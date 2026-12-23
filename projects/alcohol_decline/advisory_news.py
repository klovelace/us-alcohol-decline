"""Collect local news coverage of the 3 Jan 2025 Surgeon General advisory on alcohol and cancer.

Source: GDELT 2.0 Global Knowledge Graph 15-minute files (every online article GDELT saw).
Outlets: Local News Dataset 2018 (github.com/yinleon/LocalNewsDataset), domain -> state;
  save data/local_news_dataset_2018_for_domain_analysis.csv as raw/advisory/outlets/local_news_2018.csv.
Files are read in memory and not kept; only rows for local outlets are saved.
Usage: advisory_news.py START END STEP OUT   (YYYYMMDD, inclusive; STEP=1 every file, 4 = one in four)
"""
import sys, io, re, html, zipfile, urllib.request, datetime as dt
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import pandas as pd

ROOT = (Path(__file__).resolve().parents[2]/'data/alcohol_decline/raw/advisory').as_posix() + '/'
BAD = re.compile(r'^(facebook|twitter|google|wordpress|blogspot|iheart|patch|yahoo|tunein)\.')

def outlets():
    d = pd.read_csv(ROOT + 'outlets/local_news_2018.csv', dtype=str)
    d['domain'] = d.domain.str.lower().str.replace(r'^www\.', '', regex=True).str.strip()
    d = d[d.state.str.fullmatch(r'[A-Z]{2}', na=False) & d.domain.notna()]
    d = d[~d.medium.str.contains('College|Magazine', na=False) & ~d.domain.str.contains(BAD)]
    g = d.groupby('domain').agg(n=('state', 'nunique'), state=('state', 'first'), medium=('medium', 'first'))
    return g[g.n == 1].drop(columns='n')      # shared company sites cannot be placed in one state

OUT = outlets()
TITLE = re.compile(r'<PAGE_TITLE>(.*?)</PAGE_TITLE>')

def one(ts):
    url = f'https://data.gdeltproject.org/gdeltv2/{ts}.gkg.csv.zip'
    for k in range(3):
        try:
            raw = urllib.request.urlopen(url, timeout=60).read(); break
        except Exception as e:
            err = str(e)
            if '404' in err: return ts, None, []
    else:
        return ts, None, []
    z = zipfile.ZipFile(io.BytesIO(raw)); rows = []
    for l in io.TextIOWrapper(z.open(z.namelist()[0]), 'utf8', errors='replace', newline='\n'):
        f = l.rstrip('\n').split('\t')
        if len(f) < 27 or f[3].lower() not in OUT.index: continue
        m = TITLE.search(f[26]); th = f[7]
        rows.append((ts[:8], f[3].lower(), f[4], html.unescape(m.group(1)) if m else '',
                     'SURGEON_GENERAL' in th, 'ALCOHOL' in th, 'CANCER' in th,
                     'HEALTH' in th or 'MEDICAL' in th or 'TAX_DISEASE' in th))
    return ts, len(raw), rows

if __name__ == '__main__':
    a, b, step, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
    t = dt.datetime.strptime(a, '%Y%m%d'); end = dt.datetime.strptime(b, '%Y%m%d') + dt.timedelta(days=1)
    L = []
    while t < end: L.append(t.strftime('%Y%m%d%H%M%S')); t += dt.timedelta(minutes=15)
    L = L[::step]; rows, miss, size = [], [], 0
    with ThreadPoolExecutor(6) as ex:
        for i, (ts, n, r) in enumerate(ex.map(one, L)):
            if n is None: miss.append(ts)
            else: size += n; rows += r
            if i % 100 == 0: print(i, len(L), len(rows), flush=True)
    d = pd.DataFrame(rows, columns='day domain url title th_sg th_alc th_cancer th_health'.split()).drop_duplicates(['domain', 'url'])
    d = d.join(OUT, on='domain'); d.to_parquet(ROOT + out)
    print('files', len(L), 'missing', len(miss), miss[:10], 'GB', round(size/1e9, 2), 'articles', len(d), 'outlets', d.domain.nunique(), 'states', d.state.nunique())
