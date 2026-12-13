// Carrier Press cover engine, covers/layout.js. Copied from the engine by tools/copy-cover-engine-to-site.mjs; edit it there.
// Where everything goes. One cover design, laid on any of three pages:
//   ebook  1600 x 2560 pixels, the front alone
//   pb     a paperback wrap: back, spine, front, with bleed
//   hc     a hardcover case wrap: the same with the board turn-in round it
// The front is drawn into a panel the size of the trimmed face; every size in a design is in
// points as on a 6 inch wide face, times the panel's scale u, so the ebook front and the
// printed front are the same picture.
import { Draw, path } from "./draw.js";
import { shape } from "./font.js";
import { covers } from "../print/ttf.js";
import { divider, fleuron } from "./art.js";

export const PT = 72;
const FACE = 6 * PT; // the width a design is drawn for

/**
 * The page and its panels.
 *   { kind: "ebook", width?, height? }                                       pixels, default 1600 x 2560
 *   { kind: "pb" | "hc", size: { width, height }, spine, trim?: { w, h } }   points; size from the printer
 * safe: inches from each trimmed edge that type and ornament keep clear of.
 */
export function layoutFor(t, safe = 0.75) {
  if (t.kind === "ebook") {
    const W = t.width || 1600, H = t.height || 2560, u = W / FACE;
    return { kind: "ebook", W, H, u, front: panel(0, 0, W, H, u, safe * PT * u), back: null, spine: null };
  }
  const trim = t.trim || { w: 6 * PT, h: 9 * PT };
  const W = t.size.width, H = t.size.height, wrap = (H - trim.h) / 2, u = trim.w / FACE, s = safe * PT;
  const front = panel(W - wrap - trim.w, wrap, trim.w, trim.h, u, s);
  const back = panel(wrap, wrap, trim.w, trim.h, u, s);
  const sw = t.spine, sx = W / 2 - sw / 2;
  const spine = { x: sx, y: wrap, w: sw, h: trim.h, cx: W / 2, u, clear: 0.0625 * PT, s: { y0: wrap + s, y1: wrap + trim.h - s } };
  return { kind: t.kind, W, H, u, wrap, trim, front, back, spine, trimBox: [wrap, wrap, W - wrap, H - wrap], bleedBox: [0, 0, W, H] };
}
function panel(x, y, w, h, u, inset) {
  return { x, y, w, h, u, cx: x + w / 2, s: { x0: x + inset, y0: y + inset, x1: x + w - inset, y1: y + h - inset, w: w - 2 * inset, h: h - 2 * inset } };
}

// Little words a line should not end on when there is a better break ("The Hound of / the ...").
const GLUE = /^(a|an|the|of|in|on|at|to|and|&|or|for|with|by|from|into|upon|de|la|le|van|von|du|del)$/i;
function words(text) {
  const out = [];
  for (const w of String(text).split(/\s+/).filter(Boolean)) {
    if (out.length && /^(Dr|Mr|Mrs|Ms|St|Mt|Sir|Capt|Col|Gen|Rev|No)\.?$/i.test(out[out.length - 1].split(" ").pop())) out[out.length - 1] += " " + w;
    else out.push(w);
  }
  return out;
}
function greedy(f, ws, size, max, track) {
  const lines = [];
  let cur = "";
  for (const w of ws) { const t = cur ? cur + " " + w : w; if (!cur || shape(f, t, size, track).width <= max) cur = t; else { lines.push(cur); cur = w; } }
  if (cur) lines.push(cur);
  return lines;
}
/**
 * Break into lines that fit, as even as can be (a centred title wants no short orphan), never
 * leaving a little word hanging at the end of a line that has more in it. Tries the fewest lines
 * and one more, and keeps the better.
 */
