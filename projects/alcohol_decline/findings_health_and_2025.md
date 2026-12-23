# Person-level data and the healthy-living test

**Answers:** (1) The 2025 drop looks real. (2) "Healthy" places and people drink more, not less. (3) They did not cut back noticeably more than others, so healthy living as measured here does not explain the decline.

Files: seven CDC BRFSS person files, 2019-2025. Rates rebuilt from them match CDC's published state rates within 0.05 points for drinking, binge, heavy, exercise, obesity and smoking. CDC-layout column positions for 2024 alcohol summary variables, as first read, were two columns off; found by that check and corrected.

## 1. Is the 2025 drop real?
Any drink, 44 states present in all of 2021-2025: 52.7 / 53.3 / 52.2 / 51.5 / 49.5%.

For: industry volume (IWSR) fell 5% in 2025, down in nearly every state (beer -6, wine -6, spirits -4); Gallup 58% to 54%; the drop appears in all four quarters and in both landline (38.0 to 37.2) and cell (52.7 to 50.3) interviews; obesity and exercise did not jump.
Still open: 2024 Q4 to 2025 Q1 fell 2.7 points; the same step in earlier years was 0.3 to 2.0. Interviews done in January on the old form always show 3.6-5.3 points more drinking than those on the new form, so that overlap is a caller-selection effect and cannot settle 2025 (only 2 states).

## 2. How much, not just whether
Drinks per adult per week (self-reported, capped at 70): 2.83 to 2.41 from 2021 to 2025, -15%. About 40% of that is fewer drinkers and 60% is less per drinker. Ages 25-44: -21%; 65+: -7%.

## 3. Age with income
Largest fall in share drinking: ages 25-44 earning $35-100k, 61.5 to 53.4 (-8.1, +/-1.4). Same age $100k+: -6.2; under $35k: -4.3 (+/-2.8). At 45-64 the middle bracket also fell most (-6.2 against -2.8 at $100k+). Brackets are not inflation-adjusted, so people drift upward. By education (no drift), falls at 25-44 are similar: -5.3 to -6.4. **Superseded:** ranking people by income instead of fixed brackets shows the poorer half falling somewhat more, not a middle-income peak. See findings_cost.md.

## 4. What the health rankings use
| Ranking | Area | Ingredients | Alcohol inside? |
|---|---|---|---|
| America's Health Rankings 2025 | states | 99 measures, 50 weighted, 31 sources | Yes: excessive drinking, from BRFSS, weighted |
| County Health Rankings | counties, states | about 80 columns, downloadable | Yes: excessive drinking, alcohol-impaired deaths |
| ACSM American Fitness Index | 100 cities | BRFSS, Census, EPA, food insecurity | Not confirmed; ACSM's site refused access |
| CDC PLACES | cities, tracts | modelled from BRFSS | Yes: binge drinking |

Using a published ranking as is would partly test drinking against itself.

## 5. Health measure without alcohol
Built from the 2021 County Health Rankings release (data mostly before the decline). *Lifestyle*: smoking, obesity, inactivity, short sleep, diabetes. *Place*: life expectancy, exercise access, food environment, clean air, not driving alone (no BRFSS). Colorado ranks 1st and 5th, DC 6th and 3rd.

- **Levels:** healthier states drink more (r = +0.55 lifestyle, +0.66 place).
- **Cities:** r = +0.41 between health and binge drinking in the 100 largest. Denver is 4th healthiest and has the highest binge rate (24.4%); DC is 10th and 2nd highest (22.6%); median 16.2%.
- **Change 2021-25, share drinking:** one step (1 SD) healthier went with -0.20 (lifestyle, p 0.60) or -0.36 (place, p 0.32), against an average fall of 3.0. Binge, heavy and sales (2021-24): none significant. Power is limited: an effect up to about 1 point per SD is not ruled out. Heavy drinking fails its 2016-19 placebo.
- **People, 2021-25, age-standardised:** exercisers -3.2, non-exercisers -5.0; non-smokers -3.3, smokers -0.9; not obese -3.6, obese -2.5. All three healthy traits -3.7, two -3.2, one or none -3.8.
- More people with healthy traits (plus age mix) moved drinking by +0.17 points; the rest (-3.5) is people of the same type drinking less.

These traits do not capture *beliefs* about alcohol, sober-curious habits or wearables, which could still matter.

## 6. Data other researchers used
Nielsen/NielsenIQ household panel and store scanner data; state tax receipts; BRFSS; National Alcohol Survey; Monitoring the Future; NSDUH; primary-care screening records. Most useful additions: Nielsen (paid, via Chicago Booth Kilts Center) and Monitoring the Future's reasons-for-drinking questions.

Code: load_brfss_person.py, check_brfss_person.py, check_2025_drop.py, person_age_income.py, health_proxy.py, health_people.py, health_cities.py.
