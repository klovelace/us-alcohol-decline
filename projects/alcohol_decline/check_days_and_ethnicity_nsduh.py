import sys,numpy as np,pandas as pd
sys.argv=['x','none']
src=open('nsduh_tests.py').read().split('if sys.argv[1] == "age"')[0].replace('Path(__file__).resolve().parents[2]','Path("../..").resolve()')
exec(src)
yrs=range(2021,2026)
def row(n,q,c,s=1):
    r=[lin([(1,q&Y(y),c)]) for y in yrs]; print(f"{n:34}",[f"{s*e:.2f}({1.96*s*x:.2f})" for e,x in r])
D['perday']=np.where((D.ALCMON==1)&(D.ALCUS30D<=60),D.ALCUS30D.clip(upper=20),np.nan); D['dd']=np.where(D.ALCMON==1,D.days,np.nan)
print('DRINKERS'); row('drinks per drinking day',ad,'perday'); row('drinking days/mo',ad,'dd')
D['miss']=np.where(D.ALCMON==1,(~(D.ALCUS30D<=60))*1.,np.nan); row('missing amount share',ad,'miss',100)
for v in (1,2,3): D['p%d'%v]=np.where(D.perday.notna(),(D.perday==v)*1.,np.nan); row('usual = %d'%v,ad,'p%d'%v,100)
# race
print(D.NEWRACE2.value_counts().sort_index().to_dict())
for k,n in ((1,'white'),(2,'black'),(7,'hispanic'),(5,'asian')):
    q=ad&(D.NEWRACE2==k); row('drank '+n,q,'ALCMON',100); print('   24-25',ch(q,'ALCMON',2024),'21-25',ch(q,'ALCMON',2021))
nh=ad&(D.NEWRACE2!=7); print('non-hisp 24-25',ch(nh,'ALCMON',2024),'21-25',ch(nh,'ALCMON',2021))
print('hisp share', [round(100*D.w[ad&Y(y)&(D.NEWRACE2==7)].sum()/D.w[ad&Y(y)].sum(),1) for y in yrs])
for c in ['HPALCAMT','HPALCFRQ','HPALCPRB','HPALCCUT','HPALCTX','HPALCNOT','RSKYFQDGR','RSKYFQTES','RSKBNGDLY','RSKBNGWK']:
    for z in (c,c+'2'):
        if z in D: print(z,{y:D.loc[Y(y),z].value_counts().head(8).to_dict() for y in (2021,2024,2025)})
