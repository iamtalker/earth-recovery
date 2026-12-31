"""다른 레포의 결과 파일을 시군구별로 모아 data/regions.json에 적는다.

값을 새로 계산하지 않는다. 옆 폴더에 받아 둔 각 레포의 data/ 를 읽어 지역 이름만 맞춘다.
    python build_region.py <레포들이 있는 폴더>
"""
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).parent
# 폴더 이름은 레포 이름이거나 만든 이의 작업 폴더 이름이다
REPOS = {'lake': ('reservoir-algae-map', '저수지 녹조 지도'), 'fire': ('farm-fire-calendar', '농촌 소각 불씨 지도'), 'fish': ('fishway-check', '물고기 길 조사'),
         'well': ('village-well-arsenic', '마을 지하수 비소 조사'), 'valley': ('valley-water-chlorine', '계곡수 수도 조사'),
         'sewage': ('sewage-phosphorus-2029', '하수처리장 조사'), 'spring': ('spring-water-record', '약수터 조사'),
         'road': ('road-dust-record', '도로 먼지 조사'), 'burn': ('wildfire-recovery-map', '산불 회복 지도'),
         'waste': ('landfill-ban-2030', '생활쓰레기 매립 조사')}
SIDO = {'서울특별시': '서울', '부산광역시': '부산', '대구광역시': '대구', '인천광역시': '인천', '광주광역시': '광주', '대전광역시': '대전', '울산광역시': '울산',
        '세종특별자치시': '세종', '경기도': '경기', '강원특별자치도': '강원', '강원도': '강원', '충청북도': '충북', '충청남도': '충남', '전북특별자치도': '전북',
        '전라북도': '전북', '전라남도': '전남', '경상북도': '경북', '경상남도': '경남', '제주특별자치도': '제주'}
MERGED = '전남광주통합특별시'  # 시군은 전남, 자치구는 광주로 적어 예전 이름으로도 찾게 한다


def place(sido, rest=''):
    """'경상북도', '포항시북구 청하면' -> '경북 포항시'. 시군구가 없으면 시도만 돌려준다."""
    rest = rest.strip()
    first = rest.split(' ')[0]
    if sido == MERGED:
        sido = '광주' if first.endswith('구') else '전남'
    sido = SIDO.get(sido, sido)
    if sido == '세종':
        return '세종'
    m = re.match(r'(\S+?시)\S+구$', first)  # 일반구는 시로 묶는다
    return f'{sido} {m[1] if m else first}'.strip()


def split(key):
    a, _, b = key.partition(' ')
    return place(a, b)


