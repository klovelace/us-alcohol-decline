# Review: which results wobble, and what is missing (2026-12-22)

**Answer:** The old headline on sales (mostly the pandemic wearing off) is probably wrong. Counting canned cocktails at full spirits strength hides most of the 2021-24 fall. The fall in who drinks is real, but its size against "trend" depends on the start year. Sections 1-3 went into the report on 2026-12-22; 4, 5 and 7 did not. Caveat: NIAAA still uses fixed strengths and says strength changes are "not large enough to alter the trends", while calling the spirits drop notable.

## 1. Sales: canned cocktails (canned_cocktails.py)
- NIAAA's standard series counts all spirits at 41.1% alcohol. Its own time-varying estimate falls from 37.2% (2021) to 32.4% (2024); report #124 calls this a notable drop.
- DISCUS (Feb 2026 briefing, slide 17): spirits-based ready-to-drink volume 23.5, 36.6, 50.3, 62.5, 73.1, 85.6 million cases, 2020-25. Total spirits 312m (2024, from NIAAA gallons).
- With those at 6% and the rest at 40%, average strength is 32.1% in 2024, close to NIAAA's 32.4%. 2023 does not match (33.1 v 35.6).
- Sales per adult 2021-24: -4.9 fixed; -10.1 time-varying; -9.4 to -9.9 with cocktails separated. 2024 against trend: +0.7; -6.5; -5.4 to -8.8.
- Share of the fall that undoes the pandemic rise: 100% fixed; 56% time-varying; 21-46% with cocktails separated (depends on 2019 cocktail volume, assumed 0-15m cases, not found).
- "Spirits rose about 20%" 2019-24 becomes about +2% on time-varying strength. Spirits other than canned cocktails fell about 9% per adult, 2021-24.
- Also affected: "2% above 2019" and "3% above 2008" (time-varying: 4% and 2% below).
- Not affected by start year: +0.2 to +1.7 (fixed), -4.8 to -6.9 (time-varying).
- Marijuana synthetic control with time-varying strength: +0.2% (-2.1 to +2.6). State differences in cocktail share not tested.

## 2. Who drinks: trend choice (check_trend_windows.py)
43 states. Start year 2011: 2025 gap -3.6. 2012-14: -4.7 to -4.9. 2015: -4.0. 2016: -1.5 (and no gap in 2024). The report's 0.7 margin leaves this out. Plain change 2019-25: -3.8. California has no 2025 CDC file (nor MS, NV); in 2024 it was 51.3 v 51.1 elsewhere, so little effect on level.

## 3. How people cut back (new)
Among drinkers, 2021 to 2025: drinking days a month 8.7 to 7.8 (NSDUH), 8.7 to 7.7 (CDC); drinks per drinking day 2.60 to 2.58, 2.43 to 2.39. People drink on fewer days, not less per occasion. This also shows NSDUH's 2024 rewording of "a drink" did not shift the count.

## 4. Hispanic adults and immigration enforcement (new)
2024-25: Hispanic -0.9 (1.6) CDC, -3.1 (3.1) NSDUH; white non-Hispanic -2.0 (0.5) and -1.7 (1.8). All non-Hispanic -2.2 (1.6) NSDUH. Not a main cause of the 2025 fall. Who agrees to be interviewed may have changed; no birthplace data; CDC lacks California.

## 5. GLP-1: new evidence since the size check

(Now in the report, rev 49; see findings_glp1_v2.md.)
Three trials in alcohol use disorder show fewer heavy drinking days (Klausen 2026 Lancet n=108; Schacht 2026; Hendershot 2025), but not fewer drinks per day in the latter two. All of Us (n=3,650 users): AUDIT-C 5% lower, frequency 4% lower. The size check assumes users drink 80% of average and does not model heavy drinkers, who buy most alcohol.

## 6. Weakest points still open
Person-level belief link; whether the 2025 fall is partly people being less willing to admit drinking (no biomarker trend found); alcohol deaths fell about 4% in 2024.

## 7. Quick NHIS looks (past-year drinkers, 2022 to 2024; weighted, unadjusted, no margins)
Depression medicine: users 66.1 to 67.3, others 69.5 to 68.0; share taking it 11.3 to 11.4. Anxiety medicine: 67.3 to 69.7; share 13.9 to 14.0. Neither fits as a cause up to 2024. Born abroad 58.2 to 59.3, U.S.-born 71.7 to 70.1. GLP-1-type injectables, 2024, asked only of adults with diabetes or prediabetes: 58.4 users v 59.4 non-users. Alcohol not asked in 2025.
