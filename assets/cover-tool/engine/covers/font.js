// Carrier Press cover engine, covers/font.js. Copied from the engine by tools/copy-cover-engine-to-site.mjs; edit it there.
// What a cover needs from a TrueType font beyond ttf.js: each glyph's outline (so the same
// letters can be painted into a picture, not only embedded in a PDF) and the pair kerning the
// type designer set (GPOS "kern"). No font library; runs the same on Cloudflare and in a browser.
import { readFont, glyphsOf } from "../print/ttf.js";

const tablesOf = (b, v) => {
  const t = {};
  const n = v.getUint16(4);
  for (let i = 0; i < n; i++) {
    const at = 12 + i * 16;
    t[String.fromCharCode(b[at], b[at + 1], b[at + 2], b[at + 3])] = { off: v.getUint32(at + 8), len: v.getUint32(at + 12) };
  }
  return t;
};

/** readFont plus outline(g) and kern(a, b), both in font units. */
export function coverFont(bytes, name) {
  const f = readFont(bytes, name);
  if (f.outline) return f;
  const b = f.bytes, v = new DataView(b.buffer, b.byteOffset, b.byteLength), t = tablesOf(b, v);
  if (!t.glyf || !t.loca) throw new Error(`font ${name}: no outlines (glyf)`);
  const longLoca = v.getInt16(t.head.off + 50) === 1;
  const loca = (g) => (longLoca ? v.getUint32(t.loca.off + g * 4) : v.getUint16(t.loca.off + g * 2) * 2);
  const cache = new Map();

  /** Contours of a glyph: [[{x, y, on}]]. */
  function contours(g, depth = 0) {
    if (cache.has(g)) return cache.get(g);
    const start = loca(g), end = loca(g + 1);
    let out = [];
    if (end > start && depth < 8) {
      const at = t.glyf.off + start;
      const nc = v.getInt16(at);
      if (nc >= 0) out = simple(at, nc);
      else out = composite(at, depth);
    }
    cache.set(g, out);
    return out;
  }
  function simple(at, nc) {
    const ends = [];
    for (let i = 0; i < nc; i++) ends.push(v.getUint16(at + 10 + i * 2));
    const n = nc ? ends[nc - 1] + 1 : 0;
    let p = at + 10 + nc * 2;
    p += 2 + v.getUint16(p);
    const flags = new Uint8Array(n);
    for (let i = 0; i < n;) {
      const fl = b[p++];
      flags[i++] = fl;
      if (fl & 8) { let r = b[p++]; while (r-- > 0 && i < n) flags[i++] = fl; }
    }
    const xs = new Int32Array(n), ys = new Int32Array(n);
    let x = 0;
    for (let i = 0; i < n; i++) {
      const fl = flags[i];
      if (fl & 2) { const d = b[p++]; x += fl & 16 ? d : -d; } else if (!(fl & 16)) { x += v.getInt16(p); p += 2; }
      xs[i] = x;
    }
    let y = 0;
    for (let i = 0; i < n; i++) {
      const fl = flags[i];
      if (fl & 4) { const d = b[p++]; y += fl & 32 ? d : -d; } else if (!(fl & 32)) { y += v.getInt16(p); p += 2; }
      ys[i] = y;
    }
    const out = [];
    let s = 0;
    for (const e of ends) {
      const c = [];
      for (let i = s; i <= e; i++) c.push({ x: xs[i], y: ys[i], on: !!(flags[i] & 1) });
      if (c.length) out.push(c);
      s = e + 1;
    }
    return out;
  }
  function composite(at, depth) {
    const out = [];
    let p = at + 10, more = true;
    while (more) {
      const fl = v.getUint16(p), g = v.getUint16(p + 2);
      p += 4;
      let dx, dy;
      if (fl & 1) { dx = v.getInt16(p); dy = v.getInt16(p + 2); p += 4; } else { dx = v.getInt8(p); dy = v.getInt8(p + 1); p += 2; }
      let a = 1, bb = 0, c = 0, d = 1;
      const f2 = (o) => v.getInt16(o) / 16384;
      if (fl & 8) { a = d = f2(p); p += 2; } else if (fl & 0x40) { a = f2(p); d = f2(p + 2); p += 4; } else if (fl & 0x80) { a = f2(p); bb = f2(p + 2); c = f2(p + 4); d = f2(p + 6); p += 8; }
      if (!(fl & 2)) { dx = 0; dy = 0; } // point-matched components: rare in Latin text faces
      for (const k of contours(g, depth + 1)) out.push(k.map((q) => ({ x: a * q.x + c * q.y + dx, y: bb * q.x + d * q.y + dy, on: q.on })));
      more = !!(fl & 0x20);
    }
    return out;
  }

  /** A glyph as path commands: [["M",x,y],["L",x,y],["Q",cx,cy,x,y],["Z"]], y up. */
  f.outline = (g) => {
    const out = [];
    for (const c of contours(g)) {
      const n = c.length, s = c.findIndex((q) => q.on);
      // Start on a point that lies on the curve (or between two control points if none does),
      // walk the rest, and come back to it.
      const first = s < 0 ? { x: (c[0].x + c[n - 1].x) / 2, y: (c[0].y + c[n - 1].y) / 2, on: true } : c[s];
      const seq = s < 0 ? [...c, first] : [...c.slice(s + 1), ...c.slice(0, s), first];
      out.push(["M", first.x, first.y]);
      let ctrl = null;
      for (const q of seq) {
        if (q.on) { out.push(ctrl ? ["Q", ctrl.x, ctrl.y, q.x, q.y] : ["L", q.x, q.y]); ctrl = null; }
        else if (ctrl) { out.push(["Q", ctrl.x, ctrl.y, (ctrl.x + q.x) / 2, (ctrl.y + q.y) / 2]); ctrl = q; }
        else ctrl = q;
      }
      out.push(["Z"]);
    }
    return out;
  };

  f.kern = readKern(b, v, t.GPOS);
  return f;
}

