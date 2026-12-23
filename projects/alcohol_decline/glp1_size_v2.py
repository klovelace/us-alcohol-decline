"""How much of the fall in U.S. alcohol sales could GLP-1s explain? Version 2: measured user drinking, light and heavy drinkers separate, 2025-26 studies."""
import numpy as np, pandas as pd
from pathlib import Path
R = Path(__file__).resolve().parents[2]/"data/alcohol_decline"; N = pd.read_csv(R/"clean/national_year.csv").set_index("year"); g = np.random.default_rng(3); n = 200_000
tri = lambda a, b, c: g.triangular(a, b, c, n); nor = lambda m, lo, hi: g.normal(m, (hi-lo)/3.92, n)
P = pd.read_csv(R/"results/glp1_user_profile.csv").set_index("group"); hv = P.loc["Likely users (CDC + RAND profile)", "heavy_share_of_alcohol"]/100; rd, rw = P.loc["Users with diabetes", "rel_to_avg"], P.loc["Users without diabetes", "rel_to_avg"]
A = "ethanol_gal_pc21_total"; DV, DF = 1-N[A+"_varabv"][2024]/N[A+"_varabv"][2021], 1-N[A][2024]/N[A][2021]
# rise in share of adults taking a GLP-1 (points/100). 2021: diabetic use 1.5% of adults (7.6% in 2018 to 19.4% in 2022 of treated type 2), weight loss ~0.2% (assumed). 2024: NHIS 6.9m diabetics = 2.6%; Gallup 3% for weight loss; KFF 6% in all. 2025: CDC 9.8% past year, KFF 12% in November
U = {"2021-24": (tri(.007, .011, .016), (.011), tri(.02, .028, .042), .028), "2021-25": (tri(.012, .02, .03), .02, tri(.04, .055, .075), .055)}
# effect on drinking relative to expected level: (light central, draws), (heavy central, draws)
KL = (.32/2.71, nor(.32/2.71, .01/2.71, .64/2.71)); KH = (.66/7.81, nor(.66/7.81, -3.26/7.81, 4.57/7.81)); T = (467.5/1175, nor(467.5/1175, 467.5/1175*5.4/13.7, 467.5/1175*22/13.7)); D = (.29, 1-np.exp(nor(np.log(.71), np.log(.52), np.log(.97))))
Q = nor(.05, .01, .09); B = nor(.014, -.024, .05)
S = {"Store purchases: 1.4% less": ((.014, B), (.014, B), 1.3), "All of Us survey: 5% lower": ((.05, Q), (.05, Q), 1), "Kaiser: light 12%, heavy 8% less": (KL, KH, 1), "Light 12% (Kaiser), heavy 40% (Lancet trial)": (KL, T, 1), "Dulaglutide trial: 29% less for all": (D, D, 1), "Highest case: light 29%, heavy 40%": (D, T, 1)}
rows = []; sd, sw = g.normal(rd, .03, n), g.normal(rw, .05, n); sh = g.normal(hv, .0125, n)
for per, (ud, ud0, uw, uw0) in U.items():
    for k, ((l0, l), (h0, h), hh) in S.items():
        base, eff = (ud0*rd+uw0*rw)*hh, (1-hv)*l0+hv*h0; c = base*eff; x = (ud*sd+uw*sw)*(tri(1, 1.3, 1.6) if hh > 1 else 1)*((1-sh)*l+sh*h); den = DV if per == "2021-24" else 1-(1-DV)*.95
        rows.append(dict(period=per, evidence=k, users_cut_pct=100*eff, cut_in_sales_pct=100*c, lo=100*np.percentile(x, 2.5), hi=100*np.percentile(x, 97.5), share_of_fall_pct=100*c/den, s_lo=100*np.percentile(x, 2.5)/den, s_hi=100*np.percentile(x, 97.5)/den, share_if_fixed_strength=100*c/DF if per == "2021-24" else np.nan))
r = pd.DataFrame(rows); r.to_csv(R/"results/glp1_size_v2.csv", index=False); print(f"fall 2021-24: {DV:.1%} changing strength, {DF:.1%} fixed; rel diabetic {rd:.2f}, other {rw:.2f}, heavy share {hv:.0%}"); print(r.round(1).to_string(index=False))
for per, v in U.items(): b = v[1]*rd+v[3]*rw; print(per, f"users' share of national alcohol before the drug: {b:.1%} -> even if every new user quit completely, sales fall {b:.1%}")
z = .011*rd+.028*rw; print("heavy-only contribution in the Lancet case:", round(100*z*hv*T[0], 2), "of", round(100*z*(hv*T[0]+(1-hv)*KL[0]), 2)); print("if users' heavy drinkers held 75% of their alcohol:", round(100*z*(.75*T[0]+.25*KL[0]), 2), "| if users drank like the average adult:", round(100*.039*(hv*T[0]+(1-hv)*KL[0]), 2))
