"""How much of the 2021-24 fall in alcohol sales could GLP-1s explain? Published inputs + our panel. Runs in seconds."""
from pathlib import Path
import numpy as np, pandas as pd
R = Path(__file__).resolve().parents[2] / "data/alcohol_decline"; (R / "results").mkdir(exist_ok=True)
N = pd.read_csv(R / "clean/national_year.csv").set_index("year"); P = pd.read_csv(R / "clean/state_year_panel.csv")
rng = np.random.default_rng(3); n = 200_000; tri = lambda a, b, c: rng.triangular(a, b, c, n); nor = lambda m, lo, hi: rng.normal(m, (hi - lo) / 3.92, n)
A = "ethanol_gal_pc21_total"; dec = 1 - N[A][2024] / N[A][2021]; decv = 1 - N[A + "_varabv"][2024] / N[A + "_varabv"][2021]
wk = N[A][2021] * 128 / 0.6 / 52.14          # US standard drink = 0.6 fl oz ethanol
print(f"decline {dec:.1%} (fixed ABV), {decv:.1%} (time-varying); sales = {wk:.1f} drinks/week per adult 21+")
# ASSUMPTIONS (low, central, high)
D = dict(du=(.035, .05, .07),    # rise in current use 2021->2024: ~2% (assumed from diabetic use) to ~7% avg 2024 (KFF: 6% in spring 2024, 12% in Nov 2025)
         rel=(.5, .8, 1.0),      # users' pre-drug drinking relative to the average adult
         drk=(.4, .5, .6),       # share of users who drink
         und=(1.5, 2.0, 2.5),    # sales / self-reported drinking
         hh=(1.0, 1.3, 1.6))     # household share with a user / adult share
c = {k: v[1] for k, v in D.items()}; d = {k: tri(*v) for k, v in D.items()}
S = {"Randomized trial, dulaglutide: -29% (-48 to -3)": (c["du"] * c["rel"] * .29, d["du"] * d["rel"] * (1 - np.exp(nor(np.log(.71), np.log(.52), np.log(.97))))),
     "Cooper Clinic: -1.0 drinks/wk (-1.6 to -0.4)": (c["du"] * c["drk"] * c["und"] * 1.0 / wk, d["du"] * d["drk"] * d["und"] * nor(1.0, .4, 1.6) / wk),
     "Kaiser: -0.43 drinks/wk (-0.87 to +0.01)": (c["du"] * c["drk"] * c["und"] * .43 / wk, d["du"] * d["drk"] * d["und"] * nor(.43, -.01, .87) / wk),
     "Household purchases: -1.4% (-5 to +2.4)": (c["du"] * c["hh"] * .014, d["du"] * d["hh"] * nor(.013, -.024, .05))}
r = pd.DataFrame([dict(evidence=k, cut_in_US_sales_pct=v * 100, share_of_decline_pct=v / dec * 100, lo=np.percentile(x, 2.5) / dec * 100, hi=np.percentile(x, 97.5) / dec * 100, share_if_9_6pct_decline=v / decv * 100) for k, (v, x) in S.items()])
r.to_csv(R / "results/glp1_size_check.csv", index=False); print(r.round(1).to_string(index=False))
print("break-even: cut users would need to explain the WHOLE decline, if they drank like the average adult:", {f"+{u:.1%} use": f"{dec/u:.0%}" for u in D["du"]})
# Age test: if every drinking user quit completely
b = pd.read_csv(R / "clean/brfss_state_year_group.csv"); b = b[(b.measure == "drank30") & (b.group_type == "Age Group")]; w = b.pivot_table(index=["group", "state"], columns="year", values="pct")
use = {"18-24": 4, "25-34": None, "35-44": 11, "45-54": None, "55-64": 22, "65+": 9}; rows = []
for g, x in w.groupby(level=0):
    x = x[[2021, 2025]].dropna(); f = x[2025] - x[2021]; u = use[g]
    rows.append(dict(age=g, states=len(x), drinkers_2021=x[2021].mean(), change_2021_25=f.mean(), se=f.std() / len(x) ** .5, glp1_use_nov2025=u, max_drop_if_all_users_quit=None if u is None else -u * x[2021].mean() / 100))
t = pd.DataFrame(rows); t.to_csv(R / "results/glp1_age_test.csv", index=False); print(t.round(1).to_string(index=False))
# Could the 2026 Medicaid coverage endings show up in state sales?
q = pd.read_csv(R / "clean/medicaid_glp1_state_quarter.csv"); z = P[P.year == 2025].set_index("state")
for s in ("CA", "PA", "NH", "SC"):
    k = q[q.state == s].set_index(["year", "quarter"]); lost = (k.glp1_obesity_rx[(2025, 4)] - k.glp1_obesity_rx[(2026, 2)]) / 3
    print(s, f"weight-loss users lost ~{lost:,.0f} = {lost/z.population[s]:.2%} of residents -> state sales +{lost/z.population[s]*.8*.29:.3%}")
