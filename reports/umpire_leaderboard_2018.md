# Umpire consistency audit, 2018

379,438 taken pitches in 2,426 games. Blocked balls included.
88 of 89 umpires have at least 1,000 calls and are rated. 0 pitches had no umpire listed.

## League

- Accuracy against the measured zone: 91.2% (13.7 missed calls per game)
- Accuracy on close pitches (within 2 inches of the edge): 69.2%
- Extra strikes per 100 pitches: -0.00. This should be close to zero; it checks that the model's expectations are unbiased.
- With two strikes: -0.02; with three balls: +0.13

## Most accurate

| Rank | Umpire | Games | Accuracy (95% CI) | Missed per game | Close-pitch accuracy |
|---|---|---|---|---|---|
| 1 | Mark Wegner | 30 | 93.1% (92.3%–93.8%) | 10.9 | 74.9% |
| 2 | John Libka | 14 | 93.1% (91.9%–94.1%) | 10.6 | 72.7% |
| 3 | Will Little | 29 | 92.8% (92.0%–93.6%) | 10.8 | 72.8% |
| 4 | Ben May | 27 | 92.7% (91.9%–93.4%) | 11.7 | 72.3% |
| 5 | Tom Woodring | 20 | 92.7% (91.7%–93.5%) | 11.2 | 73.2% |
| 6 | Jansen Visconti | 27 | 92.6% (91.8%–93.4%) | 11.7 | 72.9% |
| 7 | Pat Hoberg | 31 | 92.5% (91.8%–93.2%) | 12.1 | 73.3% |
| 8 | Ryan Blakney | 30 | 92.4% (91.6%–93.1%) | 11.7 | 73.3% |
| 9 | Vic Carapazza | 30 | 92.4% (91.6%–93.1%) | 11.6 | 71.8% |
| 10 | Lance Barksdale | 29 | 92.3% (91.5%–93.1%) | 12.3 | 71.8% |

## Least accurate

| Rank | Umpire | Games | Accuracy (95% CI) | Missed per game | Close-pitch accuracy |
|---|---|---|---|---|---|
| 88 | Joe West | 31 | 89.1% (88.2%–90.0%) | 16.3 | 65.1% |
| 87 | Rob Drake | 17 | 89.1% (87.9%–90.3%) | 16.6 | 65.8% |
| 86 | Ted Barrett | 28 | 89.2% (88.3%–90.1%) | 17.5 | 64.7% |
| 85 | Dan Iassogna | 7 | 89.5% (87.6%–91.2%) | 16.7 | 62.8% |
| 84 | Gary Cederstrom | 31 | 89.6% (88.8%–90.5%) | 16.3 | 67.7% |
| 83 | Gerry Davis | 29 | 89.9% (88.9%–90.7%) | 15.7 | 67.3% |
| 82 | Laz Diaz | 29 | 89.9% (88.9%–90.7%) | 15.5 | 64.4% |
| 81 | Brian Knight | 29 | 90.0% (89.1%–90.9%) | 15.7 | 66.0% |
| 80 | Brian O'Nora | 27 | 90.1% (89.1%–90.9%) | 16.1 | 67.2% |
| 79 | Mike Winters | 28 | 90.1% (89.1%–90.9%) | 15.7 | 67.9% |

## Strike-calling tendencies

24 umpires call clearly more strikes than expected and 25 call clearly fewer (95% interval excludes zero).

Most extra strikes:

| Umpire | Extra strikes per 100 (95% CI) | With two strikes | With three balls |
|---|---|---|---|
| Doug Eddings | +3.25 (+2.64 to +3.85) | +1.89 | +3.67 |
| Mike Estabrook | +2.23 (+1.63 to +2.82) | +2.53 | +1.38 |
| Dan Iassogna | +2.13 (+0.87 to +3.38) | -0.06 | +1.50 |
| Adam Hamari | +2.07 (+1.45 to +2.70) | +2.26 | +1.66 |
| Tripp Gibson | +1.90 (+1.29 to +2.50) | +1.62 | +1.69 |

Fewest extra strikes:

| Umpire | Extra strikes per 100 (95% CI) | With two strikes | With three balls |
|---|---|---|---|
| Pat Hoberg | -2.38 (-2.99 to -1.77) | -0.96 | -2.33 |
| Mark Wegner | -2.22 (-2.83 to -1.61) | -0.43 | -4.13 |
| Chris Guccione | -2.16 (-2.79 to -1.52) | -1.32 | -2.79 |
| John Libka | -2.15 (-3.07 to -1.24) | -1.80 | -2.21 |
| Tom Woodring | -1.97 (-2.74 to -1.20) | -3.01 | -2.64 |

## How to read this

- Accuracy compares each call with the measured zone; a pitch is in if any part of the ball touches it.
- Extra strikes compare each call with what the model expects umpires in general to call for the same pitch, count and batter. Positive means more strikes than the league.
- Ranks near each other are usually not meaningfully different; check whether the intervals overlap.
- This is a consistency audit, not a verdict on any umpire.
