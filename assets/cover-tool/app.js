// The free cover maker on /publish/cover-tool/. Everything is drawn here, in the visitor's
// browser, by the Carrier Press cover engine (./engine, the same code that draws the classics
// covers). The title, text and pictures never leave the page; the one thing sent anywhere is the
// email asked for at download, to the mailing list form below.
import { coverFont } from "./engine/covers/font.js";
import { rasterize } from "./engine/covers/raster.js";
import { Draw } from "./engine/covers/draw.js";
import { AUTHOR_TEMPLATES, AUTHOR_GENRES, SCENES, TRIMS, KDP, paperbackCover, authorDraw, authorWrap } from "./engine/covers/author.js";

// The mailing list form that cover maker sign ups go to (a MailerLite form action URL,
// https://assets.mailerlite.com/jsonp/<account>/forms/<form>/subscribe). Empty: no email is sent.
// Double opt in is on: MailerLite sends the author one confirmation email.
const LEAD_FORM = "https://assets.mailerlite.com/jsonp/2504319/forms/206744539194459194/subscribe"; // "Cover maker download", group "Cover maker authors"
const REMEMBER = "cp-cover-email"; // set once an email is given, so the next download goes straight through

const FONT_FILES = {
  serif: ["regular", "EBGaramond12-Regular"], italic: ["italic", "EBGaramond12-Italic"], caps: ["caps", "EBGaramondSC12-Regular"],
  display: ["newsreader-extrabold", "Newsreader-ExtraBold"], displayB: ["newsreader-bold", "Newsreader-Bold"],
  sans: ["schibsted-extrabold", "SchibstedGrotesk-ExtraBold"], sansB: ["schibsted-bold", "SchibstedGrotesk-Bold"],
};

const $ = (id) => document.getElementById(id);
const form = $("ct-form"), canvas = $("ct-canvas"), status = $("ct-status"), note = $("ct-note"), dlStatus = $("ct-dl-status");
const state = { design: "picture", picture: "sea", upload: null, view: "front", fonts: null };

// ------------------------------------------------------------------------------- the form
for (const [g, d] of Object.entries(AUTHOR_GENRES)) $("ct-genre").add(new Option(g, d));
for (const t of Object.keys(TRIMS)) $("ct-trim").add(new Option(t, t, false, t === "6 x 9"));
for (const [k, v] of Object.entries(KDP.paperName)) $("ct-paper").add(new Option(v, k));
$("ct-genre").selectedIndex = 1; // Thriller and suspense: the full picture design

function input() {
  const v = Object.fromEntries(new FormData(form));
  const pages = Math.round(+v.pages || 0);
  return {
    book: { title: v.title, subtitle: v.subtitle, author: v.author, blurb: v.blurb, pages, barcode: !!v.barcode,
      picture: state.upload || state.picture, focus: { x: (v.fx ?? 50) / 100, y: (v.fy ?? 50) / 100 } },
    cover: paperbackCover({ trim: v.trim, pages, paper: v.paper, spineInches: +v.spine || null }),
  };
}

function paint(target, draw, W, H, sc) {
  const rgb = rasterize(draw, W, H, sc), px = new ImageData(W, H);
  for (let i = 0, j = 0; i < rgb.length; i += 3, j += 4) { px.data[j] = rgb[i]; px.data[j + 1] = rgb[i + 1]; px.data[j + 2] = rgb[i + 2]; px.data[j + 3] = 255; }
  target.width = W; target.height = H;
  target.getContext("2d").putImageData(px, 0, 0);
}

// ------------------------------------------------------------------------------- choosers
function chooser(box, items, current, onPick) {
  box.textContent = "";
  for (const [key, label] of items) {
    const b = document.createElement("button");
    b.type = "button"; b.className = "ct-pick"; b.dataset.key = key;
    b.setAttribute("role", "radio"); b.setAttribute("aria-checked", key === current);
    const c = document.createElement("canvas"); c.width = 78; c.height = 125;
    b.append(c, label);
    b.addEventListener("click", () => { for (const o of box.children) o.setAttribute("aria-checked", o === b); onPick(key); });
    box.append(b);
  }
}
chooser($("ct-designs"), Object.entries(AUTHOR_TEMPLATES).map(([k, T]) => [k, T.name]), state.design, (k) => { state.design = k; refresh(); });
chooser($("ct-scenes"), Object.entries(SCENES).map(([k, s]) => [k, s.name]), state.picture, (k) => { state.picture = k; state.upload = null; $("ct-file").value = ""; $("ct-focus").hidden = true; $("ct-file-note").hidden = true; refresh(true); });

