[中文](README.md) | [English](README.en.md) | 日本語

# carl-3d-ppt

**あらゆるプレゼン・製品発表・歴史解説を、100% オフライン単一 HTML の 3D インタラクティブ資料に変換するスキルです。**  
文字組の読みやすさはスタイルロック（CS-1）で守りつつ、スライドごとに全く異なる 3D アートスタイルへ切り替え可能。Blender のハイポリ造形＋Cycles 照明・AO ベイク＋Meshopt 圧縮により、Three.js で 60 fps リアルタイム操作と音声同期・ネタバレ防止表示・音声付き動画の自律レビューまで完結します。ダブルクリックだけで外部通信ゼロで再生できます。

### 1 行インストール（Claude Code / Codex / Cursor / Antigravity）

```bash
npx skills add LearnPrompt/carl-3d-ppt
```

![メイン事例：グレーモデルから Cycles ベイク写実の趙州橋へ](docs/images/v25/zhaozhou-hero-21x9.jpg)

---

## 🕹️ オンライン実機体験ハブ（クリックですぐ操作・インストール不要）

全デモ共通操作：`← →` / `Space` でスライド送り · **ドラッグで 3D 回転・断面スライス・分解操作** · `A` ナレーション付き自動再生 · `O` 一覧 · `P` 発表者ノート · `F` 全画面 · `M` ミュート（右上のフローティングバーから全事例をワンクリック切替可能）。

