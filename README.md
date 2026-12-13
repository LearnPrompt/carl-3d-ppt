中文 | [English](README.en.md) | [日本語](README.ja.md)

# carl-3d-ppt

**把任何 PPT、演讲稿、产品发布或历史科普做成一个 100% 离线单文件 3D HTML 交互演示。**  
文字层用风格锁（CS-1）守住清晰排印骨架，场景层放开到「一页一画风」——支持 Blender 精雕高模、Cycles 光照/AO 烘焙、Meshopt 压缩、Three.js 60 fps 实时互动，以及配音节拍防剧透与带声录屏盲审闭环。双击即可播放，零外部网络请求。

### 一行安装（Claude Code / Codex / Cursor / Antigravity）

```bash
npx skills add LearnPrompt/carl-3d-ppt
```

![主案例：从白模线框到 Cycles 烘焙写实赵州桥](docs/images/v25/zhaozhou-hero-21x9.jpg)

---

## 🕹️ 在线实机体验大厅（点击直接上手玩 · 无需安装）

所有在线演示均支持：`← →` 或空格翻页 · **鼠标拖动 360° 旋转 / 剖切 / 拆解** · `A` 自动播放带中文讲解 · `O` 总览 · `P` 讲稿窗口 · `F` 全屏 · `M` 静音（右上角悬浮栏可随时一键切换全部案例）。

