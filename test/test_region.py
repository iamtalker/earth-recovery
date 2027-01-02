import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
import build_region as b

D = json.loads((ROOT / 'data/regions.json').read_text(encoding='utf-8'))
PAGE = (ROOT / 'region.html').read_text(encoding='utf-8')
HOME = ROOT.parent
HAVE = all(any((HOME / n / 'data').exists() for n in v) for v in b.REPOS.values())


def source(k, f):
    base = next(HOME / n for n in b.REPOS[k] if (HOME / n).exists())
    return json.loads((base / 'data' / f).read_text(encoding='utf-8'))


class Names(unittest.TestCase):
    def test_place(self):
        for got, want in [(b.place('경상북도', '포항시북구 청하면'), '경북 포항시'), (b.split('경기 고양시 덕양구'), '경기 고양시'), (b.split('세종 '), '세종'),
                          (b.place('세종특별자치시', '세종특별자치시'), '세종'), (b.place(b.MERGED, '서구 치평동'), '광주 서구'), (b.place(b.MERGED, '나주시'), '전남 나주시'),
                          (b.split('제주특별자치도'), '제주'), (b.place('경기도', '시흥시'), '경기 시흥시'), (b.split('대구 군위군'), '대구 군위군')]:
            self.assertEqual(got, want)

    def test_every_place_is_known(self):
        """불씨 달력(시군구 경계)에 없는 이름은 시도 전체이거나 인천의 옛 구뿐이다"""
        odd = {a for a, v in D.items() if 'fire' not in v and ' ' in a}
        self.assertEqual(odd, {'인천 중구', '인천 동구', '인천 서구'})
        for a in odd:
            self.assertIn(f"'{a}'", PAGE)

    def test_page_has_a_card_for_every_kind(self):
        kinds = {k for v in D.values() for k in v} - {'tp', 'tp4', 'power', 'small'} | {'river'}
        order = set(re.findall(r"'(\w+)'", re.search(r'ORDER = \[(.*?)\]', PAGE)[1]))
        self.assertEqual(kinds | {'sewage'}, order)


