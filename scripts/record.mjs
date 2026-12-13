#!/usr/bin/env node
// carl-3d-ppt record: render the full timed 3D deck deterministically to MP4 (with muxed voice/BGM or cue-click track)
// + transition audit keyframes for native audio-video self-review (e.g. GPT-6.3 Astra Persistent mode).
// usage: node record.mjs <deck.html> [outDir] [--fps 24] [--width 1280] [--height 720] [--audio mix.mp3] [--max-sec 90]
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { createRequire } from 'node:module';
import { spawn, execFileSync } from 'node:child_process';
import { pathToFileURL } from 'node:url';

const args = process.argv.slice(2);
const pos = [];
const opts = { fps: 24, width: 1280, height: 720, audio: '', maxSec: 0 };
for (let i = 0; i < args.length; i++) {
  const a = args[i];
  if (a === '--fps') opts.fps = Math.max(8, Math.min(60, +args[++i] || 24));
  else if (a === '--width') opts.width = Math.max(640, +args[++i] || 1280);
  else if (a === '--height') opts.height = Math.max(360, +args[++i] || 720);
  else if (a === '--audio') opts.audio = args[++i] || '';
  else if (a === '--max-sec') opts.maxSec = Math.max(0, +args[++i] || 0);
  else pos.push(a);
}
const [deck, outArg] = pos;
if (!deck) {
  console.error('usage: node record.mjs <deck.html> [outDir] [--fps 24] [--width 1280] [--height 720] [--audio mix.mp3] [--max-sec N]');
  process.exit(2);
}

const outDir = path.resolve(outArg || path.join(path.dirname(path.resolve(deck)), 'video_audit'));
fs.mkdirSync(outDir, { recursive: true });
const kfDir = path.join(outDir, 'keyframes');
fs.rmSync(kfDir, { recursive: true, force: true });
fs.mkdirSync(kfDir, { recursive: true });

let chromium;
for (const base of [process.cwd() + '/', process.env.HOME + '/.claude/skills/gstack/']) {
  try { ({ chromium } = createRequire(base)('playwright')); break; } catch {}
}
if (!chromium) { console.error('找不到 playwright：在 ~/.claude/skills/gstack 里有一份，或在当前目录 npm i playwright'); process.exit(2); }

const gpu = process.platform === 'darwin' ? ['--use-angle=metal'] : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'];
const launchOpts = { args: [...gpu, '--ignore-gpu-blocklist', '--enable-gpu'] };
let browser;
try { browser = await chromium.launch(launchOpts); }
catch { browser = await chromium.launch({ ...launchOpts, channel: 'chrome' }); }

const page = await browser.newPage({ viewport: { width: opts.width, height: opts.height } });
const url = pathToFileURL(path.resolve(deck)).href;
const errs = [];
const extReqs = [];
page.on('pageerror', e => errs.push(e.message));
page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
page.on('request', req => {
  const u = req.url();
  if (/^https?:\/\//.test(u)) extReqs.push(u);
});

await page.goto(url + '?record=1');
await page.waitForFunction('window.__ready === true', null, { timeout: 60000 });
await page.evaluate(() => document.fonts.ready);

const info = await page.evaluate(() => window.__deckInfo());
const duration = opts.maxSec > 0 ? Math.min(info.duration, opts.maxSec) : info.duration;
const totalFrames = Math.max(1, Math.ceil(duration * opts.fps));

// Extract embedded data-URI audio tracks if present and no --audio override was passed
const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), 'c3p-rec-'));
const writeDataUri = (uri, stem) => {
  const m = /^data:audio\/([^;]+);base64,(.+)$/.exec(uri || '');
  if (!m) return null;
  const ext = m[1].includes('mpeg') ? '.mp3' : m[1].includes('wav') ? '.wav' : m[1].includes('mp4') ? '.m4a' : '.audio';
  const f = path.join(tmpDir, stem + ext);
  fs.writeFileSync(f, Buffer.from(m[2], 'base64'));
  return f;
};

