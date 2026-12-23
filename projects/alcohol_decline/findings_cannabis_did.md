# Did legal marijuana stores reduce drinking? (2026-12-21)

**Answer:** Not measurably, in alcohol sales. Store openings are unlikely to explain more than about a tenth of the 2021-2024 sales decline. Survey measures of drinking did fall, but that evidence does not hold up as causal.

**Update 2026-12-22:** California's sales source changed in 2018, the year its stores opened. Without it the primary estimate is 0.0% (-2.0 to +2.1). The upper bound on stores' share is now put at about 20%, not 10%; see findings_synthetic_control.md.

## Design (set before seeing results)
Callaway-Sant'Anna staggered DiD, equal state weights. Treatment is the first calendar year with licensed retail sales; the base year is the year before. The estimate averages years 1+ after opening. Controls are states without stores yet; VA and DC (legal possession, no stores) are excluded. 95% intervals come from a state-cluster bootstrap.

## Results
| Outcome | Effect | 95% interval | Randomization p |
|---|---|---|---|
| Total alcohol sales per adult 21+ (primary) | +1.2% | -1.2 to +5.0 | 0.46 |
| Beer / wine / spirits sales | +1.4 / -0.9 / +0.9% | all include 0 | |
| Any drink in 30 days | -1.1 pts | -1.9 to -0.2 | 0.08 |
| Binge drinking | -0.8 pts | -1.4 to -0.2 | 0.03 |
| Heavy drinking | -0.5 pts | -0.7 to -0.2 | 0.01 |
| PLACEBO: diabetes | -0.5 pts | -0.7 to -0.2 | 0.01 |

## Why the survey results are not treated as causal
- **Any drink:** already falling 0.27 pts a year, relative to controls, before stores opened. Net of that trend the effect is +0.2 (-0.8 to +1.3).
- **Binge:** fails the pre-trend test (p < 0.01).
- **Heavy:** survives trend adjustment (-0.6, -1.1 to -0.2), but diabetes, which stores should not change this way, shows an equally strong "effect". Something else differs between these states, or in how the survey behaves.
- The trend adjustment was added after seeing the main results.

## Sales robustness
Estimates in 10 alternative samples or specifications run from -0.4% to +5.3%, and every interval includes 0. Leave-one-out: -0.03 to +1.7. California drives most of the positive point estimate. TWFE: +2.0 (se 1.7); with state trends +0.3 (se 0.9). A placebo opening 4 years early gives +0.6 (-1.0 to +2.3). An injected -5 effect is recovered exactly.
Two subsamples fail pre-trends and deserve little weight: early cohorts, and the pre-2020-only run. West-only is borderline (p = 0.03).

## Share of the decline
Adults 21+ living with open stores rose from 30% (2021) to 46% (2024). National sales fell 4.9 log points.
- Point estimate: stores push sales slightly up, so they explain none of it.
- Bottom of the primary interval: 4% of the decline.
- Lowest bound in any specification: 10%.
- Raw check: sales fell 6.5% in states with no stores by 2024, 5.5% where stores opened 2021-24, and 1.3% where stores opened by 2020.

## Limits
- Smallest effect detectable with 80% power is about 4.5%, so a small true effect is possible.
- This tests store openings, not marijuana use overall. Hemp THC sold in control states, medical programs and illicit use could hide substitution.
- Sales are counted where alcohol is bought, so tourism and border shopping add noise.
- Opening dates come mainly from Wikipedia and still need confirming.

Rerun: `did_cannabis.py main|robust|loo|trend|ri|share|chart` (`share` and `chart` need `main` and `robust` first). Tables: `data/alcohol_decline/results`.
