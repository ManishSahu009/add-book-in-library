// Colour-fill a black-and-white book figure without changing any line, label or shape.
// Enclosed light regions (box interiors) are tinted; ink (lines, text) and the outer background stay as they are.
// Usage: node scripts/colorize.mjs <in.png> <out.png> [--info]
import fs from "node:fs";
import os from "node:os";
import zlib from "node:zlib";
import { Worker, isMainThread, parentPort } from "node:worker_threads";
import { fileURLToPath } from "node:url";

const PALETTE = [
  [219, 234, 254], // blue
  [220, 252, 231], // green
  [254, 243, 199], // amber
  [237, 233, 254], // violet
  [204, 251, 241], // teal
  [252, 231, 243], // pink
  [255, 237, 213], // orange
  [224, 231, 255], // indigo
];

function crc32(buf) {
  let c, crc = 0xffffffff;
  for (let n = 0; n < buf.length; n++) {
    c = (crc ^ buf[n]) & 0xff;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    crc = (crc >>> 8) ^ c;
  }
  return (crc ^ 0xffffffff) >>> 0;
}

function decode(buf) {
  let p = 8, w, h, depth, ctype, interlace, plte = null, trns = null; const idat = [];
  while (p < buf.length) {
    const len = buf.readUInt32BE(p), type = buf.toString("ascii", p + 4, p + 8), d = buf.subarray(p + 8, p + 8 + len);
    if (type === "IHDR") { w = d.readUInt32BE(0); h = d.readUInt32BE(4); depth = d[8]; ctype = d[9]; interlace = d[12]; }
    else if (type === "PLTE") plte = d;
    else if (type === "tRNS") trns = d;
    else if (type === "IDAT") idat.push(d);
    else if (type === "IEND") break;
    p += 12 + len;
  }
  if (interlace) throw new Error("interlaced PNG not supported");
  const ch = { 0: 1, 2: 3, 3: 1, 4: 2, 6: 4 }[ctype];
  const bpp = Math.max(1, (ch * depth) >> 3), stride = (w * ch * depth + 7) >> 3;
  const raw = zlib.inflateSync(Buffer.concat(idat)), out = Buffer.alloc(stride * h);
  for (let y = 0; y < h; y++) {
    const f = raw[y * (stride + 1)], src = y * (stride + 1) + 1, dst = y * stride;
    for (let x = 0; x < stride; x++) {
      const a = x >= bpp ? out[dst + x - bpp] : 0, b = y ? out[dst - stride + x] : 0, c = x >= bpp && y ? out[dst - stride + x - bpp] : 0;
      let v = raw[src + x];
      if (f === 1) v += a; else if (f === 2) v += b; else if (f === 3) v += (a + b) >> 1;
      else if (f === 4) { const pp = a + b - c, pa = Math.abs(pp - a), pb = Math.abs(pp - b), pc = Math.abs(pp - c); v += pa <= pb && pa <= pc ? a : pb <= pc ? b : c; }
      out[dst + x] = v & 255;
    }
  }
  const rgb = new Uint8Array(w * h * 3), max = (1 << depth) - 1;
  const sample = (row, i) => depth === 8 ? out[row + i] : depth === 16 ? out[row + i * 2] : (out[row + ((i * depth) >> 3)] >> (8 - depth - ((i * depth) & 7))) & max;
  for (let y = 0; y < h; y++) {
    const row = y * stride;
    for (let x = 0; x < w; x++) {
      const o = (y * w + x) * 3; let r, g, b, al = 255;
      if (ctype === 3) { const i = sample(row, x); r = plte[i * 3]; g = plte[i * 3 + 1]; b = plte[i * 3 + 2]; if (trns && i < trns.length) al = trns[i]; }
      else if (ctype === 0 || ctype === 4) { const s = sample(row, x * ch); r = g = b = depth === 8 || depth === 16 ? s : Math.round(s * 255 / max); if (ctype === 4) al = sample(row, x * ch + 1); }
      else { r = sample(row, x * ch); g = sample(row, x * ch + 1); b = sample(row, x * ch + 2); if (ctype === 6) al = sample(row, x * ch + 3); }
      if (al < 255) { r = (r * al + 255 * (255 - al)) / 255; g = (g * al + 255 * (255 - al)) / 255; b = (b * al + 255 * (255 - al)) / 255; }
      rgb[o] = r; rgb[o + 1] = g; rgb[o + 2] = b;
    }
  }
  return { w, h, rgb };
}

