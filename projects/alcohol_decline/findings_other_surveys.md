# Do other federal surveys confirm the decline, and is marijuana replacing alcohol? (2026-12-22)

**Answer:** Yes to the first; little sign of the second. NSDUH, a separate federal survey, shows the same 2025 fall as the CDC's BRFSS. Drinking fell about as much among people who do not use marijuana as among those who do.

## 1. The 2025 fall (brfss_compare.py; NSDUH 2025 report, tables A.3B, A.5B, A.6B)
Past-month drinking, %. Margins are 95%, computed here from each survey's standard errors.

| | 2021 | 2022 | 2023 | 2024 | 2025 | 2024-25 |
|---|---|---|---|---|---|---|
| NSDUH, 12+ | 47.4 | 48.7 | 47.5 | 46.6 | 44.4 | -2.2 +/-1.2 |
| NSDUH, 26+ | 51.5 | 53.4 | 51.9 | 51.0 | 48.4 | -2.6 +/-1.4 |
| BRFSS, 26+ | 53.0 | 53.5 | 52.6 | 52.0 | 49.9 | -2.1 +/-0.5 |
| NSDUH, 18-25 | 50.9 | 50.2 | 49.6 | 47.5 | 46.2 | -1.3 +/-2.2 |
| BRFSS, 18-25 | 50.8 | 51.9 | 49.8 | 48.4 | 46.6 | -1.8 +/-1.5 |

2021-25: 26+ -3.1 in both surveys; 18-25 -4.7 (NSDUH) and -4.2 (BRFSS). Different questionnaires and interview methods, so a quirk of the BRFSS alcohol questions is now unlikely. Binge drinking agrees less: 26+ -0.8 in NSDUH, -1.6 in BRFSS.

BRFSS timing check (check_2025_timing.py): some states started 2025 late. Same states and months: -2.45 +/-0.52, against -2.01 unadjusted.

## 2. The age pattern (nhis_drinking.py)
NHIS asks about alcohol only in 2020, 2022 and 2024, so it cannot test 2025. Past-year drinkers, 2022-24: 18-34 -2.7 +/-2.2; 35-44 -2.0 +/-2.3; 45-64 +0.3 +/-1.8; 65+ -0.4 +/-1.9. Supports the under-45 pattern before 2025. Never-drinkers at 18-25: 26.3% to 29.6% (+3.3 +/-3.2). The published NSDUH tables do not split adults over 25, so the under-45 pattern in 2025 still rests on BRFSS.

## 3. Marijuana users against non-users (marijuana_people.py)
BRFSS optional question, 7-8 states that asked at least 70% of people in both years.

| | Users | Non-users | Marijuana use |
|---|---|---|---|
| Share who drink, 2022-25 | 72.4 to 69.4 (-3.0 +/-3.2) | 52.3 to 48.5 (-3.9 +/-1.5) | 16.2 to 16.8% |
| Share who drink, 2024-25 | -1.7 +/-2.6 | -1.5 +/-1.2 | 17.2 to 17.2% |
| Drinks per week, 2022-25 | -13% | -17% | |

- Extra change among users, adjusted for age, sex, race, education and state: 2021-25 +2.4 [+0.3, +4.5]; 2022-25 +1.2 [-2.5, +4.9]; 2023-25 +0.1; 2024-25 +0.3. No sign users cut back more.
- Marijuana use did not rise from 2024 to 2025, when drinking fell most. NSDUH agrees (15.4 to 15.1%, 12+).
- Marijuana-only adults rose 0.7 points from 2022 to 2025 while drinking fell 3.6 in these states. If every one of them had switched from alcohol, that would be about a fifth of the fall. Over 2023-25 the same ceiling is about 45%, so it is imprecise.
- Users drink much more than non-users (+18 to 19 points, adjusted).

**Limits:** 7-8 states; different people each year, so switching is not observed; users and non-users change membership; hemp THC may not be reported as marijuana.

## Sources and access
SAMHSA's site refused automated access, so NSDUH figures come from its July 2026 report as posted by a nonprofit (johnnysambassadors.org), not checked against SAMHSA's own copy. NSDUH person files would allow the marijuana test nationally and the 26-44 split for 2025; they need a manual download. NHIS from ftp.cdc.gov.

