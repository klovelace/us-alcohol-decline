import pandas as pd,numpy as np
d='../../data/alcohol_decline/clean/'
f={y:pd.read_parquet(d+f'brfss_person_{y}.parquet',columns=['state_fips','wt','drnkany','drnkwk','avedrnk','alcday','ageg']) for y in (2019,2021,2022,2023,2024,2025)}
st=set.intersection(*[set(x.state_fips) for x in f.values()])
print(f[2025].alcday.describe().to_dict(),f[2025].alcday.value_counts().head(6).to_dict(),f[2025].avedrnk.value_counts().head(8).to_dict())
for y,x in f.items():
    x=x[x.state_fips.isin(st)]; k=x[x.drnkany==1].copy(); a=k.alcday
    days=np.where(a.between(101,107),(a-100)*30/7,np.where(a.between(201,230),a-200,np.where(a<=30,a,np.nan))); per=k.avedrnk.where(k.avedrnk<=76).clip(upper=20)
    w=lambda v:round(float(np.nansum(v*k.wt)/np.sum(k.wt[~np.isnan(np.asarray(v,float))])),2)
    print(y,'days/mo among drinkers',w(days),'drinks per day',w(per))
n=pd.read_csv(d+'national_year.csv').set_index('year')
for b in ('beer','wine','spirits'): r=(n[f'ethanol_gal_pc21_{b}_varabv']/n[f'ethanol_gal_pc21_{b}']).dropna(); print(b,'strength ratio',r.loc[2016:].round(3).to_dict())
