"""Cost test 1: national price/income arithmetic. Test 2: do states with harder squeezes cut back more?"""
import zipfile, io
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.formula.api as smf
R = Path(__file__).resolve().parents[2] / "data/alcohol_decline"
c = pd.read_csv(R / "clean/cost_series.csv").pivot(index="year", columns="series", values="value"); g = lambda s, a, b: 100 * (c.loc[b, s] / c.loc[a, s] - 1)
print("Price change %, nominal and relative to all prices"); print(pd.DataFrame({f"{a}-{b}": {s[3:]: f"{g(s,a,b):+.1f} / {100*((1+g(s,a,b)/100)/(1+g('us_all',a,b)/100)-1):+.1f}" for s in c if s.startswith("us_")} for a, b in ((2011, 2019), (2019, 2021), (2021, 2024), (2021, 2025))}).to_string())
p = pd.read_csv(R / "clean/state_year_panel.csv"); N = p.groupby("year").apply(lambda x: pd.Series({"inc": np.average(x.income_pc_usd, weights=x.population)}))
c["nom_inc"] = N.inc
for a, b, act in ((2021, 2024, -4.8), (2019, 2024, 100*(2.713348/2.665763-1))):
    rp = np.log(c.loc[b, "us_alcohol"]/c.loc[a, "us_alcohol"]) - np.log(c.loc[b, "us_all"]/c.loc[a, "us_all"]); ri = np.log(c.loc[b, "nom_inc"]/c.loc[a, "nom_inc"]) - np.log(c.loc[b, "us_all"]/c.loc[a, "us_all"])
    nec = .5*np.log(c.loc[b, "us_shelter"]/c.loc[a, "us_shelter"]) + .5*np.log(c.loc[b, "us_food_home"]/c.loc[a, "us_food_home"]); rn = np.log(c.loc[b, "nom_inc"]/c.loc[a, "nom_inc"]) - nec
    print(f"\n{a}-{b}: real alcohol price {100*rp:+.1f}%, real income/person {100*ri:+.1f}%, income vs shelter+groceries {100*rn:+.1f}% | sales actually {act:+.1f}%")
    print("   predicted, standard (price -0.5, income 0.6):", round(100*(-.5*rp + .6*ri), 1), "%; income only:", round(60*ri, 1), "%; harshest case (income vs necessities, elasticity 1.0, ignore cheaper alcohol):", round(100*rn, 1), "%")
z = zipfile.ZipFile(R / "raw/bea/SARPP.zip"); print(z.namelist()); f = [n for n in z.namelist() if n.upper().startswith("SARPP_STATE")]; r = pd.read_csv(io.BytesIO(z.read(f[0])), encoding="latin1", low_memory=False); print("\nRPP lines:", r.Description.dropna().unique().tolist()[:14])
yrs = [x for x in r.columns if x.isdigit()]; q = r[r.Description.astype(str).str.contains("Housing", case=False)]; q = q[q.LineCode == q.LineCode.min()]
F = {1:"AL",2:"AK",4:"AZ",5:"AR",6:"CA",8:"CO",9:"CT",10:"DE",11:"DC",12:"FL",13:"GA",15:"HI",16:"ID",17:"IL",18:"IN",19:"IA",20:"KS",21:"KY",22:"LA",23:"ME",24:"MD",25:"MA",26:"MI",27:"MN",28:"MS",29:"MO",30:"MT",31:"NE",32:"NV",33:"NH",34:"NJ",35:"NM",36:"NY",37:"NC",38:"ND",39:"OH",40:"OK",41:"OR",42:"PA",44:"RI",45:"SC",46:"SD",47:"TN",48:"TX",49:"UT",50:"VT",51:"VA",53:"WA",54:"WV",55:"WI",56:"WY"}
q = q.assign(state=pd.to_numeric(q.GeoFIPS.astype(str).str.replace('"', "").str.strip(), errors="coerce").floordiv(1000).map(F)).dropna(subset=["state"]).set_index("state")[yrs].apply(pd.to_numeric, errors="coerce"); q.columns = q.columns.astype(int); h = q.stack().rename("rent_rel").reset_index().rename(columns={"level_1": "year"}); print("housing price rows", len(h), "states", h.state.nunique(), "line", r[r.Description.astype(str).str.contains("Housing")].Description.iloc[0], "years", min(h.year), max(h.year))
h.merge(c["us_rent"].rename("us_rent"), left_on="year", right_index=True).assign(rent=lambda x: x.rent_rel * x.us_rent).to_csv(R / "clean/state_rent.csv", index=False); h = pd.read_csv(R / "clean/state_rent.csv")
p = p.merge(h[["state", "year", "rent"]], how="left", on=["state", "year"]); p["ls"] = 100*np.log(p.ethanol_gal_pc21_total); p["lr"] = 100*np.log(p.rent); p["li"] = 100*np.log(p.income_pc_usd); p["lprice"] = 100*np.log(p.price_parity_all_items)
def ld(col, a, b): w = p.pivot(index="state", columns="year", values=col); return w[b] - w[a]
Z = lambda s: (s - s.mean()) / s.std()
for o, a, b, xe in (("ls", 2021, 2024, 2024), ("brfss_drank30_pct", 2021, 2025, 2024), ("brfss_binge_pct", 2021, 2025, 2024), ("ls", 2015, 2019, 2019), ("brfss_drank30_pct", 2015, 2019, 2019)):
    t = pd.DataFrame({"d": ld(o, a, b), "rent": ld("lr", a, xe), "inc": ld("li", a, xe), "un": ld("unemployment_pct", a, xe), "base": p[p.year == a].set_index("state").income_pc_usd}).dropna(); t["squeeze"] = t.rent - t.inc
    out = []
    for x in ("rent", "inc", "un", "squeeze"):
        m = smf.ols(f"d~z", t.assign(z=Z(t[x]))).fit(cov_type="HC3"); out.append(f"{x} {m.params['z']:+.2f} [{m.conf_int().loc['z',0]:+.2f},{m.conf_int().loc['z',1]:+.2f}]")
    print(f"\n{o} {a}-{b}, n={len(t)}, mean change {t.d.mean():+.2f}; effect of 1 SD more:", "; ".join(out), f"| rent growth mean {t.rent.mean():.1f} sd {t.rent.std():.1f}, income sd {t.inc.std():.1f}")
w = p[(p.year.between(2011, 2024)) & (p.year != 2020)].sort_values(["state", "year"]).copy()
m = smf.ols("ls ~ li + lr + unemployment_pct + C(state) + C(year)", w.dropna(subset=["ls", "li", "lr"])).fit(cov_type="cluster", cov_kwds={"groups": w.dropna(subset=["ls", "li", "lr"]).state.astype("category").cat.codes}); print("\nPanel 2011-24, state+year effects, elasticities:", {k: f"{m.params[k]:+.3f} (se {m.bse[k]:.3f})" for k in ("li", "lr", "unemployment_pct")})
