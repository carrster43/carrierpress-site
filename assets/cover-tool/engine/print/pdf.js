// Carrier Press cover engine, print/pdf.js. Copied from the engine by tools/copy-cover-engine-to-site.mjs; edit it there.
// A small PDF writer for print files: pages of text and flat colour, TrueType fonts embedded
// whole (a printer refuses a file whose fonts are not embedded). No library.
import { glyphsOf } from "./ttf.js";
import { zlib } from "../maker/zip.js";

const enc = new TextEncoder();
const num = (x) => (Math.round(x * 1000) / 1000).toString();
const hex4 = (g) => g.toString(16).padStart(4, "0");

export class Pdf {
  constructor() { this.fonts = []; this.pages = []; this.images = []; }

  /**
   * A picture for the pages (the cover tool's author images): { w, h, data, jpeg? }. data is JPEG
   * bytes when jpeg is true, else RGB bytes, w x h. Returns its name for a "Do" operator.
   * A file with no pictures is written exactly as before.
   */
  image(img) { const name = "Im" + (this.images.length + 1); this.images.push({ ...img, name }); return name; }

  /** Register a font read by readFont; returns a handle for text(). */
  font(f) {
    let h = this.fonts.find((x) => x.f === f);
    if (!h) { h = { f, key: "F" + (this.fonts.length + 1), used: new Map() }; this.fonts.push(h); }
    return h;
  }

  /**
   * One line of text. runs: [{ font, size, text, x, y, gaps? }]; gaps = extra points after
   * each space, for justified lines. Returns PDF operators.
   */
  text(runs) {
    let s = "BT\n";
    for (const r of runs) {
      const h = this.font(r.font);
      const parts = [];
      let cur = "";
      for (const [g, ch] of glyphsOf(r.font, r.text)) {
        if (!h.used.has(g)) h.used.set(g, ch);
        cur += hex4(g);
        if (ch === " " && r.gaps) { parts.push(`<${cur}>`, num((-r.gaps * 1000) / r.size)); cur = ""; }
      }
      if (cur) parts.push(`<${cur}>`);
      if (!parts.length) continue;
      s += `/${h.key} ${num(r.size)} Tf 1 0 0 1 ${num(r.x)} ${num(r.y)} Tm [${parts.join(" ")}] TJ\n`;
    }
    return s + "ET\n";
  }

  /** Text turned a quarter: reads bottom to top (angle 90) or top to bottom (-90), as on a spine. */
  turned(run, angle) {
    const h = this.font(run.font);
    let hexs = "";
    for (const [g, ch] of glyphsOf(run.font, run.text)) { if (!h.used.has(g)) h.used.set(g, ch); hexs += hex4(g); }
    const [a, b, c, d] = angle === 90 ? [0, 1, -1, 0] : [0, -1, 1, 0];
    return `BT /${h.key} ${num(run.size)} Tf ${a} ${b} ${c} ${d} ${num(run.x)} ${num(run.y)} Tm <${hexs}> Tj ET\n`;
  }

  static rect(x, y, w, h, rgb) { return `${rgb.map((v) => num(v / 255)).join(" ")} rg ${num(x)} ${num(y)} ${num(w)} ${num(h)} re f\n`; }
  static frame(x, y, w, h, line, rgb) { return `${rgb.map((v) => num(v / 255)).join(" ")} RG ${num(line)} w ${num(x)} ${num(y)} ${num(w)} ${num(h)} re S\n`; }
  static fill(rgb) { return `${rgb.map((v) => num(v / 255)).join(" ")} rg\n`; }

  /** Add a page; size in points. box = { trim: [x0,y0,x1,y1], bleed: [...] } (optional). */
  page(w, h, ops, box = {}) { this.pages.push({ w, h, ops, box }); }

