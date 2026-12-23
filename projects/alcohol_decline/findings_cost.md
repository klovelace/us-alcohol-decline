# Cost test

**Answer:** Cost is at most a modest part of the decline on this evidence. Alcohol got cheaper relative to other things, and people under financial strain did not cut back measurably more than people who were not. A general "everything feels expensive" effect on everyone alike cannot be ruled out by these comparisons.

## 1. Prices and incomes (national)
| Change 2021-24 | Sticker price | Compared with all prices |
|---|---|---|
| All alcohol | +10.6% | -4.4% |
| At stores | +8.0% | -6.7% |
| Bars, restaurants | +14.9% | -0.7% |
| Rent | +20.3% | +3.9% |
| Groceries | +18.4% | +2.3% |

Real income per person fell 1.7% (2021 included stimulus money). Published sensitivities (Nelson 2013: price -0.5, income 0.6) then predict sales **up** 1.2%. Sales fell 4.8%.
- Income alone, ignoring cheaper alcohol: -1.0%, about a fifth of the fall.
- Deliberately harsh case: income measured against shelter and groceries only (-4.5%), income sensitivity of 1.0, cheaper alcohol ignored. This gives -4.5%, nearly the whole fall. So the arithmetic cannot exclude cost by itself; it needs assumptions the tests below do not support.

## 2. States
Rent growth, income growth, unemployment and "squeeze" (rent growth minus income growth) do not significantly predict the change in sales (2021-24) or in drinking or binge rates (2021-25). One SD more squeeze: sales -0.1% [-1.7, +1.5]; share drinking -0.40 points [-0.94, +0.15] against an average fall of 3.0. A 2011-24 panel gives an income sensitivity of -0.01 (se 0.18). Power is limited.

## 3. People (CDC person files, 44 states, 2021 to 2025, age-standardised)
| Group | Share drinking | Drinks per week |
|---|---|---|
| Skipped a doctor over cost | -2.4 (+/-1.8) | -11% |
| Did not | -3.0 | -15% |
| Renters | -3.2 | -16% |
| Owners | -3.1 | -15% |
| Could not pay bills (12 states, 2022-25) | -3.1 (+/-2.8) | -17% |
| Could pay | -3.3 | -16% |

- **Income rank, ages 25-64:** poorer half -4.8 points, richer half -3.5; gap -1.3 [-2.9, 0.0]. Drinks per week fell by the same amount in both halves. This is the only sign of cost, and it replaces the "$35-100k" lead in findings_health_and_2025.md, which was partly inflation moving people across fixed brackets.
- **Cost's distinct share:** owners with no cost barrier fell almost as much as everyone. The fall beyond theirs is 7-10% of the drop in share drinking (range -8 to 29%) and about zero for drinks per week (-19 to 7%).

## 4. What people say
YouGov (June 2025-June 2026), drinkers 21+ cutting back: less desire 50%, health 35%, cannot afford as much 20% (several answers allowed; sample size not given). IWSR's industry view puts more weight on affordability.

## Limits
- Strain comparisons miss any effect that hits everyone equally, including better-off people trimming extras.
- Hardship status is measured in the same survey, and different people are in each group each year.
- State alcohol tax changes were not used: no verified year-by-year list was found, and our tax proxy divides by gallons sold, which would create a false link.
- BLS regional alcohol prices cover only four regions, too few to test. No standard errors were pulled for household spending data, so it is not used here.

Code: fetch_cost.py, load_hardship.py, cost_states.py, cost_people.py, cost_ci.py.
