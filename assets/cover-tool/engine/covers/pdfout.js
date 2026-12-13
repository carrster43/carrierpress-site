// Carrier Press cover engine, covers/pdfout.js. Copied from the engine by tools/copy-cover-engine-to-site.mjs; edit it there.
// Writes a cover drawing (draw.js) as one PDF page: real type (fonts embedded, text you can
// copy out), shapes as vectors, sharp at any size. The same steps raster.js paints.
import { Pdf } from "../print/pdf.js";

const num = (x) => (Math.round(x * 1000) / 1000).toString();
const hex4 = (g) => g.toString(16).padStart(4, "0");
const rg = (c) => `${c.map((v) => num(v / 255)).join(" ")} rg\n`;

// PDF has no quadratic curve: each is raised to a cubic from the point before it.
function pathOps(d, H) {
  let x = 0, y = 0, sx = 0, sy = 0, out = "";
  const pt = (px, py) => `${num(px)} ${num(H - py)}`;
  for (const c of d) {
    if (c[0] === "M") { x = sx = c[1]; y = sy = c[2]; out += `${pt(x, y)} m\n`; }
    else if (c[0] === "L") { x = c[1]; y = c[2]; out += `${pt(x, y)} l\n`; }
    else if (c[0] === "C") { x = c[5]; y = c[6]; out += `${pt(c[1], c[2])} ${pt(c[3], c[4])} ${pt(x, y)} c\n`; }
    else if (c[0] === "Q") {
      const [, a, b, e, f] = c;
      out += `${pt(x + (2 / 3) * (a - x), y + (2 / 3) * (b - y))} ${pt(e + (2 / 3) * (a - e), f + (2 / 3) * (b - f))} ${pt(e, f)} c\n`;
      x = e; y = f;
    } else if (c[0] === "Z") { x = sx; y = sy; out += "h\n"; }
  }
  return out;
}

function textOps(pdf, op, H) {
  const h = pdf.font(op.font), f = op.font, k = 1000 / f.upm;
  const parts = [];
  let cur = "";
  for (let i = 0; i < op.glyphs.length; i++) {
    const gl = op.glyphs[i];
    if (!h.used.has(gl.g)) h.used.set(gl.g, gl.ch);
    cur += hex4(gl.g);
    const nx = op.glyphs[i + 1];
    if (!nx) break;
    // Where the font would put the next letter, against where the setting put it (kerning, tracking).
    const wanted = ((nx.x - gl.x) * 1000) / op.size, natural = f.adv[gl.g] * k, adj = natural - wanted;
    if (Math.abs(adj) > 0.05) { parts.push(`<${cur}>`, num(adj)); cur = ""; }
  }
  if (cur) parts.push(`<${cur}>`);
  const m = op.dir === 90 ? `0 -1 1 0 ${num(op.x)} ${num(H - op.y)}` : `1 0 0 1 ${num(op.x)} ${num(H - op.y)}`;
  return `${rg(op.fill)}BT /${h.key} ${num(op.size)} Tf ${m} Tm [${parts.join(" ")}] TJ ET\n`;
}

/**
 * The drawing as PDF bytes. box: { trim, bleed } in the drawing's units (y down), written as the
 * page's TrimBox and BleedBox.
 */
export async function toPdf(draw, { trim, bleed, title = "", author = "" } = {}) {
  const pdf = new Pdf(), H = draw.H;
  let ops = "";
  for (const op of draw.ops) {
    if (op.t === "clip") ops += `q ${num(op.x)} ${num(H - op.y - op.h)} ${num(op.w)} ${num(op.h)} re W n\n`;
    else if (op.t === "unclip") ops += "Q\n";
    else if (op.t === "rect") ops += `${rg(op.fill)}${num(op.x)} ${num(H - op.y - op.h)} ${num(op.w)} ${num(op.h)} re f\n`;
    else if (op.t === "path") ops += `${rg(op.fill)}${pathOps(op.d, H)}${op.rule === "evenodd" ? "f*" : "f"}\n`;
    else if (op.t === "text") ops += textOps(pdf, op, H);
    else if (op.t === "image") {
      const name = pdf.image(op.img.jpeg ? { w: op.img.w, h: op.img.h, data: op.img.jpeg, jpeg: true } : { w: op.img.w, h: op.img.h, data: op.img.rgb });
      ops += `q ${num(op.w)} 0 0 ${num(op.h)} ${num(op.x)} ${num(H - op.y - op.h)} cm /${name} Do Q\n`;
    }
  }
  const flip = (b) => b && [b[0], H - b[3], b[2], H - b[1]];
  pdf.page(draw.W, H, ops, { trim: flip(trim), bleed: flip(bleed) });
  return pdf.bytes({ title, author });
}
