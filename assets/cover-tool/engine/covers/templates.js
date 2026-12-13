// Carrier Press cover engine, covers/templates.js. Copied from the engine by tools/copy-cover-engine-to-site.mjs; edit it there.
// The Carrier Press cover designs: one for each kind of book, each with its own type, layout,
// ornament and colours, all sharing the series' bones (the spaced series line at the head, the
// diamond divider, the italic edition line at the foot, the CP ring on the spine) so a shelf of
// them reads as one house. Every size is in points on a 6 inch face, times u (layout.js).
import { path } from "./draw.js";
import { fit, block, spaced, volumeLine } from "./layout.js";
import * as art from "./art.js";

const cap = (f) => f.capHeight / f.upm;

/** Title, divider, author and edition centred in a box; shared by the plainer designs. */
function stack(d, c, box, book, o) {
  const { f, u } = c, cx = (box.x0 + box.x1) / 2, w = box.x1 - box.x0;
  const tf = c.pick(o.title, book.title), af = c.pick(o.author || "caps", book.author);
  const sub = book.subtitle ? fit(f.italic, book.subtitle, w * 0.92, 40 * u, { start: 15 * u, least: 10 * u, maxLines: 2, lead: 1.25 }) : null;
  const a = book.author ? fit(af, book.author, w, 40 * u, { start: (o.authorSize || 15) * u, least: 9 * u, maxLines: 2, lead: 1.3, upper: o.authorUpper !== false, track: o.authorTrack ?? 0.12 }) : null;
  const below = (sub ? sub.height + 16 * u : 0) + 34 * u + (a ? a.height : 0);
  const t = fit(tf, book.title, w, box.y1 - box.y0 - below - (o.reserve || 0) * u, { start: (o.size || 50) * u, least: (o.least || 22) * u, maxLines: o.maxLines || 4, lead: o.lead || 1.1, upper: o.upper, track: o.track || 0 });
  const total = t.height + below;
  let y = o.top !== undefined ? o.top : box.y0 + (box.y1 - box.y0 - total) / 2 - (o.lift || 0) * u;
  const last = block(d, tf, t, cx, y, o.ink);
  y = last + (sub ? 12 * u : 0);
  if (sub) y = block(d, f.italic, sub, cx, y + 4 * u, o.subInk || o.ink) ;
  y += 18 * u;
  if (o.rule !== false) d.fill(art.divider(cx, y, o.ruleHalf ? o.ruleHalf * u : 30 * u, u, 0.8), o.accent);
  y += 16 * u;
  if (a) block(d, af, a, cx, y, o.authorInk || o.ink);
  return { top: o.top ?? box.y0, bottom: y + (a ? a.height : 0) };
}
/** The edition line at the foot of a front; for one volume of a set, "VOLUME I OF III" under it. */
function edition(d, c, P, book, y, fill, size = 13) {
  if (!book.edition) return;
  if (book.volume) {
    d.text(c.f.italic, size * c.u, book.edition, P.cx, y - 15 * c.u, fill, { align: "centre" });
    spaced(d, c.f.caps, 8.5 * c.u, volumeLine(book.volume), P.cx, y, fill, 0.2);
  } else d.text(c.f.italic, size * c.u, book.edition, P.cx, y, fill, { align: "centre" });
}
const series = (d, c, P, book, y, fill, size = 8.5, font = "caps") => book.series && spaced(d, c.f[font], size * c.u, book.series, P.cx, y, fill);

