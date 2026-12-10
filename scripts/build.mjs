#!/usr/bin/env node
// carl-3d-ppt build: enforce style lock CS-1, inline fonts + three.js → one offline HTML file.
// usage: node build.mjs <deck.src.html> [out.html]   → exit 1 on any error
import fs from 'node:fs';
import path from 'node:path';

const [, , inp, outArg] = process.argv;
if (!inp) { console.error('usage: node build.mjs <deck.src.html> [out.html]'); process.exit(2); }
const out = outArg || inp.replace(/\.src\.html$/, '.html');
if (path.resolve(out) === path.resolve(inp)) { console.error('输出会覆盖源文件：源文件请命名为 *.src.html，或显式给出 out.html'); process.exit(2); }
const html = fs.readFileSync(inp, 'utf8');
const { errors, warns, slides, used } = lint(html);

for (const w of warns) console.log('⚠️  ' + w);
for (const e of errors) console.log('❌ ' + e);
if (errors.length) { console.log(`\n${errors.length} 个错误，未输出。规则见 references/style-lock.md`); process.exit(1); }

const asset = f => new URL('../assets/' + f, import.meta.url);
const three = fs.readFileSync(asset('three.min.js'), 'utf8');
if (three.includes('</script')) { console.log('❌ three.min.js 含 </script，不能内联'); process.exit(1); }
const FONTS = [['Unbounded', 'Unbounded.woff2'], ['Geist', 'Geist.woff2'], ['Geist Mono', 'GeistMono.woff2']];
const fontCss = FONTS.map(([fam, f]) => `@font-face{font-family:'${fam}';src:url(data:font/woff2;base64,${fs.readFileSync(asset('fonts/' + f)).toString('base64')}) format('woff2');font-weight:100 900;font-display:block}`).join('\n');
const final = html.replace('/*FONTS*/', () => fontCss).replace('<!--THREE-->', () => three);
fs.writeFileSync(out, final);
console.log(JSON.stringify({ out: path.resolve(out), slides: slides.length, beats: slides.reduce((a, s) => a + s.beats, 0), scenes: used, kb: Math.round(final.length / 1024), warnings: warns.length }, null, 1));