def build(root):
    base = {k: next((root / n for n in v if (root / n).exists()), None) for k, v in REPOS.items()}
    if None in base.values():
        sys.exit(f'없는 레포: {[k for k, v in base.items() if v is None]}')
    load = lambda k, f: json.loads((base[k] / 'data' / f).read_text(encoding='utf-8'))
    table = lambda k, f: list(csv.reader((base[k] / 'data' / f).read_text(encoding='utf-8-sig').splitlines()))[1:]
    out = defaultdict(dict)

    lakes = defaultdict(list)
    for r in load('lake', 'map.json')['rows']:
        lakes[place(*r['adm'].split(' ', 1))].append(r)
    for a, rs in lakes.items():
        top = sorted((r for r in rs if r['s'] == 'A'), key=lambda r: -r['ha'])
        out[a]['lake'] = {'c': Counter(r['s'] for r in rs), 'top': [[r['name'], r['adm'].split(' ')[-1], r['ha'], r['lat'], r['lon']] for r in top],
                          'q': ' '.join(rs[0]['adm'].split(' ')[:-1])}

    toc = defaultdict(list)
    for r in load('lake', 'record.json')['rows']:
        toc[r[2]].append(r)
    for q, rs in toc.items():  # 최근 3년 평균 총유기탄소가 기준(6 mg/L)을 넘는 저수지: [이름, 3년 평균, 11년 중 넘은 해]
        bad = sorted(([r[1].split('[')[0], round(sum(r[-3:]) / 3, 1), sum(v > 6 for v in r[3:])] for r in rs if sum(r[-3:]) / 3 > 6), key=lambda x: -x[1])
        assert 'rec' not in out[split(q)], q
        out[split(q)]['rec'] = {'n': len(rs), 'bad': bad, 'q': q}

    for x in load('fire', 'calendar.json')['areas']:
        a = place(x['sido'], x['name'])
        assert 'fire' not in out[a], a
        out[a]['fire'] = {'m': x['months'], 'r': sum(x['recent']), 'q': f"{x['sido']} {x['name']}"}

    for a, n in Counter((r[5], r[6]) for r in load('fish', 'fishways.json')).items():
        assert 'fish' not in out[place(*a)], a
        out[place(*a)]['fish'] = [n, ' '.join(a)]

    well = load('well', 'result.json')
    for k, v in well['region'].items():
        f = well['fluoride']['region'].get(k)
        out[split(k)]['well'] = {'as': [v['n'], v['ever'], v['twice']], 'f': f, 'q': k}

    for k, v in load('well', 'nitrate.json')['region'].items():
        assert 'no3' not in out[split(k)], k
        out[split(k)]['no3'] = [v[0], v[2], v[3], k]

    for k, v in load('valley', 'result.json')['region'].items():
        out[split(k)]['valley'] = {'y': v, 'q': k}

    for p in load('sewage', 'result.json')['plants']:
        out[place(p[0], p[1])].setdefault('tp', []).append([p[2], p[6][-1]])
    for p in load('sewage', 'zone4.json')['plants']:  # 2029년 새 기준에서 빠진 Ⅳ지역
        out[place(p[0], p[1])].setdefault('tp4', []).append([p[2], p[4], p[5]])
    for p in load('sewage', 'power.json')['plants']:
        out[place(p[0], p[1])].setdefault('power', []).append([p[2], p[8][-1], p[9], p[10]])
    small = load('sewage', 'small.json')
    for gu, name, years in small['plants']:
        if years[-1] and years[-1][2]:
            out[place('제주', gu)].setdefault('small', []).append([name, years[-1][2]])
    for sido, gu, name, _, _, over in small['rest_now']:
        out[place(sido, gu)].setdefault('small', []).append([name, over])

    for k, v in load('road', 'result.json')['roads'].items():
        a = split(k)
        r = out[a].setdefault('road', {'n': 0, 'top': [], 'q': []})
        gu = k.split(' ')[2] + ' ' if k.count(' ') == 2 else ''
        r['n'] += len(v)
        r['q'].append(k)
        r['top'] += [[gu + x[0], x[1], x[2], x[5]] for x in v if x[2] >= 2]
    for v in out.values():
        if 'road' in v:
            v['road']['top'].sort(key=lambda x: (x[3] < '2025', -x[2] / x[1], -x[2]))  # 2025년 뒤로 다시 재지 않은 길은 뒤로

    tests = defaultdict(lambda: defaultdict(list))
    for f in ('springs.csv', '2026.csv'):
        for name, day, res in table('spring', f):
            gu, s = name.split(' ', 1)
            tests['부산 ' + gu][s].append((day[:10], res))
    for gu, s, day, res in table('spring', 'incheon.csv'):
        tests['인천 ' + gu][s].append((day, res))
    for a, ss in tests.items():
        out[a]['spring'] = sorted([s, len(t), sum(r == '부적합' for _, r in t), max(d for d, _ in t)] for s, t in ss.items())

    for r in table('burn', 'slow_patches.csv'):
        b = out[place('경북', r[1])].setdefault('burn', [0, 0])
        b[0] += 1
        b[1] = round(b[1] + float(r[2]), 1)
    for sido, gu, made, _, bury, _ in load('waste', 'result.json')['places']:
        a = sido if sido == '세종' else f'{sido} {gu}'
        assert a in out, a
        out[a]['waste'] = [made, bury[-1], f'{sido} {gu}']
    return {a: out[a] for a in sorted(out)}


if __name__ == '__main__':
    d = build(Path(sys.argv[1]))
    (HERE / 'data/regions.json').write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print(len(d), Counter(k for v in d.values() for k in v))
    print('시도만 있는 것', [(a, list(v)) for a, v in d.items() if ' ' not in a])
    print('불씨 달력에 없는 이름', [(a, list(v)) for a, v in d.items() if 'fire' not in v])