| 作品定位 | 案例名称 | 在线交互网页（直接动手玩） | 高清带声视频（直接看） |
|---|---|---|---|
| **⭐ 主案例 · 历史工程讲解** | **《赵州桥为什么 1400 年不倒》100 倍电影版** | 👉 **[打开主案例 3D 交互网页](https://learnprompt.github.io/carl-3d-ppt/)** | 🎬 **[播放高清讲解视频](https://learnprompt.github.io/carl-3d-ppt/videos/?play=zhaozhou)** · [MP4](https://github.com/LearnPrompt/carl-3d-ppt/releases/download/v2.5/zhaozhou-100x-highlight.mp4) |
| **📣 宣传案例 · 发布会级** | **《一把红椅子的来路》GoodCase.ai 宣传 PPT** | 👉 **[打开红椅宣传 3D 网页](https://learnprompt.github.io/carl-3d-ppt/redchair/)** · [直达红椅客厅第 7 页](https://learnprompt.github.io/carl-3d-ppt/redchair/#7.1) | 🎬 **[播放完整宣传片](https://learnprompt.github.io/carl-3d-ppt/videos/?play=redchair)** · **[毛玻璃拆解实录](https://learnprompt.github.io/carl-3d-ppt/videos/?play=redchair-live)** |
| **🔄 同题重画 · v2 进化** | **《GoodCase 8 页 6 画风重画版》** | 👉 **[打开重画版 3D 网页](https://learnprompt.github.io/carl-3d-ppt/goodcase-v2/)** | 🎬 **[播放重画版完整视频](https://learnprompt.github.io/carl-3d-ppt/videos/?play=goodcase-v2)** · [MP4](https://github.com/LearnPrompt/carl-3d-ppt/releases/download/v2.5/goodcase-v2-redo-full.mp4) |
| **🕰️ 初版对照 · v1 经典** | **《GoodCase 8 页 6 画风初版》** | 👉 **[打开初版 v1 网页对比](https://learnprompt.github.io/carl-3d-ppt/v1-classic/)** | 🎞️ **[进入全部视频放映厅](https://learnprompt.github.io/carl-3d-ppt/videos/)** |

---

## ⭐ 主案例：《赵州桥为什么 1400 年不倒》（100 倍电影版）

> **8 页 · 15 分钟完整中文旁白 · 48 万面古桥 + 23 万面锻铁腰铁 · 1080p 稳跑 60 fps**  
> 👉 **[立即进入赵州桥 3D 交互现场](https://learnprompt.github.io/carl-3d-ppt/)**　｜　🎬 **[观看高清带声讲解成片](https://learnprompt.github.io/carl-3d-ppt/videos/?play=zhaozhou)**

端到端自动考据梁思成 1933 年实测尺寸，真实建模 28 道独立拱券、4 个敞肩分洪小券与生铁腰铁。讲到任意一页都能随时暂停，直接用鼠标拖拽旋转、滑杆沿桥宽切开 28 道拱券数清受力结构。

| 实拍动态预览（落日全景 → 敞肩泄洪 → 23 万面腰铁 → 28 道拱券剖切） | 「100 倍视觉精度」重构前后同机位对比（90 面塑料蝴蝶结 → 23 万面生铁） |
|---|---|
| ![赵州桥 100 倍电影版动态实拍](docs/images/v25/demo-zhaozhou.gif) | ![赵州桥初版与 100 倍电影版同机位对比](docs/images/v25/zhaozhou-v1-vs-100x.jpg) |

<details>
<summary>展开查看赵州桥 4 幕高清静帧特写</summary>

![赵州桥 100 倍电影版四幕抽帧](docs/images/v25/zhaozhou-100x-4frames.jpg)

</details>

---

## 📣 宣传案例：《一把红椅子的来路》（GoodCase.ai 发布会级 3D PPT）

> **8 页 · 6 个原创电影级世界 · 124 万三角面 · 52.9 MB 离线单文件 · 60 fps 实时互动**  
> 👉 **[在线玩整套宣传 PPT](https://learnprompt.github.io/carl-3d-ppt/redchair/)**　｜　🪑 **[直达第 7 页红椅客厅动手拖](https://learnprompt.github.io/carl-3d-ppt/redchair/#7.1)**　｜　🎬 **[看 2 分半完整带声宣传片](https://learnprompt.github.io/carl-3d-ppt/videos/?play=redchair)**

3D PPT 最让人上头的不是播完当视频，而是**切到哪页都能随时伸手把玩**：在「红椅客厅」页上下拖动竖棱毛玻璃看实时光学折射、移开玻璃按 `X` 键一键抬起拆解椅背看接缝阴影；在「校样台」按 `X` 键炸开镜头镜片；在「琴房」用鼠标横扫金色竖琴一根根拨出声试听。

| 实机动手互动录屏：上下拖竖棱毛玻璃看折射 + 按 `X` 键拆解红椅背 | 6 个原创电影级三维世界 8 镜头细节特写 |
|---|---|
| ![红椅客厅竖棱毛玻璃折射与拆解实录动图](docs/images/v25/demo-redchair.gif) | ![一把红椅子的来路 8 镜头细节](docs/images/v25/redchair-8details.jpg) |

---

## 🔄 同题重画案例：《GoodCase 8 页 6 画风重画版》（v1 → v2 跃迁）

> **同题重画 · 75 万面多洛米蒂高山 + 23 万面软陶工作台 · 中文旁白防剧透揭晓**  
> 👉 **[在线体验重画版 3D 网页](https://learnprompt.github.io/carl-3d-ppt/goodcase-v2/)**　｜　🕰️ **[打开初版 v1 对比](https://learnprompt.github.io/carl-3d-ppt/v1-classic/)**　｜　🎬 **[观看重画版完整带声视频](https://learnprompt.github.io/carl-3d-ppt/videos/?play=goodcase-v2)**

用同一份数据与 8 页分镜，交给 GPT-6.3 Astra 持续模式配合 v2.5 音画闭环全自动重画。不仅高山岩层肌理与软陶棚拍光影全面碾压初版，后台盲审还边看片边听声音，自动抓出并修掉了第 4 页标题提前 8 秒剧透分差的跨时间轴暗坑。

| 重画版动态预览（破壁穿隧道 → 75 万面高山推镜 → 实时左右拖动分屏） | 左旧（Opus 5.5 人工五轮） vs 右新（GPT-6.3 Astra 持续模式重画） |
|---|---|
| ![GoodCase v2 重画版动态实拍](docs/images/v25/demo-goodcase-v2.gif) | ![Opus 5.5 旧版与 GPT-6.3 Astra 重画版逐页对照](docs/images/v25/goodcase-v1-vs-v2.jpg) |

<details>
<summary>展开查看音画盲审抓取「提前 8 秒剧透」红框对照与初版 6 重画风细节</summary>

![音画盲审抓取第 4 页提前 8 秒剧透修前修后红框对照](docs/images/v25/audio-anti-spoiler.jpg)

![全套 21 帧总览拼图](docs/images/contact.jpg)

</details>

---

## 核心特性

- **100% 离线单文件交付**：Three.js（r187）、`GLTFLoader`、`MeshoptDecoder`、离线字体（Unbounded / Geist / Geist Mono）、烘焙后的 `.glb` 模型以及可选的配音/背景音乐全部内联进单个 `deck.html`，断网双击即播，0 外部网络请求。
- **锁骨架、放画风（CS-1）**：硬约束只守住排印安全区、最小字号（≥ 24px）、标题行数、禁用 AI 祖传蓝紫渐变、数据诚实编码和首尾无聊办公模板反转；每一页可拥有独立的 `THREE.Scene`、独立三点布光、独立环境反射与独立曝光，绝不串光。
- **三条制作路线自由切换**：
  - **轻量快速路线（约 1 MB）**：直接基于 `assets/template.html`，自带三点棚拍光、程序柔光棚反射、手写电影合成后处理、真实倒角方块 `K.bevelBox` 和底面接触阴影 `K.contactShadow`。
  - **电影级高精路线（见 `examples/goodcase-8slides/`）**：复杂有机/手工物件用 Blender 5.2 Python 脚本先出纯灰模验剪影、再用 Cycles 烘焙光照、切线法线与接缝阴影（AO）配合 Meshopt 压缩导出 GLB，经 `#deck-assets` 自动内联，1080p 稳跑 60 fps。
  - **持续模式讲解型 3D 路线（v2.5）**：面向支持持续长程自走与原生音视频感知的模型（如 GPT-6.3 Astra），支持**真实资料考据 → 高精可拆解三维模型（`K.explode` / `K.focusPart` + Meshopt）→ `#deck-cues` 配音节拍卡点与 `data-reveal` 防剧透揭晓 → 开播前着色器预热 → `record.mjs` 导出带音轨视频做音画闭环复查**。
- **静帧 + 录屏音画双闭环验收**：`build.mjs` 校验风格锁、时间轴与离线内联；`selftest.mjs` 验证 16 项拦截规则；`shoot.mjs` 按精确列表拍静帧拼出 `contact.jpg`（不因混入特写图丢页）；`record.mjs` 用本机 Chrome 显卡逐帧录制带音轨的 `preview.mp4`，自动拦截不足 8 帧的字幕闪跳并记录防剧透显现时间。

---

## 怎么用（装完直接一句话开工）

安装好技能后，直接向你的 AI 助手发一句需求即可（不需要多轮来回铺垫）：

```text
用 carl-3d-ppt 给我做一份 8 页左右的中文 3D 演示文稿，主题是《你的产品或汇报主题》，
核心数据是：……（粘贴你的真实数据或文档路径）。
要求每页一个实物隐喻、画风有变化，复杂主体用 Blender 建模 + Cycles 光照烘焙 + Meshopt 压缩保证浏览器 60 fps 实时互动，
跑完 build.mjs、shoot.mjs 和 record.mjs，自己看听录屏复查无穿模无剧透后交付。
```

### 本地命令行工作流（开发与复现）

```bash
# 1. 从内置模板快速建一份新演示
cp assets/template.html deck.src.html
node scripts/build.mjs deck.src.html      # 校验风格锁与时间轴，内联音频/GLB 输出 deck.html
node scripts/shoot.mjs deck.html          # 显卡实拍全套静帧并拼出 shots/contact.jpg
node scripts/record.mjs deck.html         # 显卡逐帧录制带音轨的 video_audit/preview.mp4
node scripts/selftest.mjs                 # 运行 16 项风格锁与时间轴回归自检

# 2. 复现 8 页 6 重画风完整示例（位于 examples/goodcase-8slides/）
node examples/goodcase-8slides/scripts/pack_full_deck.mjs
node examples/goodcase-8slides/scripts/verify_full_deck.mjs
```

如需重跑 Blender 5.2 建模与烘焙脚本（需本机已装 Blender 5.2+）：

```bash
/Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 \
  --python examples/goodcase-8slides/scripts/build_alpine_textured.py
```

---

## 仓库目录

```text
carl-3d-ppt/
├── SKILL.md                          # 技能主说明（流程、参数与踩坑记录）
├── references/style-lock.md          # CS-1 排印骨架锁与多画风规范
├── assets/                           # template.html、Three.js r187、GLTFLoader、MeshoptDecoder、离线字体
├── scripts/                          # build.mjs、shoot.mjs、record.mjs、selftest.mjs
├── docs/                             # GitHub Pages 在线体验大厅：赵州桥(主入口)、红椅宣传、GoodCase重画、高清视频放映厅、初版v1
└── examples/goodcase-8slides/        # 8 页 6 重画风完整源码、Blender 脚本、烘焙 GLB 与验收脚本
```

## 致谢

- 叙事语法（无聊办公模板现场自我改写、一页一实物隐喻、镜头讲数量、诚实出处标签、歪一度结尾回扣）学习自 Nikita（`@fluxxrider`）的 *The Last Boring Slide*：https://x.com/fluxxrider/status/2125622238481371372
- 风格锁校验思路（登记白名单 + 构建期硬拦截）参考自 `guizang-ppt-skill`。
- 固定 16:9 舞台等比缩放与无 `display:none` 切页方式参考自 `frontend-slides`。
- Three.js（MIT，见 `assets/three.LICENSE`）；meshoptimizer（MIT，见 `assets/meshoptimizer.LICENSE`）；Unbounded、Geist、Geist Mono 字体（SIL OFL 1.1，见 `assets/fonts/OFL.txt`）。

## License

[MIT](LICENSE)
