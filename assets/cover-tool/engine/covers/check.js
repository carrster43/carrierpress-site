// Carrier Press cover engine, covers/check.js. Copied from the engine by tools/copy-cover-engine-to-site.mjs; edit it there.
// The print safety check: every letter and ornament of a printed cover inside the safety area of
// its panel (front, back, or the spine less its fold clearance), nothing in a barcode box, no
// type smaller than 6 points. Only backgrounds may run out to the bleed.
import { boundsOf } from "./draw.js";

export function safetyProblems(d, L) {
  if (!L.back) return [];
  const zones = [
    ["front", L.front.s.x0, L.front.s.y0, L.front.s.x1, L.front.s.y1],
    ["back", L.back.s.x0, L.back.s.y0, L.back.s.x1, L.back.s.y1],
    ["spine", L.spine.x + L.spine.clear, L.spine.s.y0, L.spine.x + L.spine.w - L.spine.clear, L.spine.s.y1],
  ];
  const E = 0.01, out = [];
  const box = d.c?.barcodeBox;
  for (const op of d.ops) {
    if (op.role !== "safe") continue;
    const [x0, y0, x1, y1] = boundsOf(op);
    const z = zones.find(([, a, b, c, e]) => x0 >= a - E && y0 >= b - E && x1 <= c + E && y1 <= e + E);
    const what = op.t === "text" ? `"${op.text}"` : op.t;
    if (!z) out.push(`${what} at [${[x0, y0, x1, y1].map((v) => v.toFixed(1)).join(", ")}] is outside every safety area`);
    if (op.t === "text" && op.size < 6) out.push(`${what} is ${op.size.toFixed(2)} pt, under 6`);
    if (box && x1 > box.x0 && x0 < box.x1 && y1 > box.y0 && y0 < box.y1) out.push(`${what} is in the barcode box`);
  }
  return out;
}
