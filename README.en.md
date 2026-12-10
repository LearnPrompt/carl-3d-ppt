[中文](README.md) | English | [日本語](README.ja.md)

# carl-3d-ppt

**Turn any talk, pitch, or report into a 100% offline single-file 3D HTML presentation.**  
Typography and readability are locked by Style Lock CS-1, while every slide is free to switch into its own 3D art world — powered by real-time Three.js, optional Blender-baked `.glb` models inlined directly into the file, 2D-to-3D shatter-tunnel transitions, and live draggable 3D split-screen comparisons. Double-click to present with zero external network requests.

### One-Line Install (Claude Code / Codex / Cursor / Antigravity)

```bash
npx skills add LearnPrompt/carl-3d-ppt
```

### Live Interactive Demo (8 Slides · 6 Distinct 3D Art Styles)

👉 **[Launch Live Demo on GitHub Pages](https://learnprompt.github.io/carl-3d-ppt/)**  
(Controls: `← →` or `Space` to advance · drag to orbit 3D scenes · drag horizontally on Slide 7 to compare 3D worlds · `A` autoplay · `O` overview · `P` presenter notes · `F` fullscreen · `M` sound)

---

## Real Chrome GPU Captures (100% Offline Single-File Output)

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

- **Zero-Network Single-File HTML**: Three.js (r187), `GLTFLoader`, offline fonts (Unbounded / Geist / Geist Mono), and baked `.glb` assets are all embedded in one `deck.html`. Double-click anywhere offline.
- **Lock the Skeleton, Unlock the Art World (CS-1)**: The validator enforces clean typography, minimum font size (≥ 24px), title safe zones, honest data encoding, and dull-template bookends — while each 3D slide owns its own `THREE.Scene`, three-point studio lighting, PMREM environment reflections, and exposure without cross-bleeding.
- **Two Fidelity Tracks**:
  - **Fast Single-File Track (~1 MB)**: Built on `assets/template.html` with procedural studio PMREM, three-point lighting, hand-written filmic post-pass (ACES tone mapping, subtle bloom, vignette, fine grain), `K.bevelBox`, and `K.contactShadow`.
  - **High-Craft Multi-Style Track (~8 MB, see `examples/goodcase-8slides/`)**: Author organic/sculpted hero assets with reproducible Blender 5.2 Python scripts, pass a pure greybox silhouette gate first, bake tangent normals & assembly AO into compact `.glb` files, and pair with custom Three.js shaders and interactive mechanics.
- **Automated Build & Chrome GPU Verification**: `build.mjs` lints and bundles, `selftest.mjs` runs 12 regression checks on the lock rules, and `shoot.mjs` captures every beat on the GPU into `shots/contact.jpg` for visual inspection.

---

## Quick Start (One Prompt After Installing)

Once installed, give your coding agent everything in one prompt:

```text
Use carl-3d-ppt to create a 10-slide 3D presentation about <your topic>.
Use these verified facts and numbers: <paste data or file path>.
Give each slide a distinct physical metaphor and art direction, run build.mjs and shoot.mjs, visually inspect contact.jpg, and deliver the final deck.html.
```

### CLI Workflow (Development & Reproduction)

```bash
# 1. Start a new deck from the built-in template
cp assets/template.html deck.src.html
node scripts/build.mjs deck.src.html      # Lint CS-1 rules and bundle offline deck.html
node scripts/shoot.mjs deck.html          # Capture every beat on GPU + shots/contact.jpg
node scripts/selftest.mjs                 # Run all 12 style-lock regression tests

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
├── assets/                           # template.html, Three.js r187, GLTFLoader, offline fonts
├── scripts/                          # build.mjs, shoot.mjs, selftest.mjs
├── docs/                             # GitHub Pages live demo (index.html) & showcase renders
└── examples/goodcase-8slides/        # Complete 8-slide source, Blender scripts, baked GLBs & verifier
```

## Credits

- Narrative grammar (dull default slide that starts editing itself, one physical metaphor per scene, camera as counter, honesty tags, 1-degree callback ending) learned from Nikita (`@fluxxrider`)'s *The Last Boring Slide*: https://x.com/fluxxrider/status/2125622238481371372
- Style-lock approach (registered allowlists + build-time validator) inspired by `guizang-ppt-skill`.
- Fixed 16:9 scaled stage and no-`display:none` slide switching inspired by `frontend-slides`.
- Three.js (MIT, `assets/three.LICENSE`); Unbounded, Geist, and Geist Mono fonts (SIL OFL 1.1, `assets/fonts/OFL.txt`).

## License

[MIT](LICENSE)
