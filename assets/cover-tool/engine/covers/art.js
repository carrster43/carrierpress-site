// Carrier Press cover engine, covers/art.js. Copied from the engine by tools/copy-cover-engine-to-site.mjs; edit it there.
// The ornaments, drawn here as shapes in code: original Carrier Press drawings (see LICENSES.md),
// no outside images. Each returns a Path in the drawing's own units, y down.
import { path, Path, place } from "./draw.js";

const TAU = Math.PI * 2;

/** A pointed leaf from (x, y) out along angle a, length l, widest w. */
export function leaf(p, x, y, l, w, a) {
  const c = Math.cos(a), s = Math.sin(a), nx = -s, ny = c;
  const tx = x + c * l, ty = y + s * l;
  const m1x = x + c * l * 0.45, m1y = y + s * l * 0.45;
  return p.M(x, y).C(m1x + nx * w, m1y + ny * w, tx - c * l * 0.15 + nx * w * 0.3, ty - s * l * 0.15 + ny * w * 0.3, tx, ty)
    .C(tx - c * l * 0.15 - nx * w * 0.3, ty - s * l * 0.15 - ny * w * 0.3, m1x - nx * w, m1y - ny * w, x, y).Z();
}

/** A star of n points. */
export function star(p, cx, cy, r, n = 5, inner = 0.45, turn = -Math.PI / 2) {
  const pts = [];
  for (let i = 0; i < n * 2; i++) { const rr = i % 2 ? r * inner : r, a = turn + (i * Math.PI) / n; pts.push([cx + rr * Math.cos(a), cy + rr * Math.sin(a)]); }
  return p.poly(pts);
}

/** A diamond (lozenge). */
export const diamond = (p, cx, cy, w, h) => p.poly([[cx, cy - h], [cx + w, cy], [cx, cy + h], [cx - w, cy]]);

/** A rule broken by a diamond and two dots: the series' signature divider. */
export function divider(cx, y, half, u, weight = 0.9) {
  const p = path(), gap = 9 * u;
  p.rect(cx - half, y - (weight * u) / 2, half - gap, weight * u).rect(cx + gap, y - (weight * u) / 2, half - gap, weight * u);
  diamond(p, cx, y, 4.2 * u, 4.2 * u);
  p.circle(cx - half - 3.2 * u, y, 1.3 * u).circle(cx + half + 3.2 * u, y, 1.3 * u);
  return p;
}

/** A fleuron: a heart-shaped flower head on a curled stem (drawn for the series). */
export function fleuron(cx, cy, r) {
  const p = path(), f = place(cx, cy, r);
  const q = new Path();
  q.M(0, 0.55).C(-0.95, -0.05, -0.75, -0.95, -0.2, -0.75).C(-0.05, -0.7, 0, -0.55, 0, -0.45)
    .C(0, -0.55, 0.05, -0.7, 0.2, -0.75).C(0.75, -0.95, 0.95, -0.05, 0, 0.55).Z();
  p.add(q, f);
  // the curled stem, a crescent so it fills
  const st = new Path();
  st.M(0, 0.5).C(0.1, 0.8, 0.45, 0.95, 0.75, 0.85).C(0.5, 0.88, 0.2, 0.78, 0.06, 0.52).Z();
  p.add(st, f);
  leaf(p, ...f(-0.05, 0.62), r * 0.5, r * 0.14, Math.PI * 0.85);
  return p;
}

/** Sunburst rays between radius r0 and r1 (alternate long and short). */
export function sunburst(cx, cy, r0, r1, n, w) {
  const p = path();
  for (let i = 0; i < n; i++) {
    const a = (i / n) * TAU, rr = i % 2 ? r0 + (r1 - r0) * 0.7 : r1, c = Math.cos(a), s = Math.sin(a), d = (w / 2) * (i % 2 ? 0.7 : 1);
    p.poly([[cx + c * r0 - s * d * 0.2, cy + s * r0 + c * d * 0.2], [cx + c * rr - s * d, cy + s * rr + c * d], [cx + c * rr + s * d, cy + s * rr - c * d], [cx + c * r0 + s * d * 0.2, cy + s * r0 - c * d * 0.2]]);
  }
  return p;
}