function breakEven(f, text, size, max, track) {
  const ws = words(text), n0 = greedy(f, ws, size, max, track).length;
  if (ws.length < 2) return ws;
  // Line widths from word widths (kerning across a space is nil in these faces): quick enough to try every break.
  const pre = [0], sp = shape(f, " ", size).width + 2 * track;
  for (const w of ws) pre.push(pre[pre.length - 1] + shape(f, w, size, track).width);
  const W = (i, j) => pre[j] - pre[i] + (j - i - 1) * sp;
  const lineCost = (i, j, last) => {
    const w = W(i, j);
    if (w > max + 0.01) return Infinity;
    let c = ((max - w) / max) ** 2;
    const end = ws[j - 1];
    if (!last && GLUE.test(end) && ws.slice(i, j).some((x) => !GLUE.test(x))) c += 1.2;
    if (j - i === 1 && GLUE.test(ws[i])) c += 0.8;
    return c;
  };
  let best = null;
  for (const n of [n0, n0 + 1]) {
    if (n > ws.length) break;
    // dp[k][j]: cheapest way to set the first j words in k lines
    const dp = Array.from({ length: n + 1 }, () => new Array(ws.length + 1).fill(Infinity)), from = dp.map((r) => r.map(() => 0));
    dp[0][0] = 0;
    for (let k = 1; k <= n; k++) for (let j = k; j <= ws.length; j++) for (let i = k - 1; i < j; i++) {
      if (dp[k - 1][i] === Infinity) continue;
      const v = dp[k - 1][i] + lineCost(i, j, k === n && j === ws.length);
      if (v < dp[k][j]) { dp[k][j] = v; from[k][j] = i; }
    }
    const cost = dp[n][ws.length] + (n - n0) * 0.45;
    if (cost === Infinity) continue;
    if (!best || cost < best.cost) {
      const lines = [];
      for (let k = n, j = ws.length; k > 0; k--) { const i = from[k][j]; lines.unshift(ws.slice(i, j).join(" ")); j = i; }
      best = { cost, lines };
    }
  }
  if (!best) return greedy(f, ws, size, max, track);
  const lines = best.lines;
  // A hard fault: a line that is only a little word, or ends on one after other words.
  lines.fault = lines.some((l, i) => { const w = l.split(" "); return (w.length === 1 && GLUE.test(w[0]) && lines.length > 1) || (i < lines.length - 1 && w.length > 1 && GLUE.test(w[w.length - 1])); });
  return lines;
}

/**
 * The largest size from start down to least (step 0.5) at which text fits maxW x maxH in at most
 * maxLines lines. track is a fraction of the size (letter-spacing). Returns { lines, size, lead, track, height }.
 */
export function fit(f, text, maxW, maxH, { start, least, maxLines = 4, lead = 1.1, track = 0, upper = false }) {
  const t = upper ? String(text).toUpperCase() : String(text);
  const cap = f.capHeight / f.upm;
  const tryAt = (s, ml) => {
    const tr = track * s, lines = breakEven(f, t, s, maxW, tr);
    const h = cap * s + (lines.length - 1) * lead * s;
    return lines.length <= ml && lines.every((l) => shape(f, l, s, tr).width <= maxW + 0.01) && h <= maxH ? { lines, size: s, lead: lead * s, track: tr, height: h } : null;
  };
  const step = (z) => Math.max(0.5, z * 0.015);
  for (let s = start; s >= least; s -= step(s)) {
    const r = tryAt(s, maxLines);
    if (!r) continue;
    // A little smaller is better than a line holding only "in" or ending on "of".
    if (r.lines.fault) for (let z = s - step(s); z >= Math.max(least, s * 0.8); z -= step(z)) { const q = tryAt(z, maxLines); if (q && !q.lines.fault) return q; }
    return r;
  }
  for (let s = least; s >= least * 0.4; s -= step(s)) { const r = tryAt(s, 99); if (r) return r; }
  return tryAt(least * 0.4, 999) || { lines: [t], size: least * 0.4, lead: lead * least * 0.4, track: 0, height: cap * least * 0.4 };
}
/** Draw a fitted block centred on cx, its capitals' top at y. Returns the last baseline. */
export function block(d, f, b, cx, y, fill, align = "centre") {
  let base = y + (f.capHeight / f.upm) * b.size;
  for (let i = 0; i < b.lines.length; i++) {
    d.text(f, b.size, b.lines[i], cx, base, fill, { align, track: b.track });
    if (i < b.lines.length - 1) base += b.lead;
  }
  return base;
}
/** A spaced line of small capitals: the series name, the publisher. */
export function spaced(d, f, size, text, cx, y, fill, track = 0.22) {
  return d.text(f, size, String(text).toUpperCase(), cx, y, fill, { align: "centre", track: track * size });
}

/** Paragraph lines of a width (ragged right). */
export function paragraph(f, text, size, max) { return greedy(f, words(text), size, max, 0); }

