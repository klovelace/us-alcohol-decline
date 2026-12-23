# Study 08-A: analysis plan for the state-level test (frozen before estimation)

Written 2026-12-23, before advisory news coverage was compared with any drinking outcome.

**Already seen when this was written:** 2025 drinking results nationally, by state, age, sex, race and party (findings_beliefs.md and others). So this is not blind to the 2025 fall. The link between local coverage and drinking had not been looked at.

## Departures from protocol 08-A
| Protocol | Here | Why |
|---|---|---|
| Media markets | States | Public CDC files give state, not media market or county |
| News impressions per 1,000 adults | Advisory stories per 1,000 articles by local outlets | No open audience data |
| TV, radio, print, digital | Online articles, including local TV and newspaper sites | The open TV archive (GDELT) ends October 2024 |
| Awareness by area (HINTS) | Not testable | No HINTS survey after the advisory is public with state identifiers |
| Same people over time | Repeated cross-sections | CDC interviews new people each year |

## Exposure
- Articles by local outlets, GDELT, 3-12 January 2025. Outlet to state: Local News Dataset 2018; sites serving more than one state dropped.
- Advisory story: title mentions alcohol or a drink, and also cancer, the surgeon general or a warning label.
- Main measure: advisory stories per 1,000 articles in the state, standardised (mean 0, SD 1) over states used.
- States need at least 3 outlets and 200 articles.
- Alternative measures: article themes (surgeon general and alcohol) in place of titles; share of outlets with at least one story; rank of the main measure.
- Placebo measure: stories on flu, bird flu, norovirus or measles per 1,000 articles.

## Outcomes (CDC BRFSS, adults, 50 states and D.C. with 2022-25 data)
- **Primary: any drink in the past 30 days.**
- Secondary: drinking days among drinkers; drinks per drinking day among drinkers. Holm correction over these two.
- Placebo: any exercise; current smoking.

## Model
- Adjust each person's outcome for age, sex, race and education, then average by state and interview month.
- Subtract the national mean for each month. State change = February-December 2025 minus the average of the same months in 2022-24. January 2025 is left out.
- Regress state change on exposure. Coefficient = percentage points per 1 SD more coverage.
- Weighting (population or equal) is whichever gives the smaller detectable effect using 2022-24 data only.
- Margins: heteroskedasticity-robust (HC3), t distribution; p-value from 5,000 reshuffles of exposure over states.

## Checks
Placebo dates January 2023 and January 2024; half-year event study; exposure alternatives; placebo exposure; placebo outcomes; leaving out the five most exposed states; controls for 2024 vote, share with a degree and starting drinking rate; baseline 2024 only; state trend carried forward.

## Go/no-go: all needed for a causal reading
1. **Exposure is measurable:** splitting each state's outlets in half at random gives a reliability of at least 0.6.
2. **Exposure raised awareness:** state awareness data exist and show it.
3. **Earlier trends compatible:** both placebo-date intervals include zero, and neither estimate is larger than the main one.
4. **Enough power:** at 80% power, the smallest detectable effect, scaled from zero to average coverage, is no larger than the whole national fall from 2022-24 to 2025.
5. **Robust:** the main estimate keeps its sign in every check.

If any fails, results are suggestive only, no share of the national decline is claimed, and the randomised experiment takes priority.
