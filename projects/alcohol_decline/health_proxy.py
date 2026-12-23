"""Alcohol-free state health indexes, fixed before the decline, tested against levels and CHANGES in drinking.
lifestyle: smoking, obesity, inactivity, short sleep, diabetes (survey-based). place: life expectancy, exercise access, food environment, clean air, not driving alone, low injury... (no BRFSS).
Life expectancy includes some alcohol deaths; 'place_nolife' drops it."""
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.formula.api as smf
R = Path(__file__).resolve().parents[2] / "data/alcohol_decline"
d = pd.read_csv(R / "raw/health/chr2021.csv", low_memory=False); d = d[pd.to_numeric(d.iloc[:, 1], errors="coerce") == 0]; d = d[d["State Abbreviation"] != "US"].set_index("State Abbreviation")
g = lambda c: pd.to_numeric(d[c + " raw value"], errors="coerce"); z = lambda s: (s - s.mean()) / s.std()
I = pd.DataFrame({"lifestyle": -(z(g("Adult smoking")) + z(g("Adult obesity")) + z(g("Physical inactivity")) + z(g("Insufficient sleep")) + z(g("Diabetes prevalence"))) / 5,
  "place": (z(g("Life expectancy")) + z(g("Access to exercise opportunities")) + z(g("Food environment index")) - z(g("Air pollution - particulate matter")) - z(g("Driving alone to work"))) / 5,
  "place_nolife": (z(g("Access to exercise opportunities")) + z(g("Food environment index")) - z(g("Air pollution - particulate matter")) - z(g("Driving alone to work"))) / 4})
I = I.apply(z); I["income"] = z(np.log(g("Median household income"))); I["college"] = z(g("Some college")); I["age65"] = z(g("% 65 and older")); I["excess_drink"] = z(g("Excessive drinking")); I.index.name = "state"; I.to_csv(R / "clean/state_health_index.csv")
print("Rank order, lifestyle:", I.lifestyle.sort_values(ascending=False).index[:12].tolist(), "\nplace:", I.place.sort_values(ascending=False).index[:12].tolist()); print("DC, CO ranks:", I[["lifestyle", "place"]].rank(ascending=False).loc[["DC", "CO"]].to_dict("index"))
p = pd.read_csv(R / "clean/state_year_panel.csv"); sale = [c for c in p if "gallon" in c or "ethanol" in c or "percap" in c]; print("sales cols", sale[:12])
print("\nIndex correlations\n", I.corr().round(2).to_string())
S = next(c for c in ("niaaa_total_pc14", "gal_total_pc14", "alcohol_gal_14plus") if c in p) if any(c in p for c in ("niaaa_total_pc14", "gal_total_pc14", "alcohol_gal_14plus")) else None
if S is None: S = [c for c in p if ("total" in c or "all" in c) and ("gal" in c or "pc" in c)][0]
print("using sales column", S); p["lsale"] = 100 * np.log(p[S]); p = p.merge(I, left_on="state", right_index=True)
O = {"brfss_drank30_pct": (2021, 2025, 2016, 2019), "brfss_binge_pct": (2021, 2025, 2016, 2019), "brfss_heavy_pct": (2021, 2025, 2016, 2019), "lsale": (2021, 2024, 2016, 2019)}
for o, (a, b, e, f) in O.items():
    w = p.pivot(index="state", columns="year", values=o); q = I.copy(); q["lev"] = w[f]; q["d"] = w[b] - w[a]; q["pre"] = w[f] - w[e]; q["base"] = z(w[a]); print(f"\n{o}: mean change {a}-{b} {q.d.mean():+.2f}")
    for x in ("lifestyle", "place", "place_nolife"):
        n = q.dropna(subset=["d"]); m = lambda s, dd: smf.ols(s, dd).fit(cov_type="HC3"); A = m(f"d~{x}", n); B = m(f"d~{x}+income+age65+base", n); P = m(f"pre~{x}", q.dropna(subset=["pre"]))
        print(f"  {x:13s} level r={q.lev.corr(q[x]):+.2f} | change per 1 SD {A.params[x]:+.2f} (p {A.pvalues[x]:.2f}), with income/age/start {B.params[x]:+.2f} (p {B.pvalues[x]:.2f}), n={len(n)} | placebo {e}-{f} {P.params[x]:+.2f} (p {P.pvalues[x]:.2f})")
