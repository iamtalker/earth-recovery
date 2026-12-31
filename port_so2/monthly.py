"""항구 몫을 달마다: 2017~2024년. 가짜 방향(옆쪽)으로도 같은 셈. python monthly.py"""
import collections, datetime as dt, json, random, statistics as st
import wind as w

YEARS = range(2017, 2025)


def monthly(turn=0, half=45, far=90, calm=1.5, need=20):
    """{(측정소, 해, 달, 항목): 항구 바람 평균 - 다른 바람 평균}. turn: 항구 쪽을 이만큼 돌린 가짜 방향"""
    wd = {(c, y): w.wind(c, y) for c in ('부산', '인천') for y in YEARS}; E = {}
    for y in YEARS:
        H = json.loads((w.W / f'hours_{y}.json').read_text())
        for s, (city, _, _, _, b) in w.ST.items():
            g = collections.defaultdict(list)
            for t, v in H.get(s, {}).items():
                d = dt.datetime(int(t[:4]), int(t[4:6]), int(t[6:8])) + dt.timedelta(hours=int(t[8:10])); q = wd[city, y].get(d.strftime('%Y-%m-%dT%H:00'))
                if not q or q[0] < calm: continue
                a = abs((q[1] - b - turn + 180) % 360 - 180); k = 0 if a <= half else 1 if a > far else None
                if k is not None:
                    for i in (0, 1):
                        if v[i] is not None: g[int(t[4:6]), k, i].append(v[i])
            for m in range(1, 13):
                for i, n in enumerate(('SO2', 'NO2')):
                    p, o = g[m, 0, i], g[m, 1, i]
                    if len(p) >= need and len(o) >= need: E[s, y, m, n] = st.fmean(p) - st.fmean(o)
    return E


def halves(E, n, city=None):
    """반년마다 측정소의 평균을 다시 평균"""
    out = {}
    for y in YEARS:
        for h in (0, 1):
            x = [st.mean(z) for s in w.ST if (not city or w.ST[s][0] == city) and len(z := [E[s, y, m, n] for m in range(1 + 6 * h, 7 + 6 * h) if (s, y, m, n) in E]) >= 2]
            if x: out[f'{y}-{h + 1}'] = [round(st.mean(x), 2), len(x)]
    return out


if __name__ == '__main__':
    E = monthly()
    for n in ('SO2', 'NO2'):
        for c in (None, '부산', '인천'): print(n, c or '모두', {k: v[0] for k, v in halves(E, n, c).items()})
    for t in (90, 180, 270):
        F = monthly(turn=t); print('방향을', t, '도 돌리면 SO2', [round(st.mean(x[0] for k, x in halves(F, 'SO2').items() if k[:4] == str(y)), 2) for y in YEARS])
    q = {f'{y}-{m}': round(st.mean(x), 1) for y in (2019, 2020) for m in range(1, 13) if (x := [E[s, y, m, 'SO2'] for s in w.ST if (s, y, m, 'SO2') in E])}; print('달마다', q)
