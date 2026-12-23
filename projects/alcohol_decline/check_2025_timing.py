"""Did the late start of the 2025 CDC survey create the 2025 drop? Compare 2024 and 2025 with the same state-by-month mix."""
import numpy as np, pandas as pd
from check_2025_drop import D
D = D[D["any"].notna() & (D.iyear == D.year) & D.year.isin([2023, 2024, 2025])]
print("share of interviews by month %"); print((100*pd.crosstab(D.year, D.month, normalize="index")).round(1).to_string())
g = D.assign(v=D.wt*D["any"]).groupby(["year", "state_fips", "month"]).agg(v=("v", "sum"), w=("wt", "sum"), n=("wt", "size")).reset_index(); g["r"] = 100*g.v/g.w
def cmp(a, b):
    x = g[g.year == a].merge(g[g.year == b], on=["state_fips", "month"], suffixes=("a", "b")); x = x[(x.na >= 50) & (x.nb >= 50)]
    d = np.average(x.rb-x.ra, weights=x.wa); s = [np.average(z.rb-z.ra, weights=z.wa) for _, z in ((k, x[x.state_fips != k]) for k in x.state_fips.unique())]; k = len(s); se = np.sqrt((k-1)/k*np.sum((np.array(s)-np.mean(s))**2))
    r = lambda y: 100*np.average(D[D.year == y]["any"], weights=D[D.year == y].wt); print(f"{a}->{b}: unadjusted {r(b)-r(a):+.2f}; same states and months {d:+.2f} +/-{1.96*se:.2f} ({len(x)} cells, {k} states)")
    print("   by month:", {int(m): round(np.average(z.rb-z.ra, weights=z.wa), 1) for m, z in x.groupby("month")})
cmp(2023, 2024); cmp(2024, 2025)
