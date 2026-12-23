# Beliefs test

**Answer:** Beliefs are the best-fitting lead of those tested, but not proven. The national timing and the age pattern fit. The person-level link is weak: people who think alcohol is harmful are about as likely to drink as others. A reasonable range is 0-45% of the decline. The data cannot pin it down further.

## What fits
- **Timing:** Gallup, "moderate drinking is bad for health": 28% (2018), 39 (2023), 45 (2024), 53 (2025), 51 (2026). Share who drink: 62 (2023), 58, 54, 54 (2026). Both moved in 2023-25 and both levelled off in 2026.
- **Age:** belief among 18-34s rose from 34% (2018) to 65% (2024); 55+ was roughly flat to 2023 and stood at 39% in 2024. Share who drink, CDC 2021-25: 18-34 -5.1 points, 35-54 -4.0, 55+ -1.1.
- **Surgeon General advisory, 3 Jan 2025:** awareness of the cancer link went from 40% (Sept 2024) to 56% (Feb 2025), Annenberg. In CDC data the autumn-to-spring fall in drinking was 2.8 points that winter, 1.6 more than the 2021-24 average (spread of those winters 0.8). The CDC form also changes each January, so this is suggestive only. Follow-up test by local news coverage: findings_advisory.md (cannot tell; local coverage was too uniform).

## What does not fit
- **Belief rose 11 points from 2018 to 2023 with little change in Gallup's drinking rate** (63 to 62).
- **People:** Gallup 2025: 55% of those who say moderate drinking is bad drink, against 54% of others. Among past-week drinkers, believers had 4.5 drinks against 6.4.
- **Sex:** women hold the belief more (60 v 47%), but in CDC data fell about the same as men (-3.4 v -3.2). Gallup shows a larger fall for women.
- **Party:** Gallup: Republicans hold the belief least (44%) but fell most (19 points since 2023); Democrats most (58%) and were steady. In CDC data, state vote share is unrelated to the fall (-0.07 points per 10 points of Trump vote [-0.6, +0.4]).

## Same-person data: HINTS (National Cancer Institute), four surveys, 2019-2024
Believers compared with everyone else, adjusted for age, sex, education, income, race:

| Survey, belief | Hold it | Share who drink, gap | Drinks per week, gap |
|---|---|---|---|
| 2019 alcohol can cause cancer | 34% | -1.0 (+/-5.3) | -5% (+/-17) |
| 2020 beer raises cancer risk | 25% | -4.0 (+/-6.3) | +7% (+/-30) |
| 2022 alcohol raises cancer chance | 65% | +7.1 (+/-4.9) | +12% (+/-24) |
| 2022 1-2 drinks a day raise health risk | 43% | -2.8 (+/-4.9) | -15% (+/-22) |
| 2024 alcohol raises cancer risk | 37% | -2.3 (+/-5.1) | +15% (+/-21) |

Question wording differs, so the "hold it" column is not a trend. Outcomes are also worded differently by year.

**Sensitive choice:** "everyone else" includes many who answer "don't know", who drink least. Against only those who say 1-2 drinks are harmless, believers are 21.5 points (+/-4.9) less likely to drink. That gap is probably inflated, because people who drink are more inclined to call it harmless.

## Share of the decline
Belief rose about 18 points from 2021 to 2025 (2021 interpolated). If the whole gap were causal:
- Who drinks: 0% from Gallup's gap; 16% [-12, 44] from the closest HINTS question.
- Drinks per week: 19% [-9, 46] HINTS; 41% Gallup, unadjusted.
- Using the believers v "harmless" gap instead gives over 100% for who drinks and about 75% for drinks per week. Not treated as credible, for the reason above, but it shows how much rests on the comparison.

These are correlations. Beliefs could also work through social norms (friends, workplaces) that reach non-believers, which no person-level comparison would show.

## Experiments elsewhere
Cancer labels in a Yukon store: sales -6.3% against control regions. Australian trial at breast screening: awareness 20% to 65%, no significant change in drinking.

## Not used
Wikipedia page views for alcohol-and-health articles: article renames make the series unreliable. No state-level belief data was found.

Code: beliefs_people.py, beliefs_states_timing.py. Raw: raw/beliefs (HINTS public files, Gallup figures from news.gallup.com, county votes 2024 from github.com/tonmcg).
