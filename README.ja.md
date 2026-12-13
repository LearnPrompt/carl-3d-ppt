[中文](README.md) | [English](README.en.md) | 日本語

# carl-3d-ppt

**あらゆるプレゼン・登壇資料・解説資料を、100% オフライン単一 HTML の 3D プレゼンテーションに変換するスキルです。**  
文字組の読みやすさはスタイルロック（CS-1）で守りつつ、スライドごとに全く異なる 3D アートスタイルへ切り替え可能。Blender のハイポリ造形＋Cycles 照明・AO ベイク＋Meshopt 圧縮により、Three.js で 60 fps リアルタイム操作と音声同期・ネタバレ防止表示・音声付き動画の自律レビューまで完結します。ダブルクリックだけで外部通信ゼロで再生できます。

### 1 行インストール（Claude Code / Codex / Cursor / Antigravity）

```bash
npx skills add LearnPrompt/carl-3d-ppt
```

![v2.5 映画品質 3D プレゼンパイプライン：グレーモデルから Cycles ベイク写実の趙州橋へ](docs/images/v25/zhaozhou-hero-21x9.jpg)

### オンラインデモ（全 8 枚・6 種類の独立 3D スタイル）

👉 **[GitHub Pages でライブデモを体験する](https://learnprompt.github.io/carl-3d-ppt/)**  
（操作：`← →` / `Space` でスライド送り · ドラッグで 3D 回転 · 境界ドラッグ比較／`X` キーで分解表示 · `A` 自動再生 · `O` 一覧 · `P` 発表者ノート · `F` 全画面 · `M` 音声）

---

## v2.5 実写ショーケース（GPT-6.3 Astra 持続モード ＋ Blender Cycles ベイク ＋ 60 fps リアルタイム操作）

### 1. 歴史工学解説 3D プレゼン：『趙州橋はなぜ 1400 年崩れないのか』
全 8 枚・15 分のインタラクティブ解説。梁思成 1933 年の実測値をもとに自律考証し、48 万面の主橋＋23 万面の風化青石と鍛鉄カスガイを Cycles 照明／AO ベイク＋Meshopt 圧縮で 59 MB の単一オフライン HTML に統合。ノート PC 1080p ドラッグ操作で **60 fps** を維持します。

| 4 幕実写フレーム（夕景全景／小アーチ分水／23 万面カスガイ／28 連アーチ断面） | 「視覚精度 100 倍」再構築ビフォー・アフター（90 面ジオラマ → 23 万面鍛鉄） |
|---|---|
| ![趙州橋 100 倍映画版 4 フレーム](docs/images/v25/zhaozhou-100x-4frames.jpg) | ![趙州橋 初版 vs 100 倍映画版 同画角比較](docs/images/v25/zhaozhou-v1-vs-100x.jpg) |

### 2. 発表会向けプロモ 3D プレゼン：『赤い椅子の来歴』（GoodCase.ai）
全 8 枚・6 つのオリジナル映画調 3D ワールド。124 万ポリゴン＋Meshopt 圧縮モデル 7 点を 52.9 MB の完全オフライン単一 HTML に収録し **60 fps** で動作。「赤い椅子のリビング」ページでは縦リブすりガラスを上下ドラッグしてリアルタイム屈折を確認でき、`X` キーで背もたれを分解して接合影まで観察できます。

| 6 つのオリジナル 3D シーン 8 カット特写 | リアルタイム操作：すりガラス光学屈折（左）＆ `X` キー椅子分解（右） |
|---|---|
| ![赤い椅子の来歴 8 カット特写](docs/images/v25/redchair-8details.jpg) | ![赤い椅子のすりガラス屈折と分解インタラクション](docs/images/v25/redchair-interactive.jpg) |

<details>
<summary>v2.5 音動画クローズドループ検証を見る（8 秒早い見出しネタバレを自動検出・修正）</summary>

![音動画ブラインドレビューによるネタバレ防止ビフォー・アフター](docs/images/v25/audio-anti-spoiler.jpg)

</details>

---

## クラシック 8 枚・6 画風サンプル実写プレビュー（完全オフライン単一ファイル出力）

| 2D 破壁 → 16 層トンネル突入 ＋ 金色ドミノ 24 枚連鎖 | 手作り切り絵シアター（実測 24:18:8 比率） |
|---|---|
| ![破壁トンネルと金色ドミノ](docs/images/02-tunnel.jpg) | ![手作り切り絵シアター](docs/images/03-1.jpg) |

| ドロミーティ高山ジオラマ（Blender ベイク GLB） | パステル粘土クラフト台（Blender ベイク GLB ＋ ガラスレンズ） |
|---|---|
| ![ドロミーティ高山ジオラマ](docs/images/04-1.jpg) | ![パステル粘土クラフト台](docs/images/05-1.jpg) |

| 深宇宙フレネル二重軌道（カスタム GLSL・14 対 5） | リアルタイム 3D 左右ドラッグ比較（設計図 vs 暖金造形） |
|---|---|
| ![深宇宙二重軌道](docs/images/06-1.jpg) | ![3D左右ドラッグ比較](docs/images/07-1.jpg) |

<details>
<summary>全 21 フレームのコンタクトシートと Blender グレーボックス検証を見る</summary>

![全 21 フレーム一覧](docs/images/contact.jpg)

![Blender グレーボックス 4 アイテム特写](docs/images/clay-greybox-4items.png)

</details>

---

## 主な特徴

- **完全オフライン単一 HTML**：Three.js（r187）、`GLTFLoader`、`MeshoptDecoder`、オフラインフォント（Unbounded / Geist / Geist Mono）、ベイク済み `.glb`、さらに任意のナレーション／BGM 音声まですべて 1 つの `deck.html` に内包。外部通信ゼロで再生できます。
- **骨格をロックし、画風を解放（CS-1）**：見出し安全領域、最小フォントサイズ（24px 以上）、AI 特有の青紫グラデーション禁止、データ表現の正確さ、あえて平凡なオフィス風テンプレートの起承転結を厳格に維持しながら、各 3D ページは独立した `THREE.Scene`・3 点照明・環境反射・露出を持ちます。
- **用途に応じた 3 つの制作トラック**：
  - **軽量トラック（約 1 MB）**：`assets/template.html` ベース。プロシージャル環境光、3 点スタジオ照明、フィルム調ポストパス、面取りジオメトリ `K.bevelBox`、接地影 `K.contactShadow` を標準搭載。
  - **ハイクラフト多画風トラック（`examples/goodcase-8slides/`）**：有機造形やクラフト小物は Blender 5.2 Python スクリプトでグレーボックス検証 → Cycles 照明・法線・AO ベイク＋Meshopt 圧縮 → `#deck-assets` 経由で自動 GLB インライン埋め込みまで一貫自動化。
  - **持続モード解説 3D トラック（v2.5）**：長期自律実行とネイティブ音動画理解を備えたモデル（GPT-6.3 Astra 等）向けに、**実データ考証 → 高精細分解 3D 構造（`K.explode` / `K.focusPart` + Meshopt）→ `#deck-cues` 音声・ビート同期と `data-reveal` ネタバレ防止表示 → 再生前シェーダ予熱 → `record.mjs` の音声付き MP4 出力による自律レビュー**まで一気通貫で回せます。
- **静止画＋動画の二重自動検証**：`build.mjs` でルール・タイムライン検証とバンドル、`selftest.mjs` で 16 項目の回帰テスト、`shoot.mjs` で厳密なファイル一覧による `contact.jpg` 生成（異解像度混入による欠落防止）、`record.mjs` で音声付き `preview.mp4` 生成と 8 フレーム未満の字幕点滅・表示タイミング自動検知を行います。

---

## 使い方（インストール後、1 回の指示で作成）

インストール後、お使いの AI エージェントにそのまま指示を出してください：

```text
carl-3d-ppt を使って「＜テーマ＞」の 8 枚前後の 3D プレゼンを作成してください。
使用する実データ：＜データや資料パスを貼り付け＞。
ページごとに異なる立体メタファーと画風を設計し、複雑な造形は Blender ＋ Cycles ベイク ＋ Meshopt 圧縮で 60 fps リアルタイム操作を維持してください。
build.mjs・shoot.mjs・record.mjs を通して録画・音声を自己確認した上で deck.html を納品してください。
```

### ローカル CLI ワークフロー（開発・再現）

```bash
# 1. 内蔵テンプレートから新規プレゼンを作成
cp assets/template.html deck.src.html
node scripts/build.mjs deck.src.html      # CS-1・タイムライン検証と音声/GLB 内包の deck.html 生成
node scripts/shoot.mjs deck.html          # GPU 静止画撮影と shots/contact.jpg 生成
node scripts/record.mjs deck.html         # 音声付き検証動画 video_audit/preview.mp4 をレンダリング
node scripts/selftest.mjs                 # 16 項目のスタイルロック・タイムライン回帰テスト

# 2. 8 枚・6 画風サンプルの再バンドルと検証（examples/goodcase-8slides/）
node examples/goodcase-8slides/scripts/pack_full_deck.mjs
node examples/goodcase-8slides/scripts/verify_full_deck.mjs
```

Blender 5.2 のモデリング＆ベイクスクリプトを再実行する場合（Blender 5.2 以上が必要）：

```bash
/Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 \
  --python examples/goodcase-8slides/scripts/build_alpine_textured.py
```

---

## ディレクトリ構成

```text
carl-3d-ppt/
├── SKILL.md                          # スキル本体（制作フロー・パラメータ・知見）
├── references/style-lock.md          # CS-1 文字組ロックと多画風ルール
├── assets/                           # template.html・Three.js r187・GLTFLoader・MeshoptDecoder・フォント
├── scripts/                          # build.mjs・shoot.mjs・record.mjs・selftest.mjs
├── docs/                             # GitHub Pages ライブデモ（index.html）と v1/v2.5 実写画像
└── examples/goodcase-8slides/        # 全 8 枚ソース・Blender スクリプト・GLB・検証スクリプト
```

## 謝辞

- ナラティブ構成（平凡なテンプレートが自ら書き換わる導入、1 ページ 1 立体メタファー、カメラによる数量表現、出典ラベル、1 度傾く結末）は Nikita（`@fluxxrider`）氏の *The Last Boring Slide* から学んでいます：https://x.com/fluxxrider/status/2125622238481371372
- スタイルロックとビルド時バリデーションの設計は `guizang-ppt-skill` を参考にしています。
- 固定 16:9 ステージと `display:none` を使わないスライド切替は `frontend-slides` を参考にしています。
- Three.js（MIT、`assets/three.LICENSE`）、meshoptimizer（MIT、`assets/meshoptimizer.LICENSE`）、Unbounded / Geist / Geist Mono フォント（SIL OFL 1.1、`assets/fonts/OFL.txt`）。

## License

[MIT](LICENSE)
