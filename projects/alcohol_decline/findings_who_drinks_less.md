# Who is drinking less? (2026-12-21)

**Answer:** Mostly adults under 45. They are 46% of adults but 76% of the 2021-2025 drop in the share who drink. People 65+ did not change. The drop is similar for men and women.

Measure: any drink in the past 30 days, CDC BRFSS. Up to 47 states with both years (FL 2021 and CA, MS, NV 2025 are missing). 95% intervals from a state bootstrap.

| Group | 2021 | Change to 2025 | 95% interval |
|---|---|---|---|
| All adults | 52.3% | -3.2 pts | -3.9 to -2.4 |
| 18-24 | 49.1 | -3.9 | -5.0 to -2.8 |
| 25-34 | 61.5 | -5.8 | -6.6 to -5.0 |
| 35-44 | 59.2 | -5.2 | -6.3 to -4.2 |
| 45-54 | 54.8 | -2.8 | -3.9 to -1.4 |
| 55-64 | 51.7 | -2.4 | -3.9 to -1.1 |
| 65+ | 41.0 | +0.3 | -0.7 to +1.6 |
| Men / women | 57.4 / 47.5 | -3.2 / -3.4 | difference not significant |

Income, education and race are in `results/who_drinks_less.csv`; chart in `results/who_drinks_less.png`.

## What it says about causes
- **Not population aging:** 0.15 of the 3.2 points.
- **Not just young people:** 25-44 fell more than 18-24. For 25-34s this is a break from a flat 2011-2019 trend (6.9 points below it). 18-24s were already falling 0.3 points a year.
- **Not purely generational:** the same birth cohort drops 5-6 points over ten years as it ages. The 1981-90 cohort dropped 7.8 between 2015 and 2025, against 5.5 for the cohort before it.
- **Income:** households at $50,000-$99,999 fell 2.0 points more than those at $200,000+ (0.5 to 3.4). This fits a cost story, but bracket creep could produce it too.
- **Health beliefs (lead, untested):** Gallup's share saying moderate drinking is bad for health went 28% (2018), 39% (2023), 45% (2024), 53% (2025), 51% (2026). About two-thirds of young adults said so in 2025.

## Cautions
1. **Most of the drop is one year.** 2.0 of the points came in 2025 (state average), about three times a typical yearly move, and all 47 comparable states fell. Obesity, diabetes and exercise did not shift unusually, so it is not a general sampling problem, but a change specific to the alcohol questions cannot be ruled out. For 2021-2024 the overall drop is 1.2 points (0.5 to 1.9); 18-44 still fell most.
2. **Other surveys agree on direction.** NSDUH ages 18-25: 50.9% (2021) to 46.2% (2025), reported by WJLA. Gallup, all adults: 58% (2024) to 54% (2025).
3. **Income brackets are not fixed groups.** Every bracket fell more than the total. The likely reason is people moving up brackets as incomes and prices rose.
4. **Race conflicts across surveys.** BRFSS shows White adults falling least (-2.3) and Asian (-6.8, 32 states, small samples) and Hispanic (-4.3) adults most. Gallup shows White adults falling most and people of color steady since 2023. Treat as unresolved.
5. This is the share who drink, not how much they drink. The file has one characteristic at a time, so "young and low-income" cannot be separated.

Sources: https://data.cdc.gov/resource/dttw-5yxu ; https://news.gallup.com/poll/693362/drinking-rate-new-low-alcohol-concerns-surge.aspx ; https://news.gallup.com/poll/713534/americans-drinking-remains-record-low.aspx ; https://wjla.com/news/local/story/alcohol-use-disorder-drinking-habits-consumption-americans-data-health-gen-z-millennials-mocktails-dry-bars-sobriety-wellness-sleep-weight-loss-addiction-recovery-marijuana-trends

Rerun: `who_drinks_less.py`, then `who_chart.py`.

**Update 2026-12-22:** person-level files and 2025 industry sales (-5%) support the 2025 drop being real. See findings_health_and_2025.md.
