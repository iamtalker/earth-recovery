"""부산·인천 밖의 무역항. 자리는 지도로 어림한 점"""
import json, math
from pathlib import Path
P = Path(__file__).parent / 'work' / 'ports'
PORT = {'목포항': ('가', 34.780, 126.385), '마산항': ('가', 35.195, 128.580), '통영항': ('가', 34.838, 128.420), '여수신항': ('가', 34.753, 127.755), '제주항': ('가', 33.522, 126.535), '서귀포항': ('가', 33.238, 126.566),
        '울산본항': ('나', 35.505, 129.380), '온산항': ('나', 35.445, 129.360), '광양항': ('나', 34.905, 127.690), '여천부두': ('나', 34.850, 127.720), '포항신항': ('나', 36.010, 129.410), '대산항': ('나', 37.010, 126.420), '군산항': ('나', 35.970, 126.605), '동해항': ('나', 37.495, 129.140), '평택당진항': ('나', 36.970, 126.840)}
WIND = {'목포': '47165', '창원': '47155', '통영': '47162', '여수': '47168', '제주': '47184', '서귀포': '47189', '울산': '47152', '광양': '47168', '포항': '47138', '서산': '47129', '군산': '47140', '동해': '47106', '평택': '47129'}


def go(a, b):
    n, e = (b[0] - a[0]) * 111.2, (b[1] - a[1]) * 111.2 * math.cos(math.radians(a[0])); return math.hypot(n, e), math.degrees(math.atan2(e, n)) % 360


def choose():
    out = {}
    for k, (g, _, _) in json.loads((P / 'geo.json').read_text('utf-8')).items():
        c, n = k.split('|')
        if not g or c not in WIND: continue
        (d, b), p = min((go(g, v[1:]), p) for p, v in PORT.items())
        if .3 <= d <= 8: out[k] = [PORT[p][0], c, p, round(d, 1), round(b), WIND[c]]
    return out


if __name__ == '__main__':
    V = choose()
    for k, v in V.items(): print(k, v)
    print(len(V)); (P / 'chosen.json').write_text(json.dumps(V, ensure_ascii=False), 'utf-8')
