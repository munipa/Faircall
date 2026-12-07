"""Synthetic 2025 + 2026 seasons; tests the advisor logic only."""
import json

import numpy as np
import pandas as pd

from analysis.challenge_advisor import features, predict, run
from models.baseline import BALL_RADIUS_FT, edge_distance_ft


def _season(year, n, rng, with_challenges=False):
    df = pd.DataFrame({
        "game_pk": rng.integers(0, 300, n) + year * 1000, "game_date": f"{year}-06-01", "game_type": "R",
        "at_bat_number": rng.integers(1, 70, n), "pitch_number": rng.integers(1, 7, n),
        "plate_x": rng.uniform(-1.3, 1.3, n), "plate_z": rng.uniform(1.1, 3.9, n),
        "sz_top": 3.3, "sz_bot": 1.6, "balls": rng.integers(0, 4, n), "strikes": rng.integers(0, 3, n),
        "stand": "R", "p_throws": "R", "inning_topbot": rng.choice(["Top", "Bot"], n),
        "home_team": "NYM", "away_team": "PHI", "pitch_type": rng.choice(["FF", "SL"], n),
        "fielder_2": rng.integers(1, 4, n),
    }).drop_duplicates(["game_pk", "at_bat_number", "pitch_number"]).reset_index(drop=True)
    edge = edge_distance_ft(df)
    truth = (edge <= BALL_RADIUS_FT).astype(int)
    ump = (df["game_pk"] % 5).to_numpy()
    inside = (-df["plate_x"]).to_numpy() > 0.5                       # righty batters: inside = negative x
    # Umpire 0 calls extra strikes on the inside edge; everyone misses near the edge.
    logit = -14 * (edge - BALL_RADIUS_FT) + 1.5 * ((ump == 0) & inside)
    umpire_call = (rng.random(len(df)) < 1 / (1 + np.exp(-logit))).astype(int)
    challenged = np.zeros(len(df), bool)
    if with_challenges:
        near = np.abs(edge - BALL_RADIUS_FT) < 0.25
        challenged = near & (rng.random(len(df)) < 0.2)
    df["called_strike"] = np.where(challenged, truth, umpire_call).astype("int8")
    df["description"] = np.where(df["called_strike"] == 1, "called_strike", "ball")
    umps = pd.DataFrame({"game_pk": sorted(df["game_pk"].unique())})
    umps["umpire_id"] = umps["game_pk"] % 5
    umps["umpire_name"] = "Ump " + umps["umpire_id"].astype(str)
    ch = df.loc[challenged, ["game_pk", "at_bat_number", "pitch_number"]].copy()
    ch["final_call"] = np.where(truth[challenged] == 1, "C", "B")
    ch["original_call"] = np.where(umpire_call[challenged] == 1, "C", "B")
    ch["is_overturned"] = ch["final_call"] != ch["original_call"]
    ch["challenger_role"] = "catcher"
    return df, umps, ch


def test_advisor_learns_umpire_and_edge_and_saves_a_usable_model(tmp_path):
    rng = np.random.default_rng(11)
    raw, rep = tmp_path / "raw", tmp_path / "rep"
    raw.mkdir()
    rep.mkdir()
    for year, chal in ((2025, False), (2026, True)):
        df, umps, ch = _season(year, 40000, rng, chal)
        df.to_parquet(raw / f"statcast_{year}_06.parquet")
        umps.to_parquet(raw / f"umpires_{year}.parquet")
        if chal:
            ch.to_parquet(raw / f"abs_challenges_{year}.parquet")
    pd.DataFrame({"umpire_id": range(5), "extra_strikes_per_100": [2.0, 0, 0, 0, 0]}).to_csv(
        rep / "umpire_leaderboard_2025.csv", index=False)

    out = run(2026, raw_dir=raw, reports_dir=rep)
    model = json.loads((rep / "challenge_advisor_2026.json").read_text())
    assert model["umpires"]["0"]["edges"]["inside"] > model["umpires"]["1"]["edges"]["inside"]
    # A called strike on the inside edge is more likely wrong with umpire 0 than umpire 1.
    assert (predict(model, "strike", "inside", umpire_id=0) >
            predict(model, "strike", "inside", umpire_id=1))
    assert 0 < predict(model, "ball", "top", 3, 0) < 1
    text = (rep / "challenge_advisor_2026.md").read_text()
    for heading in ("## Calibration", "## Where calls go wrong most",
                    "## Against the challenges players actually made"):
        assert heading in text


def test_features_mirror_the_call():
    X = features(pd.Series(["strike", "ball"]), pd.Series(["inside", "inside"]), pd.Series([3, 3]),
                 pd.Series([2, 2]), pd.Series(["Fastball", "Offspeed"]), pd.Series([1.0, 1.0]),
                 pd.Series([2.0, 2.0]), pd.Series([1.0, 1.0]))
    assert X.loc[0, "strike_inside"] == 1 and X.loc[1, "ball_inside"] == 1
    assert X.loc[0, "umpire_lean"] == 2.0 and X.loc[1, "umpire_lean"] == -2.0
    assert X.loc[1, "offspeed"] == 1 and X.loc[0, "strike_three_balls"] == 1
