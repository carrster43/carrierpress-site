// Carrier Press cover engine, covers/raster.js. Copied from the engine by tools/copy-cover-engine-to-site.mjs; edit it there.
// Paints a cover drawing (draw.js) into a picture: RGB, smooth edges, no image library.
// Each shape's area in every pixel is measured exactly across the row and at five heights
// down it, the way the old cover painted its letters.
import { crc32, zlib } from "../maker/zip.js";

const SUB = 5;
let CL = null; // the clip, in whole pixels [x0, y0, x1, y1] (x1, y1 exclusive), or null

function flatten(d, push) {
  let x = 0, y = 0, sx = 0, sy = 0;
  const seg = (a, b) => { push(x, y, a, b); x = a; y = b; };
  for (const c of d) {
    switch (c[0]) {
      case "M": x = sx = c[1]; y = sy = c[2]; break;
      case "L": seg(c[1], c[2]); break;
      case "Z": if (x !== sx || y !== sy) seg(sx, sy); break;
      case "Q": {
        const [, a, b, e, f] = c, x0 = x, y0 = y, n = Math.max(2, Math.min(24, Math.ceil(Math.hypot(e - x0, f - y0) / 6)));
        for (let i = 1; i <= n; i++) { const t = i / n, u = 1 - t; seg(u * u * x0 + 2 * u * t * a + t * t * e, u * u * y0 + 2 * u * t * b + t * t * f); }
        break;
      }
      case "C": {
        const [, a, b, c2, d2, e, f] = c, x0 = x, y0 = y;
        const n = Math.max(3, Math.min(48, Math.ceil((Math.hypot(a - x0, b - y0) + Math.hypot(c2 - a, d2 - b) + Math.hypot(e - c2, f - d2)) / 6)));
        for (let i = 1; i <= n; i++) { const t = i / n, u = 1 - t; seg(u * u * u * x0 + 3 * u * u * t * a + 3 * u * t * t * c2 + t * t * t * e, u * u * u * y0 + 3 * u * u * t * b + 3 * u * t * t * d2 + t * t * t * f); }
        break;
      }
    }
  }
}

/** Edges of a step, in pixels: [x0, y0, x1, y1, ...] flat. */
function edgesOf(op, sc) {
  const out = [];
  const push = (a, b, c, d) => { if (b !== d) out.push(a * sc, b * sc, c * sc, d * sc); };
  if (op.t === "path") flatten(op.d, push);
  else if (op.t === "text") {
    const k = op.size / op.font.upm;
    for (const gl of op.glyphs) {
      const d = op.font.outline(gl.g).map((c) => {
        if (c[0] === "Z") return c;
        const o = [c[0]];
        for (let i = 1; i < c.length; i += 2) {
          const gx = gl.x + c[i] * k, gy = c[i + 1] * k;
          if (op.dir === 90) o.push(op.x + gy, op.y + gx); else o.push(op.x + gx, op.y - gy);
        }
        return o;
      });
      flatten(d, push);
    }
  }
  return out;
}

function blendRow(img, W, y, cover, lo, hi, rgb) {
  const [r, g, b] = rgb;
  const out = CL && (y < CL[1] || y >= CL[3]);
  for (let x = lo; x <= hi; x++) {
    const c = cover[x];
    cover[x] = 0;
    if (out || (CL && (x < CL[0] || x >= CL[2]))) continue;
    if (c <= 0.001) continue;
    const a = c >= 0.999 ? 1 : c, i = (y * W + x) * 3;
    img[i] += (r - img[i]) * a; img[i + 1] += (g - img[i + 1]) * a; img[i + 2] += (b - img[i + 2]) * a;
  }
}

function fillEdges(img, W, H, e, rgb, evenOdd, cover) {
  const n = e.length / 4;
  if (!n) return;
  const idx = [];
  let top = Infinity, low = -Infinity;
  for (let i = 0; i < n; i++) {
    const ya = Math.min(e[i * 4 + 1], e[i * 4 + 3]), yb = Math.max(e[i * 4 + 1], e[i * 4 + 3]);
    idx.push([ya, yb, i]);
    if (ya < top) top = ya; if (yb > low) low = yb;
  }
  idx.sort((a, b) => a[0] - b[0]);
  top = Math.max(0, Math.floor(top)); low = Math.min(H - 1, Math.ceil(low));
  let next = 0, active = [];
  const hits = [];
  for (let y = top; y <= low; y++) {
    let lo = W, hi = -1;
    for (let s = 0; s < SUB; s++) {
      const sy = y + (s + 0.5) / SUB;
      while (next < idx.length && idx[next][0] <= sy) active.push(idx[next++]);
      active = active.filter((a) => a[1] > sy);
      hits.length = 0;
      for (const [ya, , i] of active) {
        if (ya > sy) continue;
        const x0 = e[i * 4], y0 = e[i * 4 + 1], x1 = e[i * 4 + 2], y1 = e[i * 4 + 3];
        hits.push([x0 + ((sy - y0) * (x1 - x0)) / (y1 - y0), y1 > y0 ? 1 : -1]);
      }
      if (hits.length < 2) continue;
      hits.sort((a, b) => a[0] - b[0]);
      let wind = 0;
      for (let i = 0; i < hits.length - 1; i++) {
        wind += hits[i][1];
        if (evenOdd ? !(wind & 1) : !wind) continue;
        const a = Math.max(0, hits[i][0]), b = Math.min(W, hits[i + 1][0]);
        if (b <= a) continue;
        const ia = Math.floor(a), ib = Math.min(W - 1, Math.floor(b));
        if (ia < lo) lo = ia; if (ib > hi) hi = ib;
        if (ia === ib) cover[ia] += (b - a) / SUB;
        else { cover[ia] += (ia + 1 - a) / SUB; for (let x = ia + 1; x < ib; x++) cover[x] += 1 / SUB; cover[ib] += (b - ib) / SUB; }
      }
    }
    if (hi >= lo) blendRow(img, W, y, cover, lo, hi, rgb);
  }
}

