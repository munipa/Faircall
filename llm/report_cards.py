"""Write a plain-English report card for each umpire with a local LLM (Ollama, no API key).

The numbers come from the season leaderboard (python -m analysis.umpire_stats). This
script turns them into short fact phrases, asks a local model to write a paragraph
from only those facts, and checks that every number in the paragraph is one of the
facts. If a paragraph fails the check twice, the umpire gets a template card instead,
so a card can never show a wrong number.

Setup (once): install Ollama from https://ollama.com, then
    ollama pull llama3:instruct

Usage:
    python -m llm.report_cards --season 2025
    python -m llm.report_cards --all                      # every season with a leaderboard
    python -m llm.report_cards --season 2025 --limit 5    # quick look at a few cards
    python -m llm.report_cards --season 2025 --template   # no LLM, template cards only
    python -m llm.report_cards --season 2025 --force      # rewrite existing cards

Output: reports/report_cards_<season>.json, which the API and website show on each
umpire's panel. Existing cards are kept unless --force, so an interrupted run resumes.
"""
from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MODEL = "llama3:instruct"
DEFAULT_HOST = "http://localhost:11434"
SEED = 595
ALWAYS_OK = {"95", "100"}          # "95% interval", "per 100 pitches"
COUNT_LEAN = 1.5                   # mention a count split only if it's at least this big

SYSTEM = """You write short report cards about MLB home-plate umpires for a statistics project.
Rules:
- Use only the facts you are given. Do not add any other number, statistic, comparison or opinion.
- Copy numbers exactly as written in the facts. Do not round, convert or calculate new ones.
- Write 3 or 4 sentences as one paragraph of plain prose: no title, no bullet points, no markdown.
- Start with the umpire's name and the season.
- Refer to the umpire by name or as "they". Never use "he" or "she".
- Mention the rank, the accuracy, the missed calls per game and the zone lean.
- This is a consistency audit, not a judgment: stay neutral. No praise or criticism words such as
  impressive, excellent, reliable, solid, poor or struggled.

Example. Facts:
- Umpire: Jordan Example
- Season: 2030
- Rank by accuracy: 40 of 80 umpires
- Games behind the plate: 30
- Called pitches (pitches the batter did not swing at): 4,200
- Calls that matched the measured strike zone: 93.1% (95% interval 92.3% to 93.8%)
- Missed calls per game: 9.6
- Accuracy on close pitches near the edge of the zone: 71.5%
- Zone lean: called 1.4 more strikes per 100 pitches than expected for the same pitches, a clear lean toward pitchers
Report card:
Jordan Example ranked 40 of 80 umpires by accuracy in 2030. Across 30 games and 4,200 called pitches, 93.1% of their calls matched the measured strike zone, about 9.6 missed calls per game. On close pitches near the edge of the zone they were right 71.5% of the time. Their zone leaned toward pitchers, with 1.4 more strikes per 100 pitches than expected for the same pitches."""

OPINION = re.compile(r"\b(impressive\w*|excellent|outstanding|great|stellar|remarkabl\w*|solid|reliabl\w*|"
                     r"unreliabl\w*|poor\w*|bad|terribl\w*|struggl\w*|best|worst|biased|unfair)\b", re.IGNORECASE)


def reports_dir() -> Path:
    return Path(os.environ.get("FAIRCALL_REPORTS", ROOT / "reports"))


def _pct(x: float) -> str:
    return f"{100 * x:.1f}%"


def _signed(x: float) -> str:
    return f"{abs(x):.1f}"


def facts(row: dict, n_umpires: int, season: int) -> list[str]:
    """Turn one leaderboard row into the fact phrases the model may use."""
    out = [
        f"Umpire: {row['umpire']}",
        f"Season: {season}",
        f"Rank by accuracy: {int(row['rank'])} of {n_umpires} umpires",
        f"Games behind the plate: {int(row['games'])}",
        f"Called pitches (pitches the batter did not swing at): {int(row['pitches']):,}",
    ]
    acc = f"Calls that matched the measured strike zone: {_pct(row['accuracy'])}"
    if row.get("accuracy_low") is not None and row.get("accuracy_high") is not None:
        acc += f" (95% interval {_pct(row['accuracy_low'])} to {_pct(row['accuracy_high'])})"
    out.append(acc)
    out.append(f"Missed calls per game: {row['missed_per_game']:.1f}")
    if row.get("close_accuracy") is not None:
        out.append(f"Accuracy on close pitches near the edge of the zone: {_pct(row['close_accuracy'])}")

    extra, lo, hi = row.get("extra_strikes_per_100"), row.get("extra_low"), row.get("extra_high")
    if extra is not None and lo is not None and hi is not None:
        if lo > 0:
            out.append(f"Zone lean: called {_signed(extra)} more strikes per 100 pitches than expected "
                       "for the same pitches, a clear lean toward pitchers")
        elif hi < 0:
            out.append(f"Zone lean: called {_signed(extra)} fewer strikes per 100 pitches than expected "
                       "for the same pitches, a clear lean toward hitters")
        else:
            out.append("Zone lean: no clear lean; strikes called were in line with what was expected")

    for key, count in (("two_strike_extra_per_100", "two-strike counts"),
                       ("three_ball_extra_per_100", "three-ball counts")):
        x = row.get(key)
        if x is not None and abs(x) >= COUNT_LEAN:
            word = "more" if x > 0 else "fewer"
            out.append(f"On {count}: called {_signed(x)} {word} strikes per 100 pitches than expected")

    if season >= 2026:
        out.append("Note: in this season these are the umpire's original calls, before ABS challenges")
    return out


NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?")


def numbers(text: str) -> set[str]:
    return {m.replace(",", "").rstrip(".") for m in NUMBER.findall(text)}


def check(text: str, fact_list: list[str]) -> list[str]:
    """Problems with a generated card; an empty list means it can be used."""
    problems = []
    allowed = numbers(" ".join(fact_list)) | ALWAYS_OK
    stray = sorted(numbers(text) - allowed)
    if stray:
        problems.append(f"numbers not in the facts: {', '.join(stray)}")
    name = fact_list[0].split(": ", 1)[1]
    last_name = re.escape(name.split()[-1])
    if not re.search(rf"(?<!\w){last_name}(?!\w)", text):
        problems.append("umpire not named")
    if re.search(r"\b(he|she|him|her|his|hers)\b", text, re.IGNORECASE):
        problems.append("gendered pronoun")
    if not 120 <= len(text) <= 900:
        problems.append(f"length {len(text)}")
    if (m := OPINION.search(text)):
        problems.append(f"opinion word '{m.group(0)}'")
    if re.search(r"^\s*([-*#]|\d+\.)", text, re.MULTILINE):
        problems.append("not plain prose")
    return problems


def clean(text: str, fact_list: list[str]) -> str:
    """Tidy a draft: one paragraph, no "Report card:" label or "Name, 2025" heading."""
    text = " ".join(text.split())
    text = re.sub(r"^(\*\*)?report card:?(\*\*)?\s*", "", text, flags=re.IGNORECASE)
    name = re.escape(fact_list[0].split(": ", 1)[1])
    season = fact_list[1].split(": ", 1)[1]
    return re.sub(rf"^(\*\*)?{name},?\s*(\({season}\)|{season})?(\*\*)?[:.]?\s+(?=[A-Z])", "", text).strip()


ABS_NOTE = "These are the original calls, before ABS challenges."


def abs_note(text: str, season: int) -> str:
    """From 2026 every card must say it rates the original calls; the model tends to drop it."""
    return text if season < 2026 or "ABS" in text else f"{text} {ABS_NOTE}"


def template(row: dict, n_umpires: int, season: int) -> str:
    """Fallback card built from the same facts, with no LLM."""
    name, last = row["umpire"], row["umpire"].split()[-1]
    text = (f"{name} ranked {int(row['rank'])} of {n_umpires} umpires by accuracy in {season}, "
            f"calling {_pct(row['accuracy'])} of {int(row['pitches']):,} taken pitches over "
            f"{int(row['games'])} games in line with the measured zone, about "
            f"{row['missed_per_game']:.1f} missed calls per game.")
    if row.get("close_accuracy") is not None:
        text += f" On close pitches near the edge, {last} got {_pct(row['close_accuracy'])} right."
    lo, hi, extra = row.get("extra_low"), row.get("extra_high"), row.get("extra_strikes_per_100")
    if lo is not None and hi is not None and extra is not None:
        if lo > 0:
            text += f" The zone leaned toward pitchers: {_signed(extra)} more strikes per 100 pitches than expected."
        elif hi < 0:
            text += f" The zone leaned toward hitters: {_signed(extra)} fewer strikes per 100 pitches than expected."
        else:
            text += " There was no clear lean toward pitchers or hitters."
    return abs_note(text, season)


def ollama(prompt: str, model: str, host: str) -> str:
    import requests

    try:
        r = requests.post(f"{host}/api/generate", timeout=300, json={
            "model": model, "system": SYSTEM, "prompt": prompt, "stream": False,
            "options": {"temperature": 0, "seed": SEED, "num_predict": 300}})
    except requests.exceptions.ConnectionError:
        raise SystemExit(f"can't reach Ollama at {host}. Start the Ollama app (or run: ollama serve), "
                         f"then: ollama pull {model}")
    if r.status_code == 404:
        raise SystemExit(f"Ollama doesn't have {model}. Run: ollama pull {model}")
    r.raise_for_status()
    return r.json()["response"].strip()


