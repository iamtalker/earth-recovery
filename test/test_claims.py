"""claims.html의 수가 각 레포의 결과와 같은지 본다. 옆 레포의 폴더가 없으면 그 시험은 건너뛴다."""
import json, pathlib, re, unittest
H = pathlib.Path(__file__).parent.parent
P = (H / 'claims.html').read_text('utf-8')
R = json.loads((H / 'winter_dust/result.json').read_text('utf-8'))


def near(path):
    f = H.parent / path
    if not f.exists(): raise unittest.SkipTest(path)
    return f.read_text('utf-8')


class T(unittest.TestCase):
    def test_dust(self):
        d = json.loads(re.search(r'const R=(.*?);\n', P)[1]); self.assertEqual((d['n'], d['base']), (R['n'], R['base']))
        b = R['base']; self.assertLess(b['2019'][0], b['2019'][1]); self.assertGreater(b['avg'][0], b['avg'][1])  # 기준을 바꾸면 방향이 뒤집힌다
        o = [-x[1] for x in b.values()]; self.assertIn(f'제도가 없는 달도 {min(o):.0f}~{max(o):.0f}% 줄었', P)
        w = R['winter']; self.assertEqual(max(('2016', '2017', '2018', '2019'), key=w.get), '2019')
        self.assertIn(f"{R['detect']:.0f}%보다 작은 효과", P); self.assertGreater(R['chance'], .05)
        t = (H / 'winter_dust/README.md').read_text('utf-8'); self.assertIn(f"겨울은 {-b['avg'][0]:.0f}% 줄고 견줄 달은 {-b['avg'][1]:.0f}% 줄었", t); self.assertIn(f"{R['chance']*100:.0f}%입니다", t); self.assertIn(f"+{R['gap']:.0f}%", t)
    def test_stream(self):
        r = json.loads(near('하천 복원 조사/data/result.json')); self.assertIn(f"앞뒤로 {-r['raw']:.0f}% 줄었", P); self.assertTrue(.4 < r['others'] / r['raw'] < .6)
    def test_weir(self):
        r = json.loads(near('보 앞뒤 조사/data/result.json')); self.assertEqual(r['bod_better'], 11); self.assertIn('16곳 가운데 11곳', P)
    def test_reservoir(self):
        t = near('저수지 녹조 지도/record.html')
        for s in ('34%', '44곳', '65곳', '16곳'): self.assertIn(s, t); self.assertIn(s, P)
    def test_smart(self):
        t = near('하수처리장 조사/README.md'); self.assertIn('15곳의 평균은 -3.6%', t); self.assertIn('전체 7.1%', t)


if __name__ == '__main__':
    unittest.main()