let audioPath = opts.audio ? path.resolve(opts.audio) : null;
let audioSource = audioPath ? 'cli' : 'none';
if (!audioPath) {
  const embedded = await page.evaluate(() => {
    const el = document.getElementById('deck-cues');
    if (!el || !el.textContent.trim()) return null;
    try {
      const c = JSON.parse(el.textContent);
      return { audio: c.audio || '', bgm: c.bgm || '', bgmGain: c.bgmGain ?? 0.22 };
    } catch { return null; }
  });
  if (embedded) {
    const voiceF = writeDataUri(embedded.audio, 'voice');
    const bgmF = writeDataUri(embedded.bgm, 'bgm');
    if (voiceF && bgmF) {
      const mixed = path.join(tmpDir, 'mixed.wav');
      execFileSync('ffmpeg', [
        '-loglevel', 'error', '-y',
        '-i', voiceF, '-stream_loop', '-1', '-i', bgmF,
        '-filter_complex', `[1:a]volume=${embedded.bgmGain}[b];[0:a][b]amix=inputs=2:duration=first:normalize=0[a]`,
        '-map', '[a]', '-t', String(duration), mixed,
      ]);
      audioPath = mixed;
      audioSource = 'embedded-voice+bgm';
    } else if (voiceF) {
      audioPath = voiceF;
      audioSource = 'embedded-voice';
    } else if (bgmF) {
      audioPath = bgmF;
      audioSource = 'embedded-bgm';
    }
  }
}

// Synthesize a clean cue-click reference track when no audio track exists so audio-video models can hear exact beat timing
if (!audioPath) {
  const sr = 22050, totalSamples = Math.ceil(duration * sr);
  const pcm = new Int16Array(totalSamples);
  for (const c of info.cues) {
    if (c.t >= duration) break;
    const start = Math.floor(c.t * sr);
    const freq = (c.beat || 0) === 0 ? 520 : 880;
    const len = Math.floor(sr * 0.09);
    for (let i = 0; i < len && start + i < totalSamples; i++) {
      const env = Math.exp(-i / (sr * 0.025));
      const s = Math.sin(2 * Math.PI * freq * (i / sr)) * env * 0.22;
      pcm[start + i] = Math.max(-32767, Math.min(32767, pcm[start + i] + Math.round(s * 32767)));
    }
  }
  const wav = Buffer.alloc(44 + pcm.byteLength);
  wav.write('RIFF', 0); wav.writeUInt32LE(36 + pcm.byteLength, 4); wav.write('WAVE', 8);
  wav.write('fmt ', 12); wav.writeUInt32LE(16, 16); wav.writeUInt16LE(1, 20); wav.writeUInt16LE(1, 22);
  wav.writeUInt32LE(sr, 24); wav.writeUInt32LE(sr * 2, 28); wav.writeUInt16LE(2, 32); wav.writeUInt16LE(16, 34);
  wav.write('data', 36); wav.writeUInt32LE(pcm.byteLength, 40);
  Buffer.from(pcm.buffer).copy(wav, 44);
  audioPath = path.join(tmpDir, 'cue_clicks.wav');
  fs.writeFileSync(audioPath, wav);
  audioSource = 'synthesized-cue-clicks';
}

const mp4Path = path.join(outDir, 'preview.mp4');
const ffArgs = [
  '-loglevel', 'error', '-y',
  '-f', 'image2pipe', '-vcodec', 'mjpeg', '-framerate', String(opts.fps), '-i', 'pipe:0',
  '-i', audioPath,
  '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'veryfast', '-crf', '20',
  '-c:a', 'aac', '-b:a', '128k', '-shortest',
  '-movflags', '+faststart',
  mp4Path,
];
const ff = spawn('ffmpeg', ffArgs, { stdio: ['pipe', 'inherit', 'pipe'] });
let ffErr = '';
ff.stderr.on('data', d => { ffErr += d.toString(); });

