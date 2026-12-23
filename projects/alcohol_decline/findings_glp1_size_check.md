# Could GLP-1s explain the 2021-2024 drop in alcohol sales? (2026-12-21)

**Superseded by findings_glp1_v2.md (2026-12-22).**

**Answer:** Some of it, not most. Central estimates run from 2% to 24% of the 4.8% decline, depending on which study's effect is used. This is a plausibility calculation from published numbers, not a causal estimate.

## Calculation
Share of adults who started x how much each cuts x how much they drank, compared with the decline.

| Evidence on drinking | Cut in US sales | Share of the 4.8% decline | 95% range |
|---|---|---|---|
| Randomized trial (dulaglutide, smokers quitting): 29% less | 1.2% | 24% | 2 to 45% |
| Cooper Clinic: 1.0 fewer drinks a week | 0.4% | 9% | 3 to 17% |
| Kaiser: 0.43 fewer drinks a week (not significant) | 0.2% | 4% | 0 to 9% |
| Household purchases (Cornell/Numerator): 1.4% less (not significant) | 0.1% | 2% | -3 to 7% |

Against the 9.6% decline (time-varying alcohol strength), halve these shares.

**Break-even:** with use up 5 points, users would have to cut drinking 95% to explain the whole decline. With use up 7 points, 68%.

## Age test (BRFSS any drink in 30 days, average of 47 states, 2021 to 2025)
| Age | Change in % who drink | GLP-1 use, Nov 2025 (KFF) | Largest drop if every drinking user quit |
|---|---|---|---|
| 18-24 | -4.3 pts | 4% (ages 18-29) | -2.0 |
| 35-44 | -4.7 | 11% (30-49) | -6.6 |
| 55-64 | -2.4 | 22% (50-64) | -11.4 |
| 65+ | +0.1 | 9% | -3.8 |

Drinking fell most where GLP-1 use is lowest. Even total abstinence by users could not produce the 18-24 drop. KFF and BRFSS age bands do not match exactly, and KFF's age subgroups are small.

## The Medicaid coverage endings cannot settle this with sales data
CA, PA, NH and SC ending coverage in January 2026 implies a sales change of 0.1% or less per state. The marijuana DiD could only detect about 4.5%. This experiment needs individual or Medicaid-only drinking data.

## Assumptions (mine unless sourced)
- GLP-1 use rose 5 points (3.5-7) from 2021 to the 2024 average. KFF measured 6% in spring 2024 and 12% in November 2025. The 2021 level (~2%) is inferred from use among people with diabetes; no all-adult 2021 figure was found.
- Users drank 80% (50-100%) as much as the average adult beforehand.
- 50% (40-60%) of users drink. Sales run 2x (1.5-2.5x) self-reported drinking.
- Households with a user are 1.3x (1.0-1.6x) the adult share.

## Limits
- The dulaglutide trial followed 151 drinkers for 12 weeks while quitting smoking. The clinic studies are observational. Larger effects seen in people with alcohol use disorder are not applied to everyone, so if heavy drinkers take GLP-1s disproportionately, the share would be higher.
- Study abstracts were read, not full papers. The purchase estimate comes from the researcher's quote in Just Drinks.
- Use doubled between 2024 and late 2025, so the GLP-1 share may grow. 2025 sales data is not out.

## Sources
- Use: https://www.kff.org/public-opinion/kff-health-tracking-poll-prescription-drug-costs-views-on-trump-administration-actions-and-glp-1-use/ and https://www.kff.org/health-costs/poll-finding/kff-health-tracking-poll-may-2024-the-publics-use-and-views-of-glp-1-drugs/ ; diabetes use, 2022: https://www.cdc.gov/nchs/products/databriefs/db537.htm
- Trial: Probst et al. 2023, JCI Insight. Cooper Clinic: Basri et al. 2026, Mayo Clinic Proceedings. Kaiser: Palzes et al. 2025, Biological Psychiatry Global Open Science.
- Purchases: https://www.just-drinks.com/news/glp1-impacting-grocery-spending-patterns

Rerun: `glp1_size_check.py`. Tables: `data/alcohol_decline/results/glp1_*.csv`.
