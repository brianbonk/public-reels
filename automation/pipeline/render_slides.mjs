// Render carousel slides to PNG with the pre-installed Playwright Chromium.
//   node pipeline/render_slides.mjs <absolute post dir> <slide count>
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');   // pre-installed Playwright (CommonJS)
import { createServer } from 'node:http';
import { readFileSync, existsSync, statSync } from 'node:fs';
import { join, extname, relative, resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..'), [post, n] = process.argv.slice(2);
const T = { '.html': 'text/html', '.json': 'application/json', '.ttf': 'font/ttf', '.png': 'image/png', '.jpg': 'image/jpeg' };
const srv = createServer((q, r) => { const p = join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!p.startsWith(ROOT) || !existsSync(p) || statSync(p).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': T[extname(p)] || 'application/octet-stream' }); r.end(readFileSync(p)); });
await new Promise(r => srv.listen(0, '127.0.0.1', r));
const b = await chromium.launch(), pg = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
const rel = relative(join(ROOT, 'templates/carousel'), post);
for (let i = 1; i <= +n; i++) {
  await pg.goto(`http://127.0.0.1:${srv.address().port}/templates/carousel/carousel.html?post=${encodeURIComponent(rel)}&slide=${i}`);
  await pg.evaluate(() => window.ready);
  await pg.screenshot({ path: join(post, `slide-${String(i).padStart(2, '0')}.png`) });
}
await b.close(); srv.close();
