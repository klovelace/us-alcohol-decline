# GLP-1s and the fall in alcohol sales, version 2 (2026-12-22)

**Answer:** Still a small part. GLP-1s probably cut U.S. alcohol sales by 0.1-1.0% between 2021 and 2024, or 1-10% of the 9.6% fall (changing drink strength). The highest case is 1.2% (12%; upper margin 20%). In the report since rev 49 (2026-12-22).

## What changed from version 1
| Input | Version 1 | Version 2 |
|---|---|---|
| Users' drinking before the drug | assumed 80% of average | 74% for likely users (0.52 diabetic, 0.98 not), NSDUH 2021-23 weighted to CDC and RAND use rates |
| Heavy drinkers | not separated | 5% of likely users, 56% of what they drink (all adults: 7%, 55%) |
| Rise in use, 2021-24 | 5 points | 3.9 points (1.1 diabetes, 2.8 weight loss) |
| Fall in sales | 4.8% (fixed strength) | 9.6% (changing strength) |

## Results, 2021-24
| Evidence | Cut in users' drinking | Cut in sales | Share of fall (95%) |
|---|---|---|---|
| Store purchases (Cornell/Numerator) | 1.4% | 0.1% | 1% (-1 to 3) |
| All of Us survey score | 5% | 0.2% | 2% (0 to 4) |
| Kaiser, light 12% and heavy 8% | 10% | 0.3% | 3% (-7 to 15) |
| Light 12% (Kaiser), heavy 40% (Lancet trial) | 27% | 0.9% | 10% (5 to 17) |
| Dulaglutide trial, all 29% | 29% | 1.0% | 10% (1 to 19) |
| Highest: light 29%, heavy 40% | 35% | 1.2% | 12% (6 to 20) |

- **Ceiling:** new users bought about 3.3% of U.S. alcohol. If all had quit, that is a third of the fall.
- **2021-25:** 0.1-1.9% (highest 2.3%), 1-13% of a fall of about 14%. That fall uses IWSR's unofficial -5% for 2025.
- If heavy drinkers held 75% of users' alcohol, the Lancet case rises from 0.9% to 1.1%.

## Real-world check: diabetics (glp1_diabetes_test.py, glp1_diabetes_percent.py)
47% of adults with diabetes took a GLP-1 in the past year in 2025 against 6% of others (CDC). CDC person files, 43 states, matched on age, sex and education:
- Drinks per week 2021-25: diabetics -4.0%, others -10.2%. Extra change +6.8% (-4.0 to +16.7). Before (2019-21): -0.7% (-9.9 to +7.7).
- Share who drink: diabetics -4.4%, others -4.8%. Extra +0.4% (-3.1 to +4.2).
- If use rose 20 points more among diabetics, trial-sized effects predict about -5.5%. Not seen, but if use rose only 10 points more, the test could not tell.
- Obese adults without diabetes also cut back less than the non-obese. Weaker test: losing weight moves users out of the group.

## Assumptions and limits
- 2021 use (1.7% of adults) is estimated: CDC cites 7.6% (2018) and 19.4% (2022) of type 2 diabetics; weight-loss use of 0.2% is assumed. 2024: 6.9 million diabetics (NHIS) plus 3% for weight loss (Gallup), consistent with KFF's 6%.
- Lancet trial: treatment-seeking, with therapy. The 467.5 g difference came from a search summary and the 1,175 g placebo level from the press release; the paper was not opened. Its margin is borrowed from the heavy-drinking-days result.
- Trials conflict: drinks per day did not fall significantly in Hendershot 2025 or Schacht 2026, and exenatide missed its main goal.
- Kaiser's heavy-drinker result rests on 88 users (-0.66 drinks a week, -4.57 to +3.26). VA: larger cuts in hazardous drinkers (1.38 AUDIT-C points) than overall (0.09).
- Heavy = over 7 drinks a week (women) or 14 (men). Self-reports are capped at 20 drinks a day.
- Users' profile comes from who takes GLP-1s by age, sex, weight and diabetes, not from users' own answers. If heavy drinkers seek the drugs out, the true effect is higher.

Rerun in order: `load_diabetes.py YEAR`, `glp1_user_profile.py`, `glp1_size_v2.py`, `glp1_diabetes_test.py any|dpw|bin`, `glp1_diabetes_percent.py`. NSDUH weight and diabetes file: `load_nsduh_bmi.py DATA_DIR`.