/** Roman numerals for volume numbers (I, II, III ...). */
const ROMAN = [[1000, "M"], [900, "CM"], [500, "D"], [400, "CD"], [100, "C"], [90, "XC"], [50, "L"], [40, "XL"], [10, "X"], [9, "IX"], [5, "V"], [4, "IV"], [1, "I"]];
export const roman = (n) => { let s = ""; for (const [v, r] of ROMAN) while (n >= v) { s += r; n -= v; } return s; };
/** "VOLUME I OF III" for { n: 1, of: 3 }: the same words the plain wrap prints. */
export const volumeLine = ({ n, of }) => `Volume ${roman(n)} of ${roman(of)}`.toUpperCase();

/** The title before any colon or semicolon: for the spine and the back, where room is short. */
export const shortTitle = (t) => { const s = String(t).split(/[:;]/)[0].replace(/[,\s]+$/, "").trim(); return s.length >= 3 ? s : String(t); };

/** The back of a printed cover: the blurb, the title, who made it. Colours from the design. */
export function standardBack(d, P, book, c) {
  const { f, u } = c, T = c.T, ink = T.back?.ink || T.ink, accent = T.back?.accent || T.accent;
  const s = P.s, cx = P.cx, pad = 6 * u, head = T.back?.head || accent;
  if (book.series) spaced(d, f.caps, 8.5 * u, book.series, cx, s.y0 + 8 * u, head);
  d.fill(divider(cx, s.y0 + 22 * u, 34 * u, u, 0.7), head);
  let y = s.y0 + 52 * u;
  if (book.blurbHead) { d.text(f.italic, 11 * u, book.blurbHead, cx, y, accent, { align: "centre" }); y += 22 * u; }
  // The foot: title, edition line, the house. Kept clear of a barcode box when asked.
  const short = book.volume ? `${shortTitle(book.title)}, Volume ${roman(book.volume.n)} of ${roman(book.volume.of)}` : shortTitle(book.title);
  const ft = fit(f.serif, short, s.w - 2 * pad, 32 * u, { start: 12 * u, least: 8 * u, maxLines: 2, lead: 1.2 });
  const footTop = s.y1 - (book.barcode ? 1.35 * PT * u : 0) - 38 * u - ft.height;
  if (book.blurb) {
    const room = footTop - y - 14 * u;
    let size = 11.5 * u, lines;
    for (; size >= 9 * u; size -= 0.25 * u) { lines = paragraph(f.serif, book.blurb, size, s.w - 2 * pad); if (lines.length * size * 1.42 <= room) break; }
    if (lines.length * size * 1.42 > room) {
      // Still too long: end at the last whole sentence that fits.
      const keep = Math.max(1, Math.floor(room / (size * 1.42)));
      let text = lines.slice(0, keep).join(" ");
      const stop = Math.max(text.lastIndexOf(". "), text.lastIndexOf("! "), text.lastIndexOf("? "));
      text = stop > 40 ? text.slice(0, stop + 1) : text.replace(/\s+\S*$/, "") + "…";
      lines = paragraph(f.serif, text, size, s.w - 2 * pad);
    }
    // An author's back (no ornament) sets the blurb in the middle of the room it has.
    if (book.centreBlurb) y += Math.max(0, (room - lines.length * size * 1.42) / 2);
    for (const l of lines) { d.text(f.serif, size, l, s.x0 + pad, y + size * 0.7, ink); y += size * 1.42; }
  }
  // The design's emblem in the space between, when there is room for it.
  const gap = footTop - y;
  if (gap > 60 * u && !book.centreBlurb) {
    const ey = y + gap / 2 - 4 * u, r = Math.min(16 * u, gap / 5);
    if (T.emblem) T.emblem(d, cx, ey, r, c); else d.fill(fleuron(cx, ey, r), accent);
  }
  const footInk = T.back?.foot || ink, footAccent = T.back?.footAccent || accent;
  let fy = block(d, f.serif, ft, cx, footTop, footInk) + 15 * u;
  if (book.footLine) d.text(f.italic, 9.5 * u, book.footLine, cx, fy, footAccent, { align: "centre" });
  if (book.house) { fy += 14 * u; spaced(d, f.caps, 7.5 * u, book.house, cx, fy, footAccent, 0.18); }
  if (book.barcode) {
    // Left empty for the store's barcode (KDP and IngramSpark print it there): 2 x 1.2 inches.
    c.barcodeBox = { x0: s.x1 - 2 * PT * u, y0: s.y1 - 1.2 * PT * u, x1: s.x1, y1: s.y1 };
  }
}

