中文 | [English](README.en.md) | [日本語](README.ja.md)

# carl-3d-ppt

**把任何 PPT、演讲稿或产品汇报做成一个 100% 离线单文件 3D HTML 演示文稿。**  
文字层用风格锁（CS-1）守住清晰排印骨架，场景层放开到「一页一画风」——支持 Three.js 实时渲染、Blender 烘焙高精度模型内联、破壁穿隧道动画，以及真 3D 鼠标左右拖动分屏对比。双击即可播放，零外部网络请求。

### 一行安装（Claude Code / Codex / Cursor / Antigravity）

```bash
npx skills add LearnPrompt/carl-3d-ppt
```

### 在线体验 8 页 6 重画风完整示例

👉 **[打开在线交互演示（GitHub Pages）](https://learnprompt.github.io/carl-3d-ppt/)**  
（操作：`← →` 或空格翻页 · 鼠标拖动旋转 3D 场景 · 第 7 页左右拖动分屏对比 · `A` 自动播放 · `O` 总览 · `P` 讲稿窗口 · `F` 全屏 · `M` 声音）

---

## 实拍效果预览（一页一画风，均来自 100% 离线单文件 Chrome 实拍）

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

- **100% 离线单文件交付**：Three.js（r187）、`GLTFLoader`、离线字体（Unbounded / Geist / Geist Mono）与烘焙后的 `.glb` 模型全部内联进单个 `deck.html`，断网双击即播，0 外部网络请求。
- **锁骨架、放画风（CS-1）**：硬约束只守住排印安全区、最小字号（≥ 24px）、标题行数、数据诚实编码和首尾无聊办公模板反转；每一页可拥有独立的 `THREE.Scene`、独立三点布光、独立环境反射与独立曝光，绝不串光。
- **两条精度路线自由切换**：
  - **轻量快速路线（约 1 MB）**：直接基于 `assets/template.html`，自带三点棚拍光、程序柔光棚反射、手写电影合成后处理、真实倒角方块 `K.bevelBox` 和底面接触阴影 `K.contactShadow`。
  - **电影级高精路线（约 8 MB，见 `examples/goodcase-8slides/`）**：复杂有机/手工物件用 Blender 5.2 Python 脚本先出纯灰模验剪影、再烘焙切线法线与接缝阴影（AO）导出 GLB 内联，配合 Three.js 自定义着色器与交互特效。
- **自动化构建与 Chrome 显卡实拍验收**：`build.mjs` 校验风格锁、`selftest.mjs` 验证 12 项拦截规则、`shoot.mjs` 自动调本机 Chrome 显卡逐拍出图并生成 `contact.jpg` 方便肉眼验收。

---

## 怎么用（装完直接一句话开工）

安装好技能后，直接向你的 AI 助手发一句需求即可（不需要多轮来回铺垫）：

```text
用 carl-3d-ppt 给我做一份 10 页左右的中文 3D 演示文稿，主题是《你的产品或汇报主题》，
核心数据是：……（粘贴你的真实数据或文档路径）。
要求每页一个实物隐喻、画风有变化、跑完 build.mjs 和 shoot.mjs 并检查 contact.jpg 后交付。
```

### 本地命令行工作流（开发与复现）

```bash
# 1. 从内置模板快速建一份新演示
cp assets/template.html deck.src.html
node scripts/build.mjs deck.src.html      # 校验风格锁并内联输出 deck.html
node scripts/shoot.mjs deck.html          # 调用本机 Chrome 显卡实拍全套并拼出 shots/contact.jpg
node scripts/selftest.mjs                 # 运行 12 项风格锁回归自检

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
├── assets/                           # template.html、Three.js r187、GLTFLoader、离线字体
├── scripts/                          # build.mjs、shoot.mjs、selftest.mjs
├── docs/                             # GitHub Pages 在线演示（index.html）与实拍展示图
└── examples/goodcase-8slides/        # 8 页 6 重画风完整源码、Blender 脚本、烘焙 GLB 与验收脚本
```

## 致谢

- 叙事语法（无聊办公模板现场自我改写、一页一实物隐喻、镜头讲数量、诚实出处标签、歪一度结尾回扣）学习自 Nikita（`@fluxxrider`）的 *The Last Boring Slide*：https://x.com/fluxxrider/status/2125622238481371372
- 风格锁校验思路（登记白名单 + 构建期硬拦截）参考自 `guizang-ppt-skill`。
- 固定 16:9 舞台等比缩放与无 `display:none` 切页方式参考自 `frontend-slides`。
- Three.js（MIT，见 `assets/three.LICENSE`）；Unbounded、Geist、Geist Mono 字体（SIL OFL 1.1，见 `assets/fonts/OFL.txt`）。

## License

[MIT](LICENSE)
