// Usage: node scripts/stills.mjs <compositionId> <frame,frame,...> [outPrefix]
// Bundles once, then renders each frame as a JPEG into out/.
import { bundle } from '@remotion/bundler';
import { renderStill, selectComposition } from '@remotion/renderer';
import path from 'node:path';

const [id = 'TinyHeroes', framesArg = '0', prefix = 'still'] = process.argv.slice(2);
const frames = framesArg.split(',').map(Number);
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const browserExecutable = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const chromiumOptions = { gl: 'swangle' };

const t0 = Date.now();
const serveUrl = await bundle({ entryPoint: path.join(root, 'src/index.ts') });
const composition = await selectComposition({ serveUrl, id, browserExecutable, chromiumOptions });
console.log(`bundled in ${((Date.now() - t0) / 1000).toFixed(1)}s`);
for (const frame of frames) {
  const t = Date.now();
  const output = path.join(root, 'out', `${prefix}_${String(frame).padStart(3, '0')}.jpg`);
  await renderStill({ serveUrl, composition, frame, output, imageFormat: 'jpeg', jpegQuality: 90, browserExecutable, chromiumOptions, logLevel: 'error' });
  console.log(`frame ${frame} -> ${path.basename(output)} ${((Date.now() - t) / 1000).toFixed(1)}s`);
}
