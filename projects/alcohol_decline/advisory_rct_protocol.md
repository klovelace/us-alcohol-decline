# Randomised experiment: does telling drinkers about alcohol and cancer change how much they drink?

Draft, 2026-12-23. Not started. **Needs ethics (IRB) approval, a survey company and funding before anyone is contacted.**

## Design
- **Who:** U.S. adults 21 and over who drank in the past 30 days, from a probability-based panel. (The protocol said 18+; 21 avoids asking people below the legal drinking age about illegal use.)
- **Arms, equal size:**
  - A: neutral health information (sun protection).
  - B: alcohol and cancer facts from the advisory.
  - C: the same as B plus accurate figures on how many Americans drink.
- **Assignment:** random within groups set by drinking days (1-4, 5-14, 15+), age, sex and whether they already knew of the cancer link.
- **Hiding the purpose:** recruit to a "health habits" study. Every arm answers the same questions on sleep, exercise, diet and alcohol, so nobody is steered to alcohol. Tell everyone the purpose at the end.

## Outcomes
- **Primary, one only:** drinking days in the past 30, asked one month after the message, B against A.
- Secondary (Holm correction): C against B on the same outcome; drinks per drinking day; days with 4+/5+ drinks; any drinking.
- Belief steps: knows of the cancer link, own risk, what others think of drinking. Asked straight after and at one month.
- Follow-up at 2 weeks, 1 month and 3 months. The two-week survey asks about the past 14 days.
- Analysis: everyone as assigned, adjusted for their own starting level; report who dropped out by arm, with bounds if arms differ.

## How many people
CDC 2024, adults who drank in the past 30 days: 8.15 drinking days a month (SD 8.46). For 80% power at 5%, B against A. My assumptions: one person's two answers correlate at 0.6, and 25% drop out.

| Cut in drinking days | Finish per arm | Recruit per arm | Recruit, three arms |
|---|---|---|---|
| 10% (0.8 days) | 1,082 | 1,443 | 4,329 |
| 8% (0.65) | 1,691 | 2,254 | 6,762 |
| **5% (0.4)** | **4,327** | **5,770** | **17,310** |
| 3% (0.24) | 12,020 | 16,026 | 48,078 |

A single message is unlikely to cut drinking by 10%, so 5% is the sensible target. Drinks per week needs 2.7 times as many people, which is why it is not primary. C against B needs at least the same size and will probably be a smaller effect.

**Cheaper route:** pilot first with 1,500 people (500 per arm). That is enough to detect a 10-point rise in awareness (385 per arm) and to measure the real dropout and correlation. Run the full study only if B raises awareness by at least 10 points at one month. Two arms instead of three saves a third.

## Message text (check each figure against its source before use)
- **A:** three facts on sunscreen, shade and skin checks, matched to B in length and reading level.
- **B:** "Drinking alcohol raises the risk of at least seven types of cancer, including breast, bowel, liver, mouth and throat cancer. For some, risk starts to rise at one drink a day or less. The less you drink, the lower the risk." Source: Surgeon General's advisory, January 2025.
- **C:** B, plus "In a 2025 Gallup survey, 54% of U.S. adults said they drink alcohol, down from 62% in 2023." Do not add that most people are cutting back; the data do not show it.

## Questions
1. In the past 30 days, on how many days did you have at least one alcoholic drink? (0-30)
2. On those days, how many drinks did you usually have? (one drink = 12 oz beer, 5 oz wine or 1.5 oz spirits)
3. On how many days did you have [4 / 5] or more drinks on one occasion?
4. Does regularly drinking alcohol raise, lower or have no effect on the chance of getting cancer, or are you not sure?
5. How likely is drinking to harm your own health? (1-5)
6. Out of 100 adults in the U.S., how many do you think drank in the past month?
7. Would people close to you approve or disapprove if you drank less? (1-5)
8. In the next month, do you plan to drink more, the same or less?
9. In the past month, did you see or hear news about alcohol and health?

Questions 1-3 come first in every survey, before any belief question.

## Safety
Suddenly stopping can be dangerous for people dependent on alcohol. Show every arm the same note at the end: talk to a doctor before stopping suddenly if you drink heavily, and the SAMHSA helpline, 1-800-662-4357.

## What it can and cannot show
It shows whether this message changes what people report drinking over three months. It does not measure what the 2025 advisory did nationally, and people told that alcohol is harmful may under-report. Purchase records for a subset would help check that.

## Earlier trials
Randomised studies found through PubMed measure beliefs, intentions or simulated purchases, not drinking later on:
- U.S. women 21-29, n=1,038: two of three cancer warnings raised intentions to cut down ([doi](https://doi.org/10.1111/acer.70003)).
- Chile, n=7,758: a cancer label cut choice of alcohol in a mock online shop by 10.4 points ([doi](https://doi.org/10.1016/j.ypmed.2024.108087)).
- U.S. adults, n=799: stronger "causes cancer" wording did not change intentions and annoyed some people ([doi](https://doi.org/10.1016/j.addbeh.2025.108453)).

This was a short search, not a full review.

Code: advisory_rct_size.py
