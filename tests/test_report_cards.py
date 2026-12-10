"""Report cards: facts, the number check, template fallback, and the API, with a fake LLM."""
import json

import pandas as pd
import pytest

from llm.report_cards import check, clean, facts, run, template, write_card

ROW = {"rank": 3, "umpire_id": 7, "umpire": "Pat Example", "games": 25, "pitches": 3705,
       "accuracy": 0.9441, "accuracy_low": 0.9362, "accuracy_high": 0.9512, "missed_per_game": 8.36,
       "close_accuracy": 0.7731, "extra_strikes_per_100": -1.11, "extra_low": -1.76, "extra_high": -0.46,
       "two_strike_extra_per_100": 0.79, "three_ball_extra_per_100": -2.1}
GOOD = ("Pat Example ranked 3 of 84 umpires by accuracy in 2025. Across 25 games and 3,705 called "
        "pitches, 94.4% of their calls matched the measured strike zone, about 8.4 missed calls per game. "
        "Their zone leaned toward hitters, with 1.1 fewer strikes per 100 pitches than expected.")


def test_facts_describe_lean_only_when_the_interval_excludes_zero():
    f = " ".join(facts(ROW, 84, 2025))
    assert "3,705" in f and "94.4%" in f and "lean toward hitters" in f
    assert "three-ball counts: called 2.1 fewer" in f and "two-strike" not in f   # 0.79 is too small
    no_lean = facts({**ROW, "extra_low": -0.5, "extra_high": 0.3}, 84, 2025)
    assert any("no clear lean" in x for x in no_lean)
    assert any("before ABS" in x for x in facts(ROW, 84, 2026))


def test_check_accepts_a_faithful_card_and_flags_problems():
    f = facts(ROW, 84, 2025)
    assert check(GOOD, f) == []
    assert any("8.5" in p for p in check(GOOD.replace("8.4", "8.5"), f))
    assert any("pronoun" in p for p in check(GOOD.replace("their calls", "his calls"), f))
    assert any("opinion" in p for p in check(GOOD.replace("ranked", "had an impressive season, ranked"), f))


def test_check_requires_a_whole_surname():
    f = facts({**ROW, "umpire": "Pat Bell"}, 84, 2025)
    assert "umpire not named" in check(GOOD.replace("Pat Example", "Sam Bellinger"), f)
    assert check(GOOD.replace("Pat Example", "Bell"), f) == []


def test_clean_strips_a_heading():
    f = facts(ROW, 84, 2025)
    assert clean("Report card: Pat Example, 2025 Pat Example ranked 3 of 84.", f) == "Pat Example ranked 3 of 84."
    assert clean(GOOD, f) == GOOD


def test_bad_drafts_fall_back_to_a_template_that_passes_the_check():
    drafts = iter(["Pat Example called 99.9% right, he says.", "Still wrong: 12 games."])
    card = write_card(ROW, 84, 2025, lambda prompt: next(drafts))
    assert card["source"] == "template" and card["llm_problems"]
    assert card["text"] == template(ROW, 84, 2025) and check(card["text"], facts(ROW, 84, 2025)) == []
    assert write_card(ROW, 84, 2025, lambda prompt: GOOD) == {"text": GOOD, "source": "llm"}


@pytest.fixture
def reports(tmp_path, monkeypatch):
    pd.DataFrame([ROW, {**ROW, "rank": 4, "umpire_id": 8, "umpire": "Sam Sample"}]).to_csv(
        tmp_path / "umpire_leaderboard_2025.csv", index=False)
    monkeypatch.setenv("FAIRCALL_REPORTS", str(tmp_path))
    return tmp_path


def test_run_writes_cards_and_resumes(reports):
    calls = []
    def fake(prompt):
        calls.append(prompt)
        name = "Sam Sample" if "Sam Sample" in prompt else "Pat Example"
        rank = "4" if name == "Sam Sample" else "3"
        return GOOD.replace("Pat Example", name).replace("ranked 3 of 84", f"ranked {rank} of 2")

    out = run(2025, model="fake", limit=1, generate=fake)
    assert list(json.loads(out.read_text())["cards"]) == ["7"]
    run(2025, model="fake", generate=fake)                       # only the missing umpire
    cards = json.loads(out.read_text())["cards"]
    assert set(cards) == {"7", "8"} and len(calls) == 2
    assert all(c["source"] == "llm" for c in cards.values())


def test_api_attaches_the_card_to_umpire_history(reports):
    pytest.importorskip("fastapi")
    from fastapi.testclient import TestClient

    from api.main import app
    run(2025, use_llm=False)
    hist = TestClient(app).get("/api/umpires/7").json()["history"]
    assert hist[0]["report_card"].startswith("Pat Example ranked 3 of 2")


def test_2026_cards_always_carry_the_abs_note():
    from llm.report_cards import ABS_NOTE
    card = write_card(ROW, 84, 2026, lambda prompt: GOOD.replace("2025", "2026"))
    assert card["source"] == "llm" and card["text"].endswith(ABS_NOTE)
    assert template(ROW, 84, 2026).endswith(ABS_NOTE) and ABS_NOTE not in template(ROW, 84, 2025)

def test_failed_checkpoint_keeps_previous_report(reports, monkeypatch):
    from pathlib import Path

    out = run(2025, use_llm=False, limit=1)
    previous = out.read_bytes()
    def interrupt_write(self, *args, **kwargs):
        self.write_bytes(b"{")
        raise OSError("disk full")

    monkeypatch.setattr(Path, "write_text", interrupt_write)
    with pytest.raises(OSError, match="disk full"):
        run(2025, use_llm=False)
    assert out.read_bytes() == previous


def test_negative_limit_rejected_before_writing(reports):
    with pytest.raises(ValueError, match="nonnegative"):
        run(2025, use_llm=False, limit=-1)
    assert not (reports / "report_cards_2025.json").exists()
