import sys,zipfile,csv,io,re
for p in sys.argv[1:]:
    z=zipfile.ZipFile(p); n=[i for i in z.namelist() if i.lower().endswith(".csv") and "adult" in i.lower()][0]
    h=next(csv.reader(io.TextIOWrapper(z.open(n),"utf-8-sig"))); print(p[-14:],len(h),[c for c in h if re.search(r"DRK|ALC|DRINK|CANN|MARI|WTFA|INTV|AGEP|^SEX|HISP|PSTRAT|PPSU|GLP|DIBINJ|WTLOS",c.upper())])
