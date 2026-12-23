# Why are Americans drinking less?

Alcohol sales per U.S. adult fell about 10% from 2021 to 2024. The share of adults who drink fell from 54.0% in 2019 to 50.2% in 2025. This project tests the usual explanations: GLP-1 drugs, marijuana, cost, health beliefs, fitness, socializing and more.

**No single cause tested is proven to explain most of the fall.** Growing belief that alcohol is harmful fits best, but the person-by-person evidence is weak. GLP-1 drugs are a small part so far. Marijuana is not the main cause.

![How much of the fall each cause could explain](projects/alcohol_decline/charts/01_causes.png)

## What is happening

![Sales and share who drink against their old trends](projects/alcohol_decline/charts/02_decline.png)

Part of the fall in sales is the pandemic jump wearing off. The fall in who drinks is not: surveys show no pandemic jump to unwind.

![Share who drink by state, 2015 to 2025](projects/alcohol_decline/charts/states_over_time.gif)

<details><summary>The same map as a still image, with numbers</summary>

![Change in share who drink by state](projects/alcohol_decline/charts/05_states.png)

</details>

![Change in share who drink by age and year](projects/alcohol_decline/charts/04_ages.png)

![Drinking days per month, 2021 and 2025](projects/alcohol_decline/charts/06_days.png)

## Testing the suspects

![Timing of each suspected cause](projects/alcohol_decline/charts/03_timing.png)

![Change among people exposed and not exposed to each suspected cause](projects/alcohol_decline/charts/07_exposed_groups.png)

![Beliefs over time and person by person](projects/alcohol_decline/charts/08_beliefs.png)

![Synthetic control estimates for marijuana store openings](projects/alcohol_decline/charts/09_marijuana_stores.png)

## Did the Surgeon General's cancer warning matter?

These data cannot tell. After the January 2025 advisory on alcohol and cancer, the share of adults who knew of the link rose from 40% to 56% (Annenberg surveys). But local outlets nearly everywhere ran the same stories on the same two days, so there were no real high- and low-coverage places to compare. States with more coverage saw a 0.1-point larger fall in the share who drink, well within the margin (-0.5 to +0.3).

That is not evidence of no effect: this test cannot see a nationwide one. The rules for passing or failing were [written down first](projects/alcohol_decline/advisory_plan.md), and the test failed them. A [randomised experiment](projects/alcohol_decline/advisory_rct_protocol.md) is drafted but not started.

## Limits

- Most of the evidence is correlation, not proof. The causes overlap, so their shares cannot be added up.
- Comparing exposed people with others misses causes that affect everyone, or that spread through friends and social norms.
- People understate their drinking. Surveys capture about half of what is sold.
- How far sales are below trend depends on NIAAA's estimates of drink strength, which change from year to year.
- The GLP-1 estimate uses a press release and a search summary for one trial, not the full paper.
- Marijuana store dates come mainly from Wikipedia and still need checking against state regulators.

## Findings in detail

| Topic | File |
|---|---|
| Who is drinking less | [findings_who_drinks_less.md](projects/alcohol_decline/findings_who_drinks_less.md) |
| Beliefs about harm | [findings_beliefs.md](projects/alcohol_decline/findings_beliefs.md) |
| Surgeon General's alcohol and cancer advisory | [findings_advisory.md](projects/alcohol_decline/findings_advisory.md) |
| GLP-1 drugs | [findings_glp1_v2.md](projects/alcohol_decline/findings_glp1_v2.md) |
| Marijuana stores: before and after | [findings_cannabis_did.md](projects/alcohol_decline/findings_cannabis_did.md) |
| Marijuana stores: synthetic control | [findings_synthetic_control.md](projects/alcohol_decline/findings_synthetic_control.md) |
| Marijuana use, and a second survey | [findings_other_surveys.md](projects/alcohol_decline/findings_other_surveys.md) |
| Cost | [findings_cost.md](projects/alcohol_decline/findings_cost.md) |
| Socializing | [findings_socializing.md](projects/alcohol_decline/findings_socializing.md) |
| Healthy habits, and the 2025 drop | [findings_health_and_2025.md](projects/alcohol_decline/findings_health_and_2025.md) |
| Pandemic rebound, screens, remote work, population | [findings_missing_causes.md](projects/alcohol_decline/findings_missing_causes.md) |
| Later review and corrections | [findings_review_2026-12-22.md](projects/alcohol_decline/findings_review_2026-12-22.md) |

These are working notes in date order. Where two disagree, the later one stands: for sales, use the changing-drink-strength figures in the review.

## Rerunning it

The charts need only the files in this repository:

```
pip install -r requirements.txt
python projects/alcohol_decline/charts.py
```

The full analysis also needs about 1.2 GB of survey files that are not included. They are free from [CDC BRFSS](https://www.cdc.gov/brfss/annual_data/annual_data.htm), [SAMHSA NSDUH](https://www.samhsa.gov/data/), [BLS time diaries](https://www.bls.gov/tus/), [NCI HINTS](https://hints.cancer.gov/) and [NIAAA](https://www.niaaa.nih.gov/publications/surveillance-reports). [DATASET.md](projects/alcohol_decline/DATASET.md) describes the state-by-year data and its traps.

## Sources

CDC, NIAAA, SAMHSA, BLS, BEA, Census, Medicaid and the National Cancer Institute (public data); GDELT and the [Local News Dataset](https://github.com/yinleon/LocalNewsDataset) (news coverage); Gallup, Annenberg, KFF and published studies (figures quoted with links in the findings); marijuana dates from [Wikipedia](https://en.wikipedia.org/wiki/Template:US_cannabis_legalization_table) (CC BY-SA). The analysis was done with Claude Code.
