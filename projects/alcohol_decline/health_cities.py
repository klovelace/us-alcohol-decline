"""City check with CDC PLACES (modelled from BRFSS): are the 'fit' cities light drinkers? 100 largest cities, 2022-release-era vs latest."""
import json, urllib.request, urllib.parse
from pathlib import Path
import pandas as pd
R = Path(__file__).resolve().parents[2] / "data/alcohol_decline"
def get(i):
    q = urllib.parse.urlencode({"$select": "placename,locationname,stateabbr,totalpopulation,binge_adjprev,lpa_adjprev,obesity_adjprev,csmoking_adjprev,sleep_adjprev", "$limit": 50000})
    if i != "vgc8-iyc4": q = q.replace("placename%2Clocationname", "placename")
    x = pd.DataFrame(json.load(urllib.request.urlopen(f"https://data.cdc.gov/resource/{i}.json?{q}", timeout=60)))
    for c in x.columns[-6:]: x[c] = pd.to_numeric(x[c], errors="coerce")
    return x
x = get("vgc8-iyc4").dropna(subset=["binge_adjprev"]).nlargest(100, "totalpopulation").copy(); z = lambda s: (s - s.mean()) / s.std()
x["health"] = -(z(x.lpa_adjprev) + z(x.obesity_adjprev) + z(x.csmoking_adjprev) + z(x.sleep_adjprev)) / 4; x["health_rank"] = x.health.rank(ascending=False); x["binge_rank_high"] = x.binge_adjprev.rank(ascending=False); x.to_csv(R / "clean/city_health_places.csv", index=False)
print("100 largest cities: correlation of health score with binge drinking", round(x.health.corr(x.binge_adjprev), 2)); print(x[x.locationname.isin(["Washington", "Denver", "Arlington", "Minneapolis", "Seattle"])][["locationname", "stateabbr", "health_rank", "binge_adjprev", "binge_rank_high"]].to_string()); print("median binge", x.binge_adjprev.median())
