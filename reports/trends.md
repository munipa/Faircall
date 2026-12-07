# Umpire accuracy across seasons

| Season | Calls | Accuracy | Missed per game | Close-pitch accuracy | Strike rate | Zone top (in) | Zone bottom (in) |
|---|---|---|---|---|---|---|---|
| 2017 | 380,626 | 90.5% | 14.9 | 67.6% | 31.7% | 41.68 | 19.69 |
| 2018 | 379,438 | 91.2% | 13.7 | 69.2% | 31.9% | 41.13 | 19.27 |
| 2019 | 381,528 | 91.6% | 13.3 | 69.2% | 31.3% | 40.37 | 19.22 |
| 2020 | 141,115 | 91.8% | 12.9 | 69.8% | 31.4% | 40.35 | 19.14 |
| 2021 | 370,554 | 92.2% | 11.9 | 71.0% | 31.4% | 40.45 | 19.01 |
| 2022 | 366,941 | 92.5% | 11.3 | 71.7% | 31.6% | 40.55 | 19.19 |
| 2023 | 374,385 | 92.8% | 11.0 | 73.1% | 31.5% | 40.30 | 19.12 |
| 2024 | 366,873 | 92.6% | 11.2 | 72.3% | 31.7% | 40.88 | 19.21 |
| 2025 | 368,845 | 92.9% | 10.8 | 73.0% | 31.3% | 41.23 | 19.26 |
| 2026 (ABS) | 371,385 | 93.5% | 9.9 | 72.9% | 30.9% | 38.57 | 19.47 |

## Reading the trend

- Missed calls per game went from 14.9 in 2017 to 9.9 in 2026.
- Before ABS, Statcast's average zone top moved by up to 1.38 inches between seasons. Part of any year-to-year change can come from the measurement, not the umpires, so treat small changes with care.
- MLB switched pitch tracking from TrackMan to Hawk-Eye in 2020. Seasons before and after it measure location and the zone with different systems, so part of the change across that line can come from the switch.
- 2026 uses a height-based ABS zone and the umpires' original calls (5,686 overturned calls restored), so compare it with earlier seasons cautiously.

## Is umpire accuracy a stable trait?

Correlation of each umpire's numbers from one season to the next (1 = perfectly consistent, 0 = no relationship).

| Seasons | Umpires in both | Accuracy | Extra strikes |
|---|---|---|---|
| 2017→2018 | 84 | 0.65 | 0.67 |
| 2018→2019 | 85 | 0.66 | 0.62 |
| 2019→2020 | 69 | 0.50 | 0.60 |
| 2020→2021 | 71 | 0.54 | 0.40 |
| 2021→2022 | 84 | 0.69 | 0.68 |
| 2022→2023 | 81 | 0.59 | 0.67 |
| 2023→2024 | 85 | 0.65 | 0.55 |
| 2024→2025 | 81 | 0.58 | 0.48 |
| 2025→2026 | 81 | 0.66 | 0.59 |

Average: accuracy 0.61, extra strikes 0.58. Higher means umpires' tendencies carry over, so they reflect the umpire rather than luck.

## Do the leans hold every season?

Average extra strikes per 100 pitches beyond location (from analysis.bias). Positive = more strikes than location explains.

| Season | Hitter's counts (2-0, 3-0, 3-1) | Pitcher's counts (0-2, 1-2) | Two strikes (0-2, 1-2, 2-2, 3-2) | Inside edge | Outside edge |
|---|---|---|---|---|---|
| 2017 | +2.84 | -1.92 | -1.49 | -11.31 | +5.43 |
| 2018 | +2.75 | -2.03 | -1.55 | -12.75 | +6.24 |
| 2019 | +2.62 | -1.93 | -1.52 | -11.71 | +5.88 |
| 2020 | +2.57 | -1.83 | -1.58 | -8.75 | +4.78 |
| 2021 | +2.52 | -1.75 | -1.36 | -9.51 | +4.91 |
| 2022 | +2.49 | -1.68 | -1.29 | -7.36 | +3.71 |
| 2023 | +2.38 | -1.91 | -1.37 | -6.87 | +3.46 |
| 2024 | +2.41 | -1.84 | -1.47 | -7.89 | +3.73 |
| 2025 | +2.28 | -1.60 | -1.27 | -5.07 | +2.52 |
| 2026 | +1.73 | -1.35 | -1.25 | -3.02 | +1.65 |

- More strikes in hitter's counts: 10 of 10 seasons.
- Fewer strikes with two strikes: 10 of 10 seasons.
- Fewer strikes on the inside edge: 10 of 10 seasons.
- More strikes on the outside edge: 10 of 10 seasons.
