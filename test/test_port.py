"""port.html의 수를 port_so2/result.json과 견주고, 바람을 가르는 셈을 가짜 자료로 시험한다."""
import json, pathlib, re, sys, unittest
H = pathlib.Path(__file__).parent.parent
P = (H / 'port.html').read_text('utf-8'); R = json.loads((H / 'port_so2/result.json').read_text('utf-8')); S = R['summary']


class T(unittest.TestCase):
    def test_numbers(self):
        a, n = S['SO2 모두'], S['NO2 부산']
        for s in (f"측정소 {R['stations']}곳", f'{a[1]:.2f}에서 {a[3]:.2f} ppb로 {a[7][1:]}', f'{n[1]:.1f}에서 {n[3]:.1f} ppb로 {n[7][1:]}', f"{S['SO2 부산'][7][1:]}, 인천만 보면 {S['SO2 인천'][7][1:]}"): self.assertIn(s, P)
        self.assertLess(a[6][1], 0); self.assertLess(n[6][0], 0); self.assertGreater(n[6][1], 0); self.assertGreater(S['SO2 인천'][6][1], 0)
    def test_when(self):
        v = json.loads(re.search(r'const V=(\[.*?\]);', P)[1]); self.assertEqual(v, R['so2']); self.assertEqual(len(v), 96)
        self.assertIn(f"{min(v[:36]):.1f}~{max(v[:36]):.1f} ppb를 오르내리다", P); self.assertTrue(all(sum(v[k:k + 12]) / 12 > .8 for k in (0, 12, 24))); self.assertLess(max(v[36:]), .5); self.assertGreater(sum(v[24:36]), .9 * sum(v[:12]))  # 앞 세 해에 줄어드는 흐름이 없다
        self.assertTrue(all(abs(x) < .3 for t in R['turn'].values() for x in t))
    def test_observed(self):
        o = json.loads((H / 'port_so2/result_observed.json').read_text('utf-8')); a, i = o['SO2']['모두'], o['SO2']['인천']
        self.assertIn(f"{a['before']:.2f}에서 {a['after']:.2f} ppb로 {-a['percent']}%", P); self.assertIn(f"인천도 {i['before']:.2f}에서 {i['after']:.2f} ppb로 줄고 범위({-i['range'][1]:.2f}~{-i['range'][0]:.2f} 감소)", P)
        self.assertLess(a['range'][1], 0); self.assertLess(i['range'][1], 0); self.assertTrue(all(x['range'][0] < 0 < x['range'][1] for x in o['가짜 방향'].values()))
    def test_other_ports(self):
        g = json.loads((H / 'port_so2/result_ports.json').read_text('utf-8'))['groups']
        for k in ('가 SO2', '가 SO2, 여수 빼고'): x = g[k]; self.assertIn(f"{x['before']:.2f}에서 {x['after']:.2f} ppb로 {-x['percent']}%", P); self.assertLess(x['range'][1], 0)
        for k in ('가 NO2', '가 SO2 +90', '가 SO2 -90'): self.assertTrue(g[k]['range'][0] < 0 < g[k]['range'][1])
        self.assertTrue(all(v['range'][1] < 0 for k, v in g.items() if '빼고' in k)); self.assertLess(g['나 NO2']['range'][1], 0)
    def test_english(self):
        e = (H / 'port-en.html').read_text('utf-8'); a, n = S['SO2 모두'], S['NO2 부산']; g = json.loads((H / 'port_so2/result_ports.json').read_text('utf-8'))['groups']; o = json.loads((H / 'port_so2/result_observed.json').read_text('utf-8'))['SO2']['모두']
        self.assertIn(f'{a[1]:.2f} to {a[3]:.2f} ppb, or {a[7][1:]}', e); self.assertIn(f'{n[1]:.1f} to {n[3]:.1f} ppb', e); self.assertEqual(json.loads(re.search(r'const V=(\[.*?\]);', e)[1]), R['so2'])
        for x in (o, g['가 SO2'], g['가 SO2, 여수 빼고']): self.assertIn(f"{x['before']:.2f} to {x['after']:.2f} ppb ({-x['percent']}% lower; 95% range of the drop {-x['range'][1]:.2f} to {-x['range'][0]:.2f})", e)
    def test_table(self):
        self.assertEqual(len(re.findall(r'<tr><td>(?:부산|인천) ', P)), R['stations'])


if __name__ == '__main__':
    unittest.main()
