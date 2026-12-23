"""Going out: national real bar sales, and state bar/restaurant activity (BLS QCEW) against drinking and sales changes. Bars partly follow drinking, so restaurants are the cleaner measure."""
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.formula.api as smf
R = Path(__file__).resolve().parents[2] / "data/alcohol_decline"; F = {1:"AL",2:"AK",4:"AZ",5:"AR",6:"CA",8:"CO",9:"CT",10:"DE",11:"DC",12:"FL",13:"GA",15:"HI",16:"ID",17:"IL",18:"IN",19:"IA",20:"KS",21:"KY",22:"LA",23:"ME",24:"MD",25:"MA",26:"MI",27:"MN",28:"MS",29:"MO",30:"MT",31:"NE",32:"NV",33:"NH",34:"NJ",35:"NM",36:"NY",37:"NC",38:"ND",39:"OH",40:"OK",41:"OR",42:"PA",44:"RI",45:"SC",46:"SD",47:"TN",48:"TX",49:"UT",50:"VT",51:"VA",53:"WA",54:"WV",55:"WI",56:"WY"}
b = pd.read_csv(R / "raw/social/bars.csv", parse_dates=["observation_date"]); b["year"] = b.observation_date.dt.year; c = pd.read_csv(R / "clean/cost_series.csv").pivot(index="year", columns="series", values="value"); pop = pd.read_csv(R / "clean/state_year_panel.csv").groupby("year").population.sum()
n = b.groupby("year").agg(bars=("MRTSSM7224USN", "sum"), m=("MRTSSM7224USN", "count"), rest=("MRTSSM722USN", "sum")).loc[2012:2025]; n = n.join(c[["us_alc_away", "us_food_away"]]).join(pop); n["bars_real_pc"] = n.bars/n.us_alc_away/n.population; n["rest_real_pc"] = n.rest/n.us_food_away/n.population
print("Real sales per person, 2019=100"); print(pd.DataFrame({"months": n.m, "bars": 100*n.bars_real_pc/n.bars_real_pc[2019], "all eating+drinking places": 100*n.rest_real_pc/n.rest_real_pc[2019]}).round(1).T.to_string())
Q = []
for y in (2015, 2019, 2021, 2022, 2023, 2024, 2025):
    for k in (7224, 7225):
        q = pd.read_csv(R / f"raw/social/qcew_{y}_{k}.csv", dtype={"area_fips": str}); q = q[(q.own_code == 5) & q.area_fips.str.endswith("000") & q.area_fips.str[:2].str.isdigit()]; q["state"] = pd.to_numeric(q.area_fips.str[:2]).map(F); q = q.dropna(subset=["state"]); bad = (q.disclosure_code == "N"); Q.append(q[~bad].assign(year=y, k=k)[["state", "year", "k", "annual_avg_emplvl", "annual_avg_estabs"]])
Q = pd.concat(Q); print("\nstates per year", Q.groupby(["k", "year"]).state.nunique().unstack().to_string()); print("US-sum jobs, thousands\n", (Q.pivot_table(index="k", columns="year", values="annual_avg_emplvl", aggfunc="sum")/1e3).round(0).to_string())
p = pd.read_csv(R / "clean/state_year_panel.csv"); p["ls"] = 100*np.log(p.ethanol_gal_pc21_total); P = p.pivot(index="state", columns="year", values="population"); w = Q.pivot_table(index="state", columns=["k", "year"], values="annual_avg_emplvl")
g = lambda k, a, z: 100*(np.log(w[k][z]/P[z]) - np.log(w[k][a]/P[a])); Z = lambda s: (s-s.mean())/s.std()
print("\nEffect of 1 SD more growth in jobs per person")
for o, a, z in (("brfss_drank30_pct", 2021, 2025), ("brfss_drank30_pct", 2019, 2025), ("brfss_binge_pct", 2021, 2025), ("ls", 2019, 2024), ("ls", 2021, 2024), ("ls", 2015, 2019), ("brfss_drank30_pct", 2015, 2019), ("brfss_obese_pct", 2021, 2025)):
    v = p.pivot(index="state", columns="year", values=o); r = []
    for k in (7224, 7225):
        t = pd.DataFrame({"d": v[z]-v[a], "g": g(k, a, z)}).dropna(); f = smf.ols("d~q", t.assign(q=Z(t.g))).fit(cov_type="HC3"); r.append(f"{'bars' if k == 7224 else 'restaurants'} {f.params['q']:+.2f} [{f.conf_int().loc['q',0]:+.2f}, {f.conf_int().loc['q',1]:+.2f}] n={len(t)}")
    print(f"  {o} {a}-{z} (mean {(v[z]-v[a]).mean():+.2f}):", " | ".join(r))
