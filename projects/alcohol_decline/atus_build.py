"""ATUS 2003-2025 -> one row per respondent-day with social minutes. Work (tier 05) is excluded from who/where measures because 'who with' was not asked at work before 2010."""
import sys, zipfile
from pathlib import Path
import numpy as np, pandas as pd
R = Path(__file__).resolve().parents[2] / "data/alcohol_decline"
def rd(s, f, cols): return pd.read_csv(zipfile.ZipFile(R / f"raw/atus/{s}/atus{s}-0325.zip").open(f), usecols=cols)
if sys.argv[1] == "sum":
    c = zipfile.ZipFile(R / "raw/atus/sum/atussum-0325.zip").open("atussum_0325.dat").readline().decode().strip().split(","); S = [x for x in c if x.startswith(("t1201", "t1202", "t1101", "t0501"))]
    d = rd("sum", "atussum_0325.dat", ["TUCASEID", "TEAGE", "TESEX", "TUDIARYDAY", "TUFNWGTP", "TU20FWGT", "TUYEAR", "PEEDUCA"] + S)
    d["socializing"] = d.t120101; d["parties"] = d[[x for x in S if x.startswith("t1202")]].sum(axis=1); d["eat_drink"] = d[[x for x in S if x.startswith("t1101")]].sum(axis=1); d.drop(columns=S).to_parquet(R / "raw/atus/sum.parquet"); print("sum", len(d), d.TUYEAR.value_counts().sort_index().to_dict())
else:
    a = rd("act", "atusact_0325.dat", ["TUCASEID", "TUACTIVITY_N", "TUACTDUR24", "TRTIER1P", "TEWHERE", "TUSTARTTIM"]); w = rd("who", "atuswho_0325.dat", ["TUCASEID", "TUACTIVITY_N", "TUWHO_CODE"]); w["fr"] = w.TUWHO_CODE == 54; w["al"] = w.TUWHO_CODE.isin([18, 19]); w["cow"] = w.TUWHO_CODE.isin([55, 59, 60, 61, 62])
    w = w.groupby(["TUCASEID", "TUACTIVITY_N"])[["fr", "al", "cow"]].max().reset_index(); a = a.merge(w, how="left", on=["TUCASEID", "TUACTIVITY_N"]); a[["fr", "al", "cow"]] = a[["fr", "al", "cow"]].fillna(False).astype(bool)
    h = a.TUSTARTTIM.str[:2].astype(int); a["night"] = (h >= 19) | (h < 4); nw = a.TRTIER1P != 5; bar = (a.TEWHERE == 4) & nw; M = a.TUACTDUR24
    for n, k in {"friends": a.fr & nw, "friends_night": a.fr & nw & a.night, "bar_rest": bar, "bar_rest_night": bar & a.night, "bar_rest_friends": bar & a.fr, "others_home": (a.TEWHERE == 3) & nw, "alone": a.al & nw}.items(): a[n] = M.where(k, 0)
    o = a.groupby("TUCASEID")[["TUACTDUR24", "friends", "friends_night", "bar_rest", "bar_rest_night", "bar_rest_friends", "others_home", "alone"]].sum(); print("act", len(o), "days summing to 1440:", round((o.TUACTDUR24 == 1440).mean(), 4)); o.reset_index().to_parquet(R / "raw/atus/act.parquet")
