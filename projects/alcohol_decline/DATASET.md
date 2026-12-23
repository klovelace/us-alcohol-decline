# Alcohol decline: state-by-year dataset

Built 2026-12-21. 50 states + DC, 2000-2025. Main analysis window: 2011-2024 (BRFSS starts in 2011, alcohol sales end in 2024).

```powershell
.venv\Scripts\python projects\alcohol_decline\build.py      # rebuild from data\alcohol_decline\raw
.venv\Scripts\python projects\alcohol_decline\validate.py   # checks; exit code 1 on any failure
```

`fetch.py {medicaid|brfss|census|bls|bea|enroll}` downloads raw files it does not already have. The NIAAA and Census tax files were downloaded separately (URLs below), and `raw/policy/cannabis_dates.csv` was compiled by hand.

## Files in `data/alcohol_decline/clean`

| File | One row per | Contents |
|---|---|---|
| `state_year_panel.csv` | state, year | Main file |
| `brfss_state_year_group.csv` | state, year, measure, group | Drinking, exercise, obesity, diabetes by age, sex, income, education, race, with confidence intervals |
| `medicaid_glp1_state_quarter.csv` | state, quarter (2011Q1-2026Q2) | GLP-1 prescriptions, spending, rate per 1,000 enrollees |
| `policy_cannabis.csv` | state | Legal date, first retail sale date |
| `policy_medicaid_glp1_obesity.csv` | state | Medicaid weight-loss GLP-1 coverage |
| `national_year.csv` | year | US alcohol sales, CPI, real alcohol price |

Added later: `brfss_person_YEAR.parquet` (person files 2019-2025, codes as CDC's), `state_health_index.csv` (alcohol-free health indexes), `city_health_places.csv` (100 largest cities). See `findings_health_and_2025.md`.

## Main columns

| Column | Meaning | Source |
|---|---|---|
| `ethanol_gal_pc21_total` (`_beer`, `_wine`, `_spirits`) | Gallons of pure alcohol sold per person 21+, fixed alcohol strength | NIAAA Report 124 data file |
| `..._varabv` | Same, using NIAAA's year-by-year alcohol strength | NIAAA |
| `alc_tax_rev_fy_kusd` | State alcohol tax revenue, $1,000s, **fiscal** year | Census State Tax Collections |
| `alc_tax_usd_per_ethanol_gal` | Revenue / gallons of alcohol. A proxy, not a legal rate | Derived |
| `brfss_*_pct` | % of adults (crude): any drink in 30 days, binge, heavy, exercise, obese, diabetes | CDC BRFSS open data (dttw-5yxu) |
| `cannabis_retail_share_of_year` | Share of the year with licensed adult-use sales open (0-1) | Compiled dates |
| `medicaid_glp1_obesity_rx_per_1000` | Wegovy, Saxenda, Zepbound prescriptions per 1,000 Medicaid enrollees | Medicaid State Drug Utilization Data |
| `medicaid_glp1_diabetes_rx_per_1000` | All other GLP-1 brands and generics | Same |
| `pct_age_*`, `pct_*_nh`, `pct_hispanic`, `pct_female` | Population shares, 2010+ | Census estimates |
| `income_pc_real2024_usd`, `price_parity_all_items`, `unemployment_pct` | Income, overall price level, unemployment | BEA, BLS |
| `flag_*` | Warnings, described below | Derived |

## Traps to handle in the analysis

1. **Alcohol strength assumption.** The fall from 2021 to 2024 is 4.8% with fixed strength and 9.6% with time-varying strength. Report both.
2. **Sales data-source changes.** `flag_sales_source_changed` marks state-years where NIAAA switched source for a beverage. `flag_sales_jump_over_8pct` marks large moves; most are probably reporting artifacts. Check them before using those states as synthetic-control donors.
3. **Sales are where alcohol is bought,** not where the buyer lives. NH, DE, DC and NV are inflated by visitors and cross-border shoppers.
4. **The tax proxy is noisy.** NM 2017, UT 2018, IA 2020 and VT 2020 swing by reporting, not policy (`flag_tax_jump_over_25pct`). Control states also earn markups that are not counted. DC is missing before 2023.
5. **BRFSS gaps:** NJ 2019, FL 2021, KY and PA 2023, TN 2024, and CA, MS and NV 2025 are absent.
6. **BRFSS exercise** zigzags between odd and even years because the questionnaire rotates. Compare like years. `brfss_aerobic150_pct` jumps from 50% (2019) to 60% (2023), so do not compare across that break.
7. **BRFSS drinking question IDs changed in 2022**; heavy-drinking definitions also changed in 2015.
8. **Medicaid suppression.** Cells of 1-10 prescriptions are hidden and counted as 0 (`_supp` counts them). State totals are 99.7-99.9% of the national totals for 2020-2025.
9. **Medicaid coverage list.** The lists reproduce KFF's counts (16 states in October 2025, 13 in January 2026) but were assembled from KFF text, news and observed prescriptions, because KFF's named map was not readable. SC and UT rest on KFF naming them: their use is no higher than some non-covering states.
10. **`first_quarter_use_ge_0_5_per_1000` is observed use, not a legal start date.** Rates start in 2017 because enrollment does, so KS (2017Q2) may be earlier.
11. **Weight-loss brands are also approved for heart risk and sleep apnea,** so small rates in non-covering states are expected.
12. **Population estimates change vintage between 2019 and 2020.** The 21-34 share drops 0.6 points on average at that seam.
13. **Unemployment for 2025** averages 11 months; October was not collected.
14. **Cannabis dates** come mainly from Wikipedia's legalization table. Confirm against state regulators before publication. VA and DC have legal possession without licensed retail.

## Not in the dataset

- **GLP-1 use by age and state.** Medicaid data has no age field, and it misses private insurance and cash buyers.
- **State marijuana use rates (NSDUH).** SAMHSA's site refuses automated downloads. Free to download by hand.
- **Legal alcohol tax rates by year.** The NIAAA policy site and Tax Policy Center refuse automated access.
- **Garmin and Strava.** No state-by-year series was located; not searched exhaustively.
- **Hemp THC rules, medical marijuana dates, county and border data.** Not collected yet.

## Advisory test (Study 08-A, 2026-12-23)

Local news coverage of the January 2025 Surgeon General advisory against drinking by state. Order: advisory_news.py 20250103 20250112 1 news_post.parquet (4.9 GB streamed, not kept), advisory_cells.py, advisory_power.py, advisory_exposure.py, advisory_test.py. Plan: advisory_plan.md. Result: findings_advisory.md. Experiment draft: advisory_rct_protocol.md.

## Raw source URLs

- NIAAA: https://www.niaaa.nih.gov/publications/surveillance-reports (`pcyr1970-2024_final.txt`)
- Census taxes: https://www2.census.gov/programs-surveys/stc/datasets/
- BRFSS: https://data.cdc.gov/resource/dttw-5yxu
- Medicaid: https://data.medicaid.gov
- KFF coverage: https://www.kff.org/medicaid/medicaid-coverage-of-and-spending-on-glp-1s/
- Cannabis: https://en.wikipedia.org/wiki/Template:US_cannabis_legalization_table
