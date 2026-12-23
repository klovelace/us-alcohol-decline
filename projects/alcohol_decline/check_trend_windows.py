import pandas as pd,numpy as np
d='../../data/alcohol_decline/clean/'
p=pd.read_csv(d+'state_year_panel.csv')
b=p[p.year.between(2011,2025)].pivot(index='state',columns='year',values='brfss_drank30_pct')
print('missing 2025:',list(b.index[b[2025].isna()]),'missing any:',list(b.index[b.isna().any(axis=1)]))
pop=p[p.year==2021].set_index('state').population
ok=b.dropna()
for nm,w in (('equal',pd.Series(1.,ok.index)),('pop-weighted',pop.reindex(ok.index))):
    s=(ok.mul(w,axis=0)).sum()/w.sum(); print(nm,s.round(2).to_dict())
    for a in (2011,2012,2013,2014,2015,2016):
        yrs=np.arange(a,2020); c=np.polyfit(yrs,s[yrs],1); print('  survey trend from',a,'gap 2021,24,25:',[round(s[y]-np.polyval(c,y),2) for y in (2021,2024,2025)],'slope',round(c[0],2), 'flat2019 gap',round(s[2025]-s[2019],2))
n=pd.read_csv(d+'national_year.csv').set_index('year')
for v in ('ethanol_gal_pc21_total','ethanol_gal_pc21_total_varabv'):
    s=np.log(n[v].dropna())*100; print(v)
    for a in (2003,2005,2008,2010,2012,2013,2014,2015):
        for e in (2019,):
            yrs=np.arange(a,e+1)
            try: c=np.polyfit(yrs,s[yrs],1)
            except Exception as x: continue
            print('  from',a,'slope',round(c[0],2),'2024 gap %',round(s[2024]-np.polyval(c,2024),1),'2021 gap',round(s[2021]-np.polyval(c,2021),1))
print(n[['ethanol_gal_pc21_total','ethanol_gal_pc21_total_varabv']].dropna().round(3).tail(22).T.to_string())
