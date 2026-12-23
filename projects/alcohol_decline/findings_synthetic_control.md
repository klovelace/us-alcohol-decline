# Synthetic control: marijuana stores and alcohol sales (2026-12-22)

**Answer:** No detectable effect. Excluding California, whose data are unreliable here, sales ran 0.5% below the synthetic comparison (95% placebo interval -3.1 to +2.3). Best estimate of stores' share of the 2021-24 sales decline: about zero, and probably no more than about 20%.

## Design (set before seeing results)
20 states whose stores opened 2014-2023; 28 donor states with no stores through 2024 (VA, DC excluded). Outcome: log ethanol gallons per adult 21+. Donor weights are non-negative, sum to 1, and fit all years from 2000 to the year before opening, after removing each state's own mean. The effect averages all full years after opening. Intervals come from giving every donor a fake opening.

## Results
| Version | Effect on sales (%) | 95% interval |
|---|---|---|
| Primary, 20 states | +0.4 | -2.3 to +3.1 |
| **Without California** | **-0.5** | **-3.1 to +2.3** |
| Without California, ridge-augmented | -0.9 | -3.3 to +1.8 |
| Without California, classic | +0.5 | -3.1 to +4.6 |
| Without California, fit from 2010 | +0.5 | -2.0 to +3.1 |
| Drop all 7 states with a data-source change from the year before opening on | +0.1 | -2.9 to +3.3 |
| Beer / wine / spirits, without California | -0.2 / -0.5 / +0.5 | all include 0 |
| PLACEBO: 4 years early, without California | +1.4 | -0.8 to +3.8 |

An injected -5 effect is recovered as -5.0. The method matched pre-opening sales within 1.5% on average.

## California (decided after seeing results)
California shows +17%, the largest gap of any state. NIAAA switched its sales source in 2018, the year stores opened, and the gap jumps 9 points that year and keeps growing. Survey drinking in California did not rise. Excluding it is a post-hoc choice, so both versions are shown. It also drove the earlier DiD estimate: without California that moves from +1.2 (-1.2 to +5.0) to 0.0 (-2.0 to +2.1).

## Single states
Maryland (+8.9, p = 0.03) and California (p = 0.03) stand out; about one in 20 states would by chance. Michigan (-6.6, p = 0.14) and Vermont (-9.1, p = 0.28) are lowest. Alaska, New Mexico, Nevada and Vermont fit worst before opening. Do not read single states as effects.

## Survey measures (17 states, 2011-2025)
| Outcome | Effect (points) | 95% interval |
|---|---|---|
| Any drink | -0.4 | -1.3 to +0.6 |
| Binge | -0.2 | -0.8 to +0.5 |
| Heavy | -0.5 | -0.8 to -0.2 |
| Any drink, 18-24 | -1.7 | -3.3 to 0.0 |
| PLACEBO: diabetes | -0.5 | -0.8 to -0.1 |

As in the DiD, heavy drinking falls but so does diabetes, which stores should not change, so this is not treated as causal. The 18-24 result is borderline and one of several outcomes. A first run used only 7 states because donors with missing years removed those years for everyone; corrected.

## Share of the 2021-24 decline (-4.9 log points)
| Version | Share | 95% interval |
|---|---|---|
| Without California | 3% in the opposite direction (stores raised sales slightly) | up to 19% of the decline |
| Same, ridge | 2% in the opposite direction | up to 21% |
| With California | 28% in the opposite direction | up to 7% |

This measures the actual change in each state's gap from 2021 to 2024, weighted by adults. It is wider than the earlier "10% at most", which applied one average effect to all states.

## Limits
Tests store openings, not marijuana use. Hemp THC and illicit use in donor states could hide substitution. 9 of the 20 states have only one or two full years after opening. Opening dates still need confirming.

Rerun: `synth_cannabis.py main|robust|survey|share`. Tables: `data/alcohol_decline/results/synth_*.csv`.
