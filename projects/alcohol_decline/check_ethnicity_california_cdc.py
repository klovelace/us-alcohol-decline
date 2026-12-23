import pandas as pd,numpy as np
from concurrent.futures import ThreadPoolExecutor
d='../../data/alcohol_decline/clean/'
f={y:pd.read_parquet(d+f'brfss_person_{y}.parquet',columns=['state_fips','wt','race','sex','ageg','drnkany','drnkwk','avedrnk','alcday','smoke']) for y in range(2019,2026)}
print({y:sorted(set(range(1,57))-{3,7,14,43,52}-set(x.state_fips.astype(int))) for y,x in f.items()})
st=set.intersection(*[set(x.state_fips) for x in f.values()]); print(len(st))
print(f[2024].race.value_counts().to_dict(), f[2024].drnkany.value_counts(dropna=False).to_dict(), f[2024].smoke.value_counts(dropna=False).to_dict())
def m(x,q,c):
    q=q&x[c].notna(); w=x.wt[q]; mu=(w*x.loc[q,c]).sum()/w.sum(); u=w*(x.loc[q,c]-mu)/w.sum(); return mu,np.sqrt((u**2).sum())
for x in f.values(): x['any']=x.drnkany.map({1:1.,2:0.,0:0.}) if x.drnkany.max()>1 or True else x.drnkany
for n,sel in (('all',lambda x:x.wt>0),)+tuple((f'race{k}',(lambda k:lambda x:x.race==k)(k)) for k in sorted(f[2024].race.dropna().unique())):
    r={y:m(x[x.state_fips.isin(st)],sel(x[x.state_fips.isin(st)]),'any') for y,x in f.items()}
    print(n,{y:round(100*a,1) for y,(a,b) in r.items()},'24-25 %.1f +/-%.1f'%(100*(r[2025][0]-r[2024][0]),196*np.hypot(r[2025][1],r[2024][1])),'21-25 %.1f +/-%.1f'%(100*(r[2025][0]-r[2021][0]),196*np.hypot(r[2025][1],r[2021][1])))
# with/without California to 2024
for y in (2019,2021,2024):
    x=f[y]; print(y,'all states pop-weighted %.1f'%(100*m(x,x.wt>0,'any')[0]),'CA %.1f'%(100*m(x,x.state_fips==6,'any')[0]),'no CA %.1f'%(100*m(x,x.state_fips!=6,'any')[0]))
