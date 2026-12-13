---
name: carl-3d-ppt
description: 卡尔默认的 PPT 制作方式。把任何演示、幻灯片、PPT、deck、演讲稿、汇报、路演、keynote、slides 做成一个 100% 离线单文件 HTML：每页是一个独立布光的真三维世界（Three.js 实时渲染 + 可选 Blender 烘焙 GLB 内联），翻页是镜头飞入或场景切换，文字层按风格锁 CS-1 守住可读性骨架，场景层一页一画风自由创作。用户只要说做 PPT、做个演示、做几页幻灯片、把这个讲成一个 talk，就用它。只有用户点名要 .pptx 文件、要 claude.ai 的 Slides 类型、或点名别的 PPT skill 时才不用。
---

# carl-3d-ppt

产物是一个 100% 离线单文件 `deck.html`，双击就能演，零外部网络请求。五件事决定成败：**锁排印骨架、一页一画风实物隐喻、高精资产先考据再验灰模、音画节拍卡点时间轴、成片后用显卡录视频做音画闭环复查。**

开工前先读 `references/style-lock.md`。文字层硬约束与时间轴校验由 `build.mjs` 守门。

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
- **有机/手工高精度页**（如高山微缩地形、软陶手办工作台）：用 Blender 5.2+ Python 脚本建真高模 → **先出纯灰模（无色、无光效）验收剪影**（不看字一眼认不出物件不准进材质阶段）→ 烘焙切线法线与接缝 AO（JPEG 压缩嵌入 GLB，单件 ≤ 3.5 MB）→ 在 `deck.src.html` 里声明 `<script type="application/json" id="deck-assets">{ "name": "assets/model.glb" }</script>`，由 `build.mjs` 自动内联 `GLTFLoader` 与 GLB，场景里直接 `await K.loadGLB('name')`。
- **程序化/交互特效页**（如 Voronoi 破壁冲进 16 层隧道 + 24 块金色多米诺、镂空剪纸、自定义 GLSL 双轨星系、真 `setScissor` 鼠标左右拖动 3D 分屏）：用 Three.js 独立场景 + 独立灯光与曝光直接编写，绝不互相串光。
- **多模型分工建议**：总控负责定论点、分镜、标题安全区、规格书与逐轮视觉验收；工程搭档（如 Codex）负责写可复跑的 Blender Python 资产脚本、Three.js 场景/Shader 与自动验收脚本，并在总控整合后独立审查反例。

**持续模式讲解型 3D 路线（v2.5 · 适合历史建筑、工程结构、发布会宣传与科学原理讲解）**：
面向具备**长程持续模式 + 原生音视频感知 + 强 3D 建模能力**的智能体（如 GPT-6.3 Astra / Codex Persistent），走「**真实资料考据 → Blender 高精建构 + Cycles 光照烘焙 + Meshopt 压缩 → 配音音乐卡点与防剧透时间轴 → 录视频音画闭环自审**」四步闭环：
1. **考据先行**：开工前先检索真实历史图纸、工程尺寸、公开接口数据或实景照片，写出结构考据单（构件名称、真实尺寸比例、受力/工作原理、文献出处），严禁凭空编造结构或数字。
2. **高精可拆解真 3D + Cycles 光照烘焙 + Meshopt 压缩**：
   - 不必被过低的 5 MB 体积上限逼回低模沙盘——实测证明「**Blender 5.2+ 几十万级高模 + Cycles 离线光照/AO/法线烘焙（2K 贴图）+ Meshopt 压缩**」能在浏览器 1080p 稳跑 **60 fps（帧时预算 16.67 ms）**，同时保持照片级质感与自由交互；
   - `build.mjs` 已自动随 `#deck-assets` 内联 MIT 开源 `meshopt_decoder.js`，`K.loadGLB(name)` 自动挂接 `MeshoptDecoder`，零外网请求；
   - 按独立命名构件分组，为需要剖切或炸开讲解的部件预设 `userData.explodeVec`，在场景里用 `K.explode(group, factor)` 和 `K.focusPart(group, partName)` 响应讲解节拍。
3. **配音、节拍卡点与防剧透揭晓（`#deck-cues` + `data-reveal`）**：
   - 中文配音推荐用本机高质量离线语音（如 MLX 版 Qwen3-TTS 整页连读后按呼吸停顿剪辑）叠加轻量节拍伴奏（人声开口时伴奏避让压低约 2.4 dB），写入 `#deck-cues` 由 `build.mjs` 自动内联；
   - 防止画面提前剧透答案：在数字/结论标签上加 `data-reveal="key"`，并在 `#deck-cues` 对应旁白开口的节拍点里写 `"reveal": ["key"]`。自动播放/录屏时严格等旁白念到才揭晓；手动按键翻拍或静态截图时默认全部显示完整结论；
   - 开播前运行时会自动调用 `world.warmup()` 预编译着色器，消除首次切入复杂页时的帧率卡顿。
