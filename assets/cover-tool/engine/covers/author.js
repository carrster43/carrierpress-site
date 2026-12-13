// Carrier Press cover engine, covers/author.js. Copied from the engine by tools/copy-cover-engine-to-site.mjs; edit it there.
// The author side of the cover engine: what the free cover tool on the Publish With Us pages
// uses. The same designs as the classics, plus two that carry a picture (the author's own, or a
// scene from scenes.js), an author's cover text (no series line, a subtitle, room left for the
// store's barcode), and the paperback measurements a self-publisher needs.
//
// Everything here runs in a browser as well as on the Mac: it imports nothing that touches the
// classics store or the print orders.
import { layoutFor, compose, fit, block, spaced } from "./layout.js";
import { TEMPLATES } from "./templates.js";
import { SCENES } from "./scenes.js";
import { safetyProblems } from "./check.js";
import { toPdf } from "./pdfout.js";
import * as art from "./art.js";

const PT = 72;

/**
 * Paint book.picture into a box, cropped to fill it. book.picture is a scene id from SCENES, or an
 * image { w, h, rgb, jpeg? } (rgb: w x h x 3 bytes; jpeg: the same picture as JPEG bytes, used in
 * the PDF so the file stays small). focus { x, y } in 0..1 says which part of a picture to keep
 * when it is cropped (0.5, 0.5: the middle).
 */
export function paintPicture(d, box, book) {
  const pic = book.picture;
  d.clip(box.x, box.y, box.w, box.h);
  if (pic && typeof pic === "object" && pic.rgb) {
    const k = Math.max(box.w / pic.w, box.h / pic.h), w = pic.w * k, h = pic.h * k;
    const fx = book.focus?.x ?? 0.5, fy = book.focus?.y ?? 0.5;
    d.image(box.x - (w - box.w) * fx, box.y - (h - box.h) * fy, w, h, pic, "bg");
  } else {
    (SCENES[pic] || SCENES.mountains).draw(d, box);
  }
  d.unclip();
}

/** Where a picture design's picture goes on the front: the whole face, out to the bleed. */
function faceBox(L) {
  const P = L.front;
  if (L.kind === "ebook") return { x: 0, y: 0, w: L.W, h: L.H };
  return { x: P.x, y: 0, w: L.W - P.x, h: L.H }; // from the spine fold to the outer bleed edge
}