export const TEMPLATES = {
  // ---------------------------------------------------------------- the house look, by genre colour
  library: {
    name: "Library", about: "Cream paper, a colour band, a double frame. The house look, quiet and classic.",
    ink: [28, 26, 24], accent: [122, 74, 36], paper: [244, 238, 226],
    ground(d, L, c) {
      const T = c.T, P = L.front, u = P.u, col = c.band || T.accent;
      d.rect(0, 0, L.W, L.H, T.paper);
      d.rect(0, 0, L.W, P.s.y0 + 44 * u, col);
      d.rect(0, P.s.y1 - 4 * u, L.W, L.H - (P.s.y1 - 4 * u), col);
    },
    front(d, P, book, c) {
      const T = c.T, u = P.u, s = P.s, col = c.band || T.accent;
      series(d, c, P, book, s.y0 + 27 * u, T.paper, 9.5);
      d.rect(P.cx - 14 * u, s.y0 + 33.5 * u, 28 * u, 0.8 * u, T.paper, "safe");
      const fy0 = s.y0 + 58 * u, fy1 = s.y1 - 18 * u;
      d.frame(s.x0, fy0, s.w, fy1 - fy0, 1.2 * u, col).frame(s.x0 + 5 * u, fy0 + 5 * u, s.w - 10 * u, fy1 - fy0 - 10 * u, 0.45 * u, col);
      stack(d, c, { x0: s.x0 + 28 * u, x1: s.x1 - 28 * u, y0: fy0 + 30 * u, y1: fy1 - 60 * u }, book, { title: "serif", ink: T.ink, accent: col, size: 50 });
      edition(d, c, P, book, fy1 - 26 * u, col);
    },
    back: { head: [244, 238, 226] },
    spine: { font: "caps", upper: true },
  },

  // ---------------------------------------------------------------- gothic and horror
  gothic: {
    name: "Gothic", about: "Night black to oxblood, a pointed arch and a moon. For horror, ghosts and the uncanny.",
    emblem(d, cx, cy, r, c) { d.fill(art.crescent(cx, cy, r), [222, 208, 184]); },
    ink: [222, 208, 184], accent: [168, 34, 38],
    ground(d, L) { d.blend(0, 0, L.W, L.H, [16, 13, 15], [64, 12, 18]); },
    front(d, P, book, c) {
      const T = c.T, u = P.u, s = P.s, bone = T.ink, red = T.accent;
      series(d, c, P, book, s.y0 + 9 * u, bone, 8.5);
      const ax0 = s.x0 + 10 * u, ax1 = s.x1 - 10 * u, ay0 = s.y0 + 26 * u, ay1 = s.y1 - 34 * u;
      d.fill(art.lancet(ax0, ay0, ax1, ay1, 1.6 * u), red);
      d.fill(art.lancet(ax0 + 7 * u, ay0 + 8 * u, ax1 - 7 * u, ay1 - 7 * u, 0.5 * u), red);
      const half = (ax1 - ax0) / 2, spring = ay0 + half * 1.6;
      const my = ay0 + (spring - ay0) * 0.62;
      d.fill(art.crescent(P.cx - 3 * u, my, 15 * u), bone);
      for (const [dx, dy, r] of [[-38, -10, 2.2], [34, -22, 1.6], [44, 14, 1.3], [-50, 22, 1.1]]) d.fill(art.star(path(), P.cx + dx * u, my + dy * u, r * u, 4, 0.35), bone);
      stack(d, c, { x0: ax0 + 26 * u, x1: ax1 - 26 * u, y0: spring + 6 * u, y1: ay1 - 52 * u }, book, { title: "caps", upper: true, track: 0.1, ink: bone, accent: red, size: 44, least: 20, author: "italic", authorUpper: false, authorTrack: 0, authorSize: 17, maxLines: 5, lead: 1.12 });
      if (book.edition) spaced(d, c.f.caps, 8.5 * u, book.edition, P.cx, ay1 - (book.volume ? 36 : 24) * u, [196, 72, 70], 0.2);
      if (book.volume) spaced(d, c.f.caps, 8.5 * u, volumeLine(book.volume), P.cx, ay1 - 20 * u, [196, 72, 70], 0.2);
    },
    back: { ink: [222, 208, 184], accent: [190, 60, 60] },
    spine: { font: "caps", upper: true, ink: [222, 208, 184], accent: [190, 60, 60] },
  },

  // ---------------------------------------------------------------- mystery and detection
  mystery: {
    name: "Mystery", about: "Midnight navy, brass deco corners, a keyhole in a burst of light.",
    emblem(d, cx, cy, r, c) { d.fill(path().ring(cx, cy + r * 0.3, r * 1.2, r * 0.1), c.T.accent).fill(art.keyhole(cx, cy, r * 0.45), c.T.accent); },
    ink: [242, 234, 216], accent: [200, 164, 96], navy: [20, 32, 56],
    ground(d, L, c) { d.rect(0, 0, L.W, L.H, c.T.navy); },
    front(d, P, book, c) {
      const T = c.T, u = P.u, s = P.s, brass = T.accent;
      series(d, c, P, book, s.y0 + 9 * u, brass, 8.5);
      const y0 = s.y0 + 22 * u;
      d.frame(s.x0, y0, s.w, s.y1 - y0, 0.9 * u, brass).frame(s.x0 + 4 * u, y0 + 4 * u, s.w - 8 * u, s.y1 - y0 - 8 * u, 0.4 * u, brass);
      d.fill(art.decoCorners(s.x0 + 9 * u, y0 + 9 * u, s.x1 - 9 * u, s.y1 - 9 * u, 26 * u, 1.3 * u), brass);
      const ky = y0 + (s.y1 - y0) * 0.24;
      d.fill(art.sunburst(P.cx, ky + 10 * u, 30 * u, 92 * u, 48, 2.6 * u), [44, 60, 92]);
      d.fill(path().circle(P.cx, ky + 10 * u, 34 * u), T.navy);
      d.fill(path().ring(P.cx, ky + 10 * u, 31 * u, 1 * u), brass);
      d.fill(art.keyhole(P.cx, ky, 10 * u), brass);
      stack(d, c, { x0: s.x0 + 30 * u, x1: s.x1 - 30 * u, y0: ky + 70 * u, y1: s.y1 - 56 * u }, book, { title: "sans", upper: true, track: 0.06, ink: T.ink, accent: brass, size: 40, least: 18, authorInk: brass, maxLines: 5, lead: 1.08 });
      edition(d, c, P, book, s.y1 - 26 * u, brass);
    },
    spine: { font: "sans", upper: true, max: 20, ink: [242, 234, 216], accent: [200, 164, 96] },
  },

  // ---------------------------------------------------------------- adventure and travel
  adventure: {
    name: "Voyage", about: "A chart and a compass rose over a deep green band. For adventure, the sea and far places.",
    emblem(d, cx, cy, r, c) { const [a, b, g] = art.compassRose(cx, cy, r * 1.4, c.u * 0.6); d.fill(g, c.T.green).fill(b, c.T.accent).fill(a, c.T.green); },
    ink: [34, 74, 52], accent: [182, 132, 56], paper: [237, 227, 199], green: [32, 72, 52], cream: [246, 236, 210],
    ground(d, L, c) {
      const T = c.T, P = L.front, u = P.u, band = P.y + P.h * 0.6;
      d.rect(0, 0, L.W, L.H, T.paper);
      for (let x = P.cx % (36 * u); x < L.W; x += 36 * u) d.rect(x, 0, 0.5 * u, band, [218, 204, 168]);
      for (let y = (P.y + P.h * 0.3) % (36 * u); y < band; y += 36 * u) d.rect(0, y, L.W, 0.5 * u, [218, 204, 168]);
      d.rect(0, band, L.W, L.H - band, T.green);
      d.rect(0, band - 3.5 * u, L.W, 1.2 * u, T.accent);
    },
    front(d, P, book, c) {
      const T = c.T, u = P.u, s = P.s, band = P.y + P.h * 0.6;
      series(d, c, P, book, s.y0 + 9 * u, T.ink, 8.5);
      const r = Math.min(66 * u, (band - s.y0 - 62 * u) / 2);
      const [dark, light, ring] = art.compassRose(P.cx, s.y0 + 38 * u + r, r, u);
      d.fill(ring, T.ink).fill(light, T.accent).fill(dark, T.ink);
      d.text(c.f.caps, 9 * u, "N", P.cx, s.y0 + 33 * u, T.ink, { align: "centre" });
      stack(d, c, { x0: s.x0 + 14 * u, x1: s.x1 - 14 * u, y0: band + 26 * u, y1: s.y1 - 30 * u }, book, { title: "display", ink: T.cream, accent: T.accent, size: 46, least: 20, authorInk: T.accent, maxLines: 3, lead: 1.06, rule: true, authorSize: 13 });
      edition(d, c, P, book, s.y1 - 4 * u, T.cream, 12);
    },
    back: { ink: [34, 52, 40], accent: [32, 72, 52], foot: [246, 236, 210], footAccent: [182, 132, 56] },
    spine: { font: "display", upper: false, max: 26, ink: [246, 236, 210], accent: [182, 132, 56], ground: [32, 72, 52] },
  },

  // ---------------------------------------------------------------- romance and the novel of manners
  romance: {
    name: "Romance", about: "Blush and rose, an oval cartouche between two trailing vines, the title in italic.",
    ink: [139, 54, 84], accent: [139, 54, 84], blush: [246, 229, 226], cream: [252, 243, 238],
    ground(d, L, c) { d.rect(0, 0, L.W, L.H, c.T.blush); },
    front(d, P, book, c) {
      const T = c.T, u = P.u, s = P.s, rose = T.ink;
      series(d, c, P, book, s.y0 + 9 * u, rose, 8.5);
      d.fill(art.vine(s.x0 + 30 * u, s.x1 - 30 * u, s.y0 + 36 * u, 5 * u, u), rose);
      const cy = P.y + P.h * 0.45, rx = s.w / 2 - 4 * u, ry = Math.min(P.h * 0.25, rx * 1.18);
      d.fill(path().ellipse(P.cx, cy, rx, ry), rose);
      d.fill(path().ellipse(P.cx, cy, rx - 5 * u, ry - 5 * u).ellipse(P.cx, cy, rx - 6 * u, ry - 6 * u, true), T.cream);
      const t = fit(c.f.italic, book.title, rx * 1.5, ry * 1.25, { start: 50 * u, least: 20 * u, maxLines: 4, lead: 1.08 });
      block(d, c.f.italic, t, P.cx, cy - t.height / 2 - (book.subtitle ? 8 * u : 0), T.cream);
      if (book.subtitle) { const sb = fit(c.f.italic, book.subtitle, rx * 1.3, 30 * u, { start: 13 * u, least: 9 * u, maxLines: 2 }); block(d, c.f.italic, sb, P.cx, cy + t.height / 2 + 4 * u, T.cream); }
      let y = cy + ry + 30 * u;
      if (book.author) { const a = fit(c.f.caps, book.author, s.w - 40 * u, 36 * u, { start: 15 * u, least: 9 * u, maxLines: 2, upper: true, track: 0.14, lead: 1.3 }); block(d, c.f.caps, a, P.cx, y, rose); y += a.height; }
      d.fill(art.vine(s.x0 + 30 * u, s.x1 - 30 * u, s.y1 - (book.volume ? 56 : 40) * u, 5 * u, u, -1), rose);
      edition(d, c, P, book, s.y1 - 8 * u, rose);
    },
    spine: { font: "italic", upper: false, ink: [252, 243, 238], accent: [252, 243, 238], ground: [139, 54, 84] },
  },

  // ---------------------------------------------------------------- philosophy, religion, ideas
  philosophy: {
    name: "Stoa", about: "Stone and slate, a Greek key border, a temple front, capitals cut like an inscription.",
    emblem(d, cx, cy, r, c) { d.fill(art.temple(cx, cy, r * 3, c.u * 0.6), c.T.ink); },
    ink: [52, 64, 80], accent: [52, 64, 80], stone: [229, 226, 217],
    ground(d, L, c) { d.rect(0, 0, L.W, L.H, c.T.stone); },
    front(d, P, book, c) {
      const T = c.T, u = P.u, s = P.s;
      series(d, c, P, book, s.y0 + 9 * u, T.ink, 8.5);
      d.fill(art.meander(s.x0, s.x1, s.y0 + 20 * u, 18 * u), T.ink);
      d.fill(art.meander(s.x0, s.x1, s.y1 - 38 * u, 18 * u), T.ink);
      const ty = s.y0 + 20 * u + 18 * u + 60 * u;
      d.fill(art.temple(P.cx, ty, 92 * u, u), T.ink);
      stack(d, c, { x0: s.x0 + 16 * u, x1: s.x1 - 16 * u, y0: ty + 50 * u, y1: s.y1 - 58 * u }, book, { lift: 40, title: "caps", upper: true, track: 0.16, ink: T.ink, accent: T.ink, size: 38, least: 16, author: "italic", authorUpper: false, authorTrack: 0, authorSize: 17, maxLines: 5, lead: 1.25 });
      edition(d, c, P, book, s.y1 - 2 * u, T.ink, 12);
    },
    spine: { font: "caps", upper: true, ink: [229, 226, 217], ground: [52, 64, 80] },
  },

  // ---------------------------------------------------------------- children's books and humour
  children: {
    name: "Storybook", about: "A bright teal sky full of stars and a sunny circle for the title. For young readers.",
    emblem(d, cx, cy, r, c) { d.fill(art.star(path(), cx, cy, r * 1.2, 5, 0.45), c.T.accent); },
    ink: [28, 40, 48], accent: [246, 196, 72], teal: [32, 116, 124], cream: [252, 246, 228], coral: [236, 112, 84],
    ground(d, L, c) {
      const T = c.T, u = L.u;
      d.rect(0, 0, L.W, L.H, T.teal);
      const seed = art.seedOf(c.book.title);
      for (const [x, y, r] of art.scatter(seed, Math.round((L.W * L.H) / (5200 * u * u)), 0, 0, L.W, L.H)) {
        if (r < 0.75) d.fill(path().circle(x, y, (1 + r * 1.6) * u), [70, 150, 156], "bg");
        else d.fill(art.star(path(), x, y, (3 + (r - 0.75) * 14) * u, 5, 0.45, -Math.PI / 2 + r * 3), r > 0.92 ? T.accent : T.cream, "bg");
      }
    },
    front(d, P, book, c) {
      const T = c.T, u = P.u, s = P.s;
      series(d, c, P, book, s.y0 + 9 * u, T.cream, 8.5);
      const r = s.w / 2 - 18 * u, cy = s.y0 + 30 * u + 14 * u + r;
      d.fill(path().circle(P.cx, cy, r + 14 * u), T.teal);
      d.fill(art.sunburst(P.cx, cy, r + 3 * u, r + 13 * u, 36, 5 * u), T.accent);
      d.fill(path().circle(P.cx, cy, r), T.accent);
      const tf = c.pick("sans", book.title), t = fit(tf, book.title, r * 1.55, r * 1.25, { start: 46 * u, least: 18 * u, maxLines: 4, lead: 1.05 });
      block(d, tf, t, P.cx, cy - t.height / 2, T.ink);
      let y = cy + r + 34 * u;
      if (book.subtitle) { const sb = fit(c.f.italic, book.subtitle, s.w - 20 * u, 30 * u, { start: 14 * u, least: 9 * u, maxLines: 2 }); y = block(d, c.f.italic, sb, P.cx, y, T.cream) + 18 * u; }
      if (book.author) { const af = c.pick("sansB", book.author), a = fit(af, book.author, s.w - 20 * u, 40 * u, { start: 16 * u, least: 9 * u, maxLines: 2, lead: 1.25 }); block(d, af, a, P.cx, y, T.cream); }
      edition(d, c, P, book, s.y1 - 4 * u, T.cream);
    },
    back: { ink: [252, 246, 228], accent: [246, 196, 72] },
    backPanel(d, P, book, c) {
      // stars stay behind, but the blurb sits on a calm teal panel so it reads
      const u = P.u;
      d.rect(P.s.x0 - 6 * u, P.s.y0 - 6 * u, P.s.w + 12 * u, P.s.h + 12 * u, c.T.teal, "bg");
      c.std(d, P, book, c);
    },
    spine: { font: "sans", upper: false, max: 24, ink: [28, 40, 48], accent: [28, 40, 48], ground: [246, 196, 72] },
  },

  // ---------------------------------------------------------------- poetry
  poetry: {
    name: "Verse", about: "Warm white and violet, a single quill, room to breathe. For poems and songs.",
    emblem(d, cx, cy, r, c) { d.fill(art.quill(cx, cy, r * 1.4), c.T.ink).fill(art.quillBarbs(cx, cy, r * 1.4, c.u), c.T.paper); },
    ink: [70, 54, 116], accent: [70, 54, 116], paper: [249, 245, 237], text: [40, 34, 46],
    ground(d, L, c) {
      const T = c.T, P = L.front, u = P.u;
      d.rect(0, 0, L.W, L.H, T.paper);
      d.rect(0, 0, L.W, P.s.y0 - 26 * u, T.ink);
    },
    front(d, P, book, c) {
      const T = c.T, u = P.u, s = P.s;
      series(d, c, P, book, s.y0 + 10 * u, T.ink, 8.5);
      d.frame(s.x0, s.y0 + 24 * u, s.w, s.h - 24 * u, 0.5 * u, T.ink);
      const qy = s.y0 + 24 * u + 74 * u;
      d.fill(art.quill(P.cx, qy, 50 * u), T.ink).fill(art.quillBarbs(P.cx, qy, 50 * u, u), T.paper);
      stack(d, c, { x0: s.x0 + 30 * u, x1: s.x1 - 30 * u, y0: qy + 64 * u, y1: s.y1 - 60 * u }, book, { title: "italic", ink: T.ink, accent: T.ink, size: 44, least: 20, authorInk: T.text, maxLines: 4, lead: 1.1, lift: 10, authorSize: 13 });
      d.fill(art.fleuron(P.cx, s.y1 - (book.volume ? 62 : 46) * u, 9 * u), T.ink);
      edition(d, c, P, book, s.y1 - 16 * u, T.ink, 12);
    },
    back: { ink: [40, 34, 46], accent: [70, 54, 116] },
    spine: { font: "italic", upper: false, ink: [249, 245, 237], accent: [249, 245, 237], ground: [70, 54, 116] },
  },

  // ---------------------------------------------------------------- plays
  plays: {
    name: "Playbill", about: "A crimson curtain on a dark stage, gilt tassels, the title in lights. For plays and drama.",
    ink: [226, 190, 114], accent: [226, 190, 114], stage: [28, 15, 19], crimson: [146, 28, 38], deep: [100, 16, 26], cream: [246, 234, 212],
    ground(d, L, c) { d.rect(0, 0, L.W, L.H, c.T.stage); },
    front(d, P, book, c) {
      const T = c.T, u = P.u, s = P.s;
      series(d, c, P, book, s.y0 + 9 * u, T.ink, 8.5);
      const top = s.y0 + 30 * u, cw = s.w * 0.2;
      d.frame(s.x0, s.y0 + 18 * u, s.w, s.h - 18 * u, 1 * u, T.ink);
      d.fill(art.curtain(s.x0 + 5 * u, top, s.x0 + 5 * u + cw, s.y1 - 5 * u, "left"), T.crimson).fill(art.folds(s.x0 + 5 * u, top, s.x0 + 5 * u + cw, s.y1 - 5 * u, "left", 4), T.deep);
      d.fill(art.curtain(s.x1 - 5 * u - cw, top, s.x1 - 5 * u, s.y1 - 5 * u, "right"), T.crimson).fill(art.folds(s.x1 - 5 * u - cw, top, s.x1 - 5 * u, s.y1 - 5 * u, "right", 4), T.deep);
      d.fill(art.swags(s.x0 + 5 * u, s.x1 - 5 * u, top + 9 * u, 24 * u, 5), T.crimson);
      d.fill(art.tassels(s.x0 + 5 * u, s.x1 - 5 * u, top + 9 * u, 24 * u, 5, u), T.ink);
      stack(d, c, { x0: s.x0 + cw + 12 * u, x1: s.x1 - cw - 12 * u, y0: top + 70 * u, y1: s.y1 - 60 * u }, book, { title: "displayB", ink: T.ink, accent: T.ink, size: 40, least: 16, authorInk: T.cream, maxLines: 6, lead: 1.08, authorSize: 12 });
      edition(d, c, P, book, s.y1 - 24 * u, T.cream, 12);
    },
    back: { ink: [246, 234, 212], accent: [226, 190, 114] },
    spine: { font: "displayB", upper: false, max: 24, ink: [226, 190, 114], accent: [246, 234, 212], ground: [146, 28, 38] },
  },
};

/** Which design a kind of book gets. Anything else gets the house look in its genre colour. */
export const DESIGN_FOR = {
  horror: "gothic", mystery: "mystery", adventure: "adventure", travel: "adventure", romance: "romance",
  philosophy: "philosophy", religion: "philosophy", children: "children", humour: "children", poetry: "poetry", drama: "plays",
};
