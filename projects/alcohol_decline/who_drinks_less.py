"""Who is drinking less? BRFSS any-drink-in-30-days (plus binge) by group. Same states in both years of every comparison;
states weighted by the group's own adult population where Census has it (age, sex, race), otherwise all adults. Intervals: state bootstrap."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
R = Path(__file__).resolve().parents[2] / "data/alcohol_decline"; OUT = R / "results"; rng = np.random.default_rng(5)
b = pd.read_csv(R / "clean/brfss_state_year_group.csv"); P = pd.read_csv(R / "clean/state_year_panel.csv")
c = pd.read_csv(R / "raw/census/2020_2025.csv"); names = pd.read_csv(R / "raw/census/2020_2025.csv", usecols=["STATE", "NAME"]).drop_duplicates()
F = dict(zip(sorted(c.STATE.unique()), ["AL","AK","AZ","AR","CA","CO","CT","DE","DC","FL","GA","HI","ID","IL","IN","IA","KS","KY","LA","ME","MD","MA","MI","MN","MS","MO","MT","NE","NV","NH","NJ","NM","NY","NC","ND","OH","OK","OR","PA","RI","SC","SD","TN","TX","UT","VT","VA","WA","WV","WI","WY"])); assert len(F) == 51
c["state"] = c.STATE.map(F); c = c[c.AGE >= 18]; tot = c[(c.SEX == 0) & (c.ORIGIN == 0)]
AG = {"18-24": (18, 24), "25-34": (25, 34), "35-44": (35, 44), "45-54": (45, 54), "55-64": (55, 64), "65+": (65, 200)}
def cen(d, y): return d.groupby("state")[f"POPESTIMATE{y}"].sum()
W = {g: cen(tot[tot.AGE.between(*a)], 2021) for g, a in AG.items()}
W |= {"Male": cen(c[(c.SEX == 1) & (c.ORIGIN == 0)], 2021), "Female": cen(c[(c.SEX == 2) & (c.ORIGIN == 0)], 2021), "Hispanic": cen(c[(c.SEX == 0) & (c.ORIGIN == 2)], 2021)}
for n, r in (("White, non-Hispanic", 1), ("Black, non-Hispanic", 2), ("Asian, non-Hispanic", 4)): W[n] = cen(c[(c.SEX == 0) & (c.ORIGIN == 1) & (c.RACE == r)], 2021)
W0 = cen(tot, 2021)
def piv(m, g): return b[(b.measure == m) & (b.group == g)].pivot(index="state", columns="year", values="pct")
B = {s: v for s, v in zip(sorted(F.values()), rng.exponential(size=(51, 3000)))}; BW = pd.DataFrame(B).T
def chg(x, w, a, z):
    x = x[[a, z]].dropna(); w = w.loc[x.index].to_numpy(float); d = (x[z] - x[a]).to_numpy(); e = BW.loc[x.index].to_numpy() * w[:, None]
    return (d * w).sum() / w.sum(), (d[:, None] * e).sum(0) / e.sum(0), (x[a] * w).sum() / w.sum(), len(x)
ORDER = ["Overall"] + list(AG) + ["Male", "Female", "Less than $15,000", "$15,000-$24,999", "$25,000-$34,999", "$35,000-$49,999", "$50,000-$99,999", "$100,000-$199,999", "$200,000+",
         "Less than H.S.", "H.S. or G.E.D.", "Some post-H.S.", "College graduate", "White, non-Hispanic", "Black, non-Hispanic", "Hispanic", "Asian, non-Hispanic"]
rows, boot = [], {}
for g in ORDER:
    x = piv("drank30", g); w = W.get(g, W0); r = dict(group=g)
    for a, z in ((2021, 2024), (2021, 2025), (2019, 2025)):
        if a not in x or x[a].notna().sum() < 10: continue
        m, bs, base, n = chg(x, w, a, z); lo, hi = np.percentile(bs, [2.5, 97.5]); t = f"{a%100}_{z%100}"
        r |= {f"d{t}": m, f"lo{t}": lo, f"hi{t}": hi}
        if (a, z) == (2021, 2025): r |= {"base21": base, "rel_pct": m / base * 100, "states": n}; boot[g] = bs
    if 2011 in x and x.notna()[2011].sum() > 10 and x.notna()[2019].sum() > 10:
        k = x[list(range(2011, 2020)) + [2025]].dropna(); ww = w.loc[k.index]; s = (k.mul(ww, axis=0)).sum() / ww.sum(); f = np.polyfit(range(2011, 2020), s.loc[2011:2019], 1)
        r |= {"trend_11_19_per_yr": f[0], "gap_from_trend_2025": s[2025] - np.polyval(f, 2025)}
    bi, _, bb, _ = chg(piv("binge", g), w, 2021, 2025); r |= {"binge_d21_25": bi}
    rows.append(r)
T = pd.DataFrame(rows); T.to_csv(OUT / "who_drinks_less.csv", index=False)
pd.set_option("display.width", 260); print(T[["group","states","base21","d21_25","lo21_25","hi21_25","rel_pct","d21_24","lo21_24","hi21_24","d19_25","trend_11_19_per_yr","gap_from_trend_2025","binge_d21_25"]].round(1).to_string(index=False))
print("\ndifferences in change, 2021-25 (95%)")
for a, z in (("25-34", "65+"), ("18-24", "55-64"), ("35-44", "55-64"), ("Male", "Female"), ("Less than $15,000", "$200,000+"), ("$50,000-$99,999", "$200,000+"), ("College graduate", "H.S. or G.E.D."), ("White, non-Hispanic", "Hispanic"), ("White, non-Hispanic", "Black, non-Hispanic")):
    d = boot[a] - boot[z]; print(f"  {a} minus {z}: {d.mean():+.1f} ({np.percentile(d,2.5):+.1f} to {np.percentile(d,97.5):+.1f})")
# decomposition by age: behaviour vs aging
S = None
for g, a in AG.items(): 
    x = piv("drank30", g)[[2021, 2025]].dropna(); S = x.index if S is None else S.intersection(x.index)
q = {y: pd.Series({g: cen(tot[tot.AGE.between(*a)], y).loc[S].sum() for g, a in AG.items()}) for y in (2021, 2025)}; sh = {y: v / v.sum() for y, v in q.items()}
pr = {y: pd.Series({g: np.average(piv("drank30", g)[y].loc[S], weights=W[g].loc[S]) for g in AG}) for y in (2021, 2025)}
beh = (sh[2021] + sh[2025]) / 2 * (pr[2025] - pr[2021]); com = (sh[2025] - sh[2021]) * (pr[2021] + pr[2025]) / 2
print("\nage decomposition, total", round((beh + com).sum(), 2), "| behaviour", round(beh.sum(), 2), "| population aging", round(com.sum(), 2)); 
D = pd.DataFrame(dict(adult_share_2021=sh[2021] * 100, contribution_pts=beh, pct_of_behaviour=beh / beh.sum() * 100)); print(D.round(2)); D.to_csv(OUT / "who_age_decomposition.csv")
# timing, on one fixed set of states
fx = [s for s in F.values() if piv("drank30", "Overall").loc[s, 2016:2025].notna().all()]; print("\ntiming,", len(fx), "states with every year")
print(pd.DataFrame({g: {y: np.average(piv("drank30", g)[y].loc[fx], weights=W.get(g, W0).loc[fx]) for y in range(2016, 2026)} for g in ["Overall"] + list(AG)}).T.round(1).to_string())
# same birth cohort ten years later vs the previous decade
print("\nsame people ten years on (born cohort):"); 
for a, z in (("25-34", "35-44"), ("35-44", "45-54"), ("45-54", "55-64")):
    for y in (2011, 2015):
        u, v = piv("drank30", a)[y], piv("drank30", z)[y + 10]; i = u.dropna().index.intersection(v.dropna().index); w = W0.loc[i]
        print(f"  {a} in {y}: {np.average(u[i], weights=w):.1f} -> {z} in {y+10}: {np.average(v[i], weights=w):.1f} ({np.average(v[i]-u[i], weights=w):+.1f})")
# survey-quirk checks
print("\n2024->25 one-year changes in every measure (state-equal):")
o = b[b.group_type == "Overall"].pivot_table(index=["measure", "state"], columns="year", values="pct"); 
for m in ("drank30", "binge", "heavy", "obese", "diabetes", "exercise"):
    d = (o.loc[m][2025] - o.loc[m][2024]).dropna(); h = [(o.loc[m][y] - o.loc[m][y - 1]).dropna().mean() for y in range(2012, 2025)]
    print(f"  {m}: {d.mean():+.2f} (se {d.std()/len(d)**.5:.2f}); share of states falling {(d<0).mean():.0%}; typical yearly |change| {np.mean(np.abs(h)):.2f}")
