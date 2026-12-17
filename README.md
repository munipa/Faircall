# FairCall

Auditing the MLB strike zone with machine learning.
CPE 595 · Applied Machine Learning · Akhil Munipalli, Hugh O'Donnell, Soham Panigrahi

**Live demo:** https://munipa.github.io/Faircall (static site, no login)

## Results

**Data.** Taken pitches (called strikes and balls) from Statcast via pybaseball, with each game's home-plate umpire from the MLB Stats API. Seasons 2017–2026 are downloaded (3,501,690 taken pitches); the baseline models below use 2024 and 2025.

**Held-out test: trained on 2024 (366,873 pitches), tested on 2025 (368,845 pitches).**

| Model | AUC | Log loss | Accuracy |
|---|---|---|---|
| Zone rule (rulebook box) | 0.9215 | 0.2483 | 92.90% |
| Logistic regression | 0.9831 | 0.1578 | 93.37% |
| XGBoost | 0.9867 | 0.1403 | 93.95% |

XGBoost's log loss is 43.5% lower than the rulebook zone rule's (0.1403 vs 0.2483).

Within-season check (trained on April–July 2025, 247,397 pitches; tested on August–September 2025, 121,448 pitches): XGBoost AUC 0.9865, log loss 0.1382, 43.6% lower than the zone rule's 0.2451. Statcast's measured zone shifted between 2024 and 2025, so the within-season test gives better-calibrated probabilities.

Sources: `reports/baseline_metrics.md` and `reports/baseline_metrics_within_2025.md`.

## What it does
Umpires miss 10+ ball/strike calls per game, and the errors are skewed in predictable ways (two-strike counts, zone edges). FairCall:

1. **Learns the zone**: predicts the probability a pitch is called a strike from location, batter zone, count and pitch traits.
2. **Isolates bias**: separates systematic bias from noise, with confidence intervals on every metric.
3. **Explains it**: a local LLM turns the metrics into plain-language umpire report cards, and a challenge advisor gives the odds that a close call is wrong.

Results are framed as consistency audits, not judgments of individual umpires.

## Pipeline
Statcast pitch data → called-strike model (XGBoost) → bias and consistency engine → LLM report cards → FairCall web app

## Repo layout
| Folder | Purpose |
|---|---|
| `pipeline/` | Ingest and clean Statcast, umpire and ABS data |
| `models/` | Called-strike models (zone rule, logistic regression, XGBoost) |
| `analysis/` | Bias and consistency metrics |
| `api/` | FastAPI backend |
| `llm/` | Report cards written by a local LLM (Ollama) |
| `web/` | Single-page web app |
| `data/` | Raw and processed data (git-ignored) |
| `docs/` | Static website (GitHub Pages) and AI dev log |
| `reports/` | Generated results: leaderboards, bias, trends, figures, report cards |
| `scripts/` | Builds the static website from the reports |
| `tests/` | Tests |

## Tech stack
Python, pandas, pybaseball, MLB Stats API, scikit-learn, XGBoost, matplotlib, Ollama with Llama 3 (local LLM), FastAPI, pytest.

## Setup
Requires Python 3.10 or newer.
```bash
git clone https://github.com/munipa/Faircall.git && cd Faircall
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q            # 56 tests, all on synthetic data
```
No API keys are needed. Ollama is only needed to regenerate report cards (see Report cards).

## Usage guide
**Just want to look?** Open the live demo above, or run the app locally (see App). The
finished reports are committed, so the website works without downloading any data.

**Reproduce everything from scratch** (downloads take a while; run per season):
```bash
python -m pipeline.ingest --season 2025          # Statcast taken pitches
python -m pipeline.umpires --season 2025         # home-plate umpires
python -m pipeline.abs --season 2026             # 2026 only: ABS challenges
python -m analysis.umpire_stats --season 2025    # leaderboard
python -m analysis.bias --season 2025            # bias breakdowns and catcher framing
python -m analysis.trends                        # all seasons
python -m analysis.challenge_advisor --season 2026
python -m llm.report_cards --season 2025         # needs Ollama
python -m scripts.build_site                     # rebuild the static site in docs/
```
Each step is described below.

## Baseline model
Train on 2024 and test on 2025 (download both seasons with `pipeline.ingest` first):
```bash
python -m models.baseline              # train 2024, test 2025
python -m models.baseline --within 2025  # train Apr-Jul 2025, test Aug-Sep 2025
```
Compares a zone rule, logistic regression and XGBoost. Results go to `reports/`
(metrics table and calibration chart) and test-set predictions to `data/processed/`.

