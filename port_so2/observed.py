"""항구 쪽 바람에 실려 오는 이산화황이 배 연료 규제 뒤 줄었나.
쓰는 자료: 에어코리아 최종확정 시간자료에서 뽑은 측정소 값(hours_해.json), 관측소 바람(NOAA ISD).
python observed.py 자료폴더   한 번 읽어 모든 셈을 한다. 결과는 result_observed.json
"""
import collections, csv, datetime as dt, json, random, statistics as st, sys, time
from pathlib import Path

YEARS = range(2017, 2025); PRE, POST = (2017, 2018, 2019), (2022, 2023, 2024)
WMO = {'부산': '47159099999', '인천': '47112099999'}


def read_wind(folder, city):
    """{한국 시각: (m/s, 도)}. 2020년까지 3시간 간격이라 모든 해를 3시간 시각만 쓴다"""
    out = {}
    for y in YEARS:
        for r in csv.DictReader((folder / 'isd' / f'{WMO[city]}_{y}.csv').open(encoding='utf-8')):
            t = dt.datetime.fromisoformat(r['DATE'])
            if r['REPORT_TYPE'].strip() != 'FM-12' or t.minute or t.hour % 3: continue
            d, dq, _, s, sq = r['WND'].split(',')
            if s == '9999' or dq in '37' or sq in '37': continue
            out[t + dt.timedelta(hours=9)] = (0.0 if d == '999' else int(s) / 10, int(d) % 360)
    return out


def read_all(folder):
    """[(측정소, 해, 달, 항구에서 벗어난 각, 풍속, (SO2, NO2))]. 각은 -180~180, 0이면 항구에서 불어온다"""
    S = json.loads((folder / 'stations.json').read_text('utf-8')); W = {c: read_wind(folder, c) for c in WMO}; rows = []
    for y in YEARS:
        H = json.loads((folder / f'hours_{y}.json').read_text())
        for s, (city, _, _, _, port) in S.items():
            for t, v in H.get(s, {}).items():
                if int(t[8:10]) % 3: continue
                q = W[city].get(dt.datetime(int(t[:4]), int(t[4:6]), int(t[6:8])) + dt.timedelta(hours=int(t[8:10])))
                if q: rows.append((s, y, int(t[4:6]), (q[1] - port + 180) % 360 - 180, q[0], v))
    return S, rows


def share(rows, i, half=45, far=90, calm=1.5, need=10, turn=0):
    """{(측정소, 해, 달): 항구 바람 평균 - 다른 바람 평균}. turn은 방향을 일부러 돌린 가짜 시험"""
    g = collections.defaultdict(lambda: ([], []))
    for s, y, m, a, w, v in rows:
        if w < calm or v[i] is None: continue
        a = abs((a - turn + 180) % 360 - 180)
        if a <= half: g[s, y, m][0].append(v[i])
        elif a > far: g[s, y, m][1].append(v[i])
    return {k: st.fmean(p) - st.fmean(o) for k, (p, o) in g.items() if len(p) >= need and len(o) >= need}


def compare(E, S, city=None):
    """앞 세 해와 뒤 세 해. 범위는 측정소를 다시 뽑은 95%"""
    Y = {}
    for s in S:
        if city and S[s][0] != city: continue
        z = {y: [E[s, y, m] for m in range(1, 13) if (s, y, m) in E] for y in PRE + POST}
        if all(len(x) >= 6 for x in z.values()): Y[s] = {y: st.fmean(x) for y, x in z.items()}
    a = {s: st.fmean(Y[s][y] for y in PRE) for s in Y}; b = {s: st.fmean(Y[s][y] for y in POST) for s in Y}; r = random.Random(1)
    x = sorted(st.fmean(b[s] - a[s] for s in r.choices(list(Y), k=len(Y))) for _ in range(4000)); A, B = st.fmean(a.values()), st.fmean(b.values())
    return {'n': len(Y), 'before': round(A, 2), 'after': round(B, 2), 'change': round(B - A, 2), 'range': [round(x[100], 2), round(x[3899], 2)], 'percent': round(100 * (B / A - 1)) if A else None}


def halves(E):
    out = {}
    for y in YEARS:
        for h in (0, 1):
            z = [[E[s, y, m] for m in range(1 + 6 * h, 7 + 6 * h) if (s, y, m) in E] for s in {k[0] for k in E}]
            out[f'{y}-{h + 1}'] = round(st.fmean(st.fmean(x) for x in z if len(x) >= 2), 2)
    return out


if __name__ == '__main__':
    t0 = time.time(); S, rows = read_all(Path(sys.argv[1])); E = share(rows, 0)
    R = {'rows': len(rows), 'SO2': {c or '모두': compare(E, S, c) for c in (None, '부산', '인천')},
         'NO2': {c or '모두': compare(share(rows, 1), S, c) for c in (None, '부산')}, '반년': halves(E),
         '셈법을 바꾸면': {str(a): compare(share(rows, 0, **a), S) for a in ({'half': 30}, {'half': 60}, {'calm': 2.5}, {'need': 20})},
         '가짜 방향': {t: compare(share(rows, 0, turn=t), S) for t in (90, 270)}}
    (Path(__file__).parent / 'result_observed.json').write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(R, ensure_ascii=False)); print(round(time.time() - t0), '초')
