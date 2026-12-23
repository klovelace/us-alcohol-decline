# Socializing test

**Answer:** Less time socializing does not explain the 2021-25 fall. Socializing dropped mostly before 2021, while alcohol sales were rising, and has been level or slightly up since. The same holds for young adults on the best estimates, though their margins are wide (section 5). What remains open is whether social time now involves less alcohol, and whether the 2019-21 loss of social time had a delayed effect.

## 1. Timing (US, age 15+, BLS American Time Use Survey)
| Period | Socializing time | Alcohol sales per adult 21+ |
|---|---|---|
| 2003-2019 | -18% (47 to 38 min/day) | +5% |
| 2019-2021 | -11% (to 34) | +7% |
| 2021-2024 | +4% (to 35) | -5% |

2025: 35 minutes; weekend days 53 (2021) to 55. No 2020 figure. The two moved in opposite directions in every period. The series is "socializing and communicating"; it includes parties and events (corrected: an earlier version said it did not) but not time in bars or meals out. BLS's API gives no labels, so the series was identified by matching published values (47, 41, 35 minutes in 2003, 2015, 2025); weekday and weekend series average to it within 1 minute.

## 2. Going out
- Real spending at restaurants and bars per person: 97 (2021), 103 (2022), 101 (2023), 99 (2024), 100 (2025); 2019 = 100. Includes takeout.
- Bar jobs: 343,000 (2021), 416,000 (2023), 409,000 (2025). Restaurants: 9.8m to 11.0m. The bar dip after 2023 is small (-2%) and may be a result of less drinking.
- States where bar or restaurant jobs grew more did not differ in drinking, binge or sales change in any of the 2021-based comparisons (all intervals include zero). Bar data is missing for several states in 2024-25.

## 3. People
| Group, 2021-25 (lonely: 2023-25, 13 states) | Change in share who drink | Drinks/week |
|---|---|---|
| Lonely at least sometimes | -2.9 (+/-1.5) | -10% |
| Rarely or never | -3.1 (+/-1.0) | -12% |
| Not married or partnered | -3.0 (+/-0.7) | -15% |
| Married or partnered | -3.1 (+/-0.8) | -14% |

The shares lonely (32%) and unpartnered (44%) did not change, so they contribute 0.0 points. HINTS: 10 points more social isolation goes with 0.0 (+/-2.6, 2022) and -1.5 (+/-2.5, 2024) points in drinking; average isolation did not rise. Loneliness is not the same as time spent with others.

## 4. Other studies
Drinking spreads through friends and relatives (Framingham, 12,067 people). Less going out with friends explained most of a 2011-15 fall in Czech teenage drinking; similar in Sweden. So the mechanism is real for teenagers, but adult US timing does not fit it.

## 5. By age (ATUS person files, 2003-2025, 258,954 diary days)
Checks: every diary totals 24 hours; socializing plus parties matches BLS within 0.33 minutes in every year, and the published 15-24 figures (61, 35).

| Change, 2021-22 to 2024-25 | 18-34 | 35-54 | 55+ |
|---|---|---|---|
| Socializing incl. parties | -3% [-19, +13] | +3% [-9, +15] | +10% [0, +20] |
| Time with friends | +13% [-12, +38] | +8% [-14, +30] | +12% [-4, +29] |
| With friends at night | -15% [-40, +11] | -5% [-35, +25] | -5% [-35, +25] |
| In restaurants/bars | +1% [-17, +20] | +12% [-5, +28] | +19% [+6, +33] |
| Any night with friends, night at a bar/restaurant, or party | 0% [-19, +19] | +13% [-5, +31] | +5% [-13, +22] |
| **Drinks per week (CDC)** | **-18%** | **-10%** | **-6%** |

Longer view, ages 18-34, 2017-19 to 2024-25: friends 58 to 40 minutes a day (-32%), nights with friends 17 to 9 (-46%). In 2003-05 they were 83 and 30.

**Delayed effect?** Time with friends fell by about the same share since 2017-19 at every age (-32%, -33%, -29%), but drinks per week since 2019 fell -26%, -9%, -8%. A delayed effect would have to work mainly on the young.

Limits: about 2,500 young-adult diaries in 2024-25; intervals ignore the survey's replicate weights so are slightly narrow; work time is excluded from who/where measures; ATUS does not record drinking, so it cannot show whether outings became drier. Night = activities starting 7pm-4am.

## Not tested
- **Friends drinking less (norms).** No data located follows friend groups over 2021-25. It would spread and enlarge another cause rather than start the fall.

Code: social_trend.py, social_states.py, social_people.py, social_hints.py, atus_build.py, atus_age2.py (corrected main results), atus_age.py (first pass; its 'socializing' excludes parties).
