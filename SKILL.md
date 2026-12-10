---
name: carl-3d-ppt
description: 卡尔默认的 PPT 制作方式。把任何演示、幻灯片、PPT、deck、演讲稿、汇报、路演、keynote、slides 做成一个 100% 离线单文件 HTML：每页是一个独立布光的真三维世界（Three.js 实时渲染 + 可选 Blender 烘焙 GLB 内联），翻页是镜头飞入或场景切换，文字层按风格锁 CS-1 守住可读性骨架，场景层一页一画风自由创作。用户只要说做 PPT、做个演示、做几页幻灯片、把这个讲成一个 talk，就用它。只有用户点名要 .pptx 文件、要 claude.ai 的 Slides 类型、或点名别的 PPT skill 时才不用。
---

# carl-3d-ppt

产物是一个 100% 离线单文件 `deck.html`，双击就能演，零外部网络请求。四件事决定成败：**锁排印骨架、一页一画风实物隐喻、高精资产先验灰模再上材质、成片后用显卡实拍逐帧复查。**

开工前先读 `references/style-lock.md`。文字层硬约束由 `build.mjs` 守门。

## 流程

### 1. 定论点和节拍表（先写在对话里，不写代码）

从用户的话里拿到主题、听众、时长、素材。缺了就按默认走：中文，8 到 12 页，15 分钟，不停下来问。

先写一句全场论点，再写节拍表，每页一行：

| 页 | 标题（一句话论点） | 画风世界与实物隐喻 | 唯一的数字和出处 | 制作路线（Three.js / Blender GLB） | 拍 |
|---|---|---|---|---|---|

写节拍表时逐行自问：
- **几何是否诚实编码数据？** 比例→同基线严格等比高度（如 `24:18:8`）；倍数→真实齿数比或双星环清晰点数（绝不把小数字的环画得比大数字更大）；数量→镜头拉远时可直观感知的展碑或矩阵；方向误差→实时算出来的偏角光束。
- **是否避免了「全篇方块」？** 整份 PPT 最多允许 1–2 页出现方块/柱子/卡片，其余页强制切换到有机或跨风格实物（如破壁隧道 + 连锁多米诺、镂空剪纸剧场、高山野花微缩、手工软陶工作台、发光双轨星系、真 3D 拖拽分屏）。
- **首尾呼应**：第 1 页和最后一页是 `office` 无聊模板，开头某拍选择框亮起现场打字改写，结尾埋一个回扣（`data-tilt` 轻歪 1 度）。

### 2. 起文件与选路线

**轻量快速单文件（默认，1 MB 左右）**：
```bash
mkdir -p ~/Downloads/<slug> && cp ~/.claude/skills/carl-3d-ppt/assets/template.html ~/Downloads/<slug>/deck.src.html
```
模板已内置三点棚拍光 + 程序柔光棚 PMREM 环境反射 + 手写电影合成后处理（色调映射、轻辉光、微颗粒、暗角）+ `K.bevelBox(w,h,d,r,segs)` 真实倒角方块 + `K.contactShadow(w,d,op)` 底面接触阴影。

**电影级高精多画风路线（参考 `examples/goodcase-8slides/`）**：
- **有机/手工高精度页**（如高山微缩地形、软陶手办工作台）：用 Blender 5.2+ Python 脚本建真高模 → **先出纯灰模（无色、无光效）验收剪影**（不看字一眼认不出物件不准进材质阶段）→ 烘焙切线法线与接缝 AO（JPEG 压缩嵌入 GLB，单件 ≤ 3.5 MB）→ 通过 `assets/GLTFLoader.js` 将 Base64 GLB 转为 `ArrayBuffer` 离线解析进单文件 HTML。
- **程序化/交互特效页**（如 Voronoi 破壁冲进 16 层隧道 + 24 块金色多米诺、镂空剪纸、自定义 GLSL 双轨星系、真 `setScissor` 鼠标左右拖动 3D 分屏）：用 Three.js 独立场景 + 独立灯光与曝光直接编写，绝不互相串光。
- **多模型分工建议**：总控负责定论点、分镜、标题安全区、规格书与逐轮视觉验收；工程搭档（如 Codex）负责写可复跑的 Blender Python 资产脚本、Three.js 场景/Shader 与自动验收脚本，并在总控整合后独立审查反例。

