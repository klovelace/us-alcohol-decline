"""Was 2021-24 just the pandemic bump unwinding? Sales v pre-2020 trend; retail spending v NIAAA sales (stock run-down)."""
from pathlib import Path
import numpy as np, pandas as pd
R = Path(__file__).resolve().parents[2] / "data/alcohol_decline"; n = pd.read_csv(R/"clean/national_year.csv").set_index("year")
for lab, c in (("fixed ABV", "ethanol_gal_pc21_total"), ("changing ABV", "ethanol_gal_pc21_total_varabv")):
    s = np.log(n[c])*100
    for a in (2003, 2010, 2014):
        t = s.loc[a:2019]; b = np.polyfit(t.index, t, 1); f = lambda y: np.polyval(b, y); sd = (t-f(t.index)).std(ddof=2); print(f"{lab}, trend {a}-19 ({b[0]:+.2f}%/yr): gap 2021 {s[2021]-f(2021):+.1f}, 2024 {s[2024]-f(2024):+.1f} (typical miss {sd:.1f})", end=" | ")
    print(f"\n  {lab}: 2019-21 {s[2021]-s[2019]:+.1f}, 2021-24 {s[2024]-s[2021]:+.1f}, 2019-24 {s[2024]-s[2019]:+.1f}; share of 2021-24 fall that only undoes 2019-21 rise: {min(1, (s[2021]-s[2019])/(s[2021]-s[2024])):.0%}")
for b in ("beer", "wine", "spirits"): s = np.log(n[f"ethanol_gal_pc21_{b}"])*100; print(f"  {b}: 2019-21 {s[2021]-s[2019]:+.1f}, 2021-24 {s[2024]-s[2021]:+.1f}, 2019-24 {s[2024]-s[2019]:+.1f}")
rd = lambda k: (lambda d: d.set_index(d.columns[0]).iloc[:, 0])(pd.read_csv(R/f"raw/extra/{k}.csv", parse_dates=[0])); q = rd("DAOPRA3A086NBEA"); q.index = q.index.year
p = pd.read_csv(R/"clean/state_year_panel.csv").groupby("year").population.sum(); p = p[p > 3e8]; c = pd.read_csv(R/"clean/cost_series.csv").pivot(index="year", columns="series", values="value").us_alc_home; l = pd.to_numeric(rd("MRTSSM4453USN"), errors="coerce"); l = l.groupby(l.index.year).sum()
t = pd.DataFrame({"BEA real store purchases": q/p, "liquor stores, real": l/c/p, "NIAAA sales": n.ethanol_gal_pc21_total}).loc[2012:2025]; print("\nPer person, 2019=100 (NIAAA per adult 21+)"); print((100*t/t.loc[2019]).round(1).T.to_string())
g = pd.read_csv(R/"clean/brfss_state_year_group.csv"); print(g.measure.unique(), g.group_type.unique())
