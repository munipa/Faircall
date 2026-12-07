"""Challenge advisor: should you challenge this call?

A player deciding on an ABS challenge doesn't know exactly where the pitch was;
they know it was close, roughly where (high, low, inside, outside), the call,
the count, the pitch type, and who is umpiring and catching. This model uses
only that. It learns from every close pitch of the season (within 3 inches of
the zone edge, either side), not just challenged ones, and predicts the chance
the call is wrong, which is the chance a challenge wins, since FairCall's zone
matches ABS rulings on 99.9% of challenged pitches.

The umpire and catcher features come from the PREVIOUS season, the way a team's
scouting report would: the umpire's miss rate on that edge (shrunk toward the
league), his strike-calling lean, and the catcher's framing.

It's then checked against the challenges players actually made.

Usage:
    python -m analysis.challenge_advisor --season 2026

Writes: reports/challenge_advisor_<season>.md and .json (the model, for the app)
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from models.baseline import BALL_RADIUS_FT, RAW_DIR, REPORTS_DIR, TARGET

CLOSE_IN = 3.0                       # "close": within 3 inches of the edge, either side
SHRINK = 200                         # pseudo-pitches pulling umpire miss rates toward the league
REGIONS = ["top", "bottom", "inside", "outside"]
REGION_NAMES = {"Top edge": "top", "Bottom edge": "bottom", "Inside edge": "inside",
                "Outside edge": "outside"}
CALLS = ["strike", "ball"]
KEYS = ["game_pk", "at_bat_number", "pitch_number"]


# ---------------------------------------------------------------- features

def features(call: pd.Series, region: pd.Series, balls: pd.Series, strikes: pd.Series,
             pitch_group: pd.Series, ump_excess: pd.Series, ump_lean: pd.Series,
             catcher: pd.Series) -> pd.DataFrame:
    """The model's inputs. Kept simple so the website can rebuild them in JavaScript."""
    s = (call == "strike").astype(float)
    b = 1 - s
    two, three = (strikes == 2).astype(float), (balls == 3).astype(float)
    ahead = (balls > strikes).astype(float)
    sign = 2 * s - 1                 # +1 for a strike call, -1 for a ball call
    X = pd.DataFrame(index=call.index)
    for c in CALLS:
        for r in REGIONS:
            X[f"{c}_{r}"] = ((call == c) & (region == r)).astype(float)
    X["strike_two_strikes"], X["strike_three_balls"], X["strike_batter_ahead"] = s * two, s * three, s * ahead
    X["ball_two_strikes"], X["ball_three_balls"], X["ball_batter_ahead"] = b * two, b * three, b * ahead
    X["first_pitch"] = ((balls == 0) & (strikes == 0)).astype(float)
    X["breaking_ball"] = (pitch_group == "Breaking ball").astype(float)
    X["offspeed"] = (pitch_group == "Offspeed").astype(float)
    X["umpire_edge_misses"] = ump_excess.astype(float)          # extra misses per 100 on this edge
    X["umpire_lean"] = sign * ump_lean.astype(float)            # leans toward this call's kind
    X["catcher_framing"] = sign * catcher.astype(float)         # good framers draw wrong strikes
    return X


def _close(df: pd.DataFrame) -> pd.DataFrame:
    inches = (df["edge_dist"] - BALL_RADIUS_FT) * 12
    out = df[inches.abs() <= CLOSE_IN].copy()
    out["region_key"] = out["region"].map(REGION_NAMES)
    out["call"] = np.where(out[TARGET] == 1, "strike", "ball")
    out["wrong"] = (out[TARGET] != out["in_zone"]).astype(int)
    return out


def scouting(prior: int, raw_dir: Path, reports_dir: Path) -> dict:
    """Umpire and catcher tendencies from the previous season."""
    from analysis.bias import load
    from analysis.umpire_stats import attach_umpires, load_umpires

    close = _close(attach_umpires(load(prior, raw_dir), load_umpires(prior, raw_dir)))
    league = close.groupby("region_key")["wrong"].mean()
    g = close.dropna(subset=["umpire_id"]).groupby(["umpire_id", "region_key"])["wrong"].agg(["sum", "size"])
    g["shrunk"] = (g["sum"] + SHRINK * league.reindex(g.index.get_level_values(1)).to_numpy()) / (g["size"] + SHRINK)
    g["excess"] = (g["shrunk"] - league.reindex(g.index.get_level_values(1)).to_numpy()) * 100
    umps = {}
    names = close.dropna(subset=["umpire_id"]).groupby("umpire_id")["umpire_name"].first()
    for (uid, region), row in g.iterrows():
        umps.setdefault(int(uid), {"name": names.get(uid, str(uid)), "edges": {}, "lean": 0.0})
        umps[int(uid)]["edges"][region] = round(float(row["excess"]), 3)
    board = reports_dir / f"umpire_leaderboard_{prior}.csv"
    if board.exists():
        for r in pd.read_csv(board).itertuples():
            if int(r.umpire_id) in umps:
                umps[int(r.umpire_id)]["lean"] = round(float(r.extra_strikes_per_100), 3)
    framing = reports_dir / f"catcher_framing_{prior}.csv"
    catchers = ({int(r.fielder_2): round(float(r.extra_per_100), 3)
                 for r in pd.read_csv(framing).itertuples()} if framing.exists() else {})
    return {"season": prior, "league_wrong_by_edge": league.round(4).to_dict(),
            "umpires": umps, "catchers": catchers}