export function lint(src) {
  const html = src.replace(/<!--(?!THREE-->)[\s\S]*?-->/g, '');
  const errors = [], warns = [];
  const err = m => errors.push(m), warn = m => warns.push(m);
  const BUILTIN = ['office', 'tower', 'gears', 'swarm', 'dominoes', 'calendar', 'lamp', 'aim', 'bars', 'globe'];
  const WORLDS = ['office', 'studio', 'dusk', 'night', 'void', 'poster'];
  const PAINTS = ['sun', 'salmon', 'mint', 'red', 'cream'];
  const LAYOUTS = ['TL', 'BL', 'ML', 'OFFICE'];
  const SIZE = { xl: 11, '': 15, s: 20 };   // max visual chars per headline line at 108 / 80 / 58px

  // custom scenes
  const custom = {};
  for (const m of html.matchAll(/<script type="text\/scene"([^>]*)>([\s\S]*?)<\/script>/g)) {
    const name = (m[1].match(/data-name="([^"]+)"/) || [])[1];
    if (!name) { err('<script type="text/scene"> 缺 data-name'); continue; }
    if (BUILTIN.includes(name) && !/data-override/.test(m[1])) err(`自定义场景 ${name} 和内置场景重名：换个名字，或加 data-override 表示有意覆盖`);
    const w = (m[1].match(/data-world="([^"]+)"/) || [])[1];
    if (w && !WORLDS.includes(w)) err(`自定义场景 ${name} 的 data-world="${w}" 不存在，可选：${WORLDS.join(' ')}`);
    try { new Function('return (' + m[2] + ')'); } catch (e) { err(`自定义场景 ${name} 语法错误：${e.message}`); }
    custom[name] = true;
  }
  const SCENES = [...BUILTIN, ...Object.keys(custom)];

  const slideRe = /<section\s+class="slide"([^>]*)>([\s\S]*?)<\/section>/g;
  const slides = [...html.matchAll(slideRe)].map((m, i) => {
    const attrs = Object.fromEntries([...m[1].matchAll(/data-([\w-]+)="([^"]*)"/g)].map(a => [a[1], a[2]]));
    const body = m[2];
    const steps = [...body.matchAll(/data-step(?:="(\d*)")?/g)].length;
    const only = Math.max(0, ...[...body.matchAll(/data-only="(\d+)"/g)].map(x => +x[1] + 1));
    return { n: i + 1, attrs, body, beats: Math.max(+(attrs.beats || 1), steps + 1, only) };
  });
  if (!slides.length) err('没有找到 <section class="slide">：每页必须是 #stage 下的 <section class="slide">');
  const used = {};
  const bookend = !/<body[^>]*data-bookend="off"/.test(html);

  for (const s of slides) {
    const a = s.attrs, tag = `第 ${s.n} 页`, sc = a.scene, lay = a.layout;
    if (!lay || !LAYOUTS.includes(lay)) err(`${tag} data-layout="${lay || ''}" 未登记：只能用 ${LAYOUTS.join(' / ')}（标题左上 / 左下 / 左中 / 无聊模板）`);
    if (!sc) err(`${tag} 缺 data-scene：每页都要有一个场景（隐喻），office 也算`);
    else if (!SCENES.includes(sc)) err(`${tag} data-scene="${sc}" 不存在。内置：${BUILTIN.join(' ')}；或在文件里写 <script type="text/scene" data-name="${sc}">`);
    if (sc) used[sc] = (used[sc] || 0) + 1;
    if ((sc === 'office') !== (lay === 'OFFICE')) err(`${tag} office 场景和 OFFICE 版式必须成对出现`);
    for (const w of [a.world, ...(a.worlds || '').split('|')].filter(Boolean)) if (!WORLDS.includes(w)) err(`${tag} 世界 "${w}" 不存在，可选：${WORLDS.join(' ')}`);
    if (a.paint && !PAINTS.includes(a.paint)) err(`${tag} data-paint="${a.paint}" 不在色板里，可选：${PAINTS.join(' ')}`);
    if (s.beats > 4) err(`${tag} 有 ${s.beats} 拍：一页最多 4 拍，多了拆成两页`);

    // headline: one per beat, short
    const h2s = [...s.body.matchAll(/<h2([^>]*)>([\s\S]*?)<\/h2>/g)];
    if (lay !== 'OFFICE' && !h2s.length) err(`${tag} 没有 <h2> 标题：每页一句话标题，就是这页的论点`);
    if (h2s.length > 1 && h2s.some(h => !/data-only=/.test(h[1]))) err(`${tag} 有 ${h2s.length} 个 <h2>：同一页多句标题只能放在 .swap 里、每句带 data-only="拍号"`);
    for (const h of h2s) {
      const cls = (h[1].match(/class="([^"]*)"/) || [, ''])[1], tier = /\bxl\b/.test(cls) ? 'xl' : /\bs\b/.test(cls) ? 's' : '';
      const lines = h[2].replace(/<(?!br)[^>]+>/g, '').split(/<br\s*\/?>/);
      if (lines.length > 3) err(`${tag} 标题 ${lines.length} 行：最多 3 行`);
      for (const l of lines) {
        const wv = [...l.replace(/&[a-z]+;/g, 'x').trim()].reduce((n, c) => n + (/[　-鿿＀-￯]/.test(c) ? 1 : .56), 0);
        if (wv > SIZE[tier]) err(`${tag} 标题这一行太长（约 ${Math.round(wv)} 字宽，上限 ${SIZE[tier]}）：「${l.trim().slice(0, 24)}」——用 <br> 断行，或换小一档 class="s"`);
      }
      if (/\d/.test(h[2]) && !s.srcWarned && !/class="src"/.test(s.body) && !/(来源|出处|示例|示意|计算|估算|source)/i.test(s.body) && (s.srcWarned = 1)) warn(`${tag} 标题里有数字，但这页没写出处：加 <p class="src">，或在备注里写清来源/示例/计算`);
    }
    if (!/<aside class="notes">[\s\S]*?\S[\s\S]*?<\/aside>/.test(s.body)) warn(`${tag} 没有讲稿备注 <aside class="notes">（舞台提示写在括号里）`);

    // locked tokens: no literal fonts / colors inside slides
    for (const st of s.body.matchAll(/style="([^"]*)"/g)) {
      if (/font-family/.test(st[1])) err(`${tag} 行内写了 font-family：字体锁定为 display / text / mono / office 四个变量，用 class`);
      if (/#[0-9a-fA-F]{3,8}\b|rgba?\(/.test(st[1])) err(`${tag} 行内写了颜色「${st[1].slice(0, 40)}」：颜色只许用 var(--ink|--paper|--accent)，或换场景的 world/paint`);
      for (const f of st[1].matchAll(/font-size\s*:\s*(\d+(?:\.\d+)?)px/g)) if (+f[1] < 24) err(`${tag} font-size:${f[1]}px：最小 24px，放不下就拆页`);
    }
  }
  for (let i = 1; i < slides.length; i++) {
    const A = slides[i - 1].attrs, B = slides[i].attrs;
    if (A.scene && A.scene === B.scene && A.scene !== 'office') warn(`第 ${i} 和 ${i + 1} 页是同一个场景 ${A.scene}：相邻页换一个隐喻`);
  }
  if (bookend && slides.length >= 3) {
    if (slides[0].attrs.scene !== 'office') err('第 1 页不是 office：CS-1 用无聊模板开场（不要时在 <body> 加 data-bookend="off"）');
    if (slides[slides.length - 1].attrs.scene !== 'office') err('最后一页不是 office：CS-1 用无聊模板收尾，呼应开场（不要时在 <body> 加 data-bookend="off"）');
  }

  // global CSS rules
  const hue = hex => { const n = parseInt(hex.length === 3 ? hex.replace(/./g, c => c + c) : hex.slice(0, 6), 16), r = (n >> 16 & 255) / 255, g = (n >> 8 & 255) / 255, b = (n & 255) / 255, mx = Math.max(r, g, b), mn = Math.min(r, g, b), d = mx - mn;
    if (d < .2) return -1; const h = mx === r ? ((g - b) / d) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4; return (h * 60 + 360) % 360; };
  for (const m of html.matchAll(/(linear|radial|conic)-gradient\(([^;{}]*)\)/g)) {
    const hues = [...m[2].matchAll(/#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b/g)].map(h => hue(h[1])).filter(h => h >= 0);
    if (hues.some(h => h >= 200 && h <= 320)) err(`渐变里有蓝紫色（${m[0].slice(0, 60)}…）：设计铁律禁用蓝紫渐变`);
  }
  for (const m of html.matchAll(/border-radius\s*:\s*([^;"}]+)/g)) if (!/^\s*0(px)?\s*$/.test(m[1])) warn(`border-radius:${m[1].trim()}：设计系统是 0 圆角`);
  if (/\.slide[^{]*\{[^}]*display\s*:\s*none/.test(html)) err('.slide 用了 display:none：切页只用 .active，否则画布量不到尺寸');
  const accents = new Set([...html.matchAll(/--accent\s*:\s*(#[0-9a-fA-F]{3,6})/g)].map(m => m[1].toLowerCase()));
  if (accents.size > 4) warn('强调色超过预设：一份 deck 只用一个强调色，在 <body data-accent> 里选');

  // runtime integrity
  if (!html.includes('<script type="text/plain" id="three-src"><!--THREE--></script>')) err('three-src 占位丢了：从 assets/template.html 拷回 <script type="text/plain" id="three-src"><!--THREE--></script>');
  if (!html.includes('<style id="fonts">/*FONTS*/</style>')) err('字体占位丢了：从模板拷回 <style id="fonts">/*FONTS*/</style>');
  if (!html.includes('/* ============ carl-3d-ppt runtime ============ */')) err('运行时脚本丢了：不要删模板底部的 <script type="module">');
  for (const m of html.matchAll(/(?:src|href)="(https?:\/\/[^"]+)"/g)) warn(`外部资源 ${m[1]}：离线演讲时会缺，能内联就内联`);
  return { errors, warns, slides, used };
}
