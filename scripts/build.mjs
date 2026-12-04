// Regenerate index.html from template.html by inlining a self-contained
// bundle of the music-* notation engine from the sibling music-notes project.
//
// The bundle is built with esbuild from the library entry (dist-lib/components/
// index.js), which registers every music-* custom element as an import side
// effect and embeds the Bravura/Academico fonts as base64 WOFF2 data URLs.
// Inlining makes index.html a single standalone file that also works via file://.
//
// Run: node scripts/build.mjs   (or: npm run build)

import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import { dirname, join, relative } from 'node:path';
import { readFileSync, writeFileSync, statSync } from 'node:fs';

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, '..');
const sibling = join(root, '..', 'music-notes');

const templatePath = join(root, 'template.html');
const outputPath = join(root, 'index.html');
const entry = join(sibling, 'dist-lib', 'components', 'index.js');

function fail(message) {
  console.error(`\x1b[31m✗ ${message}\x1b[0m`);
  process.exit(1);
}

function check(path, label) {
  try {
    statSync(path);
  } catch {
    fail(`${label} not found: ${path}
  Expected the sibling library at: ${sibling}
  Run this build from inside the unfinished-symphonies project.`);
  }
}

check(entry, 'Library entry');
check(templatePath, 'Template');

// esbuild is a transitive dependency of the sibling project; resolve its JS API
// from that node_modules so we do not need to install it here.
let esbuild;
try {
  const require = createRequire(join(sibling, 'package.json'));
  esbuild = require('esbuild');
} catch (error) {
  fail(`Could not load esbuild from the sibling project (${error.message}).
  Install the sibling project's dependencies (npm install in ${relative(root, sibling)}).`);
}

const result = await esbuild.build({
  entryPoints: [entry],
  bundle: true,
  format: 'esm',
  platform: 'browser',
  minify: true,
  target: ['es2020'],
  write: false, // capture in memory; we inline rather than emit a file
  logLevel: 'silent',
  metafile: false,
});

const engine = result.outputFiles[0]?.text;
if (!engine) fail('esbuild produced no output file.');

// Read the template and splice the engine into the marked region.
const template = readFileSync(templatePath, 'utf8');
const marker = /(\s*)<!--\s*ENGINE:START\s*-->[\s\S]*?<!--\s*ENGINE:END\s*-->/;
if (!marker.test(template)) {
  fail('Could not find the ENGINE markers in template.html. Expected:\n    <!-- ENGINE:START -->\n    <!-- ENGINE:END -->');
}

// The minified engine contains no `</script>` today, but escape it anyway: in a
// JS string or regex the `\/` escape is a no-op, so this never changes behavior,
// yet it keeps an inline <script> from being terminated by the HTML parser.
const inlined = engine.replace(/<\/script/gi, '<\\/script');
const indent = template.match(marker)[1];
const scriptBlock = `${indent}<script type="module">\n${inlined}\n${indent}</script>`;
let output = template.replace(marker, () => scriptBlock);

// Inline the favicons as data URIs so index.html stays a single standalone
// file (works via file://). Two variants, picked by the OS color scheme via the
// <link media> attribute — mirroring the page's black-on-white / white-on-black.
const faviconMarker = /(\s*)<!--\s*FAVICON:START\s*-->[\s\S]*?<!--\s*FAVICON:END\s*-->/;
if (faviconMarker.test(template)) {
  const fIndent = template.match(faviconMarker)[1];
  const dataUri = (name) => {
    const svg = readFileSync(join(root, name), 'utf8').replace(/\s+/g, ' ').trim();
    return `data:image/svg+xml,${encodeURIComponent(svg)}`;
  };
  const links = [
    ['(prefers-color-scheme: light)', 'favicon-light.svg'],
    ['(prefers-color-scheme: dark)', 'favicon-dark.svg'],
  ]
    .map(([media, name]) => `${fIndent}<link rel="icon" type="image/svg+xml" href="${dataUri(name)}" media="${media}">`)
    .join('\n');
  output = output.replace(faviconMarker, () => links);
}

writeFileSync(outputPath, output, 'utf8');

const kb = (n) => (n / 1024).toFixed(0) + ' KB';
console.log(`✓ bundled engine:   ${kb(engine.length)} (minified, fonts inlined)`);
console.log(`✓ wrote ${relative(root, outputPath)}:  ${kb(output.length)}`);
console.log('  Open index.html directly, or serve the folder (npm run serve).');
