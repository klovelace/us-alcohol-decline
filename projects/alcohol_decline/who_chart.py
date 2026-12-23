from pathlib import Path
import pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
O = Path(__file__).resolve().parents[2] / "data/alcohol_decline/results"; T = pd.read_csv(O / "who_drinks_less.csv").set_index("group")
S = {"Age": ["18-24","25-34","35-44","45-54","55-64","65+"], "Sex": ["Male","Female"], "Household income*": ["Less than $15,000","$15,000-$24,999","$25,000-$34,999","$35,000-$49,999","$50,000-$99,999","$100,000-$199,999","$200,000+"],
     "Education": ["Less than H.S.","H.S. or G.E.D.","Some post-H.S.","College graduate"], "Race and ethnicity": ["White, non-Hispanic","Black, non-Hispanic","Hispanic","Asian, non-Hispanic"]}
plt.rcParams.update({"font.family": "Segoe UI", "text.color": "#191919"}); f, ax = plt.subplots(figsize=(9, 9.4), dpi=150); y = 0; tk = []; lb = []
for h, gs in S.items():
    ax.text(-13.6, y, h, weight="semibold", fontsize=11, va="center"); y += 1
    for g in gs:
        r = T.loc[g]; ax.plot([r.lo21_25, r.hi21_25], [y, y], color="#9dc8f7", lw=5, solid_capstyle="round"); ax.plot(r.d21_25, y, "o", color="#257de0", ms=9, mec="white", mew=1.5)
        ax.text(-13.6, y, "   " + g.replace("Less than $15,000", "Under $15,000").replace("$", r"\$").replace("-", "–").replace("non–Hispanic", "non-Hispanic"), va="center", fontsize=10, color="#666666"); ax.text(3.1, y, f"{r.d21_25:+.1f}".replace("-", "−"), va="center", ha="right", fontsize=10); y += 1
    y += .5
v = T.loc["Overall"].d21_25; ax.axvline(0, color="#666666", lw=1); ax.plot([v, v], [-.6, y], color="#666666", lw=1, ls=(0, (4, 3)), zorder=1); ax.text(v, -1.0, f"All adults {v:.1f}".replace("-", "−"), ha="center", fontsize=9.5, color="#666666")
ax.set_ylim(y, -1.6); ax.set_xlim(-13.6, 3.2); ax.set_xticks([-8, -6, -4, -2, 0, 2]); ax.set_xticklabels(["−8", "−6", "−4", "−2", "0", "+2"]); ax.set_yticks([]); ax.tick_params(colors="#666666", length=0); ax.grid(axis="x", color="#ececec"); ax.set_axisbelow(True)
for s in ax.spines.values(): s.set_visible(False)
f.suptitle("Adults under 45 account for most of the drop in drinking", x=.03, ha="left", weight="semibold", fontsize=14)
ax.set_title("Change in % who had a drink in the past 30 days, 2021 to 2025 (percentage points)", loc="left", fontsize=10.5, color="#666666", pad=8)
f.text(.03, .012, "CDC BRFSS, up to 47 states with both years (no FL, CA, MS, NV). Bars are 95% intervals.\n*Brackets are not fixed groups. People moving into higher brackets likely exaggerates these drops.", fontsize=9, color="#666666")
f.tight_layout(rect=(.01, .05, 1, .985)); f.savefig(O / "who_drinks_less.png")
