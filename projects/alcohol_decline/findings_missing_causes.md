# What else could explain the decline? (2026-12-22)

**Answer:** Two different things were being called "the decline". (1) The 2021-24 fall in alcohol *sales* is, on the standard measure, the pandemic bump wearing off. (2) *Surveys* show no pandemic bump and a real fall below the old trend, mostly in 2025 and mostly under 45. No new cause tested here explains (2).

## 1. Pandemic rebound (rebound.py, survey_trend.py)
| Sales per adult 21+ | Fixed drink strength | Changing drink strength |
|---|---|---|
| 2019-21 | +6.7% | +5.7% |
| 2021-24 | -4.9% | -10.1% |
| 2024 against the 2010-19 trend | +0.7% (typical miss 0.7) | -6.5% (typical miss 0.9) |

(Log changes x100.) With fixed strength, all of the 2021-24 fall undoes the 2019-21 rise; with NIAAA's changing strength, 56% does. The strength series moves sharply in single years, so which is right matters and is unresolved. The total hides a shift: 2019-24 beer -9.8, wine -10.0, spirits +18.5.

Share who drank in the past 30 days (43 states with every year): 54.0 (2019), 53.2 (2021), 52.9 (2023), 52.1 (2024), 50.2 (2025). Gap from own 2011-19 trend: -0.8 (2021), -1.8 (2024), -3.6 +/-0.7 (2025). Ages 25-34: -5.9; 35-44: -4.9; 55-64: -1.8.

## 2. Birth-year groups (cohort_mix.py cohort)
Turning 21 during the pandemic did not leave a distinct mark. Those aged 24-26 in 2025 fell 0.8 points more than ages 28-34 (+/-3.0). Everyone under 45 fell: 21-23 -6.6, 24-26 -7.7, 27-29 -9.5, 30-34 -5.5, 35-39 -4.4, 40-44 -5.1; 55-64 -1.3; 65+ -0.3 (2019-25). Drinks per week: ages 21-29 -34 to -36%, 45 and over -10 to -13%. The same birth years also fell as they aged, so this is a change over time hitting the young harder, not one unlucky generation.

## 3. Population change (cohort_mix.py mix)
Age, sex, race and education together: 1% of the 2019-25 fall in who drinks, 9% for drinks per week. Race/ethnicity alone would explain 13% and age 9% of who drinks, but rising education pushes the other way (-21%). Country of birth is not in these files.

## 4. Screens (atus_screens_work.py)
Games and leisure computer use, ages 18-34: 41 minutes a day (2017-19), 56 (2021-22), 58 (2024-25). The jump came before the drinking fall. Each extra hour goes with 0.8 points fewer evenings out (-1.3 to -0.4, average 12%), so the 17-minute rise implies about 0.2 of the 5-point drop in evenings out. ATUS does not capture phone use alongside other activities and does not record drinking.

## 5. Remote work
Full workdays done at home, ages 18-34: 5%, 22%, 16% over the same periods; 35-54: 7, 27, 24. It fell back while drinking kept falling. Home workers were as likely to have an evening out: +0.7 points (-0.9 to +2.3).

## 6. Retailers running down stock
Real liquor-store sales per person fell 10% from 2021 to 2024, more than NIAAA sales (-5%), which argues against stock run-down as the explanation. But BEA real store purchases of alcohol were flat (+1%), so the sources conflict. Liquor stores exclude supermarkets; BEA counts trading up as more.

## Consequence for earlier findings
The marijuana and GLP-1 shares were measured against the 2021-24 sales fall. If that fall is mostly rebound, those shares describe the wrong target. The effect sizes stand (stores about 0%; GLP-1s an estimated 0.1-1.2% cut in sales), but the percentages of "the decline" should be restated.

## Still untested
Sleep/fitness motives, marijuana use and hemp THC, social spillovers, phone use, country of birth. State remote-work data (Census API) now needs a key.
