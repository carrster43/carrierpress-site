// Carrier Press cover engine, covers/scenes.js. Copied from the engine by tools/copy-cover-engine-to-site.mjs; edit it there.
// The free picture library for the author cover tool: scenes drawn by the engine itself as
// vector shapes (original Carrier Press drawings, see LICENSES.md), so they are free for any
// use, cost nothing, print sharp at any size, and need no image files. Each fills the box given.
import { path } from "./draw.js";
import { scatter, seedOf, star, crescent } from "./art.js";

const mix = (a, b, t) => a.map((v, i) => Math.round(v + (b[i] - v) * t));
/**
 * A deterministic skyline: k knots from a seed joined across n points, smoothly (hills, dunes)
 * or in straight runs (mountains), with a little fine detail on top. Values run about -rough/2..rough/2.
 */
function ridge(seed, n, rough, k = 6, peaky = false) {
  const knots = scatter(seed, k + 2, 0, 0, 1, 1).map((p) => p[2]);
  const fine = scatter(seed + 977, n + 2, 0, 0, 1, 1).map((p) => p[2]);
  const out = [];
  for (let i = 0; i <= n; i++) {
    const t = (i / n) * k, j = Math.floor(t), f = t - j, e = peaky ? f : f * f * (3 - 2 * f);
    const v = knots[j] * (1 - e) + knots[j + 1] * e;
    out.push((v - 0.5) * rough + (fine[i] - 0.5) * rough * (peaky ? 0.06 : 0.02));
  }
  return out;
}
function band(d, box, yBase, heights, fill) {
  const p = path(), n = heights.length - 1;
  p.M(box.x, box.y + box.h);
  heights.forEach((h, i) => p.L(box.x + (box.w * i) / n, Math.min(box.y + box.h, Math.max(box.y, yBase + h))));
  p.L(box.x + box.w, box.y + box.h).Z();
  d.fill(p, fill, "bg");
}

