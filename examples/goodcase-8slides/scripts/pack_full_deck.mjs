#!/usr/bin/env node
import { existsSync } from 'node:fs';
import { readFile, writeFile, rename } from 'node:fs/promises';
import { homedir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('../', import.meta.url));
const repoAssets = join(root, '..', '..', 'assets');
const skill = existsSync(join(repoAssets, 'three.min.js')) ? repoAssets : join(homedir(), '.codex', 'skills', 'carl-3d-ppt', 'assets');
const dest = join(root, 'deck/deck.html');
const fonts = [
  ['Unbounded', 'Unbounded.woff2', '300 900'],
  ['Geist', 'Geist.woff2', '100 900'],
  ['Geist Mono', 'GeistMono.woff2', '100 900'],
];
const local = name => readFile(join(root, name));
const utf8 = buf => buf.toString('utf8');
const b64 = buf => buf.toString('base64');
const safeJson = value => JSON.stringify(value).replaceAll('<', '\\u003c');

function validateGLB(buf, poses, kind, limit) {
  if (buf.length < 28 || buf.length > limit || buf.toString('ascii', 0, 4) !== 'glTF' ||
      buf.readUInt32LE(4) !== 2 || buf.readUInt32LE(8) !== buf.length || buf.readUInt32LE(16) !== 0x4e4f534a)
    throw new Error(kind + ' 需要 ≤ ' + limit + ' 字节的 glTF 2.0 GLB');
  const chunk = buf.readUInt32LE(12);
  if (chunk > buf.length - 28 || buf.readUInt32LE(24 + chunk) !== 0x004e4942 ||
      buf.readUInt32LE(20 + chunk) + 28 + chunk !== buf.length)
    throw new Error('GLB JSON/BIN 分块无效');
  const gltf = JSON.parse(utf8(buf.subarray(20, 20 + chunk)));
  if (gltf.buffers?.length !== 1 || gltf.buffers[0].uri !== undefined ||
      !gltf.images?.length || gltf.images.some(i => i.uri !== undefined || i.mimeType !== 'image/jpeg' || !Number.isInteger(i.bufferView)))
    throw new Error('GLB 必须内嵌所有缓冲和 JPEG 贴图');
  const names = new Set(gltf.nodes.map(n => n.name));
  const vector = (x,n) => Array.isArray(x) && x.length===n && x.every(Number.isFinite);
  const cameraOK=c=>c && vector(c.position,3) && vector(c.target,3) && vector(c.bounds,4) &&
    c.bounds[1]>c.bounds[0] && c.bounds[3]>c.bounds[2] && c.near>0 && c.far>c.near &&
    c.distance>0 && Number.isFinite(c.azimuth) && Number.isFinite(c.elevation);
  if(poses.coordinateSystem!=='glTF Y-up' || !['beat0','beat1','closeup'].every(k=>cameraOK(poses.cameras?.[k])))
    throw new Error(kind + ' 缺少有效的两拍与特写机位');
  if(kind==='alpine') {
    for(const name of ['AlpineRoot','AlpineTerrain','WalnutBase','AlpineClouds','AlpineFlowers','Anchor_46','Anchor_89'])
      if(!names.has(name)) throw new Error('alpine GLB 缺少节点 '+name);
    const flowerNodes=gltf.nodes.filter(n=>/^Bloom_\d{2}_\d{2}$/.test(n.name||''));
    const baked=gltf.materials.filter(m=>m.normalTexture&&m.occlusionTexture);
    if(gltf.images.length!==4 || baked.length!==2 || poses.flowerCount!==80 || flowerNodes.length!==80 ||
       !['Anchor_46','Anchor_89'].every(k=>poses.anchors?.[k]?.parent==='AlpineRoot' &&
         vector(poses.anchors[k].position,3)))
      throw new Error('alpine 缺少两套法线/AO、80 朵花或两个评分锚点');
    return;
  }
  if (poses.coordinateSystem !== 'glTF Y-up' || poses.beats?.length !== 2 || poses.samples?.length < 2 ||
      !poses.movingNodes?.length || Object.keys(poses.anchors || {}).length !== 4 ||
      !['beat0','beat1','closeup'].every(k => poses.cameras?.[k]?.bounds?.length === 4) ||
      poses.gears?.Obj03_Gear_Main !== 10 || poses.gears?.Obj03_Gear_Sub !== 6)
    throw new Error('clay_poses.json 缺少两拍、机位、四个锚点或 10:6 齿轮');
  for (const name of ['ClayTray', ...poses.movingNodes, ...Object.keys(poses.anchors), ...Object.keys(poses.gears)])
    if (!names.has(name)) throw new Error('GLB 缺少 JSON 引用的节点 ' + name);
  if (!gltf.materials.some(m => m.name === 'Mat_LensGlass') ||
      !gltf.materials.some(m => m.normalTexture && m.occlusionTexture))
    throw new Error('GLB 缺少独立玻璃、微法线或 AO');
}

