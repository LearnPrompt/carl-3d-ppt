中文 | [English](README.en.md) | [日本語](README.ja.md)

# carl-3d-ppt

**把任何 PPT、演讲稿或产品汇报做成一个 100% 离线单文件 3D HTML 演示文稿。**  
文字层用风格锁（CS-1）守住清晰排印骨架，场景层放开到「一页一画风」——支持 Blender 精雕高模与 Cycles 光照烘焙、Meshopt 压缩、Three.js 60 fps 实时渲染、按配音节拍防剧透揭晓，以及带音轨录屏自检闭环。双击即可播放，零外部网络请求。

### 一行安装（Claude Code / Codex / Cursor / Antigravity）

```bash
npx skills add LearnPrompt/carl-3d-ppt
```

![v2.5 电影级 3D 演示管线：从白模线框到 Cycles 烘焙写实赵州桥](docs/images/v25/zhaozhou-hero-21x9.jpg)

### 在线体验 8 页 6 重画风示例

👉 **[打开在线交互演示（GitHub Pages）](https://learnprompt.github.io/carl-3d-ppt/)**  
（操作：`← →` 或空格翻页 · 鼠标拖动旋转 3D 场景 · 拖动分界对比 / `X` 键拆解部件 · `A` 自动播放 · `O` 总览 · `P` 讲稿窗口 · `F` 全屏 · `M` 声音）

---

## v2.5 实拍新案例（GPT-6.3 Astra 持续模式 + Blender Cycles 烘焙 + 60 fps 实时交互）

### 1. 历史工程讲解型 3D PPT：《赵州桥为什么 1400 年不倒》
8 页、15 分钟完整交互讲解，端到端考据梁思成 1933 年实测尺寸，48 万面古桥主体 + 23 万面风化青石与生铁腰铁，全套 Cycles 光照/AO 烘焙经 Meshopt 压缩后打包进单个 59 MB 离线网页，本机 1080p 任意拖动稳跑 **60 fps**。

| 四幕实拍抽帧（全景 / 敞肩分洪 / 23 万面腰铁 / 28 道拱券剖切） | 「100 倍视觉精度」重构前后同机位对比（90 面沙盘 → 23 万面生铁） |
|---|---|
| ![赵州桥 100 倍电影版四幕抽帧](docs/images/v25/zhaozhou-100x-4frames.jpg) | ![赵州桥初版与 100 倍电影版同机位对比](docs/images/v25/zhaozhou-v1-vs-100x.jpg) |

### 2. 发布会级宣传 3D PPT：《一把红椅子的来路》
8 页、6 个原创工业电影级三维世界，124 万三角面 + 7 件 Meshopt 压缩高模全塞进单个 52.9 MB 离线文件，笔记本实播稳跑 **60 fps**。切到「红椅客厅」页可实时上下拖动竖棱毛玻璃看光学折射，按 `X` 键一键抬起拆解红椅背查看接缝阴影。

| 6 个原创电影级场景 8 镜头细节特写 | 现场实时互动：竖棱毛玻璃光学折射（左）与按 `X` 键拆解红椅（右） |
|---|---|
| ![一把红椅子的来路 8 镜头细节](docs/images/v25/redchair-8details.jpg) | ![红椅客厅竖棱玻璃折射与拆解互动](docs/images/v25/redchair-interactive.jpg) |

<details>
<summary>查看 v2.5 音画闭环盲审效果（自动拦截提前 8 秒剧透）</summary>

![音画盲审抓取第 4 页提前 8 秒剧透修前修后红框对照](docs/images/v25/audio-anti-spoiler.jpg)

</details>

---

## 经典 8 页 6 重画风示例预览（100% 离线单文件 Chrome 实拍）

| 2D 破壁 → 冲进 16 层隧道 + 24 块金色多米诺 | 手工镂空剪纸剧场（严格 24:18:8 比例） |
|---|---|
| ![破壁穿隧道与金色多米诺](docs/images/02-tunnel.jpg) | ![手工镂空剪纸剧场](docs/images/03-1.jpg) |

| 多洛米蒂高山野花微缩景观（Blender 烘焙 GLB） | 马卡龙软陶微缩工作台（Blender 烘焙 GLB + 玻璃镜片） |
|---|---|
| ![多洛米蒂高山野花微缩景观](docs/images/04-1.jpg) | ![马卡龙软陶微缩工作台](docs/images/05-1.jpg) |

| 深蓝电光双轨星系（自定义 GLSL 着色器，14 对 5） | 真 3D 鼠标左右拖动分屏对比（蓝图线框 vs 暖金实景） |
|---|---|
| ![深蓝电光双轨星系](docs/images/06-1.jpg) | ![真3D鼠标左右拖动分屏对比](docs/images/07-1.jpg) |

<details>
<summary>查看全部 21 帧实拍总览拼图与 Blender 灰模验收图</summary>

![全套 21 帧总览拼图](docs/images/contact.jpg)

![第 5 页黏土 4 件小物灰模特写](docs/images/clay-greybox-4items.png)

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
├── docs/                             # GitHub Pages 在线演示（index.html）与 v1/v2.5 实拍展示图
└── examples/goodcase-8slides/        # 8 页 6 重画风完整源码、Blender 脚本、烘焙 GLB 与验收脚本
```

## 致谢

- 叙事语法（无聊办公模板现场自我改写、一页一实物隐喻、镜头讲数量、诚实出处标签、歪一度结尾回扣）学习自 Nikita（`@fluxxrider`）的 *The Last Boring Slide*：https://x.com/fluxxrider/status/2125622238481371372
- 风格锁校验思路（登记白名单 + 构建期硬拦截）参考自 `guizang-ppt-skill`。
- 固定 16:9 舞台等比缩放与无 `display:none` 切页方式参考自 `frontend-slides`。
- Three.js（MIT，见 `assets/three.LICENSE`）；meshoptimizer（MIT，见 `assets/meshoptimizer.LICENSE`）；Unbounded、Geist、Geist Mono 字体（SIL OFL 1.1，见 `assets/fonts/OFL.txt`）。

## License

[MIT](LICENSE)
