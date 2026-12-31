"""겨울(12~3월)의 초미세먼지가 계절관리제 뒤로 다른 달보다 더 줄었나. 셈법은 값을 열기 전에 정했다."""
import itertools, json, math, statistics as st
from pathlib import Path
D = json.loads((Path(__file__).parent / 'work/month.json').read_text('utf-8'))
WIN = [(-1, 12), (0, 1), (0, 2), (0, 3)]
CTRL = {'앞뒤 두 달씩': [(-1, 10), (-1, 11), (0, 4), (0, 5)], '4~11월': [(-1, m) for m in range(4, 12)], '뒤의 4~11월': [(0, m) for m in range(4, 12)]}
FAKE = ([(0, m) for m in (6, 7, 8, 9)], [(0, m) for m in (4, 5, 10, 11)])


def avg(k, s, t, ms):
    v = [(D.get(f'{k} {t + a}', {}).get(s) or [None] * 12)[m - 1] for a, m in ms]
    return sum(v) / len(v) if None not in v else None


def series(k, a, b, years, need):
    """해마다의 로그(a/b): 측정소마다 자기 평균을 뺀 뒤 해마다 평균. 앞과 뒤에 need만큼 값이 있는 측정소만"""
    st_ = {s for t in years for s in D.get(f'{k} {t}', {})}; out = {t: [] for t in years}; A = {t: [] for t in years}; B = {t: [] for t in years}; n = 0
    for s in st_:
        r = {t: (x, y) for t in years if (x := avg(k, s, t, a)) and (y := avg(k, s, t, b))}
        if sum(t < 2020 for t in r) < need[0] or sum(t >= 2020 for t in r) < need[1]: continue
        n += 1; mean = [st.mean(math.log(r[t][i]) for t in r) for i in (0, 1)]
        for t, (x, y) in r.items(): A[t].append(math.log(x) - mean[0]); B[t].append(math.log(y) - mean[1])
    return n, {t: st.mean(A[t]) for t in years if A[t]}, {t: st.mean(B[t]) for t in years if B[t]}


def test(z):
    ys = sorted(z); pre = [y for y in ys if y < 2020]; f = lambda p: sum(z[y] for y in ys if y not in p) / (len(ys) - len(p)) - sum(z[y] for y in p) / len(p)
    d = f(pre); al = [f(c) for c in itertools.combinations(ys, len(pre))] if math.comb(len(ys), len(pre)) < 2e5 else None
    return d, sum(abs(x) >= abs(d) - 1e-12 for x in al) / len(al), sorted(map(abs, al))[int(.95 * len(al))]


pct = lambda x: f'{100 * (math.exp(x) - 1):+.1f}%'
if __name__ == '__main__':
    for t in range(2016, 2026):
        v = [x for s in D[f'pm25 {t}'] if (x := avg('pm25', s, t, WIN))]; print(t, '겨울 PM2.5 평균', round(st.mean(v), 1), len(v), end=' | ')
    print()
    for k, ys, need in (('pm25', range(2016, 2026), (3, 5)), ('pm10', range(2016, 2026), (3, 5)), ('pm10', range(2007, 2026), (10, 5))):
        for name, b in CTRL.items():
            n, A, B = series(k, WIN, b, ys, need); z = {t: A[t] - B[t] for t in A if t in B}
            if n < 20: print(k, name, '모자람', n); continue
            d, p, m = test(z); da, _, _ = test(A); db, _, _ = test(B)
            print(f'{k} {ys[0]}~ 견줄 달 {name}: 측정소 {n} | 겨울 {pct(da)} 견줄 달 {pct(db)} | 차이 {pct(d)} 우연 {p:.3f} 알아볼 수 있는 크기 ±{100 * m:.0f}%', {t: round(100 * x) for t, x in z.items()})
        n, A, B = series(k, *FAKE, ys, need); z = {t: A[t] - B[t] for t in A}; d, p, m = test(z); print('   가짜(6~9월)', n, pct(d), round(p, 3))