  async bytes({ title = "", author = "" } = {}) {
    const objs = [];   // index = object number - 1; each is a string or { dict, data }
    const add = (o) => { objs.push(o); return objs.length; };
    const catalog = add(null), pagesObj = add(null);
    const fontRefs = [];
    for (const h of this.fonts) {
      const f = h.f, k = 1000 / f.upm;
      const file = await zlib(f.bytes);
      const ff = add({ dict: `/Filter /FlateDecode /Length1 ${f.bytes.length}`, data: file });
      const base = (f.name || "Font").replace(/[^A-Za-z0-9-]/g, "");
      const flags = 32 | (f.italicAngle ? 64 : 0) | 2;
      const fd = add(`<< /Type /FontDescriptor /FontName /${base} /Flags ${flags} /FontBBox [${f.bbox.map((x) => Math.round(x * k)).join(" ")}] /ItalicAngle ${num(f.italicAngle)} /Ascent ${Math.round(f.ascent * k)} /Descent ${Math.round(f.descent * k)} /CapHeight ${Math.round(f.capHeight * k)} /XHeight ${Math.round(f.xHeight * k)} /StemV 80 /FontFile2 ${ff} 0 R >>`);
      const gids = [...h.used.keys()].sort((a, b) => a - b);
      const w = [];
      for (let i = 0; i < gids.length;) {
        let j = i; while (j + 1 < gids.length && gids[j + 1] === gids[j] + 1) j++;
        w.push(`${gids[i]} [${gids.slice(i, j + 1).map((g) => Math.round(f.adv[g] * k)).join(" ")}]`);
        i = j + 1;
      }
      const cid = add(`<< /Type /Font /Subtype /CIDFontType2 /BaseFont /${base} /CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> /FontDescriptor ${fd} 0 R /DW 0 /W [${w.join(" ")}] /CIDToGIDMap /Identity >>`);
      const map = gids.map((g) => `<${hex4(g)}> <${[...h.used.get(g)].map((c) => { const u = c.codePointAt(0); return u > 0xffff ? hex4(0xd800 + ((u - 0x10000) >> 10)) + hex4(0xdc00 + ((u - 0x10000) & 0x3ff)) : hex4(u); }).join("")}>`);
      let cmap = "/CIDInit /ProcSet findresource begin 12 dict begin begincmap /CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def /CMapName /Adobe-Identity-UCS def /CMapType 2 def 1 begincodespacerange <0000> <FFFF> endcodespacerange\n";
      for (let i = 0; i < map.length; i += 100) { const part = map.slice(i, i + 100); cmap += `${part.length} beginbfchar\n${part.join("\n")}\nendbfchar\n`; }
      cmap += "endcmap CMapName currentdict /CMap defineresource pop end end";
      const tu = add({ dict: "/Filter /FlateDecode", data: await zlib(enc.encode(cmap)) });
      fontRefs.push(`/${h.key} ${add(`<< /Type /Font /Subtype /Type0 /BaseFont /${base} /Encoding /Identity-H /DescendantFonts [${cid} 0 R] /ToUnicode ${tu} 0 R >>`)} 0 R`);
    }
    const imgRefs = [];
    for (const im of this.images) {
      const data = im.jpeg ? im.data : await zlib(im.data);
      imgRefs.push(`/${im.name} ${add({ dict: `/Type /XObject /Subtype /Image /Width ${im.w} /Height ${im.h} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /${im.jpeg ? "DCTDecode" : "FlateDecode"}`, data })} 0 R`);
    }
    const res = add(imgRefs.length
      ? `<< /Font << ${fontRefs.join(" ")} >> /XObject << ${imgRefs.join(" ")} >> /ProcSet [/PDF /Text /ImageC] >>`
      : `<< /Font << ${fontRefs.join(" ")} >> /ProcSet [/PDF /Text] >>`);
    const kids = [];
    for (const p of this.pages) {
      const content = add({ dict: "/Filter /FlateDecode", data: await zlib(enc.encode(p.ops)) });
      const boxes = (p.box.trim ? ` /TrimBox [${p.box.trim.map(num).join(" ")}]` : "") + (p.box.bleed ? ` /BleedBox [${p.box.bleed.map(num).join(" ")}]` : "");
      kids.push(add(`<< /Type /Page /Parent ${pagesObj} 0 R /MediaBox [0 0 ${num(p.w)} ${num(p.h)}]${boxes} /Resources ${res} 0 R /Contents ${content} 0 R >>`));
    }
    objs[pagesObj - 1] = `<< /Type /Pages /Kids [${kids.map((k) => `${k} 0 R`).join(" ")}] /Count ${kids.length} >>`;
    objs[catalog - 1] = `<< /Type /Catalog /Pages ${pagesObj} 0 R >>`;
    const pdfStr = (t) => "(" + [...t].map((c) => (c.charCodeAt(0) < 128 ? c.replace(/[()\\]/g, "\\$&") : "?")).join("") + ")";
    const info = add(`<< /Title ${pdfStr(title)} /Author ${pdfStr(author)} /Producer (Carrier Press) /Creator (Carrier Press Classics) >>`);

    const chunks = [enc.encode("%PDF-1.6\n%\xE2\xE3\xCF\xD3\n")];
    let at = chunks[0].length;
    const offsets = [];
    for (let i = 0; i < objs.length; i++) {
      offsets.push(at);
      const o = objs[i];
      const parts = typeof o === "string"
        ? [enc.encode(`${i + 1} 0 obj\n${o}\nendobj\n`)]
        : [enc.encode(`${i + 1} 0 obj\n<< ${o.dict} /Length ${o.data.length} >>\nstream\n`), o.data, enc.encode("\nendstream\nendobj\n")];
      for (const p of parts) { chunks.push(p); at += p.length; }
    }
    const xref = `xref\n0 ${objs.length + 1}\n0000000000 65535 f \n${offsets.map((o) => String(o).padStart(10, "0") + " 00000 n \n").join("")}trailer\n<< /Size ${objs.length + 1} /Root ${catalog} 0 R /Info ${info} 0 R >>\nstartxref\n${at}\n%%EOF\n`;
    chunks.push(enc.encode(xref));
    const out = new Uint8Array(chunks.reduce((n, c) => n + c.length, 0));
    let o = 0;
    for (const c of chunks) { out.set(c, o); o += c.length; }
    return out;
  }
}