/** GPOS pair kerning (lookup type 2, also inside type 9 extensions), as kern(a, b) in font units. */
function readKern(b, v, gpos) {
  if (!gpos) return () => 0;
  const G = gpos.off;
  const featureList = G + v.getUint16(G + 6), lookupList = G + v.getUint16(G + 8);
  const lookups = new Set();
  for (let i = 0, n = v.getUint16(featureList); i < n; i++) {
    const r = featureList + 2 + i * 6;
    if (String.fromCharCode(b[r], b[r + 1], b[r + 2], b[r + 3]) !== "kern") continue;
    const ft = featureList + v.getUint16(r + 4);
    for (let j = 0, m = v.getUint16(ft + 2); j < m; j++) lookups.add(v.getUint16(ft + 4 + j * 2));
  }
  const coverage = (o) => {
    const fmt = v.getUint16(o), map = new Map();
    if (fmt === 1) for (let i = 0, n = v.getUint16(o + 2); i < n; i++) map.set(v.getUint16(o + 4 + i * 2), i);
    else for (let i = 0, n = v.getUint16(o + 2); i < n; i++) { const r = o + 4 + i * 6, s = v.getUint16(r), e = v.getUint16(r + 2), k = v.getUint16(r + 4); for (let g = s; g <= e; g++) map.set(g, k + g - s); }
    return map;
  };
  const classDef = (o) => {
    const fmt = v.getUint16(o), map = new Map();
    if (fmt === 1) { const s = v.getUint16(o + 2); for (let i = 0, n = v.getUint16(o + 4); i < n; i++) map.set(s + i, v.getUint16(o + 6 + i * 2)); }
    else if (fmt === 2) for (let i = 0, n = v.getUint16(o + 2); i < n; i++) { const r = o + 4 + i * 6; for (let g = v.getUint16(r); g <= v.getUint16(r + 2); g++) map.set(g, v.getUint16(r + 4)); }
    return map;
  };
  const bits = (x) => { let n = 0; while (x) { n += x & 1; x >>= 1; } return n; };
  const xAdv = (fmt) => (fmt & 4 ? bits(fmt & 3) * 2 : -1);
  const subs = [];
  for (const li of [...lookups].sort((x, y) => x - y)) {
    const L = lookupList + v.getUint16(lookupList + 2 + li * 2);
    let type = v.getUint16(L);
    for (let i = 0, n = v.getUint16(L + 4); i < n; i++) {
      let s = L + v.getUint16(L + 6 + i * 2);
      if (type === 9) { if (v.getUint16(s + 2) !== 2) continue; s = s + v.getUint32(s + 4); } else if (type !== 2) continue;
      const fmt = v.getUint16(s), vf1 = v.getUint16(s + 4), vf2 = v.getUint16(s + 6);
      const size1 = bits(vf1) * 2, size2 = bits(vf2) * 2, xa = xAdv(vf1);
      const cov = coverage(s + v.getUint16(s + 2));
      if (fmt === 1) {
        const sets = s + 10;
        subs.push((a, c) => {
          const k = cov.get(a);
          if (k === undefined) return null;
          const ps = s + v.getUint16(sets + k * 2), rec = 2 + size1 + size2;
          for (let j = 0, m = v.getUint16(ps); j < m; j++) if (v.getUint16(ps + 2 + j * rec) === c) return xa < 0 ? 0 : v.getInt16(ps + 2 + j * rec + 2 + xa);
          return null;
        });
      } else if (fmt === 2) {
        const c1 = classDef(s + v.getUint16(s + 8)), c2 = classDef(s + v.getUint16(s + 10)), n2 = v.getUint16(s + 14), rec = size1 + size2;
        subs.push((a, c) => {
          if (!cov.has(a)) return null;
          const k1 = c1.get(a) || 0, k2 = c2.get(c) || 0;
          return xa < 0 ? 0 : v.getInt16(s + 16 + (k1 * n2 + k2) * rec + xa);
        });
      }
    }
  }
  const memo = new Map();
  return (a, c) => {
    const key = a * 65536 + c;
    if (memo.has(key)) return memo.get(key);
    let r = 0;
    for (const s of subs) { const x = s(a, c); if (x !== null) { r = x; break; } }
    memo.set(key, r);
    return r;
  };
}

/**
 * A line of type, set: glyphs with their x from the line's start (in the size given), and its width.
 * track = extra space after every letter but the last, in the same units as size.
 */
export function shape(f, text, size, track = 0) {
  const k = size / f.upm, gl = glyphsOf(f, text), out = [];
  let x = 0;
  for (let i = 0; i < gl.length; i++) {
    const [g, ch] = gl[i];
    out.push({ g, ch, x });
    x += f.adv[g] * k;
    if (i < gl.length - 1) x += (f.kern(g, gl[i + 1][0]) * k) + track;
  }
  return { glyphs: out, width: x };
}
export const widthOf = (f, text, size, track = 0) => shape(f, text, size, track).width;
