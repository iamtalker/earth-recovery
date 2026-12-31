import json
import re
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
        kinds = {k for v in D.values() for k in v} - {'tp', 'power', 'small'}
        order = set(re.findall(r"'(\w+)'", re.search(r'ORDER = \[(.*?)\]', PAGE)[1]))
        self.assertEqual(kinds | {'sewage'}, order)


@unittest.skipUnless(HAVE, '옆 폴더에 다른 레포가 없음')
class Totals(unittest.TestCase):
    """모으면서 빠지거나 겹친 것이 없는지 원래 자료의 합과 맞춰 본다"""
    def add(self, f):
        return sum(f(v) for v in D.values())

    def test_built_file_is_current(self):
        self.assertEqual(json.loads(json.dumps(b.build(HOME))), D)

    def test_totals(self):
        lake = source('lake', 'map.json')
        self.assertEqual(self.add(lambda v: sum(v['lake']['c'].values()) if 'lake' in v else 0), len(lake['rows']))
        self.assertEqual(self.add(lambda v: len(v['lake']['top']) if 'lake' in v else 0), lake['count']['A'])
        self.assertEqual(self.add(lambda v: sum(v['fire']['m']) if 'fire' in v else 0), sum(sum(a['months']) for a in source('fire', 'calendar.json')['areas']))
        self.assertEqual(self.add(lambda v: v.get('fish', 0)), len(source('fish', 'fishways.json')))
        well = source('well', 'result.json')  # 시설이 5곳보다 적은 지역은 원래 자료에서 빠져 있어 지역별 합과 견준다
        part = well['region'].values()
        self.assertEqual([self.add(lambda v: v['well']['as'][i] if 'well' in v else 0) for i in range(3)], [sum(v[k] for v in part) for k in ('n', 'ever', 'twice')])
        self.assertEqual(self.add(lambda v: v['well']['f'][1] if 'well' in v and v['well']['f'] else 0), sum(x[1] for k, x in well['fluoride']['region'].items() if k in well['region']))
        valley = source('valley', 'result.json')
        for y in valley['year']:
            c = [sum(v[y][i] for v in valley['region'].values() if y in v) for i in range(4)]
            self.assertEqual([self.add(lambda v: v['valley']['y'].get(y, [0] * 4)[i] if 'valley' in v else 0) for i in range(4)], c)
        self.assertEqual(self.add(lambda v: len(v.get('tp', []))), 117)
        self.assertEqual(self.add(lambda v: len(v.get('power', []))), len(source('sewage', 'power.json')['plants']))
        self.assertEqual(self.add(lambda v: len(v.get('small', []))), 22)
        roads = source('road', 'result.json')['roads']
        self.assertEqual(self.add(lambda v: v['road']['n'] if 'road' in v else 0), sum(map(len, roads.values())))
        self.assertEqual(self.add(lambda v: len(v['road']['top']) if 'road' in v else 0), sum(x[2] >= 2 for r in roads.values() for x in r))
        self.assertEqual(self.add(lambda v: len(v.get('spring', []))), 185)
        self.assertEqual(self.add(lambda v: v['burn'][0] if 'burn' in v else 0), 788)


if __name__ == '__main__':
    unittest.main()
