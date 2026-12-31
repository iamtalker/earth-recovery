"""물환경 수질측정망(공공데이터포털 15111319)의 하천 지점을 시군구로 나누어 data/rivers.json에 적는다.

    python build_river.py net.raw adm.geojson
net.raw는 내려받은 묶음 파일, adm.geojson은 vuski/admdongkor의 행정동 경계다. numpy, pandas, shapely가 필요하다.
"""
import io
import json
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from build_region import place

HERE = Path(__file__).parent
# 환경정책기본법 시행령 별표 1의 하천 생활환경 기준(2026-10-08 시행본에서 확인). 매우 좋음, 좋음, 약간 좋음, 보통, 약간 나쁨, 나쁨의 위 끝이고 넘으면 매우 나쁨
CUTS = {'BOD': [1, 2, 3, 5, 8, 10], 'TOC': [2, 3, 4, 5, 6, 8], 'TP': [.02, .04, .1, .2, .3, .5]}
MONTHS = 9  # 한 해에 아홉 달은 재야 평균을 낸다


def grade(item, v):
    """0 매우 좋음 ~ 6 매우 나쁨. 기준과 같은 자릿수로 반올림해 견준다"""
    return int(np.searchsorted(CUTS[item], round(v, 3 if item == 'TP' else 1)))


def yearly(raw):
    rows = []
    with zipfile.ZipFile(raw) as z:
        for y in (n for n in z.namelist() if n.endswith('.zip')):
            with zipfile.ZipFile(io.BytesIO(z.read(y))) as inner:
                for f in (n for n in inner.namelist() if n.endswith('.geojson')):
                    year = int(re.search(r'(\d{4})_\d\d\.geojson$', f)[1])
                    for p in (x['properties'] for x in json.loads(inner.read(f).decode('utf-8-sig'))['features']):
                        if p['TYPE'] != '호소':
                            rows.append((p['PTNO'], year, p['ITEMBOD'], p['ITEMTOC'], p['ITEMTP'], p['PTNM'], p['Y'], p['X']))
    d = pd.DataFrame(rows, columns=['no', 'year', 'BOD', 'TOC', 'TP', 'name', 'lat', 'lon'])
    out = {}
    for k in CUTS:
        g = d[d[k] > 0].groupby(['no', 'year'])[k].agg(['mean', 'size'])  # 0은 재지 않은 것
        out[k] = g[g['size'] >= MONTHS]['mean'].unstack()
    return out, d[d.year == 2025].groupby('no').agg(name=('name', 'last'), lat=('lat', 'last'), lon=('lon', 'last'))


def persistence(mean, item):
    """2020~2022년에 '보통'을 넘은 해의 수마다 [지점, 2023~2025년에 넘은 비율]"""
    a, b = mean[[2020, 2021, 2022]], mean[[2023, 2024, 2025]]
    ok = a.notna().all(axis=1) & b.notna().all(axis=1)
    worse = lambda t: t[ok].map(lambda v: grade(item, v) > 3)
    n, later = worse(a).sum(axis=1), worse(b)
    return {int(k): [int((n == k).sum()), round(float(later[n == k].to_numpy().mean()), 3)] for k in range(4)}


def main(raw, adm):
    import shapely
    mean, site = yearly(raw)
    feats = json.loads(Path(adm).read_text(encoding='utf-8'))['features']
    tree = shapely.STRtree([shapely.geometry.shape(f['geometry']) for f in feats])
    near = tree.nearest(shapely.points(site.lon, site.lat))
    out = {}
    for (no, s), i in zip(site.iterrows(), near):
        v = [[None if no not in mean[k].index or np.isnan(x := mean[k].at[no, y]) else round(float(x), 3 if k == 'TP' else 1) for y in (2023, 2024, 2025)] for k in CUTS]
        if any(x[2] is None for x in v):
            continue
        p = feats[i]['properties']
        name = re.sub(r'<[^>]+>|\s*\(\d{4}\)', '', s['name']).strip()
        out.setdefault(place(p['sidonm'], p['sggnm']), []).append([name, *v])
    for a in out.values():
        a.sort(key=lambda x: (-max(grade(k, v[2]) for k, v in zip(CUTS, x[1:])), x[0]))
    d = {'sites': dict(sorted(out.items())), 'again': {k: persistence(mean[k], k) for k in CUTS}}
    (HERE / 'data/rivers.json').write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print(sum(map(len, out.values())), '곳', len(out), '시군구', d['again'])


if __name__ == '__main__':
    main(*sys.argv[1:])
