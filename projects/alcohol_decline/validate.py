"""Checks on the built files. Exits 1 if any fail."""
import json, sys
from pathlib import Path
import pandas as pd, numpy as np
R = Path(__file__).resolve().parents[2] / "data/alcohol_decline"; bad = 0
def ck(n, ok, info=""):
    global bad; bad += not ok; print("PASS" if ok else "FAIL", n, info)
P = pd.read_csv(R/"clean/state_year_panel.csv"); N = pd.read_csv(R/"clean/national_year.csv").set_index("year")
q = pd.read_csv(R/"clean/medicaid_glp1_state_quarter.csv"); g = pd.read_csv(R/"clean/policy_medicaid_glp1_obesity.csv"); b = pd.read_csv(R/"clean/brfss_state_year_group.csv")
ck("panel is 51 x 26, unique keys", len(P) == 1326 and not P.duplicated(["state","year"]).any())
a = [l.split() for l in open(R/"raw/niaaa/pcyr1970-2024.txt")]; a = {int(t[0]): float(t[4])/float(t[5]) for t in a if len(t)==14 and t[1]=="99" and t[2]=="4"}
pub = {2019:2.38,2020:2.44,2021:2.54,2022:2.50,2023:2.47,2024:2.42}
ck("national age-14+ gallons match NIAAA Report 124", all(abs(a[y]-v) < .0051 for y,v in pub.items()), {y: round(a[y],3) for y in pub})
s = P[P.year.between(2011,2024)].groupby("year")[["ethanol_gal_total","pop21_niaaa"]].sum(); r = s.ethanol_gal_total/s.pop21_niaaa/N.ethanol_gal_pc21_total.reindex(s.index)
ck("state sales add up to national", len(r) == 14 and (r.sub(1).abs() < .002).all(), f"{len(r)} years, max diff {r.sub(1).abs().max():.4%}")
o = P[["ethanol_gal_pc21_beer","ethanol_gal_pc21_wine","ethanol_gal_pc21_spirits"]].sum(axis=1, min_count=3) - P.ethanol_gal_pc21_total
ck("beer + wine + spirits = total", o.abs().max() < 1e-4)
P["ad"] = P.population*(P.pct_age_18_20+P.pct_age_21_34+P.pct_age_35_49+P.pct_age_50_64+P.pct_age_65plus)
for m, ids in {"drank30":["DRNKANY5","DRNKANY6"],"obese":["_BMI5CAT"],"exercise":["_TOTINDA"]}.items():
    u = pd.concat([pd.DataFrame(json.load(open(R/f"raw/brfss/{i}.json"))) for i in ids]); u = u[(u.locationabbr.isin(["US"]))&(u.break_out=="Overall")&u.response.str.match("Yes|Obese")]
    u = u.assign(y=u.year.astype(int), v=pd.to_numeric(u.data_value)).set_index("y").v.dropna()
    d = P[(P.year>=2011)&P[f"brfss_{m}_pct"].notna()]; w = d.groupby("year").apply(lambda x: np.average(x[f"brfss_{m}_pct"], weights=x.ad))
    md = d.groupby("year")[f"brfss_{m}_pct"].median(); e = (md-u).abs().dropna()
    ck(f"BRFSS {m}: CDC's US row vs our state median", len(e) > 0 and e.max() < 1.5, f"{len(e)} years, max gap {e.max():.2f} pts (vs weighted mean {(w-u).abs().max():.2f})")
ck("BRFSS shares within 0-100 and inside their intervals", b.pct.dropna().between(0,100).all() and ((b.pct>=b.ci_low-.02)&(b.pct<=b.ci_high+.02))[b.pct.notna()&b.ci_low.notna()].all())
ck("GLP-1 coverage lists match KFF counts", g.covered_oct2025.sum()==16 and g.covered_jan2026.sum()==13, (int(g.covered_oct2025.sum()), int(g.covered_jan2026.sum())))
x = q[(q.year==2025)&(q.quarter==3)].set_index("state").glp1_obesity_rx_per_1000; cov = set(g[g.covered_oct2025==1].state)|{"NC"}
ck("covering states have higher use than non-covering, 2025Q3", x[list(cov-{"UT"})].min() > x.drop(list(cov)).max() - 1e-9, f"min covering (excl. UT) {x[list(cov-{'UT'})].min():.1f}, max other {x.drop(list(cov)).max():.1f}")
c = P.pivot(index="state", columns="year", values="cannabis_retail_share_of_year")
ck("cannabis exposure never falls; 23 states selling in 2025", (c.diff(axis=1).iloc[:,1:]>=-1e-9).all().all() and (c[2025]>0).sum()==23)
ck("US population 2025 near 342M", abs(P[P.year==2025].population.sum()/1e6-341.8) < .2)
f = N.loc[[2021,2023,2024]]
for v in ("ethanol_gal_pc21_total","ethanol_gal_pc21_total_varabv"): print(f"  {v}: 2021-24 {f[v][2024]/f[v][2021]-1:+.1%}; 2023-24 {f[v][2024]/f[v][2023]-1:+.1%}; vs 2019 {f[v][2024]/N[v][2019]-1:+.1%}")
print("  2021-24 by beverage", {k: f"{f['ethanol_gal_pc21_'+k][2024]/f['ethanol_gal_pc21_'+k][2021]-1:+.1%}" for k in ("beer","wine","spirits")})
print(P[(P.year>=2011)&(P.flag_sales_jump_over_8pct==1)][["state","year","flag_sales_source_changed"]].to_string(index=False))
print("source changed state-years 2011+:", int(P[P.year>=2011].flag_sales_source_changed.sum())); print(g[(g.covered_oct2025==1)|(g.state=="NC")].to_string(index=False))
sys.exit(bad > 0)