/** A keyhole: round head over a flared foot. */
export function keyhole(cx, cy, r) {
  const p = path();
  p.circle(cx, cy, r);
  p.poly([[cx - r * 0.42, cy + r * 0.4], [cx + r * 0.42, cy + r * 0.4], [cx + r * 0.72, cy + r * 2.3], [cx - r * 0.72, cy + r * 2.3]]);
  return p;
}

/** A compass rose: returns [dark points, light points, ring] so it can be drawn in two colours. */
export function compassRose(cx, cy, r, u) {
  const dark = path(), light = path(), ring = path();
  for (let i = 0; i < 8; i++) {
    const a = (i * TAU) / 8 - Math.PI / 2, len = i % 2 ? r * 0.62 : r, w = i % 2 ? r * 0.1 : r * 0.15;
    const c = Math.cos(a), s = Math.sin(a), tip = [cx + c * len, cy + s * len], l = [cx - s * w, cy + c * w], rr = [cx + s * w, cy - c * w];
    dark.poly([[cx, cy], tip, l]);
    light.poly([[cx, cy], rr, tip]);
  }
  ring.ring(cx, cy, r * 0.78, 1.1 * u).ring(cx, cy, r * 0.7, 0.5 * u);
  for (let i = 0; i < 32; i++) { const a = (i * TAU) / 32, c = Math.cos(a), s = Math.sin(a); ring.line(cx + c * r * 0.7, cy + s * r * 0.7, cx + c * r * (i % 4 ? 0.74 : 0.78), cy + s * r * (i % 4 ? 0.74 : 0.78), 0.6 * u); }
  ring.circle(cx, cy, r * 0.05);
  return [dark, light, ring];
}

/** A pointed (lancet) arch as a band of width w: the gothic window. */
export function lancet(x0, y0, x1, y1, w) {
  const p = path(), cx = (x0 + x1) / 2, half = (x1 - x0) / 2, spring = y0 + half * 1.6;
  const arch = (inset, rev) => {
    const a = x0 + inset, b = x1 - inset, top = y0 + inset * 1.25, bot = y1 - inset, sp = spring;
    const pts = [[a, bot], [a, sp]];
    // two arcs meeting at a point: approximated with cubics
    const k = [[a, sp], [a, sp - (sp - top) * 0.55], [cx - (cx - a) * 0.35, top + (sp - top) * 0.12], [cx, top]];
    const k2 = [[cx, top], [cx + (b - cx) * 0.35, top + (sp - top) * 0.12], [b, sp - (sp - top) * 0.55], [b, sp]];
    const q = new Path();
    q.M(...pts[0]).L(...pts[1]).C(...k[1], ...k[2], ...k[3]).C(...k2[1], ...k2[2], ...k2[3]).L(b, bot).Z();
    if (!rev) return q;
    // reversed copy for the hole
    const r = new Path();
    r.M(b, bot).L(b, sp).C(...k2[2], ...k2[1], cx, top).C(...k[2], ...k[1], a, sp).L(a, bot).Z();
    return r;
  };
  p.add(arch(0, false)).add(arch(w, true));
  return p;
}

/** A crescent moon. */
export function crescent(cx, cy, r) {
  const p = path();
  p.circle(cx, cy, r).circle(cx + r * 0.38, cy - r * 0.18, r * 0.82, true);
  return p;
}

/** A Greek key (meander) band from x0 to x1, top y, height h: a running hook on a base line. */
const KEY = ["####.", "#..#.", "#.##.", "#....", "#####"];
export function meander(x0, x1, y, h) {
  const p = path(), t = h / 5, unit = 5 * t, n = Math.max(1, Math.floor((x1 - x0 - t) / unit)), start = x0 + ((x1 - x0) - (n * unit + t)) / 2;
  for (let i = 0; i < n; i++) for (let r = 0; r < 5; r++) {
    const row = r === 4 ? "#####" : KEY[r];
    for (let c0 = 0; c0 < 5;) {
      if (row[c0] !== "#") { c0++; continue; }
      let c1 = c0; while (c1 + 1 < 5 && row[c1 + 1] === "#") c1++;
      p.rect(start + i * unit + c0 * t, y + r * t, (c1 - c0 + 1) * t + (r === 4 ? 0.01 * t : 0), t);
      c0 = c1 + 1;
    }
  }
  p.rect(start + n * unit, y, t, h); // the closing upright
  return p;
}