def design(close: pd.DataFrame, scout: dict) -> pd.DataFrame:
    umps = scout["umpires"]
    excess = [umps.get(int(u), {}).get("edges", {}).get(r, 0.0) if pd.notna(u) else 0.0
              for u, r in zip(close["umpire_id"], close["region_key"])]
    lean = [umps.get(int(u), {}).get("lean", 0.0) if pd.notna(u) else 0.0 for u in close["umpire_id"]]
    catcher = close["fielder_2"].map(lambda c: scout["catchers"].get(int(c), 0.0) if pd.notna(c) else 0.0)
    return features(close["call"], close["region_key"], close["balls"], close["strikes"],
                    close.get("pitch_group", pd.Series("Fastball", index=close.index)),
                    pd.Series(excess, index=close.index), pd.Series(lean, index=close.index), catcher)


# ---------------------------------------------------------------- model

def cross_fit(X: pd.DataFrame, y: np.ndarray, groups: pd.Series, folds: int = 5) -> dict:
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import GroupKFold
    from xgboost import XGBClassifier

    p_lr, p_xgb = np.empty(len(y)), np.empty(len(y))
    for train, test in GroupKFold(n_splits=folds).split(X, groups=groups):
        lr = LogisticRegression(max_iter=2000).fit(X.iloc[train], y[train])
        p_lr[test] = lr.predict_proba(X.iloc[test])[:, 1]
        xgb = XGBClassifier(n_estimators=300, max_depth=4, learning_rate=0.05, min_child_weight=50,
                            subsample=0.8, n_jobs=-1, random_state=595).fit(X.iloc[train], y[train])
        p_xgb[test] = xgb.predict_proba(X.iloc[test])[:, 1]
    final = LogisticRegression(max_iter=2000).fit(X, y)
    return {"p": p_lr, "p_xgb": p_xgb,
            "model": {"features": list(X.columns), "intercept": float(final.intercept_[0]),
                      "coefficients": dict(zip(X.columns, map(float, final.coef_[0])))}}


def metrics(y: np.ndarray, p: np.ndarray) -> dict:
    from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score
    return {"auc": float(roc_auc_score(y, p)), "log_loss": float(log_loss(y, np.clip(p, 1e-6, 1 - 1e-6))),
            "brier": float(brier_score_loss(y, p))}


def predict(model: dict, call: str, region: str, balls: int = 0, strikes: int = 0,
            pitch_group: str = "Fastball", umpire_id: int | None = None,
            catcher_framing: float = 0.0) -> float:
    """Chance a challenge of this call wins. Used by the app."""
    ump = model.get("umpires", {}).get(str(umpire_id), {}) if umpire_id is not None else {}
    X = features(pd.Series([call]), pd.Series([region]), pd.Series([balls]), pd.Series([strikes]),
                 pd.Series([pitch_group]), pd.Series([ump.get("edges", {}).get(region, 0.0)]),
                 pd.Series([ump.get("lean", 0.0)]), pd.Series([catcher_framing])).iloc[0]
    z = model["intercept"] + sum(model["coefficients"][f] * X[f] for f in model["features"])
    return float(1 / (1 + np.exp(-z)))


# ---------------------------------------------------------------- report


def compare(p: float, wrong_rate: float, margin: float = 0.1) -> str:
    """'better', 'average' or 'worse' than a typical close call (within ±10% of the league rate)."""
    if p > wrong_rate * (1 + margin):
        return "better"
    if p < wrong_rate * (1 - margin):
        return "worse"
    return "average"

def _pct(x):
    return f"{x:.1%}"