4. **盲审迭代去塑料感与音画纠错**：用多子代理从「历史/数据还原、结构比例、材质光影、运镜节奏、音画卡点与逻辑先后」五个维度独立挑刺（重点核查旁白讲到某一句时画面有没有早出或晚出），反复修正直到录屏视频在原生音视频审查下无明显 CG 破绽或错拍。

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
`THREE`、`std(色,粗糙,金属)`、`flat(色)`、`mesh(geo,mat)`、`tex(w,h,draw)`、`glow(色,大小)`、`bevelBox(w,h,d,r,segs)`、`contactShadow(w,d,op)`、`explode(root,factor)`、`focusPart(root,name)`、`loadGLB(name)`、`ease`、`damp(a,b,dt,r)`、`fmt`、`nums`、`rnd`、`ACC`、`INK`、`PAPER`、`FLOOR`（-5）、`sfx('thud'|'tick'|'chime'|'explode')`，以及实时音画状态 `K.cue`、`K.focus`、`K.beatPulse`、`K.timeSec`。自定义场景还可实现 `cue(name, focus, idx)` 回调，在时间轴命中节拍点时联动镜头、剖切或部件高亮。

### 4. 构建

```bash
node ~/.claude/skills/carl-3d-ppt/scripts/build.mjs ~/Downloads/<slug>/deck.src.html
```

内联字体、Three.js，以及可选的 `#deck-cues` 本地音轨和 `#deck-assets` 的 `GLTFLoader` + `.glb` 模型，输出 100% 离线单文件 `deck.html`。有 ❌ 就按提示改到零错误；⚠️ 逐条判断。

### 5. 出片自检（静帧 + 录屏音画双闭环！）

**静帧全拍检查（必跑，肉眼读图）**：
```bash
node ~/.claude/skills/carl-3d-ppt/scripts/shoot.mjs ~/Downloads/<slug>/deck.html
```

自动用本机 Chrome Metal GPU（无头模式）渲染每页每拍，写出 `shots/NN-b.jpg`、`shots/contact.jpg`、`shots.json`（若未装 Playwright 捆绑浏览器会自动回退到系统 Chrome）。`problems` 和 `pageErrors` 必须清零，然后**一定要亲眼读 `contact.jpg` 和关键高清帧**：
- 主体、云朵、碎石或投影标签有没有侵入左上角标题安全区（`x: 92..1020, y: 70..375`）？
- 几何高度/数量是否诚实反映真实数据？
- 植被/物件是否真正贴地（无埋地、无无根漂浮）？
- 拖动边界（`±25°`）和 3D 分屏拖动是否穿帮或遮字？

**录屏带音轨动态检查（专供原生音视频模型闭环复查）**：
```bash
node ~/.claude/skills/carl-3d-ppt/scripts/record.mjs ~/Downloads/<slug>/deck.html
```
按精确虚拟时间逐帧用 Chrome Metal GPU 渲染并混入内联配音/BGM（无音轨时自动合成节拍提示音），输出 `video_audit/preview.mp4`、`video_audit/audit_keyframes.jpg` 与 `video_audit/record.json`。脚本会自动拦截 `externalRequestCount > 0`、`pageErrors` 以及 **字幕驻留不足 8 帧的剪点闪字（`captionFlickers`）**，并记录每个 `data-reveal` 元素的首次显现时间（`revealFirstSeen`）。把 `preview.mp4` 直接交给具备原生音视频理解能力的模型回看并复核：
- 翻页飞镜、构件拆解/剖切动画是否流畅，有无卡顿、穿模或半途遮挡标题？
- 旁白讲到某结构或数字时，画面有没有提前剧透、延后半拍或逻辑错位（如旁白说水只从大孔走时小孔提前出水）？
- 整体材质光影是否仍带明显廉价塑料/低模游戏感？

有瑕疵就改 Blender 脚本、Three.js 场景或 `#deck-cues` 时间戳，再构建、再录屏复审，直到静帧和视频双双过关。

### 6. 交付

给用户 `deck.html` 的绝对路径、`shots/contact.jpg`（如有视频验收则同时附 `video_audit/preview.mp4`）。操作说明一行：`← →` 翻页，`A` 音画同步/自动播放，`O` 总览，`P` 讲稿窗口，`F` 全屏，`M` 声音，拖动可转场景（分屏页拖动可左右对比，`[`/`]` 微调）。

## 踩坑记录

- 内置场景函数签名是 `(o)`，自定义场景是 `(K, o)`：包装自定义场景为 `o => v.f(K, o)` 再统一传 `sl.dataset`，避免内置场景读不到 `data-*`。
- Blender 中文界面下不要用 `nodes.get("Principled BSDF")` 按英文名找节点，统一按 `n.type == 'BSDF_PRINCIPLED'` / `'OUTPUT_MATERIAL'` / `'BACKGROUND'` 查找。
- 高山植被与野花务必用 `BVHTree` 射线检测贴地落点，禁止硬编码 `y` 坐标导致花埋进山体。
- `three.js` 只跳过 `visible === false` 的物体，写成 `null` 会让隔壁页的长物体漏进画面。
- 无头 Chrome 在 Mac 上用 `--use-angle=metal` 才能高速出片（软件渲染慢百倍）。
- `shoot.mjs` 自动检测 Playwright 默认浏览器，缺失时回退 `{ channel: 'chrome' }`；拼接 `contact.jpg` 改用本次实拍的精确文件列表与统一缩放尺寸，避免目录里混入不同分辨率特写图导致 ffmpeg 静默重置丢页。
- 按 `P` 打开讲稿窗口时同步传入 `#页码.拍号` 且初始化不反向重置主屏，避免从中间拍切讲稿时主屏退回第 0 拍。
- 结尾 `OFFICE` 蓝条内收 18px，防止 `data-tilt` 偏转 1 度时裁掉底边角落。
