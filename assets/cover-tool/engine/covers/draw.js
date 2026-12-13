// Carrier Press cover engine, covers/draw.js. Copied from the engine by tools/copy-cover-engine-to-site.mjs; edit it there.
// A cover as a list of drawing steps, in the units of the page it will become (pixels for the
// ebook picture, points for the print PDF), y running down. raster.js paints the list into a
// picture and pdfout.js writes it as PDF, so the ebook front and the printed wrap are the same
// drawing. Everything is filled shapes in flat colour: no strokes, no transparency, so the two
// outputs cannot drift apart and a printer has nothing to flatten.
import { shape } from "./font.js";

const K = 0.5522847498;

/** Path commands, y down: ["M",x,y] ["L",x,y] ["Q",cx,cy,x,y] ["C",x1,y1,x2,y2,x,y] ["Z"]. */
export class Path {
  constructor() { this.d = []; }
  M(x, y) { this.d.push(["M", x, y]); return this; }
  L(x, y) { this.d.push(["L", x, y]); return this; }
  Q(a, b, x, y) { this.d.push(["Q", a, b, x, y]); return this; }
  C(a, b, c, e, x, y) { this.d.push(["C", a, b, c, e, x, y]); return this; }
  Z() { this.d.push(["Z"]); return this; }
  poly(pts, rev = false) { const p = rev ? [...pts].reverse() : pts; p.forEach(([x, y], i) => (i ? this.L(x, y) : this.M(x, y))); return this.Z(); }
  rect(x, y, w, h, rev = false) { return this.poly([[x, y], [x + w, y], [x + w, y + h], [x, y + h]], rev); }
  ellipse(cx, cy, rx, ry, rev = false) {
    const s = rev ? -1 : 1, kx = rx * K, ky = ry * K * s;
    this.M(cx + rx, cy);
    this.C(cx + rx, cy + ky, cx + kx, cy + ry * s, cx, cy + ry * s);
    this.C(cx - kx, cy + ry * s, cx - rx, cy + ky, cx - rx, cy);
    this.C(cx - rx, cy - ky, cx - kx, cy - ry * s, cx, cy - ry * s);
    this.C(cx + kx, cy - ry * s, cx + rx, cy - ky, cx + rx, cy);
    return this.Z();
  }
  circle(cx, cy, r, rev = false) { return this.ellipse(cx, cy, r, r, rev); }
  /** A ring: outer circle one way, inner the other, so nonzero filling leaves the hole. */
  ring(cx, cy, r, w) { return this.circle(cx, cy, r).circle(cx, cy, r - w, true); }
  /** A straight line as a thin filled quadrilateral. */
  line(x0, y0, x1, y1, w) {
    const dx = x1 - x0, dy = y1 - y0, l = Math.hypot(dx, dy) || 1, nx = (-dy / l) * w / 2, ny = (dx / l) * w / 2;
    return this.poly([[x0 + nx, y0 + ny], [x1 + nx, y1 + ny], [x1 - nx, y1 - ny], [x0 - nx, y0 - ny]]);
  }
  /** Copy commands from another path through f(x, y) -> [x, y]. */
  add(p, f = (x, y) => [x, y]) {
    for (const c of p.d) {
      if (c[0] === "Z") { this.d.push(["Z"]); continue; }
      const o = [c[0]];
      for (let i = 1; i < c.length; i += 2) o.push(...f(c[i], c[i + 1]));
      this.d.push(o);
    }
    return this;
  }
}
export const path = () => new Path();
/** f(x, y) for placing a drawing made in a box of -1..1 at (cx, cy), half-size r, turned a radians. */
export const place = (cx, cy, r, a = 0, flipX = false) => (x, y) => { const X = flipX ? -x : x, c = Math.cos(a), s = Math.sin(a); return [cx + r * (X * c - y * s), cy + r * (X * s + y * c)]; };

/**
 * The drawing. role on each step: "bg" may run to the bleed edge; "safe" must sit inside the
 * safety area of its panel (check.js holds the printed covers to that).
 */
export class Draw {
  constructor(W, H) { this.W = W; this.H = H; this.ops = []; }
  rect(x, y, w, h, fill, role = "bg") { if (w > 0 && h > 0) this.ops.push({ t: "rect", x, y, w, h, fill, role }); return this; }
  fill(p, fill, role = "safe", rule = "nonzero") { if (p.d.length) this.ops.push({ t: "path", d: p.d, fill, rule, role }); return this; }
  /** Four thin rectangles (a frame drawn without a stroke). */
  frame(x, y, w, h, line, fill, role = "safe") {
    this.rect(x, y, w, line, fill, role).rect(x, y + h - line, w, line, fill, role);
    return this.rect(x, y + line, line, h - 2 * line, fill, role).rect(x + w - line, y + line, line, h - 2 * line, fill, role);
  }
  /** Vertical blend from colour a (top) to b (foot), in fine flat bands. */
  blend(x, y, w, h, a, b, role = "bg", steps = 96) {
    for (let i = 0; i < steps; i++) {
      const t = i / (steps - 1), c = a.map((v, k) => Math.round(v + (b[k] - v) * t));
      const y0 = y + (h * i) / steps, y1 = y + (h * (i + 1)) / steps;
      this.rect(x, y0, w, y1 - y0 + (i < steps - 1 ? h / steps / 4 : 0), c, role);
    }
    return this;
  }
  /**
   * One line of type. align: "left" | "centre" | "right" about x; dir 0 = across, 90 = turned to read
   * top to bottom (a spine). y is the baseline.
   */
  text(font, size, text, x, y, fill, { align = "left", track = 0, dir = 0, role = "safe" } = {}) {
    if (!text) return 0;
    const s = shape(font, text, size, track);
    const off = align === "centre" ? s.width / 2 : align === "right" ? s.width : 0;
    const op = { t: "text", font, size, glyphs: s.glyphs, fill, dir, role, text };
    if (dir === 90) { op.x = x; op.y = y - off; } else { op.x = x - off; op.y = y; }
    this.ops.push(op);
    return s.width;
  }
  image(x, y, w, h, img, role = "bg") { this.ops.push({ t: "image", x, y, w, h, img, role }); return this; }
  /** Steps until unclip() show only inside this rectangle (a picture kept off the spine). */
  clip(x, y, w, h) { this.ops.push({ t: "clip", x, y, w, h }); return this; }
  unclip() { this.ops.push({ t: "unclip" }); return this; }
}

/** Where a step's ink can reach: [x0, y0, x1, y1]. Text uses each glyph's outline. */
export function boundsOf(op) {
  if (op.t === "rect" || op.t === "image") return [op.x, op.y, op.x + op.w, op.y + op.h];
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  const see = (x, y) => { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; };
  if (op.t === "path") { for (const c of op.d) for (let i = 1; i < c.length; i += 2) see(c[i], c[i + 1]); }
  else if (op.t === "text") {
    const k = op.size / op.font.upm;
    for (const gl of op.glyphs) for (const c of op.font.outline(gl.g)) for (let i = 1; i < c.length; i += 2) {
      const gx = gl.x + c[i] * k, gy = c[i + 1] * k;
      if (op.dir === 90) see(op.x + gy, op.y + gx); else see(op.x + gx, op.y - gy);
    }
  }
  return [x0, y0, x1, y1];
}