export const AUTHOR_DESIGNS = {
  // ---------------------------------------------------------------- the picture is the cover
  picture: {
    name: "Full Picture", about: "Your picture across the whole front, the title and your name on solid bands.",
    ink: [244, 236, 220], accent: [214, 172, 96], night: [20, 22, 28], picture: true,
    ground(d, L, c) { d.rect(0, 0, L.W, L.H, c.T.night); },
    front(d, P, book, c) {
      const T = c.T, L = c.L, u = P.u, s = P.s, f = c.f;
      const x0 = L.kind === "ebook" ? 0 : P.x, x1 = L.kind === "ebook" ? L.W : L.W;
      const tf = c.pick("display", book.title);
      const t = fit(tf, book.title, s.w, s.h * 0.34, { start: 50 * u, least: 20 * u, maxLines: 4, lead: 1.06 });
      const sub = book.subtitle ? fit(f.italic, book.subtitle, s.w * 0.94, 36 * u, { start: 21 * u, least: 11 * u, maxLines: 2, lead: 1.2 }) : null;
      const topBand = s.y0 + 0.12 * t.size + t.height + (sub ? sub.height + 0.3 * t.size + 2 * u : 0) + 22 * u;
      d.rect(x0, 0, x1 - x0, topBand, T.night, "bg");
      d.rect(x0, topBand, x1 - x0, 1.6 * u, T.accent, "bg");
      let y = block(d, tf, t, P.cx, s.y0 + 0.12 * t.size, T.ink); // room for ascenders over the capitals
      if (sub) block(d, f.italic, sub, P.cx, y + 0.3 * t.size + 2 * u, T.accent); // clear of the title's descenders
      let bottom = L.H;
      if (book.author) {
        const a = fit(c.pick("caps", book.author), book.author, s.w * 0.9, 40 * u, { start: 22 * u, least: 9 * u, maxLines: 2, lead: 1.25, upper: true, track: 0.14 });
        const aTop = s.y1 - a.height - 0.26 * a.size; // the last line's descenders stay inside
        const bandTop = aTop - 18 * u;
        d.rect(x0, bandTop, x1 - x0, L.H - bandTop, T.night, "bg");
        d.rect(x0, bandTop - 1.6 * u, x1 - x0, 1.6 * u, T.accent, "bg");
        block(d, c.pick("caps", book.author), a, P.cx, aTop, T.ink);
        bottom = bandTop - 1.6 * u;
      }
      // The picture fills what the bands leave, out to the bleed on the outer edges.
      const F = faceBox(L);
      paintPicture(d, { x: F.x, y: topBand + 1.6 * u, w: F.w, h: bottom - topBand - 1.6 * u }, book);
    },
    back: { ink: [232, 226, 214], accent: [214, 172, 96] },
    spine: { font: "display", upper: false, max: 24, ink: [244, 236, 220], accent: [214, 172, 96] },
  },

  // ---------------------------------------------------------------- the picture in a frame
  framed: {
    name: "Framed Picture", about: "Cream paper, the title above, your picture in a double frame, your name below.",
    ink: [30, 30, 34], accent: [140, 44, 40], paper: [246, 241, 231], picture: true,
    ground(d, L, c) { d.rect(0, 0, L.W, L.H, c.T.paper); },
    front(d, P, book, c) {
      const T = c.T, u = P.u, s = P.s, f = c.f;
      const tf = c.pick("displayB", book.title);
      const t = fit(tf, book.title, s.w, s.h * 0.26, { start: 46 * u, least: 18 * u, maxLines: 3, lead: 1.06 });
      const sub = book.subtitle ? fit(f.italic, book.subtitle, s.w * 0.94, 34 * u, { start: 19 * u, least: 11 * u, maxLines: 2, lead: 1.2 }) : null;
      let y = block(d, tf, t, P.cx, s.y0 + 0.12 * t.size, T.ink);
      if (sub) y = block(d, f.italic, sub, P.cx, y + 0.3 * t.size + 2 * u, T.accent);
      const af = c.pick("caps", book.author || "");
      const a = book.author ? fit(af, book.author, s.w * 0.9, 40 * u, { start: 20 * u, least: 9 * u, maxLines: 2, lead: 1.25, upper: true, track: 0.16 }) : null;
      const aTop = a ? s.y1 - a.height - 0.26 * a.size : s.y1;
      const fy0 = y + 22 * u, fy1 = a ? aTop - 20 * u : s.y1;
      // The frame: a heavy rule, a gap, a hairline, then the picture.
      d.frame(s.x0, fy0, s.w, fy1 - fy0, 2 * u, T.accent, "safe");
      d.frame(s.x0 + 6 * u, fy0 + 6 * u, s.w - 12 * u, fy1 - fy0 - 12 * u, 0.6 * u, T.accent, "safe");
      paintPicture(d, { x: s.x0 + 10 * u, y: fy0 + 10 * u, w: s.w - 20 * u, h: fy1 - fy0 - 20 * u }, book);
      if (a) block(d, af, a, P.cx, aTop, T.ink);
    },
    spine: { font: "displayB", upper: false, max: 22 },
  },
};

/** Every design an author can pick: the eight kinds of book, the house look, and the two picture designs. */
export const AUTHOR_TEMPLATES = { ...AUTHOR_DESIGNS, ...TEMPLATES };

/** The genres the tool offers, and the design each starts on. */
export const AUTHOR_GENRES = {
  "Literary and general fiction": "library", "Thriller and suspense": "picture", "Mystery and crime": "mystery",
  "Horror and the supernatural": "gothic", "Romance": "romance", "Fantasy and science fiction": "picture",
  "Adventure and travel": "adventure", "Historical": "framed", "Children and middle grade": "children",
  "Poetry": "poetry", "Plays and scripts": "plays", "Memoir and biography": "framed",
  "Faith, philosophy and ideas": "philosophy", "Nonfiction and how to": "library",
};