| ポジション | 事例タイトル | オンライン 3D 体験ページ | 高画質・音声付き動画 |
|---|---|---|---|
| **⭐ メイン事例・歴史工学解説** | **『趙州橋はなぜ 1400 年崩れないのか』100 倍映画版** | 👉 **[メイン 3D 体験ページを開く](https://learnprompt.github.io/carl-3d-ppt/)** | 🎬 **[高画質解説動画を再生](https://learnprompt.github.io/carl-3d-ppt/videos/?play=zhaozhou)** · [MP4](https://github.com/LearnPrompt/carl-3d-ppt/releases/download/v2.5/zhaozhou-100x-highlight.mp4) |
| **📣 プロモ事例・発表会向け** | **『赤い椅子の来歴』GoodCase.ai プロモ PPT** | 👉 **[赤い椅子 3D ページを開く](https://learnprompt.github.io/carl-3d-ppt/redchair/)** · [7 枚目リビングへ直行](https://learnprompt.github.io/carl-3d-ppt/redchair/#7.1) | 🎬 **[プロモ本編を再生](https://learnprompt.github.io/carl-3d-ppt/videos/?play=redchair)** · **[ガラス屈折＆分解実録](https://learnprompt.github.io/carl-3d-ppt/videos/?play=redchair-live)** |
| **🔄 同題リメイク・v2 進化版** | **『GoodCase 全 8 枚・6 画風リメイク版』** | 👉 **[リメイク版 3D ページを開く](https://learnprompt.github.io/carl-3d-ppt/goodcase-v2/)** | 🎬 **[リメイク版動画を再生](https://learnprompt.github.io/carl-3d-ppt/videos/?play=goodcase-v2)** · [MP4](https://github.com/LearnPrompt/carl-3d-ppt/releases/download/v2.5/goodcase-v2-redo-full.mp4) |
| **🕰️ 初版比較・v1 クラシック** | **『GoodCase 全 8 枚・6 画風初版』** | 👉 **[初版 v1 と比較する](https://learnprompt.github.io/carl-3d-ppt/v1-classic/)** | 🎞️ **[全動画シアターを開く](https://learnprompt.github.io/carl-3d-ppt/videos/)** |

---

## ⭐ メイン事例：『趙州橋はなぜ 1400 年崩れないのか』（100 倍映画版）

> **全 8 枚・15 分ナレーション付きインタラクティブ解説・48 万面主橋 ＋ 23 万面鍛鉄カスガイ・1080p 60 fps 動作**  
> 👉 **[趙州橋 3D インタラクティブ体験へ](https://learnprompt.github.io/carl-3d-ppt/)**　｜　🎬 **[音声付き解説ハイライト動画を見る](https://learnprompt.github.io/carl-3d-ppt/videos/?play=zhaozhou)**

梁思成 1933 年の実測値をもとに自律考証し、28 連独立アーチ・4 つの分水用小アーチ・鍛鉄カスガイを再現。どのページでも一時停止して自由に回転・拡大し、スライダーで 28 連アーチ断面をリアルタイムに切断して観察できます。

| 実機モーションプレビュー（夕景全景 → 分水小アーチ → 23 万面カスガイ → 28 連断面） | 「視覚精度 100 倍」再構築ビフォー・アフター（90 面 → 23 万面鍛鉄） |
|---|---|
| ![趙州橋 100 倍映画版 動作 GIF](docs/images/v25/demo-zhaozhou.gif) | ![趙州橋 初版 vs 100 倍映画版 同画角比較](docs/images/v25/zhaozhou-v1-vs-100x.jpg) |

<details>
<summary>趙州橋 4 幕の高精細静止画を見る</summary>

![趙州橋 100 倍映画版 4 フレーム](docs/images/v25/zhaozhou-100x-4frames.jpg)

</details>

---

## 📣 プロモ事例：『赤い椅子の来歴』（GoodCase.ai 発表会向け 3D PPT）

> **全 8 枚・6 つのオリジナル映画調ワールド・124 万ポリゴン・52.9 MB 単一オフライン HTML・60 fps 動作**  
> 👉 **[プロモ 3D ページをフル体験](https://learnprompt.github.io/carl-3d-ppt/redchair/)**　｜　🪑 **[7 枚目リビングへ直行して触る](https://learnprompt.github.io/carl-3d-ppt/redchair/#7.1)**　｜　🎬 **[2 分半プロモ本編を見る](https://learnprompt.github.io/carl-3d-ppt/videos/?play=redchair)**

3D PPT 最大の醍醐味は、**どのスライドでも手を伸ばして直接触れること**。「赤い椅子のリビング」では縦リブすりガラスを上下ドラッグしてリアルタイム光学屈折を確認でき、`X` キーで背もたれを浮かせて接合影まで観察できます。3 枚目の光学鏡筒の分解や、5 枚目の黄金ハープをマウスで弾く体験もそのまま遊べます。

| 実機インタラクション収録：すりガラス屈折ドラッグ ＋ `X` キー背もたれ分解 | 6 つのオリジナル映画調 3D ワールド 8 カット特写 |
|---|---|
| ![赤い椅子のすりガラス屈折と分解 GIF](docs/images/v25/demo-redchair.gif) | ![赤い椅子の来歴 8 カット特写](docs/images/v25/redchair-8details.jpg) |

---

## 🔄 同題リメイク事例：『GoodCase 全 8 枚・6 画風リメイク版』（v1 → v2）

> **75 万面ドロミーティ高山 ＋ 23 万面粘土ワークベンチ・ネタバレ防止ナレーション同期**  
> 👉 **[リメイク版 3D ページを体験](https://learnprompt.github.io/carl-3d-ppt/goodcase-v2/)**　｜　🕰️ **[初版 v1 と比較](https://learnprompt.github.io/carl-3d-ppt/v1-classic/)**　｜　🎬 **[リメイク版フル動画を見る](https://learnprompt.github.io/carl-3d-ppt/videos/?play=goodcase-v2)**

同一データ・同一 8 枚構成のまま GPT-6.3 Astra 持続モードと v2.5 音動画クローズドループで全面リメイク。岩肌や粘土質感の飛躍に加え、自律音動画レビューが 4 枚目の「ナレーションより 8 秒早く結論が出てしまうネタバレ」を自動検出して修正しました。

| リメイク版モーションプレビュー（2D 破壁トンネル → 75 万面高山 → 3D 左右分割比較） | 左：初版 v1（Opus 5.5 手動 5 周） vs 右：リメイク版 v2（GPT-6.3 Astra 持続） |
|---|---|
| ![GoodCase v2 リメイク版 動作 GIF](docs/images/v25/demo-goodcase-v2.gif) | ![Opus 5.5 初版 vs GPT-6.3 Astra リメイク版比較](docs/images/v25/goodcase-v1-vs-v2.jpg) |

<details>
<summary>音動画レビューによる 8 秒ネタバレ自動修正比較と全 21 フレーム一覧を見る</summary>

![音動画ブラインドレビューによるネタバレ防止ビフォー・アフター](docs/images/v25/audio-anti-spoiler.jpg)

![全 21 フレーム一覧](docs/images/contact.jpg)

</details>

---

## 主な特徴

- **完全オフライン単一 HTML**：Three.js（r187）、`GLTFLoader`、`MeshoptDecoder`、オフラインフォント（Unbounded / Geist / Geist Mono）、ベイク済み `.glb`、さらに任意のナレーション／BGM 音声まですべて 1 つの `deck.html` に内包。外部通信ゼロで再生できます。
- **骨格をロックし、画風を解放（CS-1）**：見出し安全領域、最小フォントサイズ（24px 以上）、AI 特有の青紫グラデーション禁止、データ表現の正確さ、あえて平凡なオフィス風テンプレートの起承転結を厳格に維持しながら、各 3D ページは独立した `THREE.Scene`・3 点照明・環境反射・露出を持ちます。
- **用途に応じた 3 つの制作トラック**：
  - **軽量トラック（約 1 MB）**：`assets/template.html` ベース。プロシージャル環境光、3 点スタジオ照明、フィルム調ポストパス、面取りジオメトリ `K.bevelBox`、接地影 `K.contactShadow` を標準搭載。
  - **ハイクラフト多画風トラック（`examples/goodcase-8slides/`）**：有機造形やクラフト小物は Blender 5.2 Python スクリプトでグレーボックス検証 → Cycles 照明・法線・AO ベイク＋Meshopt 圧縮 → `#deck-assets` 経由で自動 GLB インライン埋め込みまで一貫自動化。
  - **持続モード解説 3D トラック（v2.5）**：長期自律実行とネイティブ音動画理解を備えたモデル（GPT-6.3 Astra 等）向けに、**実データ考証 → 高精細分解 3D 構造（`K.explode` / `K.focusPart` + Meshopt）→ `#deck-cues` 音声・ビート同期と `data-reveal` ネタバレ防止表示 → 再生前シェーダ予熱 → `record.mjs` の音声付き MP4 出力による自律レビュー**まで一気通貫で回せます。
- **静止画＋動画の二重自動検証**：`build.mjs` でルール・タイムライン検証とバンドル、`selftest.mjs` で 16 項目の回帰テスト、`shoot.mjs` で厳密なファイル一覧による `contact.jpg` 生成、`record.mjs` で音声付き `preview.mp4` 生成と 8 フレーム未満の字幕点滅・表示タイミング自動検知を行います。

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
├── docs/                             # GitHub Pages 体験ハブ：趙州橋（トップ）・赤い椅子・GoodCase v2・動画シアター・初版 v1
└── examples/goodcase-8slides/        # 全 8 枚ソース・Blender スクリプト・GLB・検証スクリプト
```

## 謝辞

- ナラティブ構成（平凡なテンプレートが自ら書き換わる導入、1 ページ 1 立体メタファー、カメラによる数量表現、出典ラベル、1 度傾く結末）は Nikita（`@fluxxrider`）氏の *The Last Boring Slide* から学んでいます：https://x.com/fluxxrider/status/2125622238481371372
- スタイルロックとビルド時バリデーションの設計は `guizang-ppt-skill` を参考にしています。
- 固定 16:9 ステージと `display:none` を使わないスライド切替は `frontend-slides` を参考にしています。
- Three.js（MIT、`assets/three.LICENSE`）、meshoptimizer（MIT、`assets/meshoptimizer.LICENSE`）、Unbounded / Geist / Geist Mono フォント（SIL OFL 1.1、`assets/fonts/OFL.txt`）。

## License

[MIT](LICENSE)