function assertImports(source, known, label) {
  const imports = [...source.matchAll(/^\s*(?:import\s+['"]|\}\s*from\s*['"]|import\s+[^\n]+?\s+from\s*['"]|export\s+[^\n]+?\s+from\s*['"])([^'"]+)['"]/gm)]
    .map(match => match[1]);
  if (imports.some(s => !known.includes(s)) || known.some(s => !imports.includes(s)))
    throw new Error(label + ' 的 ESM 依赖与离线解析表不符 ' + JSON.stringify(imports));
}

async function main() {
  const [src, three, loader, geometry, skeleton, clay, clayBuf, alpine, alpineBuf, ...fontBufs] = await Promise.all([
    local('deck/deck.src.html'), readFile(join(skill, 'three.min.js')),
    readFile(join(skill, 'GLTFLoader.js')), readFile(join(skill, 'BufferGeometryUtils.js')), readFile(join(skill, 'SkeletonUtils.js')),
    local('assets/clay_textured.glb'), local('assets/clay_poses.json'),
    local('assets/alpine_textured.glb'), local('assets/alpine_poses.json'),
    ...fonts.map(([, file]) => readFile(join(skill, 'fonts', file))),
  ]);
  const clayPoses=JSON.parse(utf8(clayBuf)), alpinePoses=JSON.parse(utf8(alpineBuf));
  validateGLB(clay,clayPoses,'clay',4_500_000);
  validateGLB(alpine,alpinePoses,'alpine',3_500_000);
  assertImports(utf8(three), [], 'Three.js');
  assertImports(utf8(geometry), ['three'], 'BufferGeometryUtils');
  assertImports(utf8(skeleton), ['three'], 'SkeletonUtils');
  assertImports(utf8(loader), ['three', '../utils/BufferGeometryUtils.js', '../utils/SkeletonUtils.js'], 'GLTFLoader');
  if (!/^[\s\S]{0,200}["']187["']/.test(utf8(three)) || !/\bas REVISION\b/.test(utf8(three)))
    throw new Error('离线加载器需要匹配 Three.js r187 ESM');
  let html = utf8(src);
  const pages=[...html.matchAll(/<section\b[^>]*\bdata-scene="([^"]+)"[^>]*\bdata-beats="(\d+)"[^>]*>/g)]
    .map(([,scene,beats])=>scene+':'+beats);
  const expected=['office:2','shatter:2','papercraft:2','alpine:2','clay:2','neonorbit:2','split3d:2','office:3'];
  if(pages.join()!==expected.join())
    throw new Error('8 页顺序或拍数不符，应为 '+expected.join(' / ')+'，实际为 '+pages.join(' / '));
  const embedded = {
    '/*__FONTS__*/': fonts.map(([name,, weight], i) =>
      `@font-face{font-family:'${name}';src:url(data:font/woff2;base64,${b64(fontBufs[i])}) format('woff2');font-weight:${weight};font-display:block}`).join('\n'),
    '__THREE_B64__': b64(three), '__GEOMETRY_B64__': b64(geometry), '__SKELETON_B64__': b64(skeleton),
    '__LOADER_B64__': b64(loader),
    '__CLAY_MODEL_B64__': b64(clay), '__CLAY_POSES_JSON__': safeJson(clayPoses),
    '__ALPINE_MODEL_B64__': b64(alpine), '__ALPINE_POSES_JSON__': safeJson(alpinePoses),
  };
  for (const [token, content] of Object.entries(embedded)) {
    if (html.split(token).length !== 2) throw new Error('占位符应恰好出现一次 ' + token);
    html = html.replace(token, () => content);
  }
  const tmp = join(dirname(dest), '.deck.html.' + process.pid);
  await writeFile(tmp, html);
  await rename(tmp, dest);
  console.log(`deck/deck.html ${Buffer.byteLength(html).toLocaleString()} bytes · alpine ${alpine.length.toLocaleString()} bytes · clay ${clay.length.toLocaleString()} bytes`);
}

main().catch(error => { console.error(error.message); process.exitCode = 1; });
