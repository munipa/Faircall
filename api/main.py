"""FairCall API: serves the precomputed reports and the challenge advisor.

Run:
    uvicorn api.main:app --reload
then open http://127.0.0.1:8000

Reads the files the analysis scripts write to reports/ (set FAIRCALL_REPORTS to
use another folder): umpire_leaderboard_<season>.csv, catcher_framing_<season>.csv,
trends.csv, challenge_advisor_<season>.json and report_cards_<season>.json.
"""
from __future__ import annotations

import json
import math
import os
import re
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web" / "index.html"

app = FastAPI(title="FairCall", description="Auditing the MLB strike zone")


def reports_dir() -> Path:
    return Path(os.environ.get("FAIRCALL_REPORTS", ROOT / "reports"))


def _records(df: pd.DataFrame) -> list[dict]:
    out = df.to_dict(orient="records")
    return [{k: (None if isinstance(v, float) and math.isnan(v) else v) for k, v in r.items()}
            for r in out]


def _board(season: int) -> pd.DataFrame:
    path = reports_dir() / f"umpire_leaderboard_{season}.csv"
    if not path.exists():
        raise HTTPException(404, f"no leaderboard for {season}")
    return pd.read_csv(path)


@app.get("/api/seasons")
def seasons() -> list[int]:
    found = [int(m.group(1)) for p in reports_dir().glob("umpire_leaderboard_*.csv")
             if (m := re.fullmatch(r"umpire_leaderboard_(\d{4})\.csv", p.name))]
    return sorted(found)


LEADERBOARD_COLUMNS = ["rank", "umpire_id", "umpire", "games", "pitches", "accuracy",
                       "accuracy_low", "accuracy_high", "missed_per_game", "close_accuracy",
                       "extra_strikes_per_100", "extra_low", "extra_high",
                       "two_strike_extra_per_100", "three_ball_extra_per_100"]


@app.get("/api/leaderboard/{season}")
def leaderboard(season: int) -> list[dict]:
    board = _board(season)
    return _records(board[[c for c in LEADERBOARD_COLUMNS if c in board]])


def _report_cards(season: int) -> dict:
    """Cards written by python -m llm.report_cards, keyed by umpire id; {} if none yet."""
    path = reports_dir() / f"report_cards_{season}.json"
    return json.loads(path.read_text()).get("cards", {}) if path.exists() else {}


@app.get("/api/umpires/{umpire_id}")
def umpire(umpire_id: int) -> dict:
    history = []
    for season in seasons():
        row = _board(season)
        row = row[row["umpire_id"] == umpire_id]
        if len(row):
            entry = {"season": season, **_records(row[[c for c in LEADERBOARD_COLUMNS if c in row]])[0]}
            card = _report_cards(season).get(str(umpire_id))
            if card:
                entry["report_card"] = card["text"]
            history.append(entry)
    if not history:
        raise HTTPException(404, "umpire not found")
    return {"umpire_id": umpire_id, "umpire": history[-1]["umpire"], "history": history}


@app.get("/api/trends")
def trends() -> list[dict]:
    path = reports_dir() / "trends.csv"
    if not path.exists():
        raise HTTPException(404, "run: python -m analysis.trends")
    return _records(pd.read_csv(path))


@app.get("/api/framing/{season}")
def framing(season: int) -> list[dict]:
    path = reports_dir() / f"catcher_framing_{season}.csv"
    if not path.exists():
        raise HTTPException(404, f"run: python -m analysis.bias --season {season}")
    df = pd.read_csv(path)
    return _records(df[[c for c in ["catcher", "pitches", "extra_per_100", "low", "high", "clear"]
                        if c in df]])


def _advisor(season: int = 2026) -> dict:
    path = reports_dir() / f"challenge_advisor_{season}.json"
    if not path.exists():
        raise HTTPException(404, "run: python -m analysis.challenge_advisor --season 2026")
    return json.loads(path.read_text())


@app.get("/api/challenge/umpires")
def challenge_umpires() -> list[dict]:
    """Umpires the advisor has scouting for, for the website's dropdown."""
    umps = _advisor().get("umpires", {})
    return sorted(({"umpire_id": int(k), "umpire": v["name"]} for k, v in umps.items()),
                  key=lambda u: u["umpire"])


@app.get("/api/challenge/predict")
def challenge_predict(
        call: str = Query(..., pattern="^(strike|ball)$"),
        region: str = Query(..., pattern="^(top|bottom|inside|outside)$"),
        balls: int = Query(0, ge=0, le=3), strikes: int = Query(0, ge=0, le=2),
        pitch: str = Query("Fastball", pattern="^(Fastball|Breaking ball|Offspeed)$"),
        umpire_id: int | None = None) -> dict:
    from analysis.challenge_advisor import compare, predict

    model = _advisor()
    p = predict(model, call, region, balls, strikes, pitch, umpire_id)
    rate = model.get("wrong_rate")
    return {"probability": round(p, 4), "compared": compare(p, rate) if rate else None,
            "wrong_rate": rate, "challenge_win_rate": model.get("challenge_win_rate")}


FIGURE = re.compile(r"(strike_zone|abs_fixes)_\d{4}\.png")


@app.get("/img/{name}")
def figure(name: str):
    path = reports_dir() / name
    if not FIGURE.fullmatch(name) or not path.exists():
        raise HTTPException(404, "figure not found; run: python -m analysis.figures")
    return FileResponse(path, media_type="image/png")


@app.get("/")
def home():
    return FileResponse(WEB)
