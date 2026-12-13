// Carrier Press cover engine, print/ttf.js. Copied from the engine by tools/copy-cover-engine-to-site.mjs; edit it there.
// Reads what a page needs from a TrueType font: which glyph draws each letter, how wide
// each glyph is, and the measures a PDF font descriptor asks for. No font library.

export function readFont(bytes, name) {
  const b = bytes instanceof Uint8Array ? bytes : new Uint8Array(bytes);
  const v = new DataView(b.buffer, b.byteOffset, b.byteLength);
  const tables = {};
  const n = v.getUint16(4);
  for (let i = 0; i < n; i++) {
    const at = 12 + i * 16;
    tables[String.fromCharCode(b[at], b[at + 1], b[at + 2], b[at + 3])] = { off: v.getUint32(at + 8), len: v.getUint32(at + 12) };
  }
  for (const t of ["head", "hhea", "hmtx", "maxp", "cmap"]) if (!tables[t]) throw new Error(`font ${name}: no ${t} table`);
  const head = tables.head.off, hhea = tables.hhea.off;
  const upm = v.getUint16(head + 18);
  const bbox = [v.getInt16(head + 36), v.getInt16(head + 38), v.getInt16(head + 40), v.getInt16(head + 42)];
  const glyphs = v.getUint16(tables.maxp.off + 4);
  const metrics = v.getUint16(hhea + 34);
  const adv = new Uint16Array(glyphs);
  for (let g = 0; g < glyphs; g++) adv[g] = v.getUint16(tables.hmtx.off + 4 * Math.min(g, metrics - 1));
  let capHeight = Math.round(upm * 0.65), xHeight = Math.round(upm * 0.4);
  if (tables["OS/2"] && v.getUint16(tables["OS/2"].off) >= 2) { xHeight = v.getInt16(tables["OS/2"].off + 86); capHeight = v.getInt16(tables["OS/2"].off + 88); }
  const italicAngle = tables.post ? v.getInt32(tables.post.off + 4) / 65536 : 0;
  return {
    name, bytes: b, upm, bbox, adv, capHeight, xHeight, italicAngle,
    ascent: v.getInt16(hhea + 4), descent: v.getInt16(hhea + 6),
    cmap: readCmap(v, tables.cmap.off),
  };
}

function readCmap(v, at) {
  const map = new Map();
  const n = v.getUint16(at + 2);
  let best = null;
  for (let i = 0; i < n; i++) {
    const pid = v.getUint16(at + 4 + i * 8), eid = v.getUint16(at + 6 + i * 8), off = at + v.getUint32(at + 8 + i * 8);
    const fmt = v.getUint16(off);
    const rank = fmt === 12 ? 3 : fmt === 4 && (pid === 3 || pid === 0) ? 2 : 0;
    if (rank && (!best || rank > best.rank)) best = { off, fmt, rank, eid };
  }
  if (!best) throw new Error("font: no Unicode cmap");
  const o = best.off;
  if (best.fmt === 4) {
    const segs = v.getUint16(o + 6) / 2;
    const ends = o + 14, starts = ends + segs * 2 + 2, deltas = starts + segs * 2, ranges = deltas + segs * 2;
    for (let s = 0; s < segs; s++) {
      const end = v.getUint16(ends + s * 2), start = v.getUint16(starts + s * 2), delta = v.getInt16(deltas + s * 2), ro = v.getUint16(ranges + s * 2);
      for (let c = start; c <= end && c !== 0xffff; c++) {
        let g;
        if (!ro) g = (c + delta) & 0xffff;
        else { g = v.getUint16(ranges + s * 2 + ro + (c - start) * 2); if (g) g = (g + delta) & 0xffff; }
        if (g) map.set(c, g);
      }
    }
  } else {
    const groups = v.getUint32(o + 12);
    for (let i = 0; i < groups; i++) {
      const s = v.getUint32(o + 16 + i * 12), e = v.getUint32(o + 20 + i * 12), g = v.getUint32(o + 24 + i * 12);
      for (let c = s; c <= e; c++) map.set(c, g + c - s);
    }
  }
  return map;
}

// Letters a font may lack, and what to draw instead. Order matters: first that the font has wins.
const STAND_IN = {
  0x2014: ["\u2014", "--"], 0x2013: ["\u2013", "-"], 0x2018: ["‘", "'"], 0x2019: ["’", "'"], 0x201c: ["“", '"'], 0x201d: ["”", '"'],
  0x2026: ["…", "..."], 0x00a0: [" "], 0x2009: [" "], 0x200a: [" "], 0x2002: [" "], 0x2003: [" "],
  0x2032: ["′", "'"], 0x2033: ["″", '"'], 0x2212: ["−", "-"], 0x2010: ["-"], 0x2011: ["-"], 0x00ad: [""], 0x200b: [""], 0xfeff: [""],
};

/** A string as glyph ids, with the letters each stands for (for copying text out of the PDF). */
export function glyphsOf(font, text) {
  const out = [];
  for (const ch of text) {
    const c = ch.codePointAt(0);
    let g = font.cmap.get(c);
    if (g) { out.push([g, ch]); continue; }
    const alt = STAND_IN[c] || [ch.normalize("NFD")[0]];
    let done = false;
    for (const a of alt) {
      if (a === "") { done = true; break; }
      const gs = [...a].map((x) => font.cmap.get(x.codePointAt(0)));
      if (gs.every(Boolean)) { gs.forEach((x, i) => out.push([x, [...a][i]])); done = true; break; }
    }
    if (!done) { const q = font.cmap.get(0x3f); if (q) out.push([q, "?"]); font.missing = (font.missing || 0) + 1; }
  }
  return out;
}

/** Width of a string in points at a size. */
export function widthOf(font, text, size) {
  let w = 0;
  for (const [g] of glyphsOf(font, text)) w += font.adv[g];
  return (w * size) / font.upm;
}

/** True if every letter of text has its own glyph (no stand-ins, no question marks). */
export const covers = (font, text) => [...text].every((ch) => /\s/.test(ch) || font.cmap.has(ch.codePointAt(0)));