/** The spine: real type, sized to the spine's width, reading top to bottom. */
export function standardSpine(d, S, book, c) {
  if (!S || !book.spineText) return;
  const T = c.T, f = c.f, sp = T.spine || {};
  const font = c.pick(sp.font || "caps", book.title + " " + (book.author || "") + (book.volume ? "\u00b7" : "")), upper = sp.upper !== false, ink = sp.ink || T.ink;
  const room = S.w - 2 * S.clear;
  if (room < 0.1 * PT) return;
  const ink1 = (text) => {
    let y0 = Infinity, y1 = -Infinity;
    for (const gl of shape(font, text, font.upm).glyphs) for (const cmd of font.outline(gl.g)) for (let i = 2; i < cmd.length; i += 2) { y0 = Math.min(y0, cmd[i]); y1 = Math.max(y1, cmd[i]); }
    return y0 < y1 ? [y0 / font.upm, y1 / font.upm] : [0, 0.7];
  };
  const vol = book.volume ? `  \u00b7  ${roman(book.volume.n)}` : ""; // a set reads I, II, III down the shelf
  const title = (upper ? shortTitle(book.title).toUpperCase() : shortTitle(book.title)) + vol, author = book.author ? (upper ? book.author.toUpperCase() : book.author) : "";
  const length = S.s.y1 - S.s.y0;
  const markRoom = room >= 0.22 * PT && book.mark ? room + 8 * S.u : 0;
  const tr = (s) => (upper ? 0.08 * s : 0);
  // Size from the width: the letters' full height (capitals to descenders) fills the room.
  for (const withAuthor of author ? [true, false] : [false]) {
    const text = withAuthor ? `${title}   ${author}` : title;
    const [lo, hi] = ink1(text);
    let s = Math.min(sp.max || 22, room / (hi - lo));
    const az = (z) => Math.max(6, z * 0.78);
    const lenAt = (z) => shape(font, title, z, tr(z)).width + (withAuthor ? shape(font, author, az(z), tr(az(z))).width + z * 1.6 : 0);
    while (s >= 6 && lenAt(s) > length - markRoom) s -= 0.25;
    if (s < 6) continue;
    const x = S.cx - ((hi + lo) / 2) * s;
    const total = lenAt(s), top = S.s.y0 + (length - markRoom - total) / 2;
    d.text(font, s, title, x, top, ink, { dir: 90, track: tr(s) });
    if (withAuthor) {
      const as = az(s), [alo, ahi] = ink1(author), ax = S.cx - ((ahi + alo) / 2) * as;
      d.text(font, as, author, ax, top + shape(font, title, s, tr(s)).width + s * 1.6, sp.accent || ink, { dir: 90, track: tr(as) });
    }
    break;
  }
  if (markRoom) {
    // The house mark at the foot: a ring with CP in it.
    const r = Math.min(room / 2, 0.16 * PT), cy = S.s.y1 - r;
    d.fill(path().ring(S.cx, cy, r, Math.max(0.6, r * 0.09)), sp.accent || ink);
    const ms = r * 0.82;
    d.text(f.caps, ms, "CP", S.cx, cy + (f.caps.capHeight / f.caps.upm) * ms / 2, sp.accent || ink, { align: "centre" });
  }
}

/** Draw a design on a layout. Returns the Draw, with c (what was drawn where) attached. */
export function compose(T, book, L, fonts) {
  const d = new Draw(L.W, L.H), c = { f: fonts, T, L, u: L.u, book, band: book.band, std: standardBack };
  // A face that lacks a letter of this text gives way to one that has them all (the sans face
  // has no Polish or Czech letters, say), so no title is ever printed with a question mark.
  c.pick = (key, text) => {
    const t = String(text || "").toUpperCase() + String(text || "");
    if (covers(fonts[key], t)) return fonts[key];
    return [fonts.display, fonts.serif].find((f) => covers(f, t)) || fonts.serif;
  };
  T.ground(d, L, c);
  T.front(d, L.front, book, c);
  if (L.back) (T.backPanel || standardBack)(d, L.back, book, c);
  if (L.spine) {
    if (T.spine?.ground) d.rect(L.spine.x, 0, L.spine.w, L.H, T.spine.ground, "bg");
    standardSpine(d, L.spine, book, c);
  }
  d.c = c;
  return d;
}