/** Typewriter quotes made typographic: it's -> it’s, "word" -> “word”. */
export function curly(text) {
  return String(text || "").trim()
    .replace(/(^|[\s(\[{\u2014-])"/g, "$1\u201c").replace(/"/g, "\u201d")
    .replace(/'(?=\d)/g, "\u2019").replace(/(^|[\s(\[{\u2014-])'/g, "$1\u2018").replace(/'/g, "\u2019");
}

/** What an author's cover says. Nothing of the classics series on it. */
export function authorBook({ title, subtitle, author, blurb, pages, picture, focus, barcode = true }) {
  return {
    title: curly(title) || "Your Title", subtitle: curly(subtitle), author: curly(author),
    series: "", edition: "", blurb: curly(blurb), blurbHead: "", footLine: "", house: "", mark: false, centreBlurb: true,
    spineText: (pages || 0) >= KDP.spineTextFrom, barcode: !!barcode, picture: picture || "mountains", focus,
  };
}

// ------------------------------------------------------------------- paperback measurements
/**
 * KDP's paperback numbers (KDP Help, "Cover calculator" and "Paper and trim"): inches of spine per
 * page by paper, the bleed, the smallest book that may carry spine type, the page limits.
 */
export const KDP = {
  paper: { white: 0.002252, cream: 0.0025, colour: 0.002347 },
  paperName: { white: "White paper", cream: "Cream paper", colour: "Premium colour" },
  bleed: 0.125, spineTextFrom: 80, minPages: 24, maxPages: 828,
};
/** The trims the tool offers, inches. */
export const TRIMS = { "5 x 8": [5, 8], "5.25 x 8": [5.25, 8], "5.5 x 8.5": [5.5, 8.5], "6 x 9": [6, 9], "7 x 10": [7, 10], "8.5 x 11": [8.5, 11] };

/**
 * The full paperback cover for a trim, page count and paper. spineInches overrides the computed
 * spine (IngramSpark's template can differ by a hair). All lengths returned in inches and points.
 */
export function paperbackCover({ trim = "6 x 9", pages = 200, paper = "white", spineInches = null }) {
  const [tw, th] = TRIMS[trim] || TRIMS["6 x 9"];
  const n = Math.max(KDP.minPages, Math.min(KDP.maxPages, Math.round(pages) || 0));
  const spine = spineInches > 0 ? spineInches : n * (KDP.paper[paper] || KDP.paper.white);
  const wIn = 2 * tw + spine + 2 * KDP.bleed, hIn = th + 2 * KDP.bleed;
  return {
    trim: { w: tw, h: th }, pages: n, paper, spine, widthIn: wIn, heightIn: hIn,
    size: { width: wIn * PT, height: hIn * PT }, spinePt: spine * PT, trimPt: { w: tw * PT, h: th * PT },
    spineText: n >= KDP.spineTextFrom,
  };
}

/** The type and ornament keep this far inside every trimmed edge on an author's cover. */
export const AUTHOR_SAFE = 0.5;

/** Compose an author's cover on any page: { kind: "ebook" } or the paperback from paperbackCover. */
export function authorDraw(design, input, fonts, page = { kind: "ebook" }) {
  const T = AUTHOR_TEMPLATES[design] || AUTHOR_TEMPLATES.picture;
  const book = authorBook(input);
  if (page.kind === "ebook") {
    const L = layoutFor({ kind: "ebook", width: page.width || 1600, height: page.height || 2560 }, AUTHOR_SAFE);
    return { draw: compose(T, book, L, fonts), layout: L, book };
  }
  const pc = page.cover;
  book.spineText = pc.spineText;
  const L = layoutFor({ kind: "pb", size: pc.size, spine: pc.spinePt, trim: pc.trimPt }, AUTHOR_SAFE);
  return { draw: compose(T, book, L, fonts), layout: L, book };
}

/** The print-ready paperback wrap PDF and its safety report. */
export async function authorWrap(design, input, fonts, cover) {
  const { draw, layout } = authorDraw(design, input, fonts, { kind: "pb", cover });
  const problems = safetyProblems(draw, layout);
  const pdf = await toPdf(draw, { trim: layout.trimBox, bleed: layout.bleedBox, title: input.title, author: input.author });
  return { pdf, problems, draw, layout };
}

export { SCENES, spaced, art };
