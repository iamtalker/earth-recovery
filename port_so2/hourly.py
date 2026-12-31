"""시간별 확정 자료(work/h해.zip)에서 stations.json의 측정소만 뽑아 work/hours_해.json으로: python hourly.py 해 ...
엑셀을 통째로 여는 대신 글자째 훑는다. {측정소: {때(YYYYMMDDHH): [SO2 ppb, NO2 ppb]}}"""
import csv, html, io, json, re, sys, zipfile
from pathlib import Path
W = Path(__file__).parent / 'work'; CODES = set(json.loads((W / 'stations.json').read_text('utf-8')))
CELL = re.compile(rb'<c r="([A-Z]+)\d+"([^>]*?)(?:/>|>(.*?)</c>)', re.S); VAL = re.compile(rb'<(?:v|t)[^>]*>(.*?)</(?:v|t)>', re.S)


def xlsx(b):
    x = zipfile.ZipFile(io.BytesIO(b)); names = x.namelist(); sst = []
    if 'xl/sharedStrings.xml' in names:
        sst = [html.unescape(''.join(t.decode('utf-8') for t in re.findall(rb'<t[^>]*>(.*?)</t>', s, re.S))) for s in re.findall(rb'<si>(.*?)</si>', x.read('xl/sharedStrings.xml'), re.S)]
    idx = {str(i).encode() for i, s in enumerate(sst) if s.strip() in CODES}
    want = re.compile(rb'<v>(?:' + b'|'.join(sorted({c.encode() for c in CODES} | idx)) + rb')</v>|>(?:' + b'|'.join(c.encode() for c in CODES) + rb')</t>')
    for n in names:
        if re.fullmatch(r'xl/worksheets/sheet\d+\.xml', n):
            for k, r in enumerate(x.read(n).split(b'<row ')[1:]):
                if k and not want.search(r): continue
                out = {}
                for c, a, v in CELL.findall(r):
                    m = VAL.search(v)
                    if m: s = m[1].decode('utf-8'); out[c.decode()] = sst[int(s)] if b't="s"' in a else html.unescape(s)
                yield out


def text(b):
    for enc in ('utf-8-sig', 'cp949'):
        try: t = b.decode(enc); break
        except UnicodeDecodeError: pass
    for r in csv.reader(io.StringIO(t)): yield dict(enumerate(r))


if __name__ == '__main__':
    for y in sys.argv[1:]:
        out = {c: {} for c in CODES}; z = zipfile.ZipFile(W / f'h{y}.zip')
        for i in z.infolist():
            low = i.filename.lower()
            if not low.endswith(('.xlsx', '.csv')): continue
            it = (xlsx if low.endswith('.xlsx') else text)(z.read(i)); head = {str(v).strip(): k for k, v in next(it).items()}
            C, T, S, N = (head[k] for k in ('측정소코드', '측정일시', 'SO2', 'NO2')); n = 0
            for r in it:
                c = str(r.get(C, '')).strip().split('.')[0]
                if c in out:
                    v = []
                    for k in (S, N):
                        try: x = float(r.get(k, '')); v.append(round(x * 1000, 2) if 0 <= x < 1 else None)
                        except ValueError: v.append(None)
                    out[c][str(r[T]).strip().split('.')[0]] = v; n += 1
            print(y, i.file_size, n, flush=True)
        (W / f'hours_{y}.json').write_text(json.dumps(out)); print(y, {c: len(d) for c, d in out.items()}, flush=True)