def write_card(row: dict, n_umpires: int, season: int, generate=None) -> dict:
    """One umpire's card: the LLM's paragraph if it passes the check, else the template."""
    fact_list = facts(row, n_umpires, season)
    if generate is not None:
        prompt = "Facts:\n" + "\n".join(f"- {f}" for f in fact_list) + "\n\nWrite the report card."
        problems = []
        for _ in range(2):
            text = clean(generate(prompt), fact_list)
            problems = check(text, fact_list)
            if not problems:
                return {"text": abs_note(text, season), "source": "llm"}
            prompt += f"\n\nYour last draft had problems ({'; '.join(problems)}). Write it again, following the rules."
        return {"text": template(row, n_umpires, season), "source": "template",
                "llm_problems": problems}
    return {"text": template(row, n_umpires, season), "source": "template"}


def _save_cards(path: Path, season: int, model: str, cards: dict) -> None:
    # Stage the snapshot on the same filesystem so readers see a complete JSON file.
    with TemporaryDirectory(dir=path.parent) as directory:
        staged = Path(directory) / path.name
        staged.write_text(json.dumps({"season": season, "model": model, "cards": cards}, indent=1))
        if path.exists():
            staged.chmod(path.stat().st_mode)
        staged.replace(path)


def run(season: int, model: str = DEFAULT_MODEL, host: str = DEFAULT_HOST, use_llm: bool = True,
        force: bool = False, limit: int | None = None, generate=None) -> Path:
    if limit is not None and limit < 0:
        raise ValueError("limit must be nonnegative")
    import pandas as pd

    board_path = reports_dir() / f"umpire_leaderboard_{season}.csv"
    if not board_path.exists():
        raise SystemExit(f"no leaderboard for {season}; run: python -m analysis.umpire_stats --season {season}")
    board = pd.read_csv(board_path)
    rows = [{k: (None if pd.isna(v) else v) for k, v in r.items()} for r in board.to_dict("records")]

    out_path = reports_dir() / f"report_cards_{season}.json"
    source = model if use_llm else "template"
    cards = {}
    if out_path.exists() and not force:
        old = json.loads(out_path.read_text())
        if old.get("model") == source:
            cards = old.get("cards", {})
    if use_llm and generate is None:
        generate = lambda p: ollama(p, model, host)  # noqa: E731

    todo = [r for r in rows if str(int(r["umpire_id"])) not in cards][:limit]
    print(f"{season}: {len(rows)} umpires, {len(cards)} already written, writing {len(todo)} with {source}")
    for i, row in enumerate(todo, 1):
        card = write_card(row, len(rows), season, generate if use_llm else None)
        cards[str(int(row["umpire_id"]))] = card
        flag = "" if card["source"] == ("llm" if use_llm else "template") else "  (template fallback)"
        print(f"  [{i}/{len(todo)}] {row['umpire']}{flag}")
        _save_cards(out_path, season, source, cards)
    if not todo:
        _save_cards(out_path, season, source, cards)
    fallbacks = sum(c["source"] == "template" for c in cards.values()) if use_llm else 0
    print(f"  saved {len(cards)} cards -> {out_path.name}" + (f" ({fallbacks} template fallbacks)" if use_llm else ""))
    return out_path


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--season", type=int)
    g.add_argument("--all", action="store_true", help="every season with a leaderboard")
    p.add_argument("--model", default=os.environ.get("FAIRCALL_LLM_MODEL", DEFAULT_MODEL))
    p.add_argument("--host", default=os.environ.get("OLLAMA_HOST", DEFAULT_HOST))
    p.add_argument("--template", action="store_true", help="template cards only, no LLM")
    p.add_argument("--force", action="store_true", help="rewrite existing cards")
    p.add_argument("--limit", type=int, help="write at most this many new cards")
    a = p.parse_args()
    if a.limit is not None and a.limit < 0:
        p.error("--limit must be nonnegative")
    host = a.host if a.host.startswith("http") else f"http://{a.host}"
    seasons = [a.season] if a.season else sorted(
        int(m.group(1)) for f in reports_dir().glob("umpire_leaderboard_*.csv")
        if (m := re.fullmatch(r"umpire_leaderboard_(\d{4})\.csv", f.name)))
    for s in seasons:
        run(s, a.model, host, not a.template, a.force, a.limit)


if __name__ == "__main__":
    main()