class Places(unittest.TestCase):
    """place/ 의 쪽은 region.html의 코드로 만든다"""
    def test_up_to_date(self):
        r = subprocess.run(['node', str(ROOT / 'build_place.js'), '--check'], capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_numbers_come_from_data(self):
        """쓰레기와 어도의 수를 자료에서 바로 읽어 쪽에 있는지 본다"""
        names = [k for k in D if ' ' in k or k == '세종']
        self.assertEqual({p.stem for p in (ROOT / 'place').glob('*.html')} - {'index'}, {k.replace(' ', '-') for k in names})
        for k in names:
            t = (ROOT / 'place' / (k.replace(' ', '-') + '.html')).read_text(encoding='utf-8')
            self.assertIn(f'<h1>{k}의 환경 기록</h1>', t)
            self.assertNotRegex(re.search('<title>(.*?)</title>', t)[1], '되풀이|더딘|짙었을|잡힌')  # 없는 지역도 있는 것처럼 보이지 않게
            self.assertNotRegex(t, r'undefined|NaN|\[object|지금이 살필 때')
            if 'waste' in D[k]:
                self.assertIn(f"생활쓰레기 {D[k]['waste'][0]:,}톤", t)
            self.assertEqual(f"어도 {D[k]['fish'][0]:,}곳이 등록" in t if 'fish' in D[k] else '등록되어' not in t, True, k)


class Rivers(unittest.TestCase):
    def setUp(self):
        self.r = json.loads((ROOT / 'data/rivers.json').read_text(encoding='utf-8'))
        self.readme = (ROOT / 'README.md').read_text(encoding='utf-8')

    def test_places_and_count(self):
        self.assertLessEqual(set(self.r['sites']), set(D))
        self.assertIn(f"{sum(map(len, self.r['sites'].values()))}곳의 연평균", self.readme)

    def test_page_and_script_use_same_cuts(self):
        page = json.loads(re.search(r'CUTS = (\[\[.*?\]\])', PAGE)[1].replace('[.', '[0.').replace(' .', ' 0.'))
        script = (ROOT / 'build_river.py').read_text(encoding='utf-8')
        self.assertEqual(page, [[1, 2, 3, 5, 8, 10], [2, 3, 4, 5, 6, 8], [.02, .04, .1, .2, .3, .5]])
        self.assertIn("{'BOD': [1, 2, 3, 5, 8, 10], 'TOC': [2, 3, 4, 5, 6, 8], 'TP': [.02, .04, .1, .2, .3, .5]}", script)

    def test_persistence_in_readme(self):
        a = self.r['again']
        self.assertIn(', '.join(f"{n} {a[k]['3'][1] * 100:.0f}%" for k, n in (('BOD', 'BOD'), ('TOC', '유기탄소'), ('TP', '총인'))) + '가 못 미쳤', self.readme)
        self.assertTrue(all(.004 < a[k]['0'][1] < .02 for k in a))


@unittest.skipUnless(HAVE, '옆 폴더에 다른 레포가 없음')
class Totals(unittest.TestCase):
    """모으면서 빠지거나 겹친 것이 없는지 원래 자료의 합과 맞춰 본다"""
    def add(self, f):
        return sum(f(v) for v in D.values())

    def test_reservoir_record(self):
        rows = source('lake', 'record.json')['rows']
        self.assertEqual(self.add(lambda v: v.get('rec', {}).get('n', 0)), len(rows))
        self.assertEqual(self.add(lambda v: len(v.get('rec', {}).get('bad', []))), sum(sum(r[-3:]) / 3 > 6 for r in rows))

    def test_built_file_is_current(self):
        self.assertEqual(json.loads(json.dumps(b.build(HOME))), D)

    def test_totals(self):
        lake = source('lake', 'map.json')
        self.assertEqual(self.add(lambda v: sum(v['lake']['c'].values()) if 'lake' in v else 0), len(lake['rows']))
        self.assertEqual(self.add(lambda v: len(v['lake']['top']) if 'lake' in v else 0), lake['count']['A'])
        self.assertEqual(self.add(lambda v: sum(v['fire']['m']) if 'fire' in v else 0), sum(sum(a['months']) for a in source('fire', 'calendar.json')['areas']))
        waste = source('waste', 'result.json')['places']
        self.assertEqual([self.add(lambda v: 'waste' in v), self.add(lambda v: v['waste'][1] if 'waste' in v else 0)], [len(waste), sum(p[4][-1] for p in waste)])
        self.assertEqual(self.add(lambda v: v.get('fish', [0])[0]), len(source('fish', 'fishways.json')))
        well = source('well', 'result.json')  # 시설이 5곳보다 적은 지역은 원래 자료에서 빠져 있어 지역별 합과 견준다
        part = well['region'].values()
        self.assertEqual([self.add(lambda v: v['well']['as'][i] if 'well' in v else 0) for i in range(3)], [sum(v[k] for v in part) for k in ('n', 'ever', 'twice')])
        self.assertEqual(self.add(lambda v: v['well']['f'][1] if 'well' in v and v['well']['f'] else 0), sum(x[1] for k, x in well['fluoride']['region'].items() if k in well['region']))
        no3 = source('well', 'nitrate.json')['region'].values()
        self.assertEqual([self.add(lambda v: v['no3'][i] if 'no3' in v else 0) for i in range(3)], [sum(v[j] for v in no3) for j in (0, 2, 3)])
        valley = source('valley', 'result.json')
        for y in valley['year']:
            c = [sum(v[y][i] for v in valley['region'].values() if y in v) for i in range(4)]
            self.assertEqual([self.add(lambda v: v['valley']['y'].get(y, [0] * 4)[i] if 'valley' in v else 0) for i in range(4)], c)
        self.assertEqual(self.add(lambda v: len(v.get('tp', []))), 117)
        zone4 = source('sewage', 'zone4.json')
        self.assertEqual(self.add(lambda v: len(v.get('tp4', []))), len(zone4['plants']))
        self.assertAlmostEqual(self.add(lambda v: sum(x[2] for x in v.get('tp4', []))), sum(p[5] for p in zone4['plants']), delta=.01)
        self.assertEqual(self.add(lambda v: len(v.get('power', []))), len(source('sewage', 'power.json')['plants']))
        self.assertEqual(self.add(lambda v: len(v.get('small', []))), 22)
        roads = source('road', 'result.json')['roads']
        self.assertEqual(self.add(lambda v: v['road']['n'] if 'road' in v else 0), sum(map(len, roads.values())))
        self.assertEqual(self.add(lambda v: len(v['road']['top']) if 'road' in v else 0), sum(x[2] >= 2 for r in roads.values() for x in r))
        self.assertEqual(self.add(lambda v: len(v.get('spring', []))), 185)
        self.assertEqual(self.add(lambda v: v['burn'][0] if 'burn' in v else 0), 788)


if __name__ == '__main__':
    unittest.main()