function thumbs() {
  const { book } = input();
  for (const b of $("ct-designs").children) {
    const { draw } = authorDraw(b.dataset.key, book, state.fonts, { kind: "ebook" });
    paint(b.querySelector("canvas"), draw, 78, 125, 78 / 1600);
  }
}
let scenesDrawn = false;
function sceneThumbs() {
  if (scenesDrawn) return;
  scenesDrawn = true;
  for (const b of $("ct-scenes").children) {
    const d = new Draw(78, 125);
    SCENES[b.dataset.key].draw(d, { x: 0, y: 0, w: 78, h: 125 });
    paint(b.querySelector("canvas"), d, 78, 125, 1);
  }
}

// ------------------------------------------------------------------------------- preview
let timer = 0, thumbTimer = 0;
function refresh(slowThumbs = false) {
  clearTimeout(timer);
  timer = setTimeout(draw, 120);
  if (slowThumbs) { clearTimeout(thumbTimer); thumbTimer = setTimeout(thumbs, 700); }
}

function draw() {
  if (!state.fonts) return;
  const { book, cover } = input();
  const T = AUTHOR_TEMPLATES[state.design];
  $("ct-about").textContent = T.about;
  $("ct-picture-set").hidden = !T.picture;
  if (T.picture) sceneThumbs();
  const n = cover.pages;
  $("ct-size").textContent = `Spine ${cover.spine.toFixed(3)} in. Full cover ${cover.widthIn.toFixed(3)} x ${cover.heightIn.toFixed(3)} in, with 0.125 in bleed.` +
    (n !== book.pages ? ` Page count held at ${n} (KDP prints ${KDP.minPages} to ${KDP.maxPages}).` : "") +
    (cover.spineText ? "" : ` Spine left plain: KDP puts type on spines from ${KDP.spineTextFrom} pages.`);
  const notes = [];
  if (state.view === "front") {
    const { draw: d } = authorDraw(state.design, book, state.fonts, { kind: "ebook" });
    paint(canvas, d, 360, 576, 360 / 1600);
  } else {
    const { draw: d, layout: L } = authorDraw(state.design, book, state.fonts, { kind: "pb", cover });
    const W = 420, sc = W / L.W, H = Math.round(L.H * sc);
    paint(canvas, d, W, H, sc);
    const img = d.ops.find((o) => o.t === "image");
    if (img) { const dpi = Math.round(img.img.w / (img.w / 72)); if (dpi < 250) notes.push(`Your picture prints at about ${dpi} dots per inch. A larger picture (300 is ideal) will print sharper.`); }
  }
  if (state.upload && state.upload.small) notes.push("Your picture is small for a cover. A picture at least 1600 pixels wide gives the sharpest result.");
  note.textContent = notes.join(" ");
  status.textContent = "";
}

form.addEventListener("input", (e) => {
  if (e.target.name === "genre") {
    state.design = e.target.value;
    for (const o of $("ct-designs").children) o.setAttribute("aria-checked", o.dataset.key === state.design);
  }
  refresh(["title", "subtitle", "author"].includes(e.target.name));
});
form.addEventListener("submit", (e) => e.preventDefault());
for (const tab of document.querySelectorAll(".ct-tabs button")) tab.addEventListener("click", () => {
  for (const o of document.querySelectorAll(".ct-tabs button")) o.setAttribute("aria-selected", o === tab);
  state.view = tab.dataset.view; refresh();
});

