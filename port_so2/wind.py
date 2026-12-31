"""항구에서 바람이 불어올 때와 다른 때의 차이(항구 몫)가 황 규제 뒤 줄었나. 셈법은 시간별 자료를 받기 전에 정했다."""
import collections, datetime as dt, json, math, random, statistics as st
from pathlib import Path
W = Path(__file__).parent / 'work'; ST = json.loads((W / 'stations.json').read_text('utf-8')); PRE, POST = (2017, 2018, 2019), (2022, 2023, 2024)


def wind(city, y):
    h = json.loads((W / f"w_{'busan' if city == '부산' else 'incheon'}_{y}.json").read_text())['hourly']
    return {t: (s, d) for t, s, d in zip(h['time'], h['wind_speed_10m'], h['wind_direction_10m']) if s is not None}


def excess(half=45, far=90, calm=1.5, need=20):
    """{(측정소, 해, 항목): 항구 몫(ppb)}와 다른 바람일 때의 값"""
    E, O = {}, {}; wd = {(c, y): wind(c, y) for c in ('부산', '인천') for y in PRE + POST}
    for y in PRE + POST:
        H = json.loads((W / f'hours_{y}.json').read_text())
        for s, (city, _, _, _, b) in ST.items():
            g = collections.defaultdict(list)
            for t, v in H.get(s, {}).items():
                d = dt.datetime.strptime(t[:8], '%Y%m%d') + dt.timedelta(hours=int(t[8:10])); w = wd[city, y].get(d.strftime('%Y-%m-%dT%H:00'))
                if not w or w[0] < calm: continue
                a = abs((w[1] - b + 180) % 360 - 180); k = 'port' if a <= half else 'other' if a > far else None
                if k:
                    for i in (0, 1):
                        if v[i] is not None: g[d.month, k, i].append(v[i])
            for i, n in enumerate(('SO2', 'NO2')):
                ms = [m for m in range(1, 13) if len(g[m, 'port', i]) >= need and len(g[m, 'other', i]) >= need]
                if len(ms) >= 6:
                    E[s, y, n] = st.mean(st.fmean(g[m, 'port', i]) - st.fmean(g[m, 'other', i]) for m in ms); O[s, y, n] = st.mean(st.fmean(g[m, 'other', i]) for m in ms)
    return E, O


def summary(E, n, city=None):
    ss = [s for s in ST if (not city or ST[s][0] == city) and all((s, y, n) in E for y in PRE + POST)]
    a = {s: st.mean(E[s, y, n] for y in PRE) for s in ss}; b = {s: st.mean(E[s, y, n] for y in POST) for s in ss}; r = random.Random(1)
    def boot(f):
        x = sorted(f(r.choices(ss, k=len(ss))) for _ in range(4000)); return [round(x[100], 2), round(x[3899], 2)]
    A, B = st.mean(a.values()), st.mean(b.values())
    return len(ss), round(A, 2), boot(lambda q: st.fmean(a[s] for s in q)), round(B, 2), 'ppb 변화', round(B - A, 2), boot(lambda q: st.fmean(b[s] - a[s] for s in q)), f'{100 * (B / A - 1):+.0f}%', [round(st.mean(E[s, y, n] for s in ss), 2) for y in PRE + POST]


if __name__ == '__main__':
    for args in ({}, {'half': 30}, {'calm': 2.5}):
        E, O = excess(**args); print('##', args)
        for n in ('SO2', 'NO2'):
            for c in (None, '부산', '인천'): print(n, c or '모두', *summary(E, n, c))
    E, O = excess(); print('다른 바람일 때', {n: [round(st.mean(O[s, y, n] for s in ST if (s, y, n) in O), 2) for y in PRE + POST] for n in ('SO2', 'NO2')})
    for s in ST: print(ST[s], [round(E[s, y, 'SO2'], 1) if (s, y, 'SO2') in E else None for y in PRE + POST], [round(E[s, y, 'NO2'], 1) if (s, y, 'NO2') in E else None for y in PRE + POST])
