[中文](README.md) | English | [日本語](README.ja.md)

# carl-3d-ppt

**Turn any talk, pitch, or explainer into a 100% offline single-file 3D HTML presentation.**  
Typography and readability are locked by Style Lock CS-1, while every slide is free to switch into its own 3D art world — powered by Blender high-poly modeling, Cycles lighting/AO baking, Meshopt compression, 60 fps real-time Three.js interaction, anti-spoiler voiceover sync, and closed-loop audio-video self-review. Double-click to present with zero external network requests.

### One-Line Install (Claude Code / Codex / Cursor / Antigravity)

```bash
npx skills add LearnPrompt/carl-3d-ppt
```

![v2.5 cinematic 3D pipeline: wireframe clay to Cycles-baked photorealistic Zhaozhou Bridge](docs/images/v25/zhaozhou-hero-21x9.jpg)

### Live Interactive Demo (8 Slides · 6 Distinct 3D Art Styles)

👉 **[Launch Live Demo on GitHub Pages](https://learnprompt.github.io/carl-3d-ppt/)**  
(Controls: `← →` or `Space` to advance · drag to orbit 3D scenes · drag split dividers / press `X` to explode assemblies · `A` autoplay · `O` overview · `P` presenter notes · `F` fullscreen · `M` sound)

---

## v2.5 Real Captures (GPT-6.3 Astra Persistent Mode + Blender Cycles Bake + 60 fps Real-Time)

### 1. Historical Engineering Explainer: *Why the Zhaozhou Bridge Has Stood for 1,400 Years*
8 slides, 15-minute full narrated interactive walkthrough built end-to-end from Liang Sicheng's 1933 survey measurements: 482k-tri bridge + 230k-tri weathered limestone & iron-cramp macro, Cycles lighting/AO baked and Meshopt-compressed into a single 59 MB offline HTML file running at a sustained **60 fps** at 1080p.

| 4-Beat Showcase (Sunset / Spandrel Flood / 230k Iron Cramp / 28-Arch Cutaway) | "100x Visual Fidelity" Same-Camera Before & After (90 tris → 230k tris) |
|---|---|
| ![Zhaozhou Bridge 100x 4-frame showcase](docs/images/v25/zhaozhou-100x-4frames.jpg) | ![Zhaozhou Bridge v1 vs 100x comparison](docs/images/v25/zhaozhou-v1-vs-100x.jpg) |

### 2. Keynote-Grade Promo Deck: *Origin of a Red Chair* (GoodCase.ai)
8 slides across 6 original filmic 3D worlds — 1.24M source triangles + 7 Meshopt-compressed models packed into one 52.9 MB zero-network HTML file running at **60 fps**. On the Red Chair room slide, drag the fluted glass pane vertically for live optical refraction, or press `X` to lift and inspect the exploded backrest and joint shadows.

| 8-Shot Detail Collage Across 6 Original Filmic Worlds | Live Slide Interaction: Fluted Glass Refraction (Left) & `X`-Key Explode (Right) |
|---|---|
| ![Origin of a Red Chair 8-shot details](docs/images/v25/redchair-8details.jpg) | ![Red chair fluted glass and exploded backrest interaction](docs/images/v25/redchair-interactive.jpg) |

<details>
<summary>See v2.5 closed-loop audio-video review in action (auto-catching an 8-second title spoiler)</summary>

![Before and after red-box comparison of audio-video anti-spoiler fix](docs/images/v25/audio-anti-spoiler.jpg)

</details>

---

## Classic 8-Slide · 6-Style Showcase (100% Offline Chrome GPU Captures)

| 2D Shatter → 16-Layer Tunnel + 24 Golden Dominoes | Handmade Layered Paper-Cut Diorama (Exact 24:18:8) |
|---|---|
| ![Shatter tunnel and cascading golden dominoes](docs/images/02-tunnel.jpg) | ![Layered paper-cut theater](docs/images/03-1.jpg) |

| Dolomites Alpine Wildflower Diorama (Blender Baked GLB) | Pastel Clay Tool Studio (Blender Baked GLB + Glass Lens) |
|---|---|
| ![Dolomites alpine diorama](docs/images/04-1.jpg) | ![Pastel clay studio](docs/images/05-1.jpg) |

| Deep-Space Fresnel Dual Orbits (Custom GLSL, 14 vs 5) | Live Draggable 3D Split-Screen (Blueprint vs Warm Sculpt) |
|---|---|
| ![Dual orbital galaxy](docs/images/06-1.jpg) | ![Draggable 3D split-screen comparison](docs/images/07-1.jpg) |

<details>
<summary>View full 21-frame contact sheet & Blender greybox silhouette gate</summary>

![Full 21-frame contact sheet](docs/images/contact.jpg)

![Blender greybox 4-item silhouette sheet](docs/images/clay-greybox-4items.png)

</details>

---

## Highlights

- **Zero-Network Single-File HTML**: Three.js (r187), `GLTFLoader`, `MeshoptDecoder`, offline fonts (Unbounded / Geist / Geist Mono), baked `.glb` models, and optional voiceover/BGM tracks are all embedded in one `deck.html`. Double-click anywhere offline.
- **Lock the Skeleton, Unlock the Art World (CS-1)**: The validator enforces clean typography, minimum font size (≥ 24px), title safe zones, banning generic purple-blue AI gradients, honest data encoding, and dull-template bookends — while each 3D slide owns its own `THREE.Scene`, three-point studio lighting, PMREM environment reflections, and exposure without cross-bleeding.
- **Three Production Tracks**:
  - **Fast Single-File Track (~1 MB)**: Built on `assets/template.html` with procedural studio PMREM, three-point lighting, hand-written filmic post-pass (ACES tone mapping, subtle bloom, vignette, fine grain), `K.bevelBox`, and `K.contactShadow`.
  - **High-Craft Multi-Style Track (see `examples/goodcase-8slides/`)**: Author organic/sculpted hero assets with reproducible Blender 5.2 Python scripts, pass a pure greybox silhouette gate first, bake Cycles lighting, tangent normals & assembly AO with Meshopt compression into `.glb` files, and auto-inline via `#deck-assets` for smooth 60 fps real-time interaction.
  - **Persistent Explainer 3D Track (v2.5)**: Built for long-horizon agents with native audio-video perception (such as GPT-6.3 Astra) — combining **verified research → high-poly disassemblable 3D models (`K.explode` / `K.focusPart` + Meshopt) → `#deck-cues` narration, beat sync & `data-reveal` anti-spoiler timing → pre-playback shader warmup → `record.mjs` MP4 export with muxed audio for closed-loop visual-audio self-review**.
- **Static + Video Closed-Loop Verification**: `build.mjs` lints style lock & cue timelines and bundles assets; `selftest.mjs` runs 16 regression checks; `shoot.mjs` captures every beat on GPU using an explicit file list (preventing mixed-size collage drops); `record.mjs` renders a deterministic MP4 (`video_audit/preview.mp4`) with muxed audio, flags `<8`-frame caption flickers, and logs `revealFirstSeen` timestamps for anti-spoiler review.

---

## Quick Start (One Prompt After Installing)

Once installed, give your coding agent everything in one prompt:

```text
Use carl-3d-ppt to create an 8-slide 3D presentation about <your topic>.
Use these verified facts and numbers: <paste data or file path>.
Give each slide a distinct physical metaphor and art direction, use Blender modeling + Cycles lighting/AO bake + Meshopt compression for smooth 60 fps real-time interaction,
run build.mjs, shoot.mjs, and record.mjs, review the rendered video & audio for clipping or spoilers, and deliver the final deck.html.
```

### CLI Workflow (Development & Reproduction)

```bash
# 1. Start a new deck from the built-in template
cp assets/template.html deck.src.html
node scripts/build.mjs deck.src.html      # Lint CS-1 & cues, inline audio/GLB → offline deck.html
node scripts/shoot.mjs deck.html          # Capture every beat on GPU + shots/contact.jpg
node scripts/record.mjs deck.html         # Render deterministic MP4 + audio → video_audit/preview.mp4
node scripts/selftest.mjs                 # Run all 16 style-lock & cue-timeline regression tests

# 2. Reproduce the 8-slide, 6-style showcase (examples/goodcase-8slides/)
node examples/goodcase-8slides/scripts/pack_full_deck.mjs
node examples/goodcase-8slides/scripts/verify_full_deck.mjs
```

To re-run the Blender 5.2 modeling & baking scripts (requires Blender 5.2+ installed locally):

```bash
/Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 \
  --python examples/goodcase-8slides/scripts/build_alpine_textured.py
```

---

## Repository Layout

```text
carl-3d-ppt/
├── SKILL.md                          # Main skill guide (workflow, parameters, gotchas)
├── references/style-lock.md          # CS-1 typography skeleton lock & multi-style rules
├── assets/                           # template.html, Three.js r187, GLTFLoader, MeshoptDecoder, offline fonts
├── scripts/                          # build.mjs, shoot.mjs, record.mjs, selftest.mjs
├── docs/                             # GitHub Pages live demo (index.html) & v1/v2.5 showcase renders
└── examples/goodcase-8slides/        # Complete 8-slide source, Blender scripts, baked GLBs & verifier
```

## Credits

- Narrative grammar (dull default slide that starts editing itself, one physical metaphor per scene, camera as counter, honesty tags, 1-degree callback ending) learned from Nikita (`@fluxxrider`)'s *The Last Boring Slide*: https://x.com/fluxxrider/status/2125622238481371372
- Style-lock approach (registered allowlists + build-time validator) inspired by `guizang-ppt-skill`.
- Fixed 16:9 scaled stage and no-`display:none` slide switching inspired by `frontend-slides`.
- Three.js (MIT, `assets/three.LICENSE`); meshoptimizer (MIT, `assets/meshoptimizer.LICENSE`); Unbounded, Geist, and Geist Mono fonts (SIL OFL 1.1, `assets/fonts/OFL.txt`).

## License

[MIT](LICENSE)