function encode(w, h, rgb) {
  const stride = w * 3, raw = Buffer.alloc((stride + 1) * h);
  for (let y = 0; y < h; y++) {
    raw[y * (stride + 1)] = 1;
    for (let x = 0; x < stride; x++) raw[y * (stride + 1) + 1 + x] = (rgb[y * stride + x] - (x >= 3 ? rgb[y * stride + x - 3] : 0)) & 255;
  }
  const chunk = (type, data) => { const len = Buffer.alloc(4); len.writeUInt32BE(data.length); const td = Buffer.concat([Buffer.from(type, "ascii"), data]); const c = Buffer.alloc(4); c.writeUInt32BE(crc32(td)); return Buffer.concat([len, td, c]); };
  const ihdr = Buffer.alloc(13); ihdr.writeUInt32BE(w, 0); ihdr.writeUInt32BE(h, 4); ihdr[8] = 8; ihdr[9] = 2;
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk("IHDR", ihdr), chunk("IDAT", zlib.deflateSync(raw, { level: 9 })), chunk("IEND", Buffer.alloc(0))]);
}

export function colorize({ w, h, rgb }, offset = 0) {
  const n = w * h, lum = new Uint8Array(n), sat = new Uint8Array(n);
  for (let i = 0; i < n; i++) {
    const r = rgb[i * 3], g = rgb[i * 3 + 1], b = rgb[i * 3 + 2];
    lum[i] = (r * 299 + g * 587 + b * 114) / 1000; sat[i] = Math.max(r, g, b) - Math.min(r, g, b);
  }
  const colourful = (() => { let c = 0; for (let i = 0; i < n; i += 7) if (sat[i] > 40) c++; return c / (n / 7) > 0.02; })();
  const INK = 150, paper = new Uint8Array(n);
  for (let i = 0; i < n; i++) paper[i] = lum[i] >= INK && sat[i] < 30 ? 1 : 0;
  const label = new Int32Array(n).fill(-1), comps = [], stack = new Int32Array(n);
  for (let s = 0; s < n; s++) {
    if (!paper[s] || label[s] >= 0) continue;
    const id = comps.length; let top = 0, area = 0, sum = 0, border = false, minx = w, maxx = 0, miny = h, maxy = 0;
    stack[top++] = s; label[s] = id;
    while (top) {
      const i = stack[--top], x = i % w, y = (i / w) | 0; area++; sum += lum[i];
      if (x < minx) minx = x; if (x > maxx) maxx = x; if (y < miny) miny = y; if (y > maxy) maxy = y;
      if (x === 0 || y === 0 || x === w - 1 || y === h - 1) border = true;
      if (x > 0 && paper[i - 1] && label[i - 1] < 0) { label[i - 1] = id; stack[top++] = i - 1; }
      if (x < w - 1 && paper[i + 1] && label[i + 1] < 0) { label[i + 1] = id; stack[top++] = i + 1; }
      if (y > 0 && paper[i - w] && label[i - w] < 0) { label[i - w] = id; stack[top++] = i - w; }
      if (y < h - 1 && paper[i + w] && label[i + w] < 0) { label[i + w] = id; stack[top++] = i + w; }
    }
    comps.push({ area, mean: sum / area, border, bw: maxx - minx + 1, bh: maxy - miny + 1 });
  }
  const minArea = Math.max(900, n * 0.0012), tones = new Map(); let filled = 0;
  const colour = comps.map(c => {
    if (c.border || c.area < minArea || c.bw < 24 || c.bh < 14 || c.area > n * 0.6) return null;
    if (c.area / (c.bw * c.bh) < 0.25) return null;
    const tone = Math.round(c.mean / 14);
    if (!tones.has(tone)) tones.set(tone, PALETTE[(tones.size + offset) % PALETTE.length]);
    filled++; return tones.get(tone);
  });
  if (!colourful) {
    for (let i = 0; i < n; i++) {
      const id = label[i]; if (id < 0 || !colour[id]) continue;
      const c = colour[id], k = Math.min(1, lum[i] / comps[id].mean);
      for (let j = 0; j < 3; j++) rgb[i * 3 + j] = Math.round(c[j] * k);
    }
    // soften the anti-aliased ink edge next to a tinted region so no grey halo remains
    for (let i = 0; i < n; i++) {
      if (paper[i] || lum[i] < 90) continue;
      const nb = [i - 1, i + 1, i - w, i + w].find(j => j >= 0 && j < n && label[j] >= 0 && colour[label[j]]);
      if (nb === undefined) continue;
      const c = colour[label[nb]], k = Math.min(1, lum[i] / comps[label[nb]].mean);
      for (let j = 0; j < 3; j++) rgb[i * 3 + j] = Math.round(c[j] * k);
    }
  }
  return { filled: colourful ? 0 : filled, tones: tones.size, colourful, regions: comps.length };
}