export const SCENES = {
  mountains: {
    name: "Mountains at dusk",
    draw(d, b) {
      d.blend(b.x, b.y, b.w, b.h * 0.75, [34, 44, 86], [238, 150, 96], "bg", 64);
      d.rect(b.x, b.y + b.h * 0.74, b.w, b.h * 0.26 + 0.5, [238, 150, 96], "bg");
      d.fill(path().circle(b.x + b.w * 0.62, b.y + b.h * 0.5, b.w * 0.09), [250, 214, 150], "bg");
      const layers = [[0.5, [120, 92, 120]], [0.58, [84, 64, 96]], [0.67, [56, 44, 72]], [0.78, [30, 26, 44]]];
      layers.forEach(([y, c], i) => band(d, b, b.y + b.h * y, ridge(11 + i * 7, 90, b.h * (0.2 - i * 0.03), 5 + i, true), c));
    },
  },
  sea: {
    name: "Moon over the sea",
    draw(d, b) {
      d.blend(b.x, b.y, b.w, b.h * 0.62, [10, 18, 40], [44, 70, 112], "bg", 64);
      for (const [x, y, r] of scatter(7, 70, b.x, b.y, b.x + b.w, b.y + b.h * 0.55)) d.fill(path().circle(x, y, b.w * (0.0012 + r * 0.0022)), [230, 232, 240], "bg");
      d.fill(crescent(b.x + b.w * 0.7, b.y + b.h * 0.2, b.w * 0.07), [244, 238, 214], "bg");
      d.rect(b.x, b.y + b.h * 0.6, b.w, b.h * 0.4 + 0.5, [18, 34, 64], "bg");
      for (let i = 0; i < 14; i++) {
        const y = b.y + b.h * (0.62 + i * 0.028), c = mix([40, 66, 104], [14, 26, 50], i / 14);
        const hs = ridge(100 + i, 40, b.h * 0.012, 12).map((v, k) => v + Math.sin(k * 0.9 + i) * b.h * 0.004);
        band(d, b, y, hs, c);
      }
      d.fill(path().ellipse(b.x + b.w * 0.7, b.y + b.h * 0.66, b.w * 0.05, b.h * 0.006), [200, 200, 180], "bg");
      d.fill(path().ellipse(b.x + b.w * 0.7, b.y + b.h * 0.7, b.w * 0.035, b.h * 0.005), [170, 172, 160], "bg");
    },
  },
  forest: {
    name: "Pines in the mist",
    draw(d, b) {
      d.blend(b.x, b.y, b.w, b.h, [210, 220, 214], [140, 162, 150], "bg", 64);
      const rows = [[0.55, [150, 170, 158], 0.12], [0.65, [104, 128, 114], 0.16], [0.78, [58, 82, 68], 0.22], [0.92, [26, 44, 34], 0.3]];
      rows.forEach(([y, c, h], r) => {
        const p = path(), n = 9 + r * 2;
        for (const [x, , q] of scatter(40 + r, n, b.x - b.w * 0.05, 0, b.x + b.w * 1.05, 1)) {
          const th = b.h * h * (0.75 + q * 0.5), tw = th * 0.32, base = b.y + b.h * y + q * b.h * 0.02;
          for (let k = 0; k < 4; k++) { const top = base - th + (k * th) / 5, bot = base - th * 0.15 * (3 - k); p.poly([[x, top], [x + tw * (0.5 + k * 0.17), bot], [x - tw * (0.5 + k * 0.17), bot]]); }
          p.rect(x - tw * 0.06, base - th * 0.2, tw * 0.12, th * 0.22);
        }
        d.fill(p, c, "bg");
        d.rect(b.x, b.y + b.h * y, b.w, b.h * (1 - y) + 0.5, c, "bg");
      });
    },
  },
  city: {
    name: "City at night",
    draw(d, b) {
      d.blend(b.x, b.y, b.w, b.h * 0.8, [16, 14, 40], [86, 48, 92], "bg", 64);
      d.rect(b.x, b.y + b.h * 0.79, b.w, b.h * 0.21 + 0.5, [86, 48, 92], "bg");
      for (const [layer, c, lit] of [[0, [52, 34, 70], [150, 110, 140]], [1, [24, 18, 36], [250, 210, 120]]]) {
        const p = path(), win = path();
        let x = b.x - b.w * 0.02;
        const s = scatter(300 + layer, 40, 0, 0, 1, 1);
        for (let i = 0; x < b.x + b.w && i < 40; i++) {
          const w = b.w * (0.06 + s[i][0] * 0.08), h = b.h * (layer ? 0.18 + s[i][1] * 0.32 : 0.28 + s[i][1] * 0.3), top = b.y + b.h - h;
          const x1 = Math.min(x + w, b.x + b.w), x0 = Math.max(x, b.x);
          if (x1 > x0) {
            p.rect(x0, top, x1 - x0, h);
            const ww = b.w * 0.008, gap = b.w * 0.016;
            for (let wy = top + gap; wy < b.y + b.h - gap * 2; wy += gap * 1.6) for (let wx = x0 + gap * 0.6; wx < x1 - ww - gap * 0.4; wx += gap) if (((wx * 7 + wy * 13 + i) | 0) % 3 === 0) win.rect(wx, wy, ww, ww * 1.4);
          }
          x += w + b.w * 0.004;
        }
        d.fill(p, c, "bg").fill(win, lit, "bg");
      }
    },
  },
  dunes: {
    name: "Desert dunes",
    draw(d, b) {
      d.blend(b.x, b.y, b.w, b.h * 0.6, [246, 206, 150], [240, 168, 104], "bg", 64);
      d.rect(b.x, b.y + b.h * 0.59, b.w, b.h * 0.41 + 0.5, [240, 168, 104], "bg");
      d.fill(path().circle(b.x + b.w * 0.3, b.y + b.h * 0.34, b.w * 0.11), [252, 236, 196], "bg");
      [[0.56, [222, 140, 84]], [0.64, [200, 116, 66]], [0.74, [172, 92, 52]], [0.86, [134, 66, 38]]].forEach(([y, c], i) => band(d, b, b.y + b.h * y, ridge(60 + i * 3, 80, b.h * (0.1 - i * 0.012), 3), c));
    },
  },
  stars: {
    name: "Starfield",
    draw(d, b) {
      d.blend(b.x, b.y, b.w, b.h, [8, 10, 26], [36, 22, 62], "bg", 64);
      for (const [x, y, r] of scatter(seedOf("stars"), 260, b.x, b.y, b.x + b.w, b.y + b.h)) {
        if (r < 0.93) d.fill(path().circle(x, y, b.w * (0.0008 + r * 0.0018)), mix([150, 160, 200], [255, 255, 255], r), "bg");
        else d.fill(star(path(), x, y, b.w * 0.012, 4, 0.22), [255, 246, 220], "bg");
      }
    },
  },
};
