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
  mobile).
- **Light / dark follows the OS** (`prefers-color-scheme`): light mode is black
  ink on a white page; dark mode is white ink on a black page. There is no
  theme toggle and no other UI — just the notation.
- The notation is monochrome ink on a white field baked into the component's
  shadow root, with no theming hook of its own. In dark mode the page applies
  `filter: invert(1)` to the staff, so the white field becomes the black page
  and the ink becomes white.
- The default on-screen transcript ("Read score as text") and diagnostics
  panels are hidden via `::part(transcript)` / `::part(diagnostics)`, and the
  measure number is suppressed (`measure-numbers="none"`) for a clean, minimal
  page.
- The **favicon** is the real Bravura treble-clef glyph (extracted from the
  font embedded in the engine), on a rounded tile that mirrors the page: white
  with ink in light mode, black with white in dark mode. Both variants are
  inlined as data URIs and selected with `<link media>`.

## Files

| File                    | Purpose |
| ----------------------- | ------- |
| `index.html`             | The deliverable — a single self-contained page (engine, fonts, and favicons inlined). Open it directly. |
| `template.html`          | Readable source with `<!-- ENGINE:START/END -->` and `<!-- FAVICON:START/END -->` markers. |
| `favicon-light.svg`      | Favicon source: white tile, ink clef. |
| `favicon-dark.svg`       | Favicon source: black tile, white clef. |
| `scripts/build.mjs`      | Regenerates `index.html` (esbuild engine bundle + favicon data URIs inlined). |
| `scripts/glyph2path.py`  | Extracts the treble-clef glyph outline from the Bravura font embedded in `index.html`. |
| `scripts/make-favicon.py`| Builds `favicon-light.svg` / `favicon-dark.svg` from the extracted glyph. |

## Build

Regenerate `index.html` from `template.html`:

```sh
node scripts/build.mjs
```

The build bundles `../music-notes/dist-lib/components/index.js` with esbuild —
which registers every `music-*` element as an import side effect and embeds the
Bravura/Academico fonts as base64 WOFF2 — then inlines the result, plus the two
favicon data URIs, between the markers. Because everything is inlined,
`index.html` is fully self-contained and runs **offline** and **via `file://`**.

The build is self-contained: it resolves esbuild from the sibling project's
`node_modules` (a transitive dependency via Vite), so it does **not** require
anything to be installed in this folder.

## Regenerating the favicon

The favicon glyphs come from the Bravura font embedded in the engine, so
regenerating them needs `fontTools` (one-time, in a scratch venv):

```sh
python3 -m venv /tmp/fc-venv
/tmp/fc-venv/bin/pip install fonttools brotli
/tmp/fc-venv/bin/python scripts/glyph2path.py index.html /tmp/clef.json
/tmp/fc-venv/bin/python scripts/make-favicon.py /tmp/clef.json .
node scripts/build.mjs
```

## Serve or open

The page is a single file, so either:

- open `index.html` directly in a browser (it works via `file://`), or
- serve the folder, e.g. `python3 -m http.server 8123` and visit
  <http://127.0.0.1:8123/index.html>.

## Note on the existing config

This folder also contains `package.json`, `vite.config.ts`, and `tsconfig.json`
from an **unrelated** project (`opencode-keep-trying`, an OpenCode plugin).
Those are untouched — no scripts were added to that `package.json`. This page's
build is driven entirely by `scripts/build.mjs` and does not depend on them.