function fillRect(img, W, H, op, sc, cover) {
  const x0 = op.x * sc, y0 = op.y * sc, x1 = (op.x + op.w) * sc, y1 = (op.y + op.h) * sc;
  const ya = Math.max(0, Math.floor(y0)), yb = Math.min(H - 1, Math.ceil(y1) - 1);
  const xa = Math.max(0, Math.floor(x0)), xb = Math.min(W - 1, Math.ceil(x1) - 1);
  for (let y = ya; y <= yb; y++) {
    const vy = Math.min(y + 1, y1) - Math.max(y, y0);
    if (vy <= 0) continue;
    for (let x = xa; x <= xb; x++) cover[x] = vy * (Math.min(x + 1, x1) - Math.max(x, x0));
    blendRow(img, W, y, cover, xa, xb, op.fill);
  }
}

function drawImage(img, W, H, op, sc) {
  const { img: src } = op, x0 = op.x * sc, y0 = op.y * sc, w = op.w * sc, h = op.h * sc;
  const ya = Math.max(0, Math.floor(y0)), yb = Math.min(H - 1, Math.ceil(y0 + h) - 1);
  const xa = Math.max(0, Math.floor(x0)), xb = Math.min(W - 1, Math.ceil(x0 + w) - 1);
  for (let y = ya; y <= yb; y++) {
    if (CL && (y < CL[1] || y >= CL[3])) continue;
    const v = Math.min(src.h - 1, Math.max(0, ((y + 0.5 - y0) / h) * src.h - 0.5)), v0 = Math.floor(v), v1 = Math.min(src.h - 1, v0 + 1), fv = v - v0;
    for (let x = xa; x <= xb; x++) {
      if (CL && (x < CL[0] || x >= CL[2])) continue;
      const u = Math.min(src.w - 1, Math.max(0, ((x + 0.5 - x0) / w) * src.w - 0.5)), u0 = Math.floor(u), u1 = Math.min(src.w - 1, u0 + 1), fu = u - u0;
      const o = (y * W + x) * 3;
      for (let k = 0; k < 3; k++) {
        const p = (yy, xx) => src.rgb[(yy * src.w + xx) * 3 + k];
        img[o + k] = (p(v0, u0) * (1 - fu) + p(v0, u1) * fu) * (1 - fv) + (p(v1, u0) * (1 - fu) + p(v1, u1) * fu) * fv;
      }
    }
  }
}

/** The drawing as RGB pixels, W x H; sc turns drawing units into pixels. */
export function rasterize(draw, W, H, sc = 1) {
  // Bytes, not floats: a 1600 x 2560 picture is 12 MB this way, and a Worker shares 128 MB.
  const img = new Uint8ClampedArray(W * H * 3).fill(255);
  const cover = new Float32Array(W + 2);
  CL = null;
  for (const op of draw.ops) {
    if (op.t === "clip") { CL = [Math.round(op.x * sc), Math.round(op.y * sc), Math.round((op.x + op.w) * sc), Math.round((op.y + op.h) * sc)]; continue; }
    if (op.t === "unclip") { CL = null; continue; }
    if (op.t === "rect") fillRect(img, W, H, op, sc, cover);
    else if (op.t === "image") drawImage(img, W, H, op, sc);
    else fillEdges(img, W, H, edgesOf(op, sc), op.fill, op.rule === "evenodd", cover);
  }
  CL = null;
  return new Uint8Array(img.buffer);
}

/** RGB pixels as PNG bytes. */
export async function png(rgb, W, H) {
  const row = W * 3, raw = new Uint8Array((row + 1) * H);
  for (let y = 0; y < H; y++) {
    const o = y * (row + 1), s = y * row;
    raw[o] = 1; // "Sub": each byte less the one to its left, which flat colour turns to zeros
    for (let i = 0; i < row; i++) raw[o + 1 + i] = (rgb[s + i] - (i >= 3 ? rgb[s + i - 3] : 0)) & 255;
  }
  const head = new Uint8Array(13), v = new DataView(head.buffer);
  v.setUint32(0, W); v.setUint32(4, H); head[8] = 8; head[9] = 2;
  const parts = [new Uint8Array([137, 80, 78, 71, 13, 10, 26, 10]), chunk("IHDR", head), chunk("IDAT", await zlib(raw)), chunk("IEND", new Uint8Array(0))];
  const out = new Uint8Array(parts.reduce((n, p) => n + p.length, 0));
  let o = 0;
  for (const p of parts) { out.set(p, o); o += p.length; }
  return out;
}
function chunk(type, data) {
  const b = new Uint8Array(12 + data.length), v = new DataView(b.buffer);
  v.setUint32(0, data.length);
  for (let i = 0; i < 4; i++) b[4 + i] = type.charCodeAt(i);
  b.set(data, 8);
  v.setUint32(8 + data.length, crc32(b.subarray(4, 8 + data.length)));
  return b;
}