/** A laurel branch curving along an arc from angle a0 to a1 around (cx, cy). */
export function laurel(cx, cy, r, a0, a1, leaves, size) {
  const p = path();
  const n = leaves, da = (a1 - a0) / n;
  for (let i = 0; i <= n; i++) {
    const a = a0 + da * i, x = cx + r * Math.cos(a), y = cy + r * Math.sin(a), tang = a + (da > 0 ? Math.PI / 2 : -Math.PI / 2);
    leaf(p, x, y, size, size * 0.32, tang - 0.6);
    leaf(p, x, y, size, size * 0.32, tang + 0.6 + Math.PI * 0);
  }
  // the stem
  const steps = 24;
  const pts = [], back = [];
  for (let i = 0; i <= steps; i++) { const a = a0 + ((a1 - a0) * i) / steps; pts.push([cx + (r - size * 0.04) * Math.cos(a), cy + (r - size * 0.04) * Math.sin(a)]); back.push([cx + (r + size * 0.04) * Math.cos(a), cy + (r + size * 0.04) * Math.sin(a)]); }
  p.poly([...pts, ...back.reverse()]);
  return p;
}

/** A trailing vine with leaves along a gentle wave from x0 to x1 at y. */
export function vine(x0, x1, y, amp, u, flip = 1) {
  const p = path(), steps = 40, top = [], bot = [], w = 0.8 * u;
  const yAt = (t) => y + Math.sin(t * Math.PI * 2) * amp * flip;
  for (let i = 0; i <= steps; i++) { const t = i / steps, x = x0 + (x1 - x0) * t; top.push([x, yAt(t) - w / 2]); bot.push([x, yAt(t) + w / 2]); }
  p.poly([...top, ...bot.reverse()]);
  for (let i = 1; i < 8; i++) {
    const t = i / 8, x = x0 + (x1 - x0) * t, yy = yAt(t);
    leaf(p, x, yy, 14 * u, 4.6 * u, (i % 2 ? -1 : 1) * flip * 0.9 - Math.PI / 2 * (i % 2 ? -1 : 1) * 0.35);
  }
  p.circle(x0, y, 1.6 * u).circle(x1, y, 1.6 * u);
  return p;
}

/** A quill feather, tip up-right. */
export function quill(cx, cy, r) {
  const p = path(), f = place(cx, cy, r, -Math.PI / 5);
  const vane = new Path();
  vane.M(0, -1).C(0.32, -0.6, 0.3, 0.1, 0.06, 0.55).L(-0.04, 0.55).C(-0.26, 0.1, -0.3, -0.55, 0, -1).Z();
  p.add(vane, f);
  const shaft = new Path();
  shaft.M(-0.012, -0.85).L(0.012, -0.85).L(0.02, 1).L(-0.005, 1.08).L(-0.02, 1).Z();
  p.add(shaft, f);
  return p;
}

/** Barbs cut into a quill: thin lines in the ground colour, drawn over it. */
export function quillBarbs(cx, cy, r, u) {
  const p = path(), f = place(cx, cy, r, -Math.PI / 5);
  for (let i = 0; i < 9; i++) {
    const y = -0.7 + i * 0.14, l = new Path();
    l.line(0.01, y, 0.24 - Math.abs(y + 0.2) * 0.12, y - 0.12, 0.012).line(-0.01, y, -0.22 + Math.abs(y + 0.2) * 0.1, y - 0.1, 0.012);
    p.add(l, f);
  }
  return p;
}

/** A theatre valance: n swags hanging from y to y + depth across x0..x1. */
export function swags(x0, x1, y, depth, n) {
  const p = path(), w = (x1 - x0) / n;
  p.rect(x0, y - depth * 0.35, x1 - x0, depth * 0.36);
  for (let i = 0; i < n; i++) {
    const a = x0 + i * w, b = a + w;
    p.M(a, y).C(a + w * 0.1, y + depth * 1.15, b - w * 0.1, y + depth * 1.15, b, y).Z();
  }
  return p;
}

