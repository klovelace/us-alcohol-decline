"""NSDUH public-use files -> clean/nsduh_{25,2124}.parquet. Usage: load_nsduh.py ZIP TAG OUTDIR"""
import sys, zipfile, re, pandas as pd
z = zipfile.ZipFile(sys.argv[1]); n = z.namelist()[0]; h = z.open(n).readline().decode("utf-8-sig").rstrip("\r\n").split("\t")
W = re.compile(r"^(YEAR|QUESTID2|VESTR_C|VEREP|AGE3|CATAG7|CATAG6|CATAG3|IRSEX|NEWRACE2|EDUHIGHCAT|INCOME|COUTYP\d|IRMARIT|ANALWT2.*|ALCMON|ALCYR|ALCFLAG|BNGDRKMON|HVYDRKMON|IRALCFM|ALCUS30D|MRJMON|MRJYR|MRJFLAG|IRMJFM|MRJMDAYS|CBDHMPYR|CBDHMPMON|CBDHMPFLAG|HPALC.*|DRV.*|RSK.*(ALC|BNG|DRK|5).*|RSKYF.*|.*GLP.*|IRALCRC)$")
u = [c for c in h if W.match(c)]; s = {c for c in u}
d = pd.concat(pd.read_csv(z.open(n), sep="\t", usecols=u, chunksize=20000, low_memory=False, encoding="utf-8-sig"), ignore_index=True)
if "YEAR" not in d: d["YEAR"] = 2025
d.to_parquet(f"{sys.argv[3]}/nsduh_{sys.argv[2]}.parquet"); print(sys.argv[2], d.shape, u); print(d.groupby("YEAR")[[c for c in u if c.startswith("ANALWT")]].sum().div(1e6).round(1).to_string())
