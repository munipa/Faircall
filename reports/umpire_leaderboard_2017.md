# Umpire consistency audit, 2017

380,626 taken pitches in 2,428 games. Blocked balls included.
88 of 92 umpires have at least 1,000 calls and are rated. 0 pitches had no umpire listed.

## League

- Accuracy against the measured zone: 90.5% (14.9 missed calls per game)
- Accuracy on close pitches (within 2 inches of the edge): 67.6%
- Extra strikes per 100 pitches: +0.00. This should be close to zero; it checks that the model's expectations are unbiased.
- With two strikes: -0.04; with three balls: +0.14

## Most accurate

| Rank | Umpire | Games | Accuracy (95% CI) | Missed per game | Close-pitch accuracy |
|---|---|---|---|---|---|
| 1 | Eric Cooper | 27 | 92.5% (91.7%–93.3%) | 11.3 | 71.5% |
| 2 | Vic Carapazza | 29 | 92.5% (91.7%–93.2%) | 11.1 | 72.3% |
| 3 | Ben May | 23 | 91.8% (90.8%–92.6%) | 12.7 | 69.9% |
| 4 | Lance Barksdale | 31 | 91.8% (91.0%–92.5%) | 13.1 | 70.0% |
| 5 | Tom Woodring | 26 | 91.7% (90.8%–92.5%) | 12.4 | 69.1% |
| 6 | Pat Hoberg | 29 | 91.6% (90.8%–92.4%) | 13.8 | 70.2% |
| 7 | Adam Hamari | 27 | 91.6% (90.7%–92.4%) | 13.0 | 69.5% |
| 8 | Will Little | 27 | 91.5% (90.6%–92.3%) | 13.4 | 69.7% |
| 9 | John Tumpane | 28 | 91.4% (90.6%–92.2%) | 13.3 | 69.2% |
| 10 | Mark Carlson | 28 | 91.4% (90.5%–92.2%) | 13.1 | 71.7% |

## Least accurate

| Rank | Umpire | Games | Accuracy (95% CI) | Missed per game | Close-pitch accuracy |
|---|---|---|---|---|---|
| 88 | Mike Winters | 31 | 88.7% (87.8%–89.6%) | 17.7 | 64.7% |
| 87 | Rob Drake | 30 | 88.8% (87.8%–89.6%) | 17.5 | 65.8% |
| 86 | Kerwin Danley | 25 | 88.9% (87.9%–89.8%) | 17.5 | 65.4% |
| 85 | CB Bucknor | 25 | 88.9% (87.9%–89.9%) | 17.0 | 62.8% |
| 84 | Mike Estabrook | 27 | 89.1% (88.2%–90.1%) | 16.6 | 64.5% |
| 83 | Jerry Layne | 28 | 89.2% (88.2%–90.1%) | 16.5 | 65.6% |
| 82 | Angel Hernandez | 29 | 89.4% (88.4%–90.2%) | 17.2 | 65.5% |
| 81 | Ed Hickox | 17 | 89.4% (88.2%–90.5%) | 16.9 | 65.4% |
| 80 | Larry Vanover | 25 | 89.5% (88.5%–90.4%) | 16.9 | 66.2% |
| 79 | Marvin Hudson | 28 | 89.5% (88.6%–90.4%) | 17.2 | 66.8% |

## Strike-calling tendencies

20 umpires call clearly more strikes than expected and 22 call clearly fewer (95% interval excludes zero).

Most extra strikes:

| Umpire | Extra strikes per 100 (95% CI) | With two strikes | With three balls |
|---|---|---|---|
| Doug Eddings | +3.65 (+3.01 to +4.28) | +1.59 | +4.33 |
| Bill Miller | +3.39 (+2.76 to +4.01) | +3.45 | +3.40 |
| Kerwin Danley | +1.76 (+1.06 to +2.47) | +0.94 | +5.81 |
| Mike Estabrook | +1.64 (+0.95 to +2.32) | +1.17 | +0.44 |
| Lance Barrett | +1.58 (+0.91 to +2.25) | +0.59 | +2.71 |

Fewest extra strikes:

| Umpire | Extra strikes per 100 (95% CI) | With two strikes | With three balls |
|---|---|---|---|
| Carlos Torres | -2.18 (-2.85 to -1.51) | -1.30 | -1.62 |
| Clint Fagan | -2.04 (-2.91 to -1.18) | -0.07 | -0.96 |
| Tom Woodring | -1.79 (-2.49 to -1.09) | -0.85 | -1.21 |
| Bill Welke | -1.72 (-2.36 to -1.08) | -0.40 | +0.82 |
| Mark Wegner | -1.69 (-2.35 to -1.04) | +0.22 | -4.10 |

## How to read this

- Accuracy compares each call with the measured zone; a pitch is in if any part of the ball touches it.
- Extra strikes compare each call with what the model expects umpires in general to call for the same pitch, count and batter. Positive means more strikes than the league.
- Ranks near each other are usually not meaningfully different; check whether the intervals overlap.
- This is a consistency audit, not a verdict on any umpire.