// Pick audit keyframe indices: right after each cue transition (+0.35s mid-motion & +1.35s settled)
const keyframeFrames = new Map();
for (let ci = 0; ci < info.cues.length; ci++) {
  const c = info.cues[ci];
  if (c.t > duration) break;
  const fMid = Math.min(totalFrames - 1, Math.round((c.t + 0.35) * opts.fps));
  const fSet = Math.min(totalFrames - 1, Math.round((c.t + 1.35) * opts.fps));
  if (!keyframeFrames.has(fMid)) keyframeFrames.set(fMid, `c${String(ci + 1).padStart(2, '0')}-mid.jpg`);
  if (!keyframeFrames.has(fSet)) keyframeFrames.set(fSet, `c${String(ci + 1).padStart(2, '0')}-set.jpg`);
}

const captionRuns = [];
let activeCap = '', capStartFrame = 0;
const revealFirstSeen = {};

for (let f = 0; f < totalFrames; f++) {
  const t = f / opts.fps;
  const st = await page.evaluate(sec => window.__seek(sec), t);
  const cap = (st && st.caption) || '';
  if (cap !== activeCap) {
    if (activeCap) captionRuns.push({ text: activeCap, startFrame: capStartFrame, frames: f - capStartFrame, startSec: +(capStartFrame / opts.fps).toFixed(2) });
    activeCap = cap;
    capStartFrame = f;
  }
  if (st && Array.isArray(st.revealed)) {
    for (const rk of st.revealed) {
      if (revealFirstSeen[rk] === undefined) revealFirstSeen[rk] = +t.toFixed(2);
    }
  }
  const jpg = await page.screenshot({ type: 'jpeg', quality: 86 });
  if (keyframeFrames.has(f)) {
    fs.writeFileSync(path.join(kfDir, keyframeFrames.get(f)), jpg);
  }
  if (!ff.stdin.write(jpg)) {
    await new Promise(res => ff.stdin.once('drain', res));
  }
}
if (activeCap) captionRuns.push({ text: activeCap, startFrame: capStartFrame, frames: totalFrames - capStartFrame, startSec: +(capStartFrame / opts.fps).toFixed(2), atEnd: true });
const captionFlickers = captionRuns.filter(r => !r.atEnd && r.frames < 8);
ff.stdin.end();
const ffCode = await new Promise(res => ff.on('close', res));
await browser.close();

let auditContact = null;
const kfList = fs.readdirSync(kfDir).filter(f => f.endsWith('.jpg')).sort();
if (kfList.length) {
  try {
    const cols = 4;
    const rows = Math.ceil(kfList.length / cols);
    const listFile = path.join(tmpDir, 'kf_list.txt');
    fs.writeFileSync(listFile, kfList.map(f => `file '${path.join(kfDir, f).replace(/'/g, "'\\''")}'`).join('\n') + '\n');
    execFileSync('ffmpeg', [
      '-loglevel', 'error', '-y',
      '-f', 'concat', '-safe', '0', '-i', listFile,
      '-vf', `scale=480:270:force_original_aspect_ratio=decrease,pad=480:270:(ow-iw)/2:(oh-ih)/2:white,tile=${cols}x${rows}:padding=6:color=white`,
      '-frames:v', '1',
      path.join(outDir, 'audit_keyframes.jpg'),
    ]);
    auditContact = path.join(outDir, 'audit_keyframes.jpg');
  } catch {}
}

fs.rmSync(tmpDir, { recursive: true, force: true });

const report = {
  deck: path.resolve(deck),
  mp4: mp4Path,
  auditContact,
  duration: +duration.toFixed(2),
  fps: opts.fps,
  resolution: `${opts.width}x${opts.height}`,
  frames: totalFrames,
  cues: info.cues.length,
  audioSource,
  revealFirstSeen,
  captionFlickers,
  externalRequestCount: extReqs.length,
  pageErrors: [...new Set(errs)],
  passed: ffCode === 0 && errs.length === 0 && extReqs.length === 0 && captionFlickers.length === 0,
};
fs.writeFileSync(path.join(outDir, 'record.json'), JSON.stringify(report, null, 2));
if (ffCode !== 0) {
  console.error('ffmpeg 编码失败:\n' + ffErr);
  process.exit(1);
}
console.log(JSON.stringify(report, null, 2));
process.exit(report.passed ? 0 : 1);
