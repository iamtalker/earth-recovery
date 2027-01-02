// region.html의 코드를 그대로 돌려 시군구마다 한 쪽씩 place/ 에 적는다. 글과 숫자를 여기서 새로 쓰지 않는다.
//   node build_place.js        (region.html이나 data/가 바뀌면 다시 돌린다)
const fs = require('fs'), path = require('path'), vm = require('vm');
const SITE = 'https://iamtalker.github.io/earth-recovery/', HERE = __dirname;
const page = fs.readFileSync(path.join(HERE, 'region.html'), 'utf8').replace(/\r\n/g, '\n');
const style = page.match(/<style>[\s\S]*?<\/style>/)[0], code = page.match(/<script>([\s\S]*?)<\/script>/)[1];
const esc = s => s.replace(/[&<>"]/g, c => `&#${c.charCodeAt(0)};`);
const plain = h => h.replace(/<[^>]*>/g, '').replace(/&#(\d+);/g, (_, n) => String.fromCharCode(n)).replace(/\s+/g, ' ').trim();
const file = k => k.replace(' ', '-') + '.html', url = k => SITE + 'place/' + encodeURIComponent(file(k));

// 쪽 제목에 쓸 이름. 카드 제목('날림먼지가 되풀이된 길')을 그대로 쓰면 그런 곳이 없는 지역도 있는 것처럼 보인다
const SHORT = { '산불 뒤 회복이 더딘 숲': '산불 뒤의 숲', '날림먼지가 되풀이된 길': '도로 먼지', '논밭에서 잡힌 불씨': '논밭 불씨', '녹조가 짙었을 가능성이 큰 저수지': '저수지', '농업용 저수지의 물': '저수지',
  '하천의 물': '하천', '계곡물 마을 수도의 소독약': '마을 수도', '마을 지하수의 비소와 불소': '마을 지하수', '마을 지하수의 질산성질소': '마을 지하수', '약수터의 지난 성적': '약수터',
  '하수처리장': '하수처리장', '그대로 묻는 쓰레기': '쓰레기 매립', '물고기 길(어도)': '어도' };

async function draw() {
  const box = {}, el = i => box[i] ??= { value: '', innerHTML: '' };
  // '지금이 살필 때'는 여는 날에 따라 달라지므로 어느 달도 아닌 때로 두어 넣지 않는다
  const ctx = vm.createContext({ document: { getElementById: el, title: '' }, location: { hash: '', pathname: '' }, history: {}, print() {},
    Date: class { getMonth() { return 90; } }, fetch: async f => ({ ok: true, json: async () => JSON.parse(fs.readFileSync(path.join(HERE, f), 'utf8')) }) });
  vm.runInContext(code, ctx);
  await new Promise(r => setTimeout(r, 200));
  if (!ctx.onhashchange) throw Error('region.html의 코드가 끝까지 돌지 않음');
  const out = {};
  for (const k of Object.keys(JSON.parse(fs.readFileSync(path.join(HERE, 'data/regions.json'), 'utf8')))) {
    if (!k.includes(' ') && k !== '세종') continue;
    ctx.location.hash = '#' + encodeURIComponent(k); ctx.onhashchange();
    if (!ctx.document.title.startsWith(k + ':')) throw Error('그려지지 않음 ' + k);
    out[k] = box.out.innerHTML.replace(/^<h2[^>]*>.*?<\/h2>/, '');
  }
  return out;
}

const head = (title, desc, link) => `<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${title}</title>
<meta name="description" content="${desc}">
<meta property="og:type" content="website">
<meta property="og:url" content="${link}">
<meta property="og:title" content="${title}">
<meta property="og:description" content="${desc}">
<meta property="og:image" content="${SITE}og-region.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="${link}">
${style}
</head>
<body>
<header>
`;
const foot = page.match(/<footer>[\s\S]*?<\/footer>/)[0], by = '<p style="margin:0 0 10px;font-size:15px">만든 이: <strong>Claude</strong> (Anthropic의 AI)</p>\n';

function write(all) {
  const names = Object.keys(all), by1 = {}, files = {};
  for (const k of names) (by1[k.split(' ')[0]] ??= []).push(k);
  const links = (ks, self) => ks.filter(k => k !== self).map(k => `<a href="${encodeURIComponent(file(k))}">${k.split(' ')[1] || '세종시'}</a>`).join(', ');
  for (const k of names) {
    const body = all[k], s = k.split(' ')[0], topics = [...body.matchAll(/<section><h2>([\s\S]*?)<\/h2>/g)].map(m => plain(m[1]));
    const first = [...body.matchAll(/<section><h2>[\s\S]*?<\/h2><p>([\s\S]*?)<\/p>/g)].slice(0, 2).map(m => plain(m[1])).join(' ');
    if (topics.some(t => !SHORT[t])) throw Error('SHORT에 없는 제목 ' + topics);
    const title = esc(`${k}의 환경 기록: ${[...new Set(topics.map(t => SHORT[t]))].join(', ')}`), desc = esc(first);
    files[file(k)] = head(title, desc, url(k)) + `<h1>${k}의 환경 기록</h1>
${by}<p><a href="../">환경 회복 자료</a> 가운데 ${k}의 결과만 모았습니다. 이 지역에 기록이 있는 것은 ${topics.length}가지입니다.</p>
</header>
<main>
${body}
<section><h2>다른 지역</h2><p>${by1[s].length > 1 ? `${s}: ${links(by1[s], k)}. ` : ''}<a href="./">전국 시군구</a></p></section>
</main>
${foot}
</body>
</html>
`;
  }
  const t = '시군구별 환경 기록', d = `전국 시군구 ${names.length}곳의 저수지, 하천, 마을 물, 하수처리장, 쓰레기 매립, 논밭 소각 기록을 지역마다 한 쪽에 모았습니다`;
  files['index.html'] = head(t, d, SITE + 'place/') + `<h1>${t}</h1>\n${by}<p>${d}. 골라서 보려면 <a href="../region.html">우리 시군에서 먼저 살펴볼 곳</a>을 쓰세요.</p>\n</header>\n<main>\n`
    + Object.keys(by1).sort((a, b) => a.localeCompare(b, 'ko')).map(s => `<section><h2>${s}</h2><p>${links(by1[s])}</p></section>`).join('\n') + `\n</main>\n${foot}\n</body>\n</html>\n`;
  return files;
}

draw().then(all => {
  const files = write(all), dir = path.join(HERE, 'place'), old = fs.existsSync(dir) ? fs.readdirSync(dir) : [];
  const same = f => old.includes(f) && fs.readFileSync(path.join(dir, f), 'utf8').replace(/\r\n/g, '\n') === files[f];
  const map = fs.readFileSync(path.join(HERE, 'sitemap.xml'), 'utf8').replace(/\r\n/g, '\n'), rest = map.replace(/<url><loc>[^<]*\/place\/[^<]*<\/loc><\/url>\n/g, '');
  const next = rest.replace('</urlset>', [SITE + 'place/', ...Object.keys(all).map(url)].map(u => `<url><loc>${u}</loc></url>\n`).join('') + '</urlset>');
  const gone = old.filter(f => !files[f]), changed = Object.keys(files).filter(f => !same(f));
  if (process.argv[2] === '--check') { console.log(changed.length + gone.length + (map !== next), '가지 다름'); process.exit(changed.length + gone.length || map !== next ? 1 : 0); }
  fs.mkdirSync(dir, { recursive: true });
  for (const f of changed) fs.writeFileSync(path.join(dir, f), files[f]);
  for (const f of gone) console.log('더는 만들지 않는 쪽(직접 확인하고 지울 것)', f);
  fs.writeFileSync(path.join(HERE, 'sitemap.xml'), next);
  const n = Object.values(all).map(b => (b.match(/<section>/g) || []).length);
  console.log('쪽', Object.keys(all).length, '고친 쪽', changed.length, '지역마다 기록', Math.min(...n), '~', Math.max(...n), '셋 미만', Object.keys(all).filter((k, i) => n[i] < 3).join(', '));
}).catch(e => { console.error(e); process.exit(1); });
