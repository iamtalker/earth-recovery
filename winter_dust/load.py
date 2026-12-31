"""대기환경연보 묶음(work/해.zip)의 '월별 측정소별 농도'에서 도시대기측정망의 PM2.5와 PM10을 work/month.json으로 모은다."""
import io, json, re, sys, zipfile
from pathlib import Path
import openpyxl, xlrd
W = Path(__file__).parent / 'work'


def name(i):
    n = i.filename
    if not i.flag_bits & 0x800:
        try: n = n.encode('cp437').decode('cp949')
        except UnicodeError: pass
    return n


def files(z):
    for i in z.infolist():
        n = name(i)
        if n.lower().endswith('.zip'): yield from files(zipfile.ZipFile(io.BytesIO(z.read(i))))
        elif not i.is_dir(): yield n, lambda i=i: z.read(i)


def sheets(n, b):
    if n.endswith('.xls'):
        for s in xlrd.open_workbook(file_contents=b).sheets(): yield s.name, [s.row_values(r) for r in range(s.nrows)]
    else:
        for s in openpyxl.load_workbook(io.BytesIO(b), read_only=True, data_only=True).worksheets: yield s.title, [list(r) for r in s.iter_rows(values_only=True)]


def table(rows):
    """도시대기측정망 묶음의 (도시, 측정소) → 열두 달. '**'가 붙은 값(자료가 모자란 달)은 뺀다."""
    out, on, col, city = {}, True, None, ''
    for r in rows:
        t = [str(x).strip() if x is not None else '' for x in r]; line = ''.join(t)
        if re.search(r'\[.*측정망\]?', line): on = '도시대기' in line; col = None; continue
        if '1월' in t and '12월' in t: col = t.index('1월'); nc = next((i for i, x in enumerate(t) if x.startswith('측정소') or x.startswith('측정지점')), 2); continue
        if not on or col is None: continue
        if t[1]: city = t[1]
        s = re.sub(r'\s|\(.*', '', t[nc])
        if not s or s in ('평균', '계'): continue
        v = []
        for x in r[col:col + 12]:
            try: v.append(float(x) if x not in (None, '') and float(x) > 0 else None)
            except (TypeError, ValueError): v.append(None)
        if any(v): out[re.sub(r'\s', '', city) + '|' + s] = v
    return out


if __name__ == '__main__':
    D = {}
    for y in range(2005, 2026):
        for n, get in files(zipfile.ZipFile(W / f'{y}.zip')):
            if '월별' in n and '측정소' in n and n.lower().endswith(('.xls', '.xlsx')) and not re.search('중금속|산성|유해|초과|강우', n):
                for s, rows in sheets(n, get()):
                    k = re.sub(r'[^a-z0-9]', '', s.lower())
                    if k in ('pm10', 'pm25', 'no2', 'co'):
                        t = table(rows)
                        if t: D.setdefault(f'{k} {y}', {}).update(t)
    (W / 'month.json').write_text(json.dumps(D, ensure_ascii=False), 'utf-8')
    for k in sorted(D): print(k, len(D[k]), '빈 달', sum(x is None for v in D[k].values() for x in v))
