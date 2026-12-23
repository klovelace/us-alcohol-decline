import sys,zipfile,pandas as pd,glob
R=sys.argv[1]
for p,need,t in ((glob.glob(R+'/raw/nsduh/puf2124/*.zip')[0],['YEAR','QUESTID2','BMI2','DIABETEVR'],'2124'),(glob.glob(R+'/raw/nsduh/puf25/*.zip')[0],['QUESTID2','BMICALC2','DIABETEVR2'],'25')):
    z=zipfile.ZipFile(p); n=z.namelist()[0]
    d=pd.concat(pd.read_csv(z.open(n),sep='\t',usecols=lambda c:c.lstrip('\ufeff') in need,chunksize=20000,low_memory=False,encoding='utf-8-sig'),ignore_index=True)
    d.columns=[c.replace('BMICALC2','bmi').replace('BMI2','bmi').replace('DIABETEVR2','diab').replace('DIABETEVR','diab') for c in d.columns]
    if 'YEAR' not in d: d['YEAR']=2025
    d.to_parquet(R+f'/clean/nsduh_bmi_{t}.parquet'); print(t,d.shape); print(d.bmi.describe()); print(pd.to_numeric(d.bmi,errors='coerce').isna().groupby(d.YEAR).mean()); print(pd.crosstab(d.YEAR,d.diab))
