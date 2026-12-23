import sys,zipfile,re
H=[]
for p in sys.argv[1:]:
    z=zipfile.ZipFile(p); h=z.open(z.namelist()[0]).readline().decode("utf-8-sig").rstrip("\r\n").split("\t"); H.append(set(h))
    print(p[-40:],len(h)); print([c for c in h if re.search(r"^(ALC(MON|YR|EVER|FLAG|REC|DAYS|YRTOT|YDAYS)|MRJ(MON|YR|FLAG|REC|MDAYS)|MJ(REC|EVER|DAY30A)|ALDAYS|BNG|HVY|AGE|CATAG|IRSEX|NEWRACE|EDU|IREDU|EDUHIGH|ANALWT|VEST|VEREP|FILEDATE|QUESTID|YEAR|SURVYR|IRALC|IRMJ|IRMAR|INCOME|POVERTY|COUTYP|IRCBD|CBD|MM|GLP|MMJ|HEMP|DELTA|DN?ALC|INTV|MODE|IRPINC|IRALCFY|IRALCFM|IRALCBNG)",c)][:140])
print("only 2025:",sorted(H[0]-H[1])[:200])