# Update: NSDUH person files, 2021-2025 (load_nsduh.py, nsduh_tests.py, brfss_same_ages.py)

This section replaces the national and age conclusions above where they differ. Files downloaded by the user from SAMHSA. Rebuilt estimates match the published report within 0.3 points for alcohol, binge and marijuana (public files are altered slightly for privacy). Sample, ages 12+: 232,441 over 2021-24 and 50,400 in 2025.

## A. Under 45? Only partly supported
Share who drank in the past month, change in points (95% margin):

| Age | NSDUH 2021-25 | CDC 2021-25 | NSDUH 2024-25 | CDC 2024-25 |
|---|---|---|---|---|
| 18-25 | -4.8 (2.6) | -4.3 (1.6) | -1.8 (2.3) | -1.8 (1.5) |
| 26-34 | -4.2 (2.5) | -5.7 (1.4) | -0.9 (2.5) | -3.2 (1.3) |
| 35-49 | -3.8 (2.8) | -4.3 (1.1) | -3.0 (2.3) | -2.5 (1.0) |
| 50-64 | -2.4 (3.0) | -2.7 (1.0) | -1.2 (3.1) | -2.4 (1.0) |
| 65+ | -2.2 (3.2) | +0.1 (0.8) | -3.8 (3.1) | -0.5 (0.8) |
| **18-49** | -4.2 (1.9) | -4.7 (0.8) | -2.2 (1.6) | -2.5 (0.7) |
| **50+** | -2.6 (2.3) | -1.6 (0.6) | -2.6 (2.3) | -1.5 (0.6) |

- Extra fall at 18-49 over 50+, 2021-25: CDC -3.1 (1.0); NSDUH -1.6 (2.9). Same direction; NSDUH is too noisy to confirm or reject.
- For 2025 alone neither survey shows a clearly larger fall among younger adults: CDC -0.9 (1.0), NSDUH +0.4 (2.7). The 2025 fall was broad.
- From 2022, NSDUH has 50+ down 4.6 (2.3) against 2.1 (0.6) in the CDC data.
- NSDUH has no single 45 cut; its public bands are 35-49 and 50-64.

## B. Amount in 2025: the surveys disagree
Drinks per week, all adults: NSDUH 3.12, 2.96, 2.96, 2.69, 2.67 (2024-25 0.0 +/-0.2); CDC 2.79, 2.94, 2.69, 2.71, 2.39. Both fell about 14% over 2021-25, but NSDUH puts the fall before 2025. Binge drinking 2024-25: NSDUH -0.4 (1.1), CDC -1.5 (0.4). So in 2025 fewer people drank in both, but less drinking in total is seen only in the CDC data.

## C. Marijuana, nationally: not the main cause
Adults 18+:

| | Users | Non-users | Marijuana use |
|---|---|---|---|
| 2021-25 | 72.7 to 69.4 (-3.3 +/-2.7) | 47.9 to 43.7 (-4.2 +/-1.6) | 13.9 to 16.1% |
| 2022-25 | -3.3 +/-2.7 | -5.5 +/-1.5 | 16.0 to 16.1% |
| 2024-25 | +0.3 +/-2.7 | -2.8 +/-1.5 | 16.3 to 16.1% |

- Extra change among users 2022-25, adjusted: +2.6 [-0.4, +5.7] (users fell less, if anything).
- Ceiling if every added marijuana-only adult had switched: 0.6 of 5.1 points for 2022-25 (about 12%); 1.1 of 3.5 for 2021-25 (about 31%); none for 2024-25.
- CBD/hemp use fell, 11.0% (2022) to 9.7% (2025). Non-users of both marijuana and hemp fell 5.3 (1.5). The question covers CBD and hemp products together, not THC drinks separately.
- Not a test of switching by the same person.

## Consequence for the report
"Concentrated among adults under 45, especially in 2025" is too strong. Supported: fell more among younger adults since 2021 (CDC, and direction in NSDUH and NHIS); the 2025 fall was broad. This also weakens the age-pattern argument for beliefs.
