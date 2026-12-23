"""Does counting canned cocktails at full spirits strength hide a real fall in alcohol sales?
Inputs: NIAAA national file; spirits-based ready-to-drink volumes, DISCUS Annual Economic Briefing, Feb 2026, slide 17 (million 9-litre cases). 2019 and earlier are assumed."""
import re, numpy as np, pandas as pd
RTD = {2020: 23.5, 2021: 36.6, 2022: 50.3, 2023: 62.5, 2024: 73.1}; CPG = 128/(9*33.814); c = lambda l, a, b: float(l[a-1:b])
rows = [(int(l[:4]), int(l[8]), c(l, 11, 20), c(l, 22, 30), c(l, 52, 60), c(l, 74, 76)/1000, c(l, 78, 86)) for l in open("../../data/alcohol_decline/raw/niaaa/pcyr1970-2024.txt", encoding="latin1") if re.match(r"^\d{4} +99 [123] ", l) and int(l[:4]) >= 2010]
d = pd.DataFrame(rows, columns="y b gal eth pop abv ev".split()); s = d[d.b == 1].set_index("y"); p = d.pivot(index="y", columns="b", values="eth"); v = d.pivot(index="y", columns="b", values="ev"); cases = s.gal*CPG/1e6
def show(name, e):
    l = np.log(e/s["pop"])*100; k = np.polyfit(range(2010, 2020), l.loc[2010:2019], 1); up, dn = l[2021]-l[2019], l[2024]-l[2021]
    print(f"{name:52} 2019-21 {up:+.1f}  2021-24 {dn:+.1f}  2019-24 {l[2024]-l[2019]:+.1f}  2024 v trend {l[2024]-np.polyval(k, 2024):+.1f}  share of fall that undoes the rise {min(1, up/-dn):.0%}")
show("NIAAA fixed strength", p.sum(axis=1)); show("NIAAA time-varying strength", v.sum(axis=1))
for base in (0, 8, 15):
    for a in (.05, .06, .08):
        r = pd.Series({y: RTD.get(y, base*min(1, max(0, (y-2014)/5))) for y in s.index}); show(f"canned cocktails at {a:.0%}, {base}m cases in 2019", ((cases-r)*.411+r*a)/CPG*1e6 + p[2] + p[3])
print("implied average spirits strength, cocktails 6%, rest 40%:", {y: round((r*.06+(cases[y]-r)*.4)/cases[y], 3) for y, r in RTD.items()}, "NIAAA:", {y: s.abv[y] for y in RTD})
x = pd.Series({y: (cases[y]-RTD[y])/s["pop"][y]*1e6 for y in RTD}); print("full-strength spirits per adult, % change 2021-24:", round(100*(x[2024]/x[2021]-1), 1), "| all spirits gallons:", round(100*((s.gal/s['pop'])[2024]/(s.gal/s['pop'])[2021]-1), 1))
