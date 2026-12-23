"""Local coverage of the advisory by state, and how reliably it is measured. Needs raw/advisory/news_post.parquet (advisory_news.py). No drinking data used."""
import re, sys, numpy as np, pandas as pd
from advisory_lib import R, FIPS, cells
d = pd.read_parquet(R/"raw/advisory/news_post.parquet"); t = d.title.fillna("")
drink = r"\b(?:alcohol\w*|drink(?:s|ing|ers?)?|booze|wine|beer|liquor)\b"
d["adv"] = t.str.contains(drink, case=False) & t.str.contains(r"cancer|surgeon general|warning label", case=False)
d["theme"] = d.th_sg & d.th_alc
d["flu"] = t.str.contains(r"\bflu\b|influenza|h5n1|norovirus|measles|hmpv", case=False)
d["fips"] = d.state.map(FIPS); keep = set(cells.state)
g = d.groupby("fips").agg(articles=("url", "size"), outlets=("domain", "nunique"), adv=("adv", "sum"), theme=("theme", "sum"), flu=("flu", "sum"))
g["outlets_with_story"] = d[d.adv].groupby("fips").domain.nunique(); g = g.fillna(0)
for a in ("adv", "theme", "flu"): g[a+"_rate"] = 1000*g[a]/g.articles
g["share_outlets"] = 100*g.outlets_with_story/g.outlets
u = g[(g.outlets >= 3) & (g.articles >= 200) & g.index.isin(keep)]
print("all local outlets", d.domain.nunique(), "articles", len(d), "| advisory stories", int(d.adv.sum()), "theme", int(d.theme.sum()), "both", int((d.adv & d.theme).sum()), "flu", int(d.flu.sum()))
print("states used", len(u), "dropped", sorted(keep-set(u.index))); print(u[["articles", "outlets", "adv", "adv_rate", "theme_rate", "flu_rate", "share_outlets"]].describe().round(2))
print("by day", d[d.adv].groupby("day").size().to_dict()); print(u.adv_rate.sort_values().round(2).pipe(lambda s: (s.head(6).to_dict(), s.tail(6).to_dict())))
o = d[d.fips.isin(u.index)].groupby(["fips", "domain"]).agg(a=("adv", "sum"), n=("url", "size")).reset_index(); rng = np.random.default_rng(1); r = []
for _ in range(500):
    o["h"] = (o.assign(z=rng.random(len(o))).groupby("fips").z.rank() % 2).astype(int); p = o.groupby(["fips", "h"])[["a", "n"]].sum(); q = (p.a/p.n).unstack().dropna(); c = np.corrcoef(q[0], q[1])[0, 1]; r.append(2*c/(1+c))
print("split-half reliability: median", round(np.median(r), 2), "middle 90%", np.percentile(r, [5, 95]).round(2))
for c in ("adv_rate", "theme_rate", "flu_rate", "share_outlets"): u = u.assign(**{"z_"+c: (u[c]-u[c].mean())/u[c].std()})
u = u.assign(z_rank=lambda q: (q.adv_rate.rank()-q.adv_rate.rank().mean())/q.adv_rate.rank().std()); print(u.filter(like="z_").corr().round(2)); u.to_csv(R/"results/advisory_exposure.csv")
s = d[d.adv].groupby("domain").size().sort_values(ascending=False); print("top outlets", s.head(8).to_dict()); d[d.adv | d.theme].sample(min(150, int((d.adv | d.theme).sum())), random_state=1)[["domain", "state", "adv", "theme", "title"]].to_csv(R/"results/advisory_story_sample.csv", index=False)
