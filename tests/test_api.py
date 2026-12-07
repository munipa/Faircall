"""API tests against a small fake reports folder."""
import json

import pandas as pd
import pytest

pytest.importorskip("fastapi")
from fastapi.testclient import TestClient  # noqa: E402

from api.main import app  # noqa: E402


@pytest.fixture
def client(tmp_path, monkeypatch):
    for season, acc in ((2024, 0.92), (2025, 0.93)):
        pd.DataFrame({"rank": [1, 2], "umpire_id": [7, 8], "umpire": ["Ump A", "Ump B"],
                      "games": 30, "pitches": 4000, "accuracy": [acc + 0.01, acc],
                      "accuracy_low": acc - 0.01, "accuracy_high": acc + 0.02,
                      "missed_per_game": [9.0, 10.0], "close_accuracy": 0.72,
                      "extra_strikes_per_100": [1.0, -1.0], "extra_low": [0.2, -1.8],
                      "extra_high": [1.8, -0.2]}).to_csv(tmp_path / f"umpire_leaderboard_{season}.csv", index=False)
    pd.DataFrame({"season": [2024, 2025], "accuracy": [0.92, 0.93], "missed_per_game": [11.0, 10.5],
                  "close_accuracy": [0.72, 0.73]}).to_csv(tmp_path / "trends.csv", index=False)
    from analysis.challenge_advisor import features
    cols = list(features(*[pd.Series([v]) for v in ["strike", "top", 0, 0, "Fastball", 0, 0, 0]]).columns)
    coefs = {c: 0.0 for c in cols}
    coefs["umpire_edge_misses"] = 0.5
    (tmp_path / "challenge_advisor_2026.json").write_text(json.dumps({
        "wrong_rate": 0.4, "challenge_win_rate": 0.54, "features": cols, "intercept": -0.5,
        "coefficients": coefs, "umpires": {"7": {"name": "Ump A", "edges": {"inside": 4.0}, "lean": 1.0}}}))
    monkeypatch.setenv("FAIRCALL_REPORTS", str(tmp_path))
    return TestClient(app)


def test_seasons_leaderboard_and_umpire_history(client):
    assert client.get("/api/seasons").json() == [2024, 2025]
    board = client.get("/api/leaderboard/2025").json()
    assert board[0]["umpire"] == "Ump A" and "accuracy" in board[0]
    ump = client.get("/api/umpires/7").json()
    assert [h["season"] for h in ump["history"]] == [2024, 2025]
    assert client.get("/api/leaderboard/1999").status_code == 404


def test_trends_framing_and_advisor(client):
    assert client.get("/api/trends").json()[-1]["season"] == 2025
    assert client.get("/api/framing/2025").status_code == 404     # not built yet
    base = client.get("/api/challenge/predict", params={"call": "strike", "region": "inside"}).json()
    ump = client.get("/api/challenge/predict", params={"call": "strike", "region": "inside", "umpire_id": 7}).json()
    assert ump["probability"] > base["probability"]
    assert base["compared"] == "average" and ump["compared"] == "better"
    assert client.get("/api/challenge/umpires").json() == [{"umpire_id": 7, "umpire": "Ump A"}]
    assert client.get("/api/challenge/predict", params={"call": "x", "region": "top"}).status_code == 422


def test_figures_are_served_only_by_name(client, tmp_path):
    (tmp_path / "strike_zone_2025.png").write_bytes(b"\x89PNG fake")
    assert client.get("/img/strike_zone_2025.png").status_code == 200
    assert client.get("/img/trends.csv").status_code == 404
    assert client.get("/img/abs_fixes_2026.png").status_code == 404


def test_home_page_serves(client):
    page = client.get("/")
    assert page.status_code == 200 and "FairCall" in page.text
