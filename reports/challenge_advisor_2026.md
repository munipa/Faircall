# Challenge advisor, 2026

Should you challenge this call? The advisor uses only what a player knows in the moment: the call, roughly where the pitch was (high, low, inside or outside edge, not which side of the line), the count, the pitch type, and scouting from 2025 on the umpire and catcher.

Trained on 115,368 close 2026 pitches (within 3 inches of the zone edge, either side), of which 20.2% were called wrong. Validated with 5-fold cross-validation grouped by game.

| Model | AUC | Log loss | Brier |
|---|---|---|---|
| Guess the average (20.2% wrong) | 0.500 | 0.5036 | 0.1614 |
| Advisor (logistic regression) | 0.561 | 0.5000 | 0.1602 |
| XGBoost, same inputs | 0.573 | 0.4983 | 0.1596 |

The website uses the logistic regression: it's nearly as good and easy to explain.

## Calibration

| Advisor says | Close calls | Actually wrong |
|---|---|---|
| 0%–20% | 60,546 | 17.4% |
| 20%–30% | 54,110 | 23.3% |
| 30%–40% | 712 | 26.8% |

## Where calls go wrong most

Chance a close call is wrong, by call and edge, at a 1-1 count on a fastball with an average umpire:

| Edge | Called strike | Called ball |
|---|---|---|
| Top | 25.8% | 19.7% |
| Bottom | 22.0% | 20.5% |
| Inside | 15.9% | 18.4% |
| Outside | 22.1% | 18.1% |

Other factors (odds multiplier on the call being wrong):

- Strike two strikes: ×1.22
- Ball batter ahead: ×0.87
- Ball three balls: ×1.14
- Ball two strikes: ×0.93
- Umpire lean: ×1.07 per point
- Catcher framing: ×1.06 per point
- Strike batter ahead: ×1.05
- Offspeed: ×0.95
- Strike three balls: ×0.96
- Umpire edge misses: ×1.03 per point
- First pitch: ×0.97
- Breaking ball: ×1.03

## Against the challenges players actually made

- 9,894 real 2026 challenges on close pitches; players won 54.0%.
- The advisor separates winners from losers with AUC 0.502 (0.5 = no better than chance).

| Advisor rated the challenge | Challenges | Won |
|---|---|---|
| Under 30% | 9,749 | 54.1% |
| 30–50% | 145 | 50.3% |

## Limits

- "Close" and the edge come from pitch tracking; a player's own read of the pitch is rougher.
- Players see more than these inputs (the catcher's reaction, the batter's read), which is why their own picks can beat the advisor.
- Scouting uses the previous season; umpires or catchers new to the league get league averages.
