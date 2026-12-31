"""부산·인천 밖의 무역항에서 같은 셈. python ports_effect.py → work/ports/result.json"""
import csv, datetime as dt, json, random, statistics as st, sys
from pathlib import Path
import observed as o
P = Path(__file__).parent / 'work' / 'ports'; K = json.loads((P / 'chosen.json').read_text('utf-8')); YS = o.PRE + o.POST


def wind(w):
    out = {}
    for y in YS:
        for r in csv.DictReader((P / 'isd' / f'{w}_{y}.csv').open(encoding='utf-8')):
            t = dt.datetime.fromisoformat(r['DATE'])
            if r['REPORT_TYPE'].strip() != 'FM-12' or t.minute or t.hour % 3: continue
            d, dq, _, s, sq = r['WND'].split(',')
            if s == '9999' or dq in '37' or sq in '37': continue
            out[t + dt.timedelta(hours=9)] = (0. if d == '999' else int(s) / 10, int(d) % 360)
    return out


if __name__ == '__main__':
    W = {w: wind(w) for w in {v[5] for v in K.values()}}; rows = []
    print('바람 수', {w: len(x) for w, x in W.items()})
    for y in YS:
        for k, d in json.loads((P / f'p_{y}.json').read_text('utf-8')).items():
            b, w = K[k][4], W[K[k][5]]
            for t, v in d.items():
                if int(t[8:10]) % 3: continue
                q = w.get(dt.datetime(int(t[:4]), int(t[4:6]), int(t[6:8])) + dt.timedelta(hours=int(t[8:10])))
                if q: rows.append((k, y, int(t[4:6]), (q[1] - b + 180) % 360 - 180, q[0], v))
    R = {}
    for g in '가나':
        S = {k: v for k, v in K.items() if v[0] == g}
        for n, a in (('SO2', dict(i=0)), ('NO2', dict(i=1)), ('SO2 +90', dict(i=0, turn=90)), ('SO2 -90', dict(i=0, turn=-90)), ('SO2 30도', dict(i=0, half=30)), ('SO2 2.5m', dict(i=0, calm=2.5))):
            try: R[f'{g} {n}'] = o.compare(o.share(rows, **a), S)
            except (st.StatisticsError, IndexError): R[f'{g} {n}'] = None
            print(g, n, R[f'{g} {n}'])
    E = o.share(rows, 0); T = {}
    for k in K:
        z = {y: [E[k, y, m] for m in range(1, 13) if (k, y, m) in E] for y in YS}; T[k] = [round(st.fmean(x), 2) if len(x) >= 6 else None for x in z.values()]
        mean = [round(st.fmean(x), 1) if (x := [r[5][0] for r in rows if r[0] == k and r[1] in Y and r[5][0] is not None]) else None for Y in (o.PRE, o.POST)]
        print(K[k][0], k, K[k][2], K[k][3], T[k], '전체 평균', mean)
    for c in sorted({v[1] for v in K.values() if v[0] == '가'}):  # 결과를 본 뒤 더한 확인: 도시 하나씩 빼기
        R[f'가 SO2, {c} 빼고'] = o.compare(E, {k: v for k, v in K.items() if v[0] == '가' and v[1] != c}); print(c, '빼고', R[f'가 SO2, {c} 빼고'])
    (P / 'result.json').write_text(json.dumps({'groups': R, 'stations': T}, ensure_ascii=False, indent=1), 'utf-8')
