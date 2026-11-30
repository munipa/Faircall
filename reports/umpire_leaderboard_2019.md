# Umpire consistency audit, 2019

381,528 taken pitches in 2,415 games. Blocked balls included.
89 of 93 umpires have at least 1,000 calls and are rated. 0 pitches had no umpire listed.

## League

- Accuracy against the measured zone: 91.6% (13.3 missed calls per game)
- Accuracy on close pitches (within 2 inches of the edge): 69.2%
- Extra strikes per 100 pitches: -0.00. This should be close to zero; it checks that the model's expectations are unbiased.
- With two strikes: -0.03; with three balls: +0.12

## Most accurate

| Rank | Umpire | Games | Accuracy (95% CI) | Missed per game | Close-pitch accuracy |
|---|---|---|---|---|---|
| 1 | Jansen Visconti | 34 | 93.8% (93.1%–94.4%) | 9.9 | 74.4% |
| 2 | Will Little | 28 | 93.7% (92.9%–94.4%) | 10.1 | 74.2% |
| 3 | Pat Hoberg | 28 | 93.5% (92.8%–94.2%) | 10.2 | 72.8% |
| 4 | Jeremie Rehak | 31 | 93.4% (92.7%–94.0%) | 10.6 | 73.9% |
| 5 | John Libka | 26 | 93.2% (92.4%–93.9%) | 10.8 | 73.3% |
| 6 | Ramon De Jesus | 28 | 93.1% (92.3%–93.8%) | 11.0 | 73.7% |
| 7 | Ben May | 21 | 92.9% (92.0%–93.8%) | 10.7 | 74.0% |
| 8 | Tripp Gibson | 31 | 92.9% (92.2%–93.6%) | 11.6 | 72.2% |
| 9 | Alan Porter | 30 | 92.6% (91.8%–93.3%) | 11.9 | 69.9% |
| 10 | Brennan Miller | 9 | 92.6% (91.1%–93.8%) | 12.0 | 72.8% |

## Least accurate

| Rank | Umpire | Games | Accuracy (95% CI) | Missed per game | Close-pitch accuracy |
|---|---|---|---|---|---|
| 89 | Laz Diaz | 28 | 89.5% (88.5%–90.4%) | 16.3 | 66.3% |
| 88 | Adrian Johnson | 31 | 89.5% (88.6%–90.4%) | 16.3 | 65.5% |
| 87 | Kerwin Danley | 25 | 89.7% (88.8%–90.7%) | 16.0 | 66.9% |
| 86 | Ed Hickox | 27 | 89.9% (89.0%–90.7%) | 16.7 | 64.1% |
| 85 | Ted Barrett | 29 | 90.0% (89.1%–90.8%) | 15.7 | 66.7% |
| 84 | CB Bucknor | 29 | 90.0% (89.2%–90.9%) | 16.1 | 66.4% |
| 83 | Mark Carlson | 25 | 90.1% (89.2%–91.0%) | 16.2 | 67.2% |
| 82 | Tom Hallion | 26 | 90.3% (89.4%–91.2%) | 15.5 | 67.4% |
| 81 | Joe West | 31 | 90.4% (89.6%–91.2%) | 15.3 | 69.0% |
| 80 | Gerry Davis | 28 | 90.4% (89.5%–91.2%) | 15.4 | 66.6% |

## Strike-calling tendencies

23 umpires call clearly more strikes than expected and 21 call clearly fewer (95% interval excludes zero).

Most extra strikes:

| Umpire | Extra strikes per 100 (95% CI) | With two strikes | With three balls |
|---|---|---|---|
| Doug Eddings | +2.33 (+1.71 to +2.94) | +0.92 | +0.84 |
| Bill Miller | +2.07 (+1.45 to +2.70) | +1.84 | +1.36 |
| Vic Carapazza | +1.99 (+1.33 to +2.65) | +2.27 | +3.08 |
| Nick Mahrley | +1.67 (+0.77 to +2.57) | +1.98 | +2.95 |
| Adam Hamari | +1.57 (+0.96 to +2.19) | +0.90 | +1.70 |

Fewest extra strikes:

| Umpire | Extra strikes per 100 (95% CI) | With two strikes | With three balls |
|---|---|---|---|
| Dana DeMuth | -2.68 (-3.48 to -1.89) | -2.81 | -1.69 |
| Brennan Miller | -1.91 (-3.03 to -0.80) | +0.31 | -3.10 |
| Mark Wegner | -1.87 (-2.49 to -1.25) | -0.02 | -2.84 |
| Tom Woodring | -1.85 (-2.72 to -0.99) | -1.67 | -0.15 |
| Alfonso Márquez | -1.83 (-2.40 to -1.25) | -1.37 | -1.46 |

## How to read this

- Accuracy compares each call with the measured zone; a pitch is in if any part of the ball touches it.
- Extra strikes compare each call with what the model expects umpires in general to call for the same pitch, count and batter. Positive means more strikes than the league.
- Ranks near each other are usually not meaningfully different; check whether the intervals overlap.
- This is a consistency audit, not a verdict on any umpire.