/** Tassels under each swag join. */
export function tassels(x0, x1, y, depth, n, u) {
  const p = path(), w = (x1 - x0) / n;
  for (let i = 0; i <= n; i++) {
    const x = x0 + i * w;
    p.rect(x - 0.6 * u, y, 1.2 * u, depth * 0.45).circle(x, y + depth * 0.5, 2.4 * u);
    p.poly([[x - 2.2 * u, y + depth * 0.55], [x + 2.2 * u, y + depth * 0.55], [x + 3.4 * u, y + depth * 0.95], [x - 3.4 * u, y + depth * 0.95]]);
  }
  return p;
}

/** A side curtain gathered toward the foot: side "left" or "right" of the stage. */
export function curtain(x0, y0, x1, y1, side) {
  const p = path(), w = x1 - x0, h = y1 - y0;
  if (side === "left") p.M(x0, y0).L(x1, y0).C(x1 - w * 0.1, y0 + h * 0.5, x0 + w * 0.55, y0 + h * 0.72, x0 + w * 0.3, y1).L(x0, y1).Z();
  else p.M(x1, y0).L(x0, y0).C(x0 + w * 0.1, y0 + h * 0.5, x1 - w * 0.55, y0 + h * 0.72, x1 - w * 0.3, y1).L(x1, y1).Z();
  return p;
}

/** Folds in a curtain: darker slivers. */
export function folds(x0, y0, x1, y1, side, n) {
  const p = path(), w = x1 - x0, h = y1 - y0;
  for (let i = 1; i <= n; i++) {
    const t = i / (n + 1), xa = side === "left" ? x0 + w * t * 0.92 : x1 - w * t * 0.92;
    const xb = side === "left" ? x0 + w * 0.3 * t : x1 - w * 0.3 * t, d = w * 0.018;
    p.M(xa - d, y0).L(xa + d, y0).C(xa, y0 + h * 0.5, xb + d * 2, y0 + h * 0.75, xb + d, y1).L(xb - d, y1).C(xb, y0 + h * 0.75, xa - d * 2, y0 + h * 0.5, xa - d, y0).Z();
  }
  return p;
}

/** A small temple front: pediment, columns, steps. */
export function temple(cx, cy, w, u) {
  const p = path(), h = w * 0.62, top = cy - h / 2, ped = h * 0.28;
  p.poly([[cx - w / 2, top + ped], [cx, top], [cx + w / 2, top + ped]]);
  p.rect(cx - w / 2, top + ped + 1.5 * u, w, h * 0.07);
  const cols = 6, colTop = top + ped + h * 0.07 + 3 * u, colBot = cy + h / 2 - h * 0.16;
  for (let i = 0; i < cols; i++) { const x = cx - w / 2 + w * 0.08 + (i * (w * 0.84)) / (cols - 1); p.rect(x - w * 0.028, colTop, w * 0.056, colBot - colTop); }
  p.rect(cx - w / 2, colBot + 1.5 * u, w, h * 0.05).rect(cx - w / 2 - w * 0.04, colBot + h * 0.08, w * 1.08, h * 0.06);
  return p;
}

/** Deterministic scattered positions (children's stars), from a seed. */
export function scatter(seed, n, x0, y0, x1, y1) {
  let s = seed >>> 0;
  const rnd = () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  return Array.from({ length: n }, () => [x0 + rnd() * (x1 - x0), y0 + rnd() * (y1 - y0), rnd()]);
}
export const seedOf = (t) => { let h = 2166136261; for (const c of String(t)) h = Math.imul(h ^ c.codePointAt(0), 16777619); return h >>> 0; };

/** Stepped art-deco corner brackets inside a box. */
export function decoCorners(x0, y0, x1, y1, len, w) {
  const p = path();
  for (const [x, y, sx, sy] of [[x0, y0, 1, 1], [x1, y0, -1, 1], [x0, y1, 1, -1], [x1, y1, -1, -1]]) {
    const r = (ax, ay, bw, bh) => p.rect(sx > 0 ? ax : ax - bw, sy > 0 ? ay : ay - bh, bw, bh);
    r(x, y, len, w); r(x, y, w, len);
    r(x + sx * w * 2.5, y + sy * w * 2.5, len * 0.55, w); r(x + sx * w * 2.5, y + sy * w * 2.5, w, len * 0.55);
  }
  return p;
}
