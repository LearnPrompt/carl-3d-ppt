[中文](README.md) | [English](README.en.md) | 日本語

# carl-3d-ppt

**あらゆるプレゼン・登壇資料・レポートを、100% オフライン単一 HTML の 3D プレゼンテーションに変換するスキルです。**  
文字組の読みやすさはスタイルロック（CS-1）で守りつつ、スライドごとに全く異なる 3D アートスタイルへ切り替え可能。Three.js リアルタイム描画、Blender でベイクした高精度 `.glb` のインライン埋め込み、2D から 3D へ突き抜けるトンネル演出、マウスドラッグでリアルタイム比較できる 3D 分割画面まで対応。ダブルクリックだけで外部通信ゼロで再生できます。

### 1 行インストール（Claude Code / Codex / Cursor / Antigravity）

```bash
npx skills add LearnPrompt/carl-3d-ppt
```

### オンラインデモ（全 8 枚・6 種類の独立 3D スタイル）

👉 **[GitHub Pages でライブデモを体験する](https://learnprompt.github.io/carl-3d-ppt/)**  
（操作：`← →` / `Space` でスライド送り · ドラッグで 3D 回転 · 7 枚目は左右ドラッグで 3D 分割比較 · `A` 自動再生 · `O` 一覧 · `P` 発表者ノート · `F` 全画面 · `M` 音声）

---

## Chrome GPU 実写プレビュー（完全オフライン単一ファイル出力）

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

- **完全オフライン単一 HTML**：Three.js（r187）、`GLTFLoader`、オフラインフォント（Unbounded / Geist / Geist Mono）、ベイク済み `.glb` をすべて 1 つの `deck.html` に内包。外部ネットワーク通信ゼロで動作します。
- **骨格をロックし、画風を解放（CS-1）**：見出し安全領域、最小フォントサイズ（24px 以上）、データ表現の正確さ、あえて平凡なオフィス風テンプレートの起承転結を厳格に維持しながら、各 3D ページは独立した `THREE.Scene`・3 点照明・環境反射・露出を持ちます。
- **用途に応じた 2 つの制作トラック**：
  - **軽量トラック（約 1 MB）**：`assets/template.html` ベース。プロシージャル環境光、3 点スタジオ照明、フィルム調ポストパス、面取りジオメトリ `K.bevelBox`、接地影 `K.contactShadow` を標準搭載。
  - **ハイクラフト多画風トラック（約 8 MB・`examples/goodcase-8slides/`）**：有機造形やクラフト小物は Blender 5.2 Python スクリプトでグレーボックス検証 → 法線・AO ベイク → GLB インライン埋め込みまで一貫自動化。
- **ビルド検証と GPU 自動撮影**：`build.mjs` でルール検証とバンドル、`selftest.mjs` で 12 項目の回帰テスト、`shoot.mjs` でローカル Chrome GPU による全ビート撮影と `contact.jpg` 生成を行います。

---

## 使い方（インストール後、1 回の指示で作成）

インストール後、お使いの AI エージェントにそのまま指示を出してください：

```text
carl-3d-ppt を使って「＜テーマ＞」の 10 枚前後の 3D プレゼンを作成してください。
使用する実データ：＜データや資料パスを貼り付け＞。
ページごとに異なる立体メタファーと画風を設計し、build.mjs と shoot.mjs を通して contact.jpg を目視確認した上で deck.html を納品してください。
```

### ローカル CLI ワークフロー（開発・再現）

```bash
# 1. 内蔵テンプレートから新規プレゼンを作成
cp assets/template.html deck.src.html
node scripts/build.mjs deck.src.html      # CS-1 検証と単一 deck.html 生成
node scripts/shoot.mjs deck.html          # GPU 自動撮影と shots/contact.jpg 生成
node scripts/selftest.mjs                 # 12 項目のスタイルロック回帰テスト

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
├── assets/                           # template.html・Three.js r187・GLTFLoader・フォント
├── scripts/                          # build.mjs・shoot.mjs・selftest.mjs
├── docs/                             # GitHub Pages ライブデモ（index.html）と実写画像
└── examples/goodcase-8slides/        # 全 8 枚ソース・Blender スクリプト・GLB・検証スクリプト
```

## 謝辞

- ナラティブ構成（平凡なテンプレートが自ら書き換わる導入、1 ページ 1 立体メタファー、カメラによる数量表現、出典ラベル、1 度傾く結末）は Nikita（`@fluxxrider`）氏の *The Last Boring Slide* から学んでいます：https://x.com/fluxxrider/status/2125622238481371372
- スタイルロックとビルド時バリデーションの設計は `guizang-ppt-skill` を参考にしています。
- 固定 16:9 ステージと `display:none` を使わないスライド切替は `frontend-slides` を参考にしています。
- Three.js（MIT、`assets/three.LICENSE`）、Unbounded / Geist / Geist Mono フォント（SIL OFL 1.1、`assets/fonts/OFL.txt`）。

## License

[MIT](LICENSE)
