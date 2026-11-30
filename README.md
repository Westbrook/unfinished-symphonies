# Unfinished Symphony: Bach

A single standalone HTML page that spells **Bach** in music notation — using the
real `music-*` custom elements from the sibling
[`../music-notes`](../music-notes) project, rendered with VexFlow underneath.

Inspired by <https://unfinishedsymphoni.es/>, but instead of hand-rolled
`<m-bar>`/`<m-note>` glyphs it uses the genuine notation engine.

## What it shows

The name **Bach** written as pitches (the German-notation mnemonic
B = B♭, C = H):

| Letter | Pitch | Duration |
| ------ | ----- | -------- |
| **B**  | B♭4   | half     |
| **A**  | A4    | quarter  |
| **C**  | C5    | quarter  |
| **H**  | B4    | whole    |

The score is laid out on a treble-clef staff in **two 4/4 measures**:

- **Measure 1:** B♭4 (half) + A4 (quarter) + C5 (quarter)
- **Measure 2:** B4 (whole), ending on a **double bar line**

A whole note overflows a single 4/4 bar, so the staff splits the four notes
across two bars — mirroring the reference, which auto-splits its four notes too.

## Design

- **Centered**, both vertically and horizontally, and responsive (desktop →
  mobile). On narrow screens the notation reflows into stacked systems instead of
  overflowing.
- **Light / dark follows the OS** (`prefers-color-scheme`). There is no theme
  toggle and no other UI — just the notation.
- The notation itself is monochrome ink on white "paper" inside the component's
  shadow root, so the paper stays white in both schemes and only the surrounding
  page background adapts.
- The default on-screen transcript ("Read score as text") and diagnostics panels
  are hidden via `::part(transcript)` / `::part(diagnostics)`, and the measure
  number is suppressed (`measure-numbers="none"`) for a clean, minimal page.

## Files

| File                 | Purpose |
| -------------------- | ------- |
| `index.html`         | The deliverable — a single self-contained page (engine + fonts inlined). Open it directly. |
| `template.html`      | Readable source with `<!-- ENGINE:START/END -->` markers; the human-authored CSS and markup. |
| `scripts/build.mjs`  | Regenerates `index.html` by inlining a minified esbuild bundle of the engine. |

## Build

Regenerate `index.html` from `template.html`:

```sh
node scripts/build.mjs
```

The build bundles `../music-notes/dist-lib/components/index.js` with esbuild —
which registers every `music-*` element as an import side effect and embeds the
Bravura/Academico fonts as base64 WOFF2 — then inlines the result between the
`ENGINE` markers. Because the engine is inlined, `index.html` is fully
self-contained and runs **offline** and **via `file://`**.

The build is self-contained: it resolves esbuild from the sibling project's
`node_modules` (a transitive dependency via Vite), so it does **not** require
anything to be installed in this folder.

## Serve or open

The page is a single file, so either:

- open `index.html` directly in a browser (it works via `file://`), or
- serve the folder, e.g. `python3 -m http.server 8123` and visit
  <http://127.0.0.1:8123/index.html>.

## Note on the existing config

This folder already contained `package.json`, `vite.config.ts`, and
`tsconfig.json` from an **unrelated** project (`opencode-keep-trying`, an OpenCode
plugin). Those were left untouched — no scripts were added to that `package.json`.
This page's build is driven entirely by `scripts/build.mjs` and does not depend on
them.