const hash = s => [...s].reduce((a, c) => (a * 31 + c.charCodeAt(0)) >>> 0, 7);
export { decode, encode };
const SELF = fileURLToPath(import.meta.url);

function processFigure(src, dst, f) {
  const img = decode(fs.readFileSync(`${src}/${f}`)), info = colorize(img, hash(f) % PALETTE.length);
  const out = `${dst}/${f}`;
  if (info.filled > 0) fs.writeFileSync(out, encode(img.w, img.h, img.rgb)); else if (fs.existsSync(out)) fs.unlinkSync(out);
  return { f, ...info };
}

if (!isMainThread) {
  // worker: colour one figure per message, send the report row back
  parentPort.on("message", m => parentPort.postMessage({ i: m.i, row: processFigure(m.src, m.dst, m.f) }));
} else if (process.argv[2] === "--book") {
  // node scripts/colorize.mjs --book <slug> [--force]  -> books/<slug>/figures-color/*.png (+ report.json)
  // Figures run in parallel (one worker per core). A figure is skipped when its result is newer than the source image
  // and this script; use --force to redo everything. Pixels are identical to a sequential run.
  const slug = process.argv[3], force = process.argv.includes("--force"), src = `books/${slug}/figures`, dst = `books/${slug}/figures-color`;
  fs.mkdirSync(dst, { recursive: true });
  const files = fs.readdirSync(src).filter(f => f.endsWith(".png")).sort();
  const repPath = `${dst}/report.json`, rep = new Array(files.length);
  let old = new Map(), repTime = 0;
  if (!force && fs.existsSync(repPath)) {
    repTime = fs.statSync(repPath).mtimeMs;
    try { old = new Map(JSON.parse(fs.readFileSync(repPath, "utf8")).map(r => [r.f, r])); } catch { old = new Map(); }
  }
  const selfTime = fs.statSync(SELF).mtimeMs, todo = [];
  files.forEach((f, i) => {
    const r = old.get(f), out = `${dst}/${f}`;
    const fresh = r && repTime >= selfTime && repTime >= fs.statSync(`${src}/${f}`).mtimeMs &&
      (r.filled > 0 ? fs.existsSync(out) && fs.statSync(out).mtimeMs >= fs.statSync(`${src}/${f}`).mtimeMs : !fs.existsSync(out));
    if (fresh) rep[i] = r; else todo.push(i);
  });
  const finish = () => {
    fs.writeFileSync(repPath, JSON.stringify(rep));
    console.log(slug, "figures", rep.length, "colour-filled", rep.filter(r => r.filled).length, "already colourful", rep.filter(r => r.colourful).length, "nothing to fill", rep.filter(r => !r.filled && !r.colourful).length, "(reused", files.length - todo.length + ")");
  };
  if (!todo.length) finish();
  else {
    const n = Math.min(todo.length, Math.max(1, os.availableParallelism()), 8); let next = 0, done = 0;
    const feed = w => { if (next < todo.length) { const i = todo[next++]; w.postMessage({ i, src, dst, f: files[i] }); } else w.terminate(); };
    for (let k = 0; k < n; k++) {
      const w = new Worker(SELF);
      w.on("message", m => { rep[m.i] = m.row; if (++done === todo.length) finish(); feed(w); });
      w.on("error", e => { console.error("worker failed:", e); process.exit(1); });
      feed(w);
    }
  }
} else if (process.argv[1] && process.argv[1].endsWith("colorize.mjs")) {
  const [inp, outp] = process.argv.slice(2);
  const img = decode(fs.readFileSync(inp)), info = colorize(img, hash(inp.split("/").pop()) % PALETTE.length);
  if (outp) fs.writeFileSync(outp, encode(img.w, img.h, img.rgb));
  console.log(JSON.stringify({ file: inp, w: img.w, h: img.h, ...info }));
}
