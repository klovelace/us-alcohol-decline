# Study 08-A: did the Surgeon General's alcohol and cancer advisory change drinking?

**Answer:** These data cannot tell. The advisory was followed by a real jump in awareness, but local coverage was too similar everywhere to compare high- and low-coverage places. The historical test fails its own go/no-go rules, so no share of the decline is claimed. The next step that could answer the question is the randomised experiment (advisory_rct_protocol.md).

Plan and pass/fail rules were fixed in advisory_plan.md before coverage was compared with drinking (fingerprint in advisory_plan.sha256). The 2025 fall in drinking was already known at that point.

## Go/no-go
| Rule | Result | Verdict |
|---|---|---|
| Coverage is reliably measured (split-half at least 0.6) | 0.11 (90% of splits -0.38 to 0.40) | **Fail** |
| Coverage raised awareness by state | No public state awareness data after the advisory | **Cannot test** |
| Earlier trends compatible | Both placebo intervals include zero, but both estimates (-0.22, +0.47) are larger than the main one (-0.10) | **Fail** |
| Enough power | As written, passes: could detect 1.4 points against a 3.0-point fall. Allowing for the noisy coverage measure: roughly 12 points, and still 3.4 at the best reliability in the range | **Passes on paper only** |
| Same sign in every check | Changes sign in two | **Fail** |

## Why it fails
- 195,229 articles from 1,635 local outlets, 3-12 January 2025; 526 advisory stories. 86% ran on 3-4 January.
- 83% of the stories share a headline with another outlet: mostly wire copy and station-group stories.
- Differences between states are barely more than chance (p = 0.05). Nearly everyone was exposed to the same news at the same time.
- Media markets would not clearly fix this. The stories were the same there too, and public CDC files do not identify markets.

## Estimates (suggestive only)
44 states. Change from 2022-24 to February-December 2025, per 1 SD more coverage, adjusted for age, sex, race and education:

| Outcome | Estimate | 95% margin |
|---|---|---|
| Any drink in 30 days (primary) | -0.10 points | -0.53 to +0.34 |
| Drinking days, drinkers | +0.04 | -0.04 to +0.12 |
| Drinks per drinking day, drinkers | +0.02 | -0.01 to +0.05 |

Placebo checks (flu coverage, exercise, smoking) also show nothing. A null here does **not** show the advisory had no effect: a nationwide effect would be invisible to this test.

## National timing
| Annenberg survey | Say regular drinking raises cancer risk |
|---|---|
| September 2024 | 40% |
| 30 Jan-10 Feb 2025 | 56% |
| February 2026 | about 53% (from "five points" in the later release) |
| 22 Sept-5 Oct 2026 | 58% |

Awareness rose and stayed up. That fits a lasting effect, but one national jump cannot be separated from other changes in 2025, including the new CDC form each January. Among people who had heard of one of the reports, 29% said they would be less likely to accept a drink, 61% no effect, 9% more likely.

The advisory also cannot explain the fall before it: drinking in the past 30 days was already down from 53.5% (2022) to 51.5% (2024), then 49.4% in 2025 (February-December, 44 states, adjusted for age, sex, race and education).

## Limits
- Online articles only. The open TV archive ends October 2024; no audience figures, so "impressions" were not measured. National TV, social media and conversation are not captured.
- Outlet list is from 2018. Sites serving several states were dropped.
- 8 of 526 stories contain no alcohol word in the title; 7 are about coffee or tea. Left in because the rule was fixed.
- The theme-based alternative is poor: it mostly picks up a different surgeon general story.
- States left out: California, Mississippi, Nevada (no 2025 CDC data), Kentucky, Pennsylvania (none for 2023), Tennessee (none for 2024), Delaware (too few local articles or outlets).
- No December 2024 baseline for outlets was collected; total articles in the same days were used instead.

## Not done from the protocol
Media-market data, HINTS and NSDUH comparisons (no state identifiers in public files after the advisory), the mediation analysis and the national contribution model. The last two depend on gates that failed.

## What would help
1. The randomised experiment, starting with a 1,500-person pilot.
2. Google searches by media market for alcohol and cancer, January 2025. Google refused automated access; a person can download it. It measures attention, not assigned exposure, so it would test awareness and not settle cause.
3. Annenberg respondent-level data, if they will share it: some respondents may appear in both September 2024 and February 2025.

Code: advisory_news.py, advisory_cells.py, advisory_lib.py, advisory_power.py, advisory_exposure.py, advisory_test.py, advisory_rct_size.py. Sources: GDELT 2.0; Local News Dataset 2018 (github.com/yinleon/LocalNewsDataset); CDC BRFSS 2022-25; [Annenberg 2025](https://www.annenbergpublicpolicycenter.org/awareness-grows-of-cancer-risk-from-alcohol-consumption/) and [2026](https://www.eurekalert.org/news-releases/1149417).
