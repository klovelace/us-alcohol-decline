"""Survey drinking 2011-2025 against its own 2011-2019 trend: was there a pandemic bump in people's reports? Average of states with every year."""
from pathlib import Path
import numpy as np, pandas as pd
R = Path(__file__).resolve().parents[2]/"data/alcohol_decline"; g = pd.read_csv(R/"clean/brfss_state_year_group.csv"); g = g[g.group_type.isin(["Overall", "Age Group"])]
for me in ("drank30", "binge", "heavy"):
    for gr in ["Overall", "18-24", "25-34", "35-44", "45-54", "55-64", "65+"]:
        v = g[(g.measure == me) & ((g.group == gr) | ((gr == "Overall") & (g.group_type == "Overall")))].pivot(index="state", columns="year", values="pct").dropna(); 
        if v.empty: continue
        b = np.polyfit(range(2011, 2020), v.loc[:, 2011:2019].T.to_numpy(), 1); gap = {y: v[y]-(b[0]*y+b[1]) for y in (2021, 2024, 2025)}
        if gr == "Overall" or me == "drank30": print(me, gr, f"n={len(v)}", "level", v.mean().round(1).loc[[2011, 2015, 2019, 2021, 2023, 2024, 2025]].to_dict() if gr == "Overall" else "", f"slope {b[0].mean():+.2f}/yr; gap from trend", {y: f"{x.mean():+.1f}+/-{1.96*x.std()/len(x)**.5:.1f}" for y, x in gap.items()})