def build_report(close: pd.DataFrame, fit: dict, ch: pd.DataFrame, season: int, prior: int) -> str:
    y = close["wrong"].to_numpy()
    base = np.full(len(y), y.mean())
    m_lr, m_x, m_b = metrics(y, fit["p"]), metrics(y, fit["p_xgb"]), metrics(y, base)
    m_b["auc"] = 0.5
    lines = [f"# Challenge advisor, {season}", "",
             "Should you challenge this call? The advisor uses only what a player knows in the "
             "moment: the call, roughly where the pitch was (high, low, inside or outside edge, "
             "not which side of the line), the count, the pitch type, and scouting from "
             f"{prior} on the umpire and catcher.", "",
             f"Trained on {len(close):,} close {season} pitches (within {CLOSE_IN:g} inches of the "
             f"zone edge, either side), of which {y.mean():.1%} were called wrong. "
             "Validated with 5-fold cross-validation grouped by game.", "",
             "| Model | AUC | Log loss | Brier |", "|---|---|---|---|",
             f"| Guess the average ({y.mean():.1%} wrong) | 0.500 | {m_b['log_loss']:.4f} | {m_b['brier']:.4f} |",
             f"| Advisor (logistic regression) | {m_lr['auc']:.3f} | {m_lr['log_loss']:.4f} | {m_lr['brier']:.4f} |",
             f"| XGBoost, same inputs | {m_x['auc']:.3f} | {m_x['log_loss']:.4f} | {m_x['brier']:.4f} |", "",
             "The website uses the logistic regression: it's nearly as good and easy to explain.", "",
             "## Calibration", "", "| Advisor says | Close calls | Actually wrong |", "|---|---|---|"]
    bins = pd.cut(fit["p"], [0, .2, .3, .4, .5, .6, 1], include_lowest=True)
    for b, g in pd.DataFrame({"p": fit["p"], "y": y}).groupby(bins, observed=True):
        lines.append(f"| {max(b.left, 0):.0%}–{b.right:.0%} | {len(g):,} | {_pct(g['y'].mean())} |")

    coef = fit["model"]["coefficients"]
    edge_cells = {f"{c}_{r}" for c in CALLS for r in REGIONS}
    top = sorted(((k, v) for k, v in coef.items() if k not in edge_cells), key=lambda kv: -abs(kv[1]))
    lines += ["", "## Where calls go wrong most", "",
              "Chance a close call is wrong, by call and edge, at a 1-1 count on a fastball with an average umpire:", "",
              "| Edge | Called strike | Called ball |", "|---|---|---|"]
    for r in REGIONS:
        ps = predict(fit["model"], "strike", r, 1, 1)
        pb = predict(fit["model"], "ball", r, 1, 1)
        lines.append(f"| {r.capitalize()} | {_pct(ps)} | {_pct(pb)} |")
    lines += ["", "Other factors (odds multiplier on the call being wrong):", ""]
    for k, v in top:
        unit = " per point" if k in {"umpire_edge_misses", "umpire_lean", "catcher_framing"} else ""
        lines.append(f"- {k.replace('_', ' ').capitalize()}: ×{np.exp(v):.2f}{unit}")

    if len(ch):
        a = ch["advisor"]
        lines += ["", "## Against the challenges players actually made", "",
                  f"- {len(ch):,} real {season} challenges on close pitches; players won "
                  f"{ch['is_overturned'].mean():.1%}.",
                  f"- The advisor separates winners from losers with AUC {metrics(ch['is_overturned'].astype(int).to_numpy(), a.to_numpy())['auc']:.3f} "
                  "(0.5 = no better than chance).",
                  "", "| Advisor rated the challenge | Challenges | Won |", "|---|---|---|"]
        for lo, hi, label in ((0, .3, "Under 30%"), (.3, .5, "30–50%"), (.5, 1.01, "50% or more")):
            g = ch[(a >= lo) & (a < hi)]
            if len(g):
                lines.append(f"| {label} | {len(g):,} | {_pct(g['is_overturned'].mean())} |")
    lines += ["", "## Limits", "",
              "- \"Close\" and the edge come from pitch tracking; a player's own read of the pitch is rougher.",
              "- Players see more than these inputs (the catcher's reaction, the batter's read), which is "
              "why their own picks can beat the advisor.",
              "- Scouting uses the previous season; umpires or catchers new to the league get league averages."]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- main

def run(season: int = 2026, raw_dir: Path = RAW_DIR, reports_dir: Path = REPORTS_DIR) -> dict:
    from analysis.bias import load
    from analysis.umpire_stats import attach_umpires, load_umpires

    prior = season - 1
    scout = scouting(prior, raw_dir, reports_dir)
    close = _close(attach_umpires(load(season, raw_dir), load_umpires(season, raw_dir)))
    close = close.dropna(subset=["region_key"]).reset_index(drop=True)
    X = design(close, scout)
    fit = cross_fit(X, close["wrong"].to_numpy(), close["game_pk"])
    close["advisor"] = fit["p"]
    ch = close[close.get("challenged", pd.Series(False, index=close.index)).fillna(False).astype(bool)]
    report = build_report(close, fit, ch, season, prior)
    reports_dir.mkdir(parents=True, exist_ok=True)
    (reports_dir / f"challenge_advisor_{season}.md").write_text(report)
    umps_now = close.dropna(subset=["umpire_id"]).groupby("umpire_id")["umpire_name"].first()
    model = {"season": season, "scouting_season": prior, "close_inches": CLOSE_IN,
             "wrong_rate": float(close["wrong"].mean()),
             "challenge_win_rate": float(ch["is_overturned"].mean()) if len(ch) else None,
             **fit["model"],
             "umpires": {str(int(u)): {"name": n, **{k: v for k, v in scout["umpires"].get(int(u), {}).items()
                                                      if k != "name"}}
                         for u, n in umps_now.items()}}
    (reports_dir / f"challenge_advisor_{season}.json").write_text(json.dumps(model, indent=1))
    print(report)
    return {"fit": fit, "close": close, "model": model}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("--season", type=int, default=2026)
    run(p.parse_args().season)


if __name__ == "__main__":
    main()
