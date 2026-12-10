#!/usr/bin/env node
import { access, mkdir, readFile, writeFile } from 'node:fs/promises';
import { constants } from 'node:fs';
import { createRequire } from 'node:module';
import { homedir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { performance } from 'node:perf_hooks';

const root = fileURLToPath(new URL('../', import.meta.url));
const deck = join(root, 'deck', 'deck.html');
const out = join(root, 'deck', 'shots');
const sceneNames=['office','shatter','papercraft','alpine','clay','neonorbit','split3d','office'];
const cases=sceneNames.flatMap((scene,index)=>{
  const shot=index+1;
  const name=String(shot).padStart(2,'0');
  if(scene==='split3d') return [
    ['07-0.jpg',{shot,beat:0}],
    ['07-split-left.jpg',{shot,beat:1,split:.30}],
    ['07-1.jpg',{shot,beat:1,split:.52}],
    ['07-split-right.jpg',{shot,beat:1,split:.72}],
  ];
  const shots=Array.from({length:shot===sceneNames.length?3:2},(_,beat)=>[`${name}-${beat}.jpg`,{shot,beat}]);
  if(scene==='shatter') shots.splice(1,0,['02-tunnel.jpg',{shot,beat:1,progress:.52}]);
  if(scene==='alpine') shots.push(['04-closeup.jpg',{shot,beat:1,view:'closeup'}]);
  return shots;
});
const viewport = {width:1920, height:1080};
const report = {
  deck, browser:null, coldStartMs:null, browserReadyMs:null, shots:[], contact:null,
  pageErrors:[], consoleErrors:[], failedRequests:[], externalRequestCount:0,
  layoutProblems:[], runErrors:[], splitInteraction:null,
};

function playwright() {
  for (const base of [import.meta.url, join(process.cwd(),'package.json'),
    join(homedir(),'.claude/skills/gstack/package.json'), join(homedir(),'.codex/skills/gstack/package.json')]) {
    try { return createRequire(base)('playwright').chromium; }
    catch (error) { if (error.code !== 'MODULE_NOT_FOUND') throw error; }
  }
  throw new Error('找不到 Playwright。请在当前工程或 gstack 安装 playwright。');
}

async function launch() {
  const chromium = playwright();
  if(process.platform!=='darwin') throw new Error('实拍需要 macOS Chrome Metal');
  const opts={args:['--use-angle=metal','--disable-background-networking','--ignore-gpu-blocklist','--enable-gpu']};
  const attempts=[
    ['local-chrome',{...opts,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'}],
    ['installed-chrome',{...opts,channel:'chrome'}],
  ];
  const failures = [];
  for (const [name, options] of attempts) {
    let browser;
    try {
      browser = await chromium.launch(options);
      const probe = await browser.newPage();
      try {
        const gpu = await probe.evaluate(() => {
          const gl = document.createElement('canvas').getContext('webgl2');
          if (!gl) return null;
          const extension = gl.getExtension('WEBGL_debug_renderer_info');
          return extension ? gl.getParameter(extension.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);
        });
        if (!gpu || !/metal/i.test(gpu) || /swiftshader|llvmpipe|software/i.test(gpu))
          throw new Error('WebGL2 硬件探测未通过 ' + gpu);
        report.browser = {name, version:browser.version(), renderer:gpu, angle:'metal'};
        return browser;
      } finally { await probe.close(); }
    } catch (error) {
      failures.push(name + ' ' + error.message.split('\n')[0]);
      await browser?.close();
    }
  }
  throw new Error('浏览器启动失败\n' + failures.join('\n'));
}

async function capture(browser, expected, file, interaction) {
  const context = await browser.newContext({viewport, deviceScaleFactor:1, serviceWorkers:'block'});
  const scope=file??(interaction?'07-split-interaction':'interactive-start');
  const deckURL=pathToFileURL(deck).href;
  const allowed=url=>/^(blob:|data:)/i.test(url) || url.split(/[?#]/,1)[0]===deckURL;
  const blocked = new WeakSet();
  await context.route('**/*', async route => {
    const request = route.request();
    if (!allowed(request.url())) {
      blocked.add(request);
      await route.abort('blockedbyclient');
    } else await route.continue();
  });
  context.on('request', request => {
    if (allowed(request.url())) return;
    report.externalRequestCount++;
    report.failedRequests.push({shot:scope, url:request.url(), reason:'external request'});
  });
  context.on('requestfailed', request => {
    if (!blocked.has(request) && allowed(request.url()))
      report.failedRequests.push({shot:scope, url:request.url(), reason:request.failure()?.errorText || 'request failed'});
  });
  context.on('response', response => {
    if (allowed(response.url()) && response.status() >= 400)
      report.failedRequests.push({shot:scope, url:response.url(), reason:'HTTP ' + response.status()});
  });
  const page = await context.newPage();
  page.on('pageerror', e => report.pageErrors.push({shot:scope, message:e.message}));
  page.on('console', m => { if (m.type() === 'error') report.consoleErrors.push({shot:scope, message:m.text()}); });
  try {
    const url = pathToFileURL(deck);
    if(interaction) url.hash='7.1';
    for (const [key, value] of Object.entries(expected??{})) url.searchParams.set(key, value);
    const start = performance.now();
    await page.goto(url.href, {waitUntil:'load', timeout:60_000});
    await page.waitForFunction(() => window.__ready === true || Boolean(window.__deck?.error), null, {timeout:60_000});
    const timing = Math.round(performance.now()-start);
    const state = await page.evaluate(() => {
      if (!window.__ready) throw new Error(window.__deck?.error || '未完成首帧');
      return window.__deck.state();
    });
    if(interaction) {
      await verifySplitInteraction(page);
      return;
    }
    if(!file) {
      report.coldStartMs=timing;
      report.browserReadyMs=Math.round(state.loadedAt);
      if(state.page!==1 || state.beat!==0) throw new Error('演示未从第一页第 0 拍启动');
      const available=await page.evaluate(()=>window.__deck.slides);
      if(available.length!==sceneNames.length || available.some((s,i)=>s.scene!==sceneNames[i] ||
        s.beats!==(i===sceneNames.length-1?3:2))) throw new Error('演示页序或拍数不符');
      return;
    }
    if (state.page !== expected.shot || state.beat !== expected.beat || state.scene!==sceneNames[expected.shot-1] ||
        state.view !== (expected.view || 'wide') || state.yaw !== (expected.yaw || 0) || !state.rendered)
      report.layoutProblems.push({shot:scope, message:'定帧状态不符 ' + JSON.stringify(state)});
    const problems = await audit(page, expected);
    for (const message of problems) report.layoutProblems.push({shot:scope, message});
    await page.screenshot({path:join(out,file),type:'jpeg',quality:90,animations:'disabled'});
    report.shots.push({file, params:expected, readyMs:timing,
      ...(state.scene==='shatter'?{metrics:state.audit.metrics}:{}),
      ...(state.scene==='split3d'?{split:state.audit.metrics.split}:{})});
  } finally { await context.close(); }
}

async function verifySplitInteraction(page) {
  const read=()=>page.evaluate(()=>window.__split);
  const state=()=>page.evaluate(()=>window.__deck.state());
  const check=(ok,message)=>{if(!ok) throw new Error(message);};
  const target=page.getByRole('slider');
  const box=await target.boundingBox();
  check(box,'找不到第 7 页真实分屏手柄');
  const y=box.y+box.height/2, startX=960, leftX=640, rightX=1382;
  const entry=report.splitInteraction={before:await read(),startX,leftX,rightX,y,passed:false};
  const initial=await state();
  check(initial.page===7&&initial.beat===1&&Math.abs(entry.before-.52)<.001,'分屏交互未从第 7 页第 1 拍启动');
  check(await target.evaluate((el,{x,y})=>el.contains(document.elementFromPoint(x,y)),{x:startX,y}),
    '鼠标起点未命中分屏手柄');
  await page.mouse.move(startX,y);
  await page.mouse.down();
  await page.mouse.move(leftX,y,{steps:12});
  entry.afterLeft=await read();
  await page.waitForFunction(value=>Math.abs(window.__deck.state().audit.metrics.split-value)<.001,entry.afterLeft);
  await page.mouse.move(rightX,y,{steps:18});
  await page.mouse.up();
  entry.afterRight=await read();
  check(Math.abs(entry.afterLeft-(entry.before+(leftX-startX)/viewport.width))<.003 &&
    Math.abs(entry.afterRight-(entry.before+(rightX-startX)/viewport.width))<.003,'左右拖动未按实际鼠标位移改变分屏比例');
  await page.waitForFunction(value=>Math.abs(window.__deck.state().audit.metrics.split-value)<.001,entry.afterRight);
  await page.keyboard.press('[');
  entry.afterBracketLeft=await read();
  await page.keyboard.press(']');
  entry.afterBracketRight=await read();
  check(Math.abs(entry.afterBracketLeft-(entry.afterRight-.025))<.001 &&
    Math.abs(entry.afterBracketRight-entry.afterRight)<.001,'方括号未按预期微调分屏位置');
  await page.keyboard.press('ArrowRight');
  const forward=await state();
  await page.keyboard.press('ArrowLeft');
  const back=await state();
  entry.navigation=[[forward.page,forward.beat],[back.page,back.beat]];
  check(String(entry.navigation)==='8,0,7,1','方向键翻页受到分屏交互干扰');
  entry.passed=true;
}

function audit(page, expected) {
  return page.evaluate(({shot,beat,view,split,progress}) => {
    const issues = [];
    const active = document.querySelector('.slide.active');
    const bounds = document.querySelector('#stage').getBoundingClientRect();
    if (!active) return ['没有当前页面'];
    const visible = el => {
      const style = getComputedStyle(el);
      return style.visibility === 'visible' && style.display !== 'none' &&
        Number(style.opacity) > 0 && el.getBoundingClientRect().height > 0;
    };
    const title = [...active.querySelectorAll('h2')].filter(visible);
    const labels = [...active.querySelectorAll('.lbl')].filter(visible);
    if (title.length !== 1) issues.push('可见标题数量应为 1，实际为 ' + title.length);
    const state=window.__deck.state(), audit=state.audit;
    const scene=state.scene;
    const count=beat===1&&view!=='closeup'?({shatter:(progress??1)>.92?2:0,papercraft:3,alpine:2,clay:4,neonorbit:2}[scene]??0):0;
    if(audit.missingLabels?.length) issues.push('未能放置标签 '+audit.missingLabels.join('、'));
    const safe={left:bounds.left+92,top:bounds.top+70,right:bounds.left+1020,bottom:bounds.top+375};
    const inSafe=r=>r.left>=safe.left-1 && r.right<=safe.right+1 && r.top>=safe.top-1 && r.bottom<=safe.bottom+1;
    const toRect=b=>({left:bounds.left+b.x,right:bounds.left+b.x+b.w,top:bounds.top+b.y,bottom:bounds.top+b.y+b.h});
    const metrics=audit.metrics??{};
    if(scene==='shatter') {
      const expectedProgress=progress??beat;
      if(metrics.pieces!==42||metrics.steles!==50||metrics.heroSteles!==3||metrics.beams!==3)
        issues.push('破壁碎片、展碑或体积光数量不符');
      if(metrics.tunnelLayers!==16||metrics.dominoCount!==24)
        issues.push('门框或金色骨牌数量不等于 16 / 24');
      if(!Number.isFinite(metrics.progress)||Math.abs(metrics.progress-expectedProgress)>1e-8)
        issues.push('破壁定帧进度不符');
      if(beat===0 && !(metrics.cameraZ>0&&metrics.tunnelPassed===0&&metrics.dominoUpright===24))
        issues.push('起拍应位于墙前，24 块骨牌全部直立');
      if(progress===.52 && !(metrics.cameraZ<0&&metrics.tunnelPassed>=6&&metrics.tunnelPassed<=10&&
        metrics.dominoDown>=8&&metrics.dominoUpright>=10&&metrics.dominoDown+metrics.dominoUpright<24))
        issues.push('中段未同时呈现穿框、已倒、正在倾倒和直立的骨牌');
      if(expectedProgress===1 && !(metrics.tunnelPassed===16&&metrics.tunnelExitReveals>=1&&metrics.tunnelExitReveals<=2&&metrics.visibleDebris>=2&&
        metrics.dominoDown===24&&metrics.dominoStacked===23&&Math.abs(metrics.lastDominoAngle-88)<.01))
        issues.push('终态未穿完 16 层、保留出口门框与边缘碎片，或倒完 24 块骨牌');
    }
    if(scene==='papercraft' && (!metrics.heights || metrics.heights.some((h,i)=>Math.abs(h-[7.2,5.4,2.4][i])>1e-8)))
      issues.push('剪纸立面高度不是 7.20 / 5.40 / 2.40');
    if(scene==='alpine' && metrics.flowers!==80) issues.push('高山花朵节点数不等于 80');
    if(scene==='neonorbit' && (String(metrics.stars)!=='14,5'||String(metrics.radii)!=='4.6,2.4'))
      issues.push('双轨星体数量或半径不符');
    const directions=[...active.querySelectorAll('.split-direction')].filter(visible);
    if(scene==='split3d') {
      const fixed=split??(beat===0?.22:.52);
      if(!Number.isFinite(window.__split)||Math.abs(window.__split-fixed)>.001||
        !Number.isFinite(metrics.split)||Math.abs(metrics.split-fixed)>.001)
        issues.push('第 7 页定帧分屏位置不符');
      if(!(metrics.coldCalls>0 && metrics.warmCalls>0)) issues.push('左右场景未在同帧分别渲染');
      if(metrics.columns!==8||metrics.ribs!==16||!(metrics.coldRibs<metrics.ribs)||metrics.shadowMap!==2048)
        issues.push('建筑柱廊、左右肋条差异或软阴影规格不符');
      const handle=active.querySelector('.split-handle');
      const rect=handle?.getBoundingClientRect();
      if(!handle||!visible(handle)||!rect||Math.abs((rect.left+rect.width/2-bounds.left)/bounds.width-fixed)>.001||
        overlap(rect,safe)) issues.push('可拖手柄未对齐定帧分屏位置或压住标题');
      if(directions.length!==2) issues.push('分屏应显示两枚方向标');
    }
    if (labels.length !== count) issues.push('可见标签数量应为 ' + count + '，实际为 ' + labels.length);
    const els = [...title,...labels,...directions,...[...active.querySelectorAll('.sub,.src,.counter,.o-sub,.o-pg')].filter(visible)];
    const textRects = el => {
      if (el.matches('.lbl,.split-direction')) return [el.getBoundingClientRect()];
      const range = document.createRange();
      range.selectNodeContents(el);
      return [...range.getClientRects()].filter(r => r.width > 0 && r.height > 0);
    };
    const name = el => el.textContent.trim();
    function overlap(a,b) {
      return a.left < b.right-1 && a.right > b.left+1 && a.top < b.bottom-1 && a.bottom > b.top+1;
    }
    for (const el of els) {
      const rects = textRects(el);
      if (!rects.length) issues.push('没有文本包围盒 ' + name(el));
      if (rects.some(r => r.left < bounds.left-1 || r.right > bounds.right+1 || r.top < bounds.top-1 || r.bottom > bounds.bottom+1))
        issues.push('越界 ' + name(el));
      if (parseFloat(getComputedStyle(el).fontSize) < 24) issues.push('字号小于 24px ' + name(el));
      if (el.matches('h2') && new Set(rects.map(r => Math.round(r.top))).size > 3)
        issues.push('标题超过三行 ' + name(el));
    }
    if(scene!=='office') {
      for(const t of [...title,...els.filter(e=>e.matches('.sub'))])
        if(textRects(t).some(r=>!inSafe(r))) issues.push('标题区越界 '+name(t));
      const cores=(audit.coreRects||[]).map(toRect);
      for(const el of [...labels,...directions]) {
        const r=el.getBoundingClientRect();
        if(overlap(r,safe)) issues.push('标签进入标题安全区 '+name(el));
        if(!el.matches('.split-direction')&&cores.some(c=>overlap(r,c))) issues.push('标签压住投影主体 '+name(el));
      }
      if(scene!=='clay' && cores.some(c=>overlap(c,safe))) issues.push('主体进入标题安全区');
    }
    if(shot===8 && active.classList.contains('tilt')!==(beat===2)) issues.push('尾页 1° 只应出现在第 3 拍');
    for (const [i, a] of els.entries()) for (const b of els.slice(i+1))
      if (textRects(a).some(u => textRects(b).some(v => overlap(u,v)))) issues.push('碰撞 ' + name(a) + ' / ' + name(b));
    return issues;
  }, expected);
}

async function contactSheet(browser) {
  const cells = await Promise.all(report.shots.map(async ({file}) =>
    '<figure><img src="data:image/jpeg;base64,' + (await readFile(join(out,file))).toString('base64') +
    '"><figcaption>' + file + '</figcaption></figure>'));
  const page = await browser.newPage({viewport:{width:1942,height:1224}, deviceScaleFactor:1});
  try {
    await page.setContent(`<!doctype html><meta charset="utf-8"><style>
      body{margin:0;padding:6px;background:white;display:grid;grid-template-columns:repeat(4,478px);gap:6px;font:17px monospace}
      figure{margin:0}img{width:478px;height:auto;display:block}figcaption{padding:5px 8px;color:#151412}
      </style>${cells.join('')}`, {waitUntil:'load'});
    await page.screenshot({path:join(out,'contact.jpg'),type:'jpeg',quality:88,fullPage:true});
    report.contact = 'contact.jpg';
  } finally { await page.close(); }
}

await mkdir(out,{recursive:true});
let browser;
try {
  await access(deck, constants.R_OK);
  browser = await launch();
  try { await capture(browser,null,null); }
  catch(error) { report.runErrors.push({shot:'interactive-start',message:error.message}); }
  for (const [file, expected] of cases) {
    try { await capture(browser, expected, file); }
    catch (error) { report.runErrors.push({shot:file, message:error.message}); }
  }
  try { await capture(browser,null,null,true); }
  catch(error) { report.runErrors.push({shot:'07-split-interaction',message:error.message}); }
  if (report.shots.length) await contactSheet(browser);
} catch (error) {
  report.runErrors.push({message:error.message});
} finally {
  try { await browser?.close(); }
  catch (error) { report.runErrors.push({message:error.message}); }
  report.passed = report.shots.length === cases.length && report.contact !== null && Number.isFinite(report.coldStartMs) &&
    report.splitInteraction?.passed === true &&
    !['pageErrors','consoleErrors','failedRequests','layoutProblems','runErrors'].some(k => report[k].length)
    && report.externalRequestCount === 0;
  await writeFile(join(out,'report.json'), JSON.stringify(report,null,2) + '\n');
  console.log(JSON.stringify(report,null,2));
  process.exitCode = report.passed ? 0 : 1;
}