// ------------------------------------------------------------------------------- your picture
$("ct-file").addEventListener("change", async (e) => {
  const file = e.target.files[0];
  if (!file) return;
  const fileNote = $("ct-file-note");
  try {
    const bmp = await createImageBitmap(file);
    const k = Math.min(1, 3200 / Math.max(bmp.width, bmp.height)), w = Math.round(bmp.width * k), h = Math.round(bmp.height * k);
    const c = document.createElement("canvas"); c.width = w; c.height = h;
    const ctx = c.getContext("2d"); ctx.fillStyle = "#fff"; ctx.fillRect(0, 0, w, h); ctx.drawImage(bmp, 0, 0, w, h);
    const px = ctx.getImageData(0, 0, w, h).data, rgb = new Uint8Array(w * h * 3);
    for (let i = 0, j = 0; j < px.length; i += 3, j += 4) { rgb[i] = px[j]; rgb[i + 1] = px[j + 1]; rgb[i + 2] = px[j + 2]; }
    const blob = await new Promise((r) => c.toBlob(r, "image/jpeg", 0.92));
    state.upload = { w, h, rgb, jpeg: new Uint8Array(await blob.arrayBuffer()), small: bmp.width < 1600 };
    for (const o of $("ct-scenes").children) o.setAttribute("aria-checked", false);
    fileNote.textContent = `Using ${file.name} (${bmp.width} x ${bmp.height} pixels). It stays on your computer.`;
    fileNote.hidden = false; $("ct-focus").hidden = false;
    refresh(true);
  } catch {
    fileNote.textContent = "That file could not be opened as a picture. Try a JPEG or PNG.";
    fileNote.hidden = false;
  }
});

// ------------------------------------------------------------------------------- downloads
const slug = (s) => String(s || "cover").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 60) || "cover";
function save(blob, name) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob); a.download = name;
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 4000);
}
const tick = () => new Promise((r) => setTimeout(r, 30)); // let the status line show before the work

async function ebook() {
  const { book } = input();
  dlStatus.textContent = "Drawing your ebook cover at full size…";
  await tick();
  const { draw: d } = authorDraw(state.design, book, state.fonts, { kind: "ebook" });
  const c = document.createElement("canvas");
  paint(c, d, 1600, 2560, 1);
  const blob = await new Promise((r) => c.toBlob(r, "image/jpeg", 0.95));
  save(blob, `${slug(book.title)}-ebook-cover-1600x2560.jpg`);
  dlStatus.textContent = "Your ebook cover is downloading. It is a 1600 x 2560 JPEG in RGB, ready for KDP.";
}
async function print() {
  const { book, cover } = input();
  dlStatus.textContent = "Building your paperback cover…";
  await tick();
  const r = await authorWrap(state.design, book, state.fonts, cover);
  save(new Blob([r.pdf], { type: "application/pdf" }), `${slug(book.title)}-paperback-${cover.trim.w}x${cover.trim.h}-${cover.pages}p.pdf`);
  dlStatus.textContent = r.problems.length
    ? "Downloaded, but some type sits close to the trim. Try a shorter title or back text."
    : `Your paperback cover is downloading: ${cover.widthIn.toFixed(3)} x ${cover.heightIn.toFixed(3)} in, spine ${cover.spine.toFixed(3)} in, bleed included.`;
}

const gate = $("ct-gate"), gateForm = $("ct-gate-form");
let pending = null;
function ask(fn) {
  if (!state.fonts) return;
  let known = false;
  try { known = localStorage.getItem(REMEMBER) === "1"; } catch {}
  if (known) return fn();
  pending = fn;
  $("ct-gate-err").hidden = true;
  gate.showModal();
}
$("ct-gate-cancel").addEventListener("click", () => { pending = null; gate.close(); });
gateForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const email = gateForm.elements.email.value.trim();
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) { $("ct-gate-err").hidden = false; return; }
  if (LEAD_FORM) {
    const fd = new FormData(); fd.append("fields[email]", email); fd.append("ml-submit", "1");
    try { await fetch(LEAD_FORM, { method: "POST", body: fd }); } catch { /* the download never waits on the list */ }
  }
  try { localStorage.setItem(REMEMBER, "1"); } catch {}
  gate.close();
  const fn = pending; pending = null;
  if (fn) fn();
});
$("ct-dl-ebook").addEventListener("click", () => ask(ebook));
$("ct-dl-print").addEventListener("click", () => ask(print));

// ------------------------------------------------------------------------------- start
(async () => {
  try {
    const entries = await Promise.all(Object.entries(FONT_FILES).map(async ([k, [file, name]]) => {
      const r = await fetch(new URL(`./fonts/${file}.ttf`, import.meta.url));
      return [k, coverFont(new Uint8Array(await r.arrayBuffer()), name)];
    }));
    state.fonts = Object.fromEntries(entries);
    status.textContent = "";
    draw(); thumbs();
  } catch (e) {
    status.textContent = "The cover maker could not load. Please refresh the page.";
    console.error(e);
  }
})();
