# AI Dev Log

| Date | Tool | Prompt / task | Outcome |
|---|---|---|---|
| 2026-11-05 | Claude Code | Planned project from proposal slides | Plan + repo scaffold |
| 2026-11-06 | Claude | Baseline called-strike models (zone rule, logistic regression, XGBoost) with tests | Tested on synthetic data, then run on real 2024-2025 data; added a within-season test after finding cross-season zone drift |
| 2026-11-07 | Claude | Umpire leaderboard: accuracy, close-pitch accuracy and extra strikes vs a cross-fitted model, with 95% intervals | Tested on synthetic data with a planted biased umpire, then run on real 2025 data (84 umpires rated) |
| 2026-11-20 | Claude | 2026 ABS challenge parser (pipeline/abs.py) and original-call restore in the leaderboard | Probed the real feed first; parser matched one game's box score 4/4; tested on synthetic feeds |
| 2026-11-20 | Claude | Multi-season trends report (analysis/trends.py); ABS report now validates our zone against ABS rulings and counts misses fixed | Run on real 2021-2026 data; our zone matched ABS rulings on 99.9% of challenged pitches |
| 2026-11-20 | Claude | Bias breakdowns (analysis/bias.py), challenge advisor (analysis/challenge_advisor.py), FastAPI + web app prototype (api/, web/) | 29 tests on synthetic data; advisor run on real 2026 challenges (AUC 0.999 in grouped CV); app checked in a browser with real leaderboards |
| 2026-11-21 | Claude | Presentation figures (analysis/figures.py) and a Findings section on the website | Checked both figures by eye on real data; fixed a scatter that overstated the share of misses ABS fixed |
| 2026-11-30 | Claude | Ran leaderboards, trends and site build for 2017-2020 (seasons downloaded by Hugh) | Data checks 0 FAIL for 2017; league expected-strikes check 0.00 every season |
| 2026-11-30 | Claude | Bias breakdowns for all 10 seasons, a leans-across-seasons table and tracking-change note in trends, catcher framing season picker on the website | All four leans held in 10 of 10 seasons; 35 tests pass |
| 2026-11-30 | Claude | Rebuilt the challenge advisor to use only in-the-moment information (call, edge, count, pitch type, 2025 umpire and catcher scouting) after the team found the old one, which used exact pitch location, unrealistic | AUC 0.561 vs 0.500 baseline; players won 54.0% of real challenges; website compares a call with a typical close call; 36 tests pass |
| 2026-12-09 | Codex | Made report-card checkpoints atomic, rejected negative generation limits, and corrected the dashboard attribution for template cards | Simulated a partial write, resumed the run, and verified negative limits through the CLI and Python function |
| 2026-12-09 | Codex | Added a two-umpire comparison with six season metrics and accuracy gaps across years to the FastAPI and static dashboards | Node regression tests passed on both page scripts for signed gaps, missing data, duplicate selections and stale responses |