## Umpire leaderboard
Accuracy and strike-calling tendencies for each home-plate umpire in one season:
```bash
python -m pipeline.umpires --season 2025
python -m analysis.umpire_stats --season 2025
```
Writes `reports/umpire_leaderboard_<season>.md`, `.csv` and `.png`. Expected strikes come
from the XGBoost baseline cross-fitted within the season, and every metric has a 95% interval.

## 2026 ABS challenges
Statcast records the call after an ABS challenge. This recovers the umpire's original call
on every challenged pitch from the MLB Stats API game feed and reports how challenges went:
```bash
python -m pipeline.abs --season 2026
python -m analysis.umpire_stats --season 2026   # uses the original calls
```
Writes `data/raw/abs_challenges_2026.parquet` and `reports/abs_challenges_2026.md`.

## Trends across seasons
League accuracy by season, Statcast's zone measurements, and whether umpire accuracy
carries over from one season to the next:
```bash
python -m analysis.trends
```
Writes `reports/trends.md` and `reports/trends.png`.

## Bias breakdowns
Where umpires lean beyond location: by count, previous pitch, home or away,
handedness, pitch type, zone region, plus catcher framing:
```bash
python -m analysis.bias --season 2025 --catcher-names
```

## Challenge advisor
Should a player challenge a close call? The advisor uses only what a player knows in the moment:
the call, which edge the pitch was near (not which side of the line), the count, the pitch type,
and 2025 scouting on the umpire and catcher. It is trained on close 2026 pitches (within 3 inches
of the zone edge, either side) and checked with 5-fold cross-validation grouped by game:
```bash
python -m analysis.challenge_advisor --season 2026
```
- 115,368 close pitches; 20.2% were called wrong.
- Advisor AUC 0.561 (logistic regression), 0.573 with XGBoost on the same inputs. In-the-moment
  clues only nudge the odds: the advisor's estimates range from about 15% to 30%.
- Players won 54.0% of 9,894 challenges on close pitches, far above the 20.2% base rate, so what
  players see (the pitch itself, the catcher's reaction) matters more than count, umpire or pitch type.
- On the website the advisor says whether a call has better, worse or about the same odds as a
  typical close call, rather than a yes/no.

## Figures
Presentation graphs in FairCall's colors: the real strike zone vs the rulebook (and by count),
and which 2026 umpire misses ABS fixed:
```bash
python -m analysis.figures
```
Writes `reports/strike_zone_2025.png` and `reports/abs_fixes_2026.png`. The website shows both.

## Report cards
A short plain-English report card for each umpire and season, written by a local LLM through
[Ollama](https://ollama.com), so it needs no API key and costs nothing. Setup, once:
install Ollama, then `ollama pull llama3:instruct`. Run the leaderboards first, then:
```bash
python -m llm.report_cards --season 2025       # or --all for every season
python -m llm.report_cards --season 2025 --template   # no LLM: template cards
```
The model only rewrites facts taken from the leaderboard. Every number in a card is checked
against those facts, along with opinion words and pronouns, and a card that fails twice falls back to a
template. Writes `reports/report_cards_<season>.json`; existing cards are kept unless `--force`, so
an interrupted run resumes. The website shows each umpire's card above their history. Only the
person regenerating cards needs Ollama: the finished cards are committed with the site.

## App
FastAPI backend plus a single web page (leaderboard, umpire histories, trends,
catcher framing, challenge advisor). Run the analyses first, then:
```bash
uvicorn api.main:app --reload
```
and open http://127.0.0.1:8000

Use **Compare umpires** to compare two umpires from the selected leaderboard season across six workload and calling metrics, then inspect accuracy gaps across all seasons either umpire worked. Percentage gaps are shown in percentage points.

## Status
Done: data for 2017–2026 (3,501,690 taken pitches), baseline models, umpire leaderboards, bias
breakdowns and catcher framing for every season, 2026 ABS challenges, multi-season trends,
challenge advisor, LLM report cards for every umpire and season, umpire comparison and the website.

Next: compare a PyTorch model with XGBoost, and add LLM-written game recaps.

## AI tool usage
- **Claude Code and Claude** (Anthropic): project plan and repo scaffold; data pipeline, models,
  leaderboard, ABS parser, bias engine, challenge advisor, API and website, each tested on
  synthetic data before running on real seasons.
- **OpenAI Codex**: report-card checkpointing and input checks, and the umpire comparison view.
- **Llama 3 via Ollama** (inside the product): writes the umpire report cards; every number is
  checked against the data.

The team reviewed all AI-written code. For example, we caught that the first challenge advisor
used exact pitch location, which a player can't know, and had it rebuilt. Every prompt and
outcome is logged in [`docs/AI_DEV_LOG.md`](docs/AI_DEV_LOG.md).