### 3. 写页面和场景（模板快速路径）

每页一个 `<section class="slide">`：

```html
<section class="slide" data-scene="dominoes" data-world="studio" data-layout="TL" data-beats="3" data-ratio="1.5" data-count="9">
  <div class="swap">
    <h2 data-only="0" data-type>每一块，只比前一块<br>大 1.5 倍。</h2>
    <h2 data-only="1">推一下。</h2>
  </div>
  <p class="src">计算：1.5⁸ ≈ 25.6</p>
  <aside class="notes">要说的话。（括号里写动作：停顿、按键。）</aside>
</section>
```

自定义场景写在 `<script type="text/scene" data-name="..." data-world="...">` 里，可用 `K` 工具包：
`THREE`、`std(色,粗糙,金属)`、`flat(色)`、`mesh(geo,mat)`、`tex(w,h,draw)`、`glow(色,大小)`、`bevelBox(w,h,d,r,segs)`、`contactShadow(w,d,op)`、`ease`、`damp(a,b,dt,r)`、`fmt`、`nums`、`rnd`、`ACC`、`INK`、`PAPER`、`FLOOR`（-5）、`sfx('thud'|'tick')`。

### 4. 构建

```bash
node ~/.claude/skills/carl-3d-ppt/scripts/build.mjs ~/Downloads/<slug>/deck.src.html
```

内联字体和 Three.js，输出 `deck.html`。有 ❌ 就按提示改到零错误；⚠️ 逐条判断。若含内联 GLB，可参考 `examples/goodcase-8slides/scripts/pack_full_deck.mjs` 打包并校验 GLB 节点、贴图与零外网请求。

### 5. 出片自检（必须肉眼读图！）

```bash
node ~/.claude/skills/carl-3d-ppt/scripts/shoot.mjs ~/Downloads/<slug>/deck.html
```

自动用本机 Chrome Metal GPU（无头模式）渲染每页每拍，写出 `shots/NN-b.jpg`、`shots/contact.jpg`、`shots.json`（若未装 Playwright 捆绑浏览器会自动回退到系统 Chrome）。`problems` 和 `pageErrors` 必须清零，然后**一定要亲眼读 `contact.jpg` 和关键高清帧**：
- 主体、云朵、碎石或投影标签有没有侵入左上角标题安全区（`x: 92..1020, y: 70..375`）？
- 几何高度/数量是否诚实反映真实数据？
- 植被/物件是否真正贴地（无埋地、无无根漂浮）？
- 拖动边界（`±25°`）和 3D 分屏拖动是否穿帮或遮字？

有瑕疵就改机位或资产，再打包、再实拍，直到每一帧都能单独成立。

### 6. 交付

给用户 `deck.html` 的绝对路径和 `contact.jpg`。操作说明一行：`← →` 翻页，`A` 自动播放，`O` 总览，`P` 讲稿窗口，`F` 全屏，`M` 声音，拖动可转场景（分屏页拖动可左右对比，`[`/`]` 微调）。

## 踩坑记录

- 内置场景函数签名是 `(o)`，自定义场景是 `(K, o)`：包装自定义场景为 `o => v.f(K, o)` 再统一传 `sl.dataset`，避免内置场景读不到 `data-*`。
- Blender 中文界面下不要用 `nodes.get("Principled BSDF")` 按英文名找节点，统一按 `n.type == 'BSDF_PRINCIPLED'` / `'OUTPUT_MATERIAL'` / `'BACKGROUND'` 查找。
- 高山植被与野花务必用 `BVHTree` 射线检测贴地落点，禁止硬编码 `y` 坐标导致花埋进山体。
- `three.js` 只跳过 `visible === false` 的物体，写成 `null` 会让隔壁页的长物体漏进画面。
- 无头 Chrome 在 Mac 上用 `--use-angle=metal` 才能高速出片（软件渲染慢百倍）。
- `shoot.mjs` 自动检测 Playwright 默认浏览器，缺失时回退 `{ channel: 'chrome' }`。
