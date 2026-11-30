# Umpire consistency audit, 2020

141,115 taken pitches in 898 games. Blocked balls included.
73 of 90 umpires have at least 1,000 calls and are rated. 0 pitches had no umpire listed.

## League

- Accuracy against the measured zone: 91.8% (12.9 missed calls per game)
- Accuracy on close pitches (within 2 inches of the edge): 69.8%
- Extra strikes per 100 pitches: -0.00. This should be close to zero; it checks that the model's expectations are unbiased.
- With two strikes: -0.06; with three balls: +0.04

## Most accurate

| Rank | Umpire | Games | Accuracy (95% CI) | Missed per game | Close-pitch accuracy |
|---|---|---|---|---|---|
| 1 | Jeff Nelson | 9 | 93.9% (92.5%–95.0%) | 9.9 | 77.0% |
| 2 | John Libka | 13 | 93.9% (92.7%–94.8%) | 9.5 | 78.7% |
| 3 | Mark Ripperger | 13 | 93.5% (92.3%–94.4%) | 10.7 | 74.7% |
| 4 | Will Little | 13 | 93.4% (92.3%–94.4%) | 11.0 | 72.4% |
| 5 | Jeremie Rehak | 13 | 93.4% (92.3%–94.4%) | 10.5 | 73.3% |
| 6 | Stu Scheurwater | 12 | 93.3% (92.1%–94.3%) | 11.2 | 75.0% |
| 7 | Alan Porter | 10 | 93.3% (91.9%–94.5%) | 9.7 | 72.0% |
| 8 | Jordan Baker | 12 | 93.2% (92.0%–94.2%) | 11.2 | 74.3% |
| 9 | Pat Hoberg | 11 | 93.1% (91.8%–94.2%) | 10.5 | 69.2% |
| 10 | Chris Segal | 12 | 93.1% (91.8%–94.2%) | 9.8 | 74.1% |

## Least accurate

| Rank | Umpire | Games | Accuracy (95% CI) | Missed per game | Close-pitch accuracy |
|---|---|---|---|---|---|
| 73 | Larry Vanover | 9 | 89.4% (87.5%–90.9%) | 14.8 | 67.8% |
| 72 | Ted Barrett | 14 | 89.5% (88.1%–90.7%) | 15.6 | 65.7% |
| 71 | Doug Eddings | 14 | 89.7% (88.4%–90.9%) | 16.8 | 64.6% |
| 70 | Joe West | 11 | 89.9% (88.2%–91.3%) | 13.7 | 67.4% |
| 69 | Adam Hamari | 14 | 89.9% (88.5%–91.1%) | 15.1 | 63.4% |
| 68 | Paul Nauert | 9 | 89.9% (88.2%–91.4%) | 15.3 | 62.8% |
| 67 | Rob Drake | 14 | 90.0% (88.7%–91.2%) | 15.6 | 63.7% |
| 66 | Jerry Meals | 13 | 90.5% (89.2%–91.7%) | 14.9 | 65.9% |
| 65 | Jose Navas | 9 | 90.6% (89.0%–91.9%) | 16.0 | 65.6% |
| 64 | Chad Whitson | 11 | 90.6% (89.1%–91.9%) | 14.1 | 63.5% |

## Strike-calling tendencies

14 umpires call clearly more strikes than expected and 14 call clearly fewer (95% interval excludes zero).

Most extra strikes:

| Umpire | Extra strikes per 100 (95% CI) | With two strikes | With three balls |
|---|---|---|---|
| Adam Hamari | +3.26 (+2.34 to +4.19) | +3.71 | +2.26 |
| Ed Hickox | +2.90 (+1.95 to +3.85) | +1.90 | +0.84 |
| Lance Barrett | +2.78 (+1.87 to +3.69) | +0.07 | +2.23 |
| Doug Eddings | +2.60 (+1.71 to +3.49) | +2.88 | +1.58 |
| Nick Mahrley | +2.31 (+1.25 to +3.36) | +0.81 | +3.05 |

Fewest extra strikes:

| Umpire | Extra strikes per 100 (95% CI) | With two strikes | With three balls |
|---|---|---|---|
| Alfonso Márquez | -2.17 (-3.03 to -1.30) | -2.21 | -2.51 |
| Pat Hoberg | -1.97 (-2.99 to -0.95) | -1.55 | -0.74 |
| Mark Wegner | -1.74 (-2.81 to -0.68) | -1.17 | -7.18 |
| Edwin Moscoso | -1.62 (-2.44 to -0.80) | +0.44 | -1.40 |
| Jose Navas | -1.49 (-2.54 to -0.43) | +0.24 | +1.47 |

## How to read this

- Accuracy compares each call with the measured zone; a pitch is in if any part of the ball touches it.
- Extra strikes compare each call with what the model expects umpires in general to call for the same pitch, count and batter. Positive means more strikes than the league.
- Ranks near each other are usually not meaningfully different; check whether the intervals overlap.
- This is a consistency audit, not a verdict on any umpire.
