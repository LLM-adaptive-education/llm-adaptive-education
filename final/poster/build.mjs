// Renders poster.html to poster.pdf (A0 landscape) and poster_preview.png.
// Run from frontend/ dependencies: node final/poster/build.mjs
import { createRequire } from "node:module";
import { fileURLToPath, pathToFileURL } from "node:url";
import path from "node:path";
const name = process.argv[2] ?? "poster";
const here = path.dirname(fileURLToPath(import.meta.url));
const { chromium } = createRequire(path.join(here, "../../frontend/package.json"))("playwright-core");
const b = await chromium.launch({ channel: "chrome" });
const p = await b.newPage({ viewport: { width: 4494, height: 3179 }, deviceScaleFactor: 0.5 });
await p.goto(pathToFileURL(path.join(here, `${name}.html`)).href);
await p.evaluate(() => document.fonts.ready);
const info = await p.evaluate(() => ({
  words: document.body.innerText.split(/\s+/).filter((w) => /\w/.test(w)).length,
  overflow: [...document.querySelectorAll("section,.poster,.col")].filter((e) => e.scrollHeight > e.clientHeight + 2 || e.scrollWidth > e.clientWidth + 2).map((e) => e.className + e.id),
  cols: [...document.querySelectorAll(".col")].map((c) => [c.getBoundingClientRect().bottom, c.lastElementChild.getBoundingClientRect().bottom]),
  minPt: Math.min(...[...document.querySelectorAll("body *")].filter((e) => [...e.childNodes].some((n) => n.nodeType === 3 && n.data.trim())).map((e) => parseFloat(getComputedStyle(e).fontSize) * 0.75)),
}));
console.log(JSON.stringify(info));
await p.screenshot({ path: path.join(here, `${name}_preview.png`) });
await p.pdf({ path: path.join(here, `${name}.pdf`), width: "1189mm", height: "841mm", printBackground: true, pageRanges: "1" });
await b.close();
