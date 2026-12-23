"""Draws every chart in charts/ from the small summary files (no person-level data needed). Usage: charts.py [name ...]"""
import sys, textwrap
from pathlib import Path
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle
H = Path(__file__).resolve().parent; R = H.parents[1]/"data/alcohol_decline"; O = H/"charts"; O.mkdir(exist_ok=True)
BLUE, ORANGE, AQUA, RED, INK, MUTE, GRID, GRAY = "#257de0", "#f47230", "#00b894", "#ec4647", "#191919", "#666666", "#e6e6e6", "#b9b9b9"
DIV = LinearSegmentedColormap.from_list("d", ["#0e3d7e", "#2370cd", "#84b9f3", "#f1f1f1", "#f2a3a3", "#dc3c3d", "#8f1d1e"])
plt.rcParams.update({"font.family": ["Segoe UI", "Arial", "DejaVu Sans"], "font.size": 12, "text.color": INK, "axes.edgecolor": GRID, "axes.labelcolor": MUTE, "xtick.color": MUTE, "ytick.color": MUTE, "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "xtick.major.size": 0, "ytick.major.size": 0, "figure.facecolor": "white", "lines.solid_capstyle": "round"})
P = pd.read_csv(R/"clean/state_year_panel.csv"); N = pd.read_csv(R/"clean/national_year.csv").set_index("year"); W = P.pivot(index="state", columns="year", values="brfss_drank30_pct"); DR = W.loc[:, 2011:2025].dropna().mean()
def fig(w, h, title, sub, src, top=None):
    f = plt.figure(figsize=(w, h)); s = textwrap.fill(sub, int(w*11.5)); k = s.count("\n")+1; f.text(.04, 1-.3/h, title, size=19, weight="bold", va="top"); f.text(.04, 1-.75/h, s, size=12.5, color=MUTE, va="top", linespacing=1.35); f.text(.04, .13/h, textwrap.fill(src, int(w*15)), size=9.5, color=MUTE, va="bottom"); f.top = 1-(.95+.27*k)/h; return f
def save(f, n): f.savefig(O/f"{n}.png", dpi=150); plt.close(f); print(n)
def ygrid(a): a.grid(axis="y", color=GRID, lw=.8); a.set_axisbelow(True)

def causes():
    f = fig(12, 7.4, "No single cause explains the decline. Beliefs about harm fit best.", "How much of the fall each cause could explain. Solid: range of estimates. Pale: how far the margin of error reaches. Causes overlap, so the bars cannot be added up.", "Fall in who drinks: beliefs and cost 2021\u201325, marijuana 2022\u201325 (31% if measured from 2021), population 2019\u201325. Fall in sales: GLP-1s 2021\u201324. Sources and methods: findings files in this repository.")
    a = f.add_axes([.25, .13, .70, f.top-.16]); rows = [("Beliefs about harm", 0, 16, 44, BLUE, "0\u201316%, margin to 44%", "Best fit, not proven"), ("", 0, 41, 46, AQUA, "0\u201341%, margin to 46%", ""), ("Cost", 0, 10, 29, BLUE, "0\u201310%, margin to 29%", "Small"), ("Marijuana use", 0, 12, 12, BLUE, "At most 12%", "Not the main cause"), ("GLP-1 drugs", 1, 12, 20, ORANGE, "1\u201310%, highest case 12%, margin to 20%", "Small so far"), ("Population change", 0, 1, 1, BLUE, "About 1%", "Very small")]
    for i, (n, lo, hi, m, c, t, v) in enumerate(rows):
        a.barh(i, 100, color="#f4f4f4", height=.5); a.barh(i, m-lo, left=lo, color=c, alpha=.28, height=.5); a.barh(i, hi-lo, left=lo, color=c, height=.5); a.text(m+1.5, i, t, va="center", weight="bold"); a.text(99, i, v, va="center", ha="right", color=MUTE); a.text(-2, i, n, va="center", ha="right", size=13.5, weight="bold")
    for i, (n, t) in enumerate([("Marijuana stores opening", "No detectable effect on sales (0.0%, margin \u22122.0 to +2.1)"), ("Socializing, screens, remote\nwork, healthy habits", "Timing or patterns do not fit, so no share was estimated")], 6): a.text(-2, i, n, va="center", ha="right", size=13.5 if i == 6 else 12, weight="bold"); a.text(0, i, t, va="center", color=MUTE)
    a.set(xlim=(0, 100), ylim=(7.6, -.6), yticks=[], xticks=range(0, 101, 20)); a.set_xticklabels([f"{x}%" for x in range(0, 101, 20)]); a.spines["bottom"].set_visible(False)
    for x, c, t in ((.25, BLUE, "Fall in who drinks"), (.44, AQUA, "Fall in drinks per week"), (.66, ORANGE, "Fall in alcohol sales")): f.text(x, f.top-.012, "\u25a0", color=c, size=14, va="center"); f.text(x+.018, f.top-.012, t, size=11.5, va="center")
    save(f, "01_causes")

def decline():
    f = fig(12, 6.2, "Americans are buying less alcohol, and fewer of them drink", "Shaded gap: how far each measure has fallen below its own pre-pandemic trend (dashed).", "Sales: NIAAA, gallons of pure alcohol per adult 21+, changing drink strength, trend 2010\u201319. Drinkers: CDC BRFSS, average of 43 states with data every year, trend 2011\u201319. The size of the gap depends on the trend years chosen. Vertical axes do not start at zero.")
    s = N.ethanol_gal_pc21_total_varabv.dropna().loc[2010:]
    for i, (v, b, t, fmt, lim) in enumerate(((s, (2010, 2019), "Alcohol sold per adult, gallons", "{:.2f}", (2.4, 2.85)), (DR, (2011, 2019), "Adults who drank in the past 30 days", "{:.1f}%", (48.5, 56.5)))):
        a = f.add_axes([.065+.485*i, .19, .42, f.top-.27]); y = np.arange(*b)
        y = np.arange(b[0], b[1]+1); logs = i == 0; g = (np.log if logs else np.asarray)(v[y]); k = np.polyfit(y, g, 1); q = np.arange(b[0], v.index.max()+1); tr = (np.exp if logs else np.asarray)(np.polyval(k, q)); c = (ORANGE, BLUE)[i]
        a.plot(q, tr, "--", color=MUTE, lw=1.5); m = q >= 2021; a.fill_between(q[m], v[q[m]].astype(float), tr[m], where=v[q[m]] < tr[m], interpolate=True, color=c, alpha=.18, lw=0); a.plot(v.index, v, color=c, lw=2.6); e = v.index.max()
        for yy, dy in ((2019, -19 if i == 0 else 9), (2021, 9 if i == 0 else -20), (e, -19)): a.plot(yy, v[yy], "o", color=c, ms=8, mec="white", mew=1.5); a.annotate(f"{fmt.format(v[yy])}", (yy, v[yy]), (0, dy), textcoords="offset points", ha="center", weight="bold")
        a.set_title(t, loc="left", size=13.5, weight="bold", pad=12); a.set(ylim=lim, xlim=(b[0]-.4, 2025.9), xticks=range(2011, 2026, 2)); a.set_yticks(a.get_yticks()[1:-1]); ygrid(a); a.annotate("Old trend", (q[-1], tr[-1]), (0, 7), textcoords="offset points", ha="center", color=MUTE, size=11); print(t, "gap vs trend", round(v[e]-tr[-1], 3), f"{100*(v[e]/tr[-1]-1):.1f}%")
    save(f, "02_decline")

def timing():
    f = fig(13, 9, "Which suspects changed at the right time?", "A cause of the recent fall should have moved between 2021 and 2025 (shaded). Harm beliefs and GLP-1 use did. Socializing fell too early, marijuana use has been flat since 2022, and alcohol got cheaper relative to other things.", "CDC BRFSS (43 states); Gallup, \u201cmoderate drinking is bad for health\u201d; GLP-1: 2021 is this study\u2019s estimate, 2024 KFF, 2025 CDC past-year use, so the points are not one series; NSDUH adults 18+, past month; BLS time diaries, ages 15+, no 2020 figure; BLS consumer prices.")
    soc = pd.read_csv(R/"clean/socializing_minutes.csv").set_index("year")["all"]; mj = pd.read_csv(R/"results/chart_marijuana_use.csv").set_index("YEAR").iloc[:, 0]; g = pd.Series({2018: 28, 2023: 39, 2024: 45, 2025: 53, 2026: 51}); gl = pd.Series({2021: 1.7, 2024: 6., 2025: 9.8}); pr = N.real_alcohol_price_2019eq100.dropna()
    X = [("Adults who drink", DR, "{:.0f}%", (46, 60), "THE FALL TO EXPLAIN", INK), ("Say moderate drinking is harmful", g, "{:.0f}%", (15, 65), "TIMING MOSTLY FITS", BLUE), ("Adults taking a GLP-1 drug", gl, "{:.0f}%", (-1, 13), "TIMING FITS, BUT FEW USERS", BLUE), ("Adults using marijuana", mj, "{:.0f}%", (8, 21), "FLAT SINCE 2022", GRAY), ("Minutes a day socializing", soc[soc.index >= 2011], "{:.0f}", (29, 48), "FELL TOO EARLY", GRAY), ("Alcohol price against all prices", pr[pr.index >= 2011], "{:.0f}", (90, 106), "GOT CHEAPER", GRAY)]
    w, h = .27, (f.top-.29)/2
    for i, (t, v, fmt, lim, tag, c) in enumerate(X):
        a = f.add_axes([.045+.318*(i % 3), .095+(h+.125)*(1-i//3), w, h-.02]); a.axvspan(2021, 2025, color="#f3f3f3", lw=0); a.plot(v.index, v, color=c if c != GRAY else "#8a8a8a", lw=2.8, ls="--" if "GLP" in t else "-", marker="o" if len(v) < 7 else None, ms=7, mec="white", mew=1.2)
        if "GLP" in t: a.plot(2021, 1.7, "o", ms=7, mfc="white", mec=c, mew=2)
        K = [{2011: (6, 6, "left"), 2021: (0, 11, "center"), 2025: (7, -3, "left")}, {2018: (-2, 10, "center"), 2023: (-9, 4, "right"), 2025: (-9, 3, "right")}, {2021: (-10, -4, "right"), 2024: (-10, 0, "right"), 2025: (-10, 0, "right")}, {2021: (-10, -4, "right"), 2025: (9, -4, "left")}, {2011: (-2, -18, "center"), 2021: (-5, -16, "center"), 2025: (7, -4, "left")}, {2011: (0, 9, "left"), 2021: (9, 0, "left"), 2024: (7, -4, "left")}][i]
        for yy, (dx, dy, ha) in K.items(): a.annotate(fmt.format(v[yy]), (yy, v[yy]), (dx, dy), textcoords="offset points", ha=ha, weight="bold", size=11.5)
        a.set(xlim=(2010.3, 2027.6), ylim=lim, yticks=[], xticks=[2011, 2016, 2021, 2025]); a.text(0, 1.16, t, transform=a.transAxes, size=13, weight="bold", va="bottom"); a.text(0, 1.135, tag, transform=a.transAxes, size=9.5, weight="bold", color=c if c != GRAY else MUTE, va="top")
    save(f, "03_timing")

def ages():
    d = pd.read_csv(R/"results/chart_age_year.csv"); t = d.pivot(index="age", columns="year", values="change"); t = t.loc[d.age.drop_duplicates(), 2020:]
    f = fig(11, 9, "The pullback started with the young and spread upward", "Change since 2019 in the share of each age group who drink, in percentage points. Darker blue means a bigger fall. By 2025 it had reached almost everyone under 60.", f"CDC BRFSS person files, 43 states with data every year. Typical margin of error for one square: about {d[d.year == 2025].moe.mean():.0f} points, so read the overall pattern, not single squares. A second survey, NSDUH, points the same way on age since 2021 but is too noisy to confirm it.")
    a = f.add_axes([.12, .09, .85, f.top-.13]); norm = TwoSlopeNorm(0, -9.5, 9.5)
    for i, (n, r) in enumerate(t.iterrows()):
        for j, (y, v) in enumerate(r.items()): a.add_patch(FancyBboxPatch((j+.04, i+.05), .92, .9, boxstyle="round,pad=0,rounding_size=.08", fc=DIV(norm(v)) if y > 2019 else "#f7f7f7", lw=0)); a.text(j+.5, i+.5, "2019\nlevel" if y == 2019 and i == 0 else ("" if y == 2019 else f"{v:+.0f}".replace("-", "\u2212").replace("+0", "0").replace("\u22120", "0")), ha="center", va="center", color="white" if v < -4.2 else INK, size=8.5 if y == 2019 else 12.5, weight="normal" if y == 2019 else "bold")
    a.set(xlim=(0, 6), ylim=(len(t), 0), xticks=np.arange(6)+.5, yticks=np.arange(len(t))+.5); a.set_xticklabels(t.columns, size=12.5); a.set_yticklabels(t.index, size=12.5); a.xaxis.tick_top(); a.spines[:].set_visible(False); a.set_ylabel("Age", size=12.5); save(f, "04_ages")

G = """AK 0 0|ME 0 11|VT 1 10|NH 1 11|WA 2 1|ID 2 2|MT 2 3|ND 2 4|MN 2 5|IL 2 6|WI 1 6|MI 2 7|NY 2 9|RI 2 11|MA 2 10|OR 3 1|NV 3 2|WY 3 3|SD 3 4|IA 3 5|IN 3 6|OH 3 7|PA 3 8|NJ 3 9|CT 3 10|CA 4 1|UT 4 2|CO 4 3|NE 4 4|MO 4 5|KY 4 6|WV 4 7|VA 4 8|MD 4 9|DE 4 10|AZ 5 2|NM 5 3|KS 5 4|AR 5 5|TN 5 6|NC 5 7|SC 5 8|DC 5 9|OK 6 4|LA 6 5|MS 6 6|AL 6 7|GA 6 8|HI 7 0|TX 7 4|FL 7 9"""
TILE = {q.split()[0]: tuple(map(int, q.split()[1:])) for q in G.split("|")}
def tiles(a, v, norm, lab=True):
    for s, (r, c) in TILE.items():
        x = v.get(s, np.nan); no = np.isnan(x); a.add_patch(FancyBboxPatch((c+.04, r+.04), .92, .92, boxstyle="round,pad=0,rounding_size=.1", fc="white" if no else DIV(norm(x)), ec="#cfcfcf" if no else "none", lw=1, ls="--" if no else "-")); k = "#8a8a8a" if no else ("white" if x < -3.45 else INK)
        a.text(c+.5, r+(.36 if lab else .5), s, ha="center", va="center", size=12.5, weight="bold", color=k); lab and a.text(c+.5, r+.69, "no data" if no else (f"{x:+.1f}".replace("-", "\u2212")), ha="center", va="center", size=8 if no else 10.5, color=k)
    a.set(xlim=(0, 12), ylim=(8, 0)); a.set_aspect("equal"); a.axis("off")
def states():
    b = W[[2017, 2018, 2019]].mean(axis=1); v = W[[2023, 2024, 2025]].mean(axis=1)-b; n = (v < 0).sum(); print("states down", n, "of", len(v))
    f = fig(11, 9, f"Fewer people drink in almost every state", f"Change in the share of adults who drink, 2017\u201319 average to 2023\u201325 average, in percentage points. Blue is a fall, red a rise. It fell in {n} of 51 (50 states and D.C.).", "CDC BRFSS state rates (50 states and DC), averaging the years each state reported. Small changes are within the margin of error. Not adjusted for age.")
    a = f.add_axes([.03, .05, .94, f.top-.06]); tiles(a, v.to_dict(), TwoSlopeNorm(0, -7.5, 7.5)); save(f, "05_states")
def gif():
    from PIL import Image
    b = W[[2017, 2018, 2019]].mean(axis=1); fr = []; norm = TwoSlopeNorm(0, -9, 9)
    for y in range(2015, 2026):
        f = fig(8.6, 7.6, f"{y}", "Share of adults who drink, compared with each state\u2019s 2017\u201319 average. Blue: lower. Red: higher.", "CDC BRFSS. Dashed: no data that year. One-year state figures are noisy.")
        a = f.add_axes([.03, .06, .94, f.top-.08]); tiles(a, (W[y]-b).to_dict(), norm, False); f.canvas.draw(); fr.append(Image.fromarray(np.asarray(f.canvas.buffer_rgba())).convert("RGB")); plt.close(f)
    z = Image.new("RGB", (fr[0].width, fr[0].height*len(fr))); [z.paste(q, (0, i*q.height)) for i, q in enumerate(fr)]; pal = z.quantize(255, method=Image.Quantize.FASTOCTREE); fr = [q.quantize(palette=pal, dither=Image.Dither.NONE) for q in fr]; fr[0].save(O/"states_over_time.gif", save_all=True, append_images=fr[1:], duration=[700]*10+[3500], loop=0, optimize=True); print("gif")

def days():
    f = fig(12, 4.9, "People who drink are doing it on fewer days, not drinking less each time", "An average month for an adult who drinks. Each blue circle is a drinking day.", "CDC BRFSS, 44 states, people who drank in the past 30 days. NSDUH shows the same: 8.7 to 7.8 days, 2.6 drinks both years.")
    for i, (y, d, p) in enumerate(((2021, 8.70, 2.43), (2025, 7.72, 2.39))):
        a = f.add_axes([.04+.48*i, .1, .44, f.top-.08])
        for k in range(30):
            r, c = divmod(k, 10); a.add_patch(Circle((c+.5, r+.5), .4, fc="#efefef", lw=0)); z = np.clip(d-k, 0, 1)
            if z > 0: q = Circle((c+.5, r+.5), .4, fc=BLUE, lw=0); a.add_patch(q); q.set_clip_path(Rectangle((c+.1, r), .8*z, 1, transform=a.transData))
        a.set(xlim=(0, 10), ylim=(3.1, -1.55)); a.set_aspect("equal"); a.axis("off"); a.text(.1, -1.05, y, size=17, weight="bold", va="center"); a.text(.1, -.35, f"{d:.1f} drinking days a month, {p:.1f} drinks each time", size=12.5, va="center", color=MUTE)
    save(f, "06_days")

def exposed():
    e = pd.read_csv(R/"results/chart_exposed_groups.csv").set_index(["trait", "exposed"]); q = lambda t, k: tuple(e.loc[(t, k), ["change", "moe"]])
    X = [("If marijuana were replacing alcohol\u2026", "Marijuana users", (-3.3, 2.7), "Non-users", (-5.5, 1.5)), ("If GLP-1 drugs were the main cause\u2026", "People with diabetes\n(47% took a GLP-1 in 2025)", q("dm", 1), "Similar people without (6%)", q("dm", 0)), ("If cost were the main cause\u2026", "Skipped a doctor over cost", q("cost", 1), "Did not", q("cost", 0)), ("If fitness habits were the main cause\u2026", "People who exercise", q("exer", 1), "People who do not", q("exer", 0)), ("If loneliness were the main cause\u2026", "Lonely at least sometimes", (-2.9, 1.5), "Rarely or never lonely", (-3.1, 1.0))]
    f = fig(12, 9, "The people most exposed to each suspect did not cut back more", "Change in the share who drink, in percentage points, with 95% margins. If a suspect were the main cause, the blue dot should sit clearly to the left of the gray one. It never does.", "CDC BRFSS 2021\u201325, adjusted for age (diabetes: also sex and education); loneliness 2023\u201325, 13 states; marijuana: NSDUH 2022\u201325, not adjusted. These comparisons miss causes that affect everyone equally, or that spread through friends.")
    a = f.add_axes([.33, .11, .63, f.top-.14])
    for i, (h, n1, p1, n0, p0) in enumerate(X):
        y = i*3; a.text(-.46, y-.1, h, size=12.5, weight="bold", va="center", clip_on=False, transform=a.get_yaxis_transform())
        for k, (n, p, c) in enumerate(((n1, p1, BLUE), (n0, p0, "#8a8a8a"))): z = y+.72+k*.92; a.plot([p[0]-p[1], p[0]+p[1]], [z, z], color=c, lw=3, alpha=.35); a.plot(p[0], z, "o", color=c, ms=12, mec="white", mew=1.5); a.text(-7.45, z, n, ha="right", va="center", size=11.5 if "\n" not in n else 10.5, color=c if c == BLUE else MUTE, linespacing=1.05); a.annotate(f"{p[0]:+.1f}".replace("-", "\u2212"), (p[0], z), (0, 9), textcoords="offset points", ha="center", weight="bold", size=11.5)
        i and a.plot([-.46, 1], [y-.75]*2, color=GRID, lw=.8, clip_on=False, transform=a.get_yaxis_transform())
    a.axvline(0, color=MUTE, lw=1); a.set(xlim=(-7.3, .9), ylim=(14.4, -.7), yticks=[], xticks=range(-7, 1)); a.set_xticklabels([str(x).replace("-", "\u2212") for x in range(-7, 1)]); a.grid(axis="x", color=GRID, lw=.8); a.set_axisbelow(True); save(f, "07_exposed_groups")

def beliefs():
    f = fig(12.5, 6.4, "The best lead has a hole in it", "Belief that moderate drinking is harmful rose as drinking fell. But people who hold that belief are about as likely to drink as everyone else.", "Gallup polls: 2018, 2023\u20132026 (left); 2025 (right). Lines join the polls shown. Beliefs could still work through friends and social norms, which this comparison cannot see.")
    a = f.add_axes([.05, .15, .53, f.top-.22]); y = [2018, 2023, 2024, 2025, 2026]
    for v, c, n, dy in (([63, 62, 58, 54, 54], ORANGE, "Drink alcohol", 10), ([28, 39, 45, 53, 51], BLUE, "Say moderate drinking\nis bad for health", -20)):
        a.plot(y, v, color=c, lw=3, marker="o", ms=9, mec="white", mew=1.5); [a.annotate(f"{q}%", (x, q), (0, dy), textcoords="offset points", ha="center", weight="bold") for x, q in zip(y, v)]; a.text(2018.6 if c == ORANGE else 2018.0, v[0]+(4 if c == ORANGE else 8.5), n, color=INK, size=12, va="center", weight="bold")
    a.set(ylim=(15, 76), xlim=(2017.6, 2026.4), yticks=[], xticks=y); a.set_title("Over time, the lines meet", loc="left", size=13.5, weight="bold", pad=10)
    b = f.add_axes([.66, .15, .31, f.top-.22]); b.bar([0, 1], [55, 54], width=.6, color=[BLUE, GRAY]); [b.text(i, v+1.5, f"{v}%", ha="center", weight="bold", size=15) for i, v in enumerate((55, 54))]; b.set(ylim=(0, 76), yticks=[], xticks=[0, 1], xlim=(-.5, 1.5)); b.set_xticklabels(["Say it is\nbad for health", "Everyone\nelse"], size=11.5); b.set_title("Person by person, no gap (share who drink)", loc="left", size=13.5, weight="bold", pad=10); save(f, "08_beliefs")

def stores():
    d = pd.read_csv(R/"results/synth_states.csv"); d = d[d.state != "CA"].sort_values("effect").reset_index(drop=True); s = pd.read_csv(R/"results/synth_no_california.csv").iloc[0]
    f = fig(12, 6.6, "Marijuana stores opened in 19 states. Alcohol sales did not clearly change.", "Alcohol sales after stores opened, compared with a blend of similar states that had none. Only Maryland stands out from chance, and with 19 states one would be expected to.", "NIAAA sales per adult 21+ (fixed drink strength), synthetic control with 28 comparison states. California is left out because its sales data changed source the year its stores opened. Smaller effects of 2\u20133% cannot be ruled out.")
    a = f.add_axes([.06, .16, .9, f.top-.25]); a.axvspan(s.lo, s.hi, color=BLUE, alpha=.13, lw=0); a.axvline(0, color=MUTE, lw=1); a.axvline(s.att, color=BLUE, lw=2.5); assert (d.p > .05).sum() >= 18, d[d.p <= .05]
    used = []
    for _, r in d.iterrows():
        k = next(k for k in (0, 1, -1, 2, -2, 3, -3) if all(abs(r.effect-x) > .62 or j != k for x, j in used)); used.append((r.effect, k)); a.plot(r.effect, k, "o", ms=25, color="white", mec=INK, mew=1.4); a.text(r.effect, k, r.state, ha="center", va="center", size=10.5, weight="bold")
    a.text(s.att, 2.45, f"Average {s.att:+.1f}%".replace("-", "\u2212")+f"  (95% range {s.lo:+.1f} to {s.hi:+.1f})".replace("-", "\u2212"), ha="center", weight="bold", color="#1b64be"); a.set(ylim=(-1.9, 2.2), xlim=(-11, 11), yticks=[], xticks=range(-10, 11, 5)); a.set_xticklabels(["\u221210%", "\u22125%", "No effect", "+5%", "+10%"]); print(d[["state", "effect", "p"]].round(2).T.to_string()); save(f, "09_marijuana_stores")

if __name__ == "__main__":
    A = [causes, decline, timing, ages, states, gif, days, exposed, beliefs, stores]
    for q in A:
        if len(sys.argv) == 1 or q.__name__ in sys.argv[1:]: q()
