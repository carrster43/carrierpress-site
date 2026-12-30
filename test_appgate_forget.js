/* Exercise the real assets/appgate.js click handler.
   Run by test_appgate_forget.py, which CI runs. */
"use strict";

const fs = require("fs");
const path = require("path");
const vm = require("vm");

const scriptPath = process.env.APPGATE_JS || path.join(__dirname, "assets", "appgate.js");
const source = fs.readFileSync(scriptPath, "utf8");

function el(attrs) {
  const node = {
    attrs: Object.assign({}, attrs),
    hidden: false,
    textContent: "",
    className: "",
    listeners: {},
    children: [],
    getAttribute(name) { return this.attrs[name] == null ? null : String(this.attrs[name]); },
    setAttribute(name, value) { this.attrs[name] = String(value); },
    addEventListener(type, fn) { (this.listeners[type] || (this.listeners[type] = [])).push(fn); },
    click() {
      (this.listeners.click || []).forEach((fn) => fn({ preventDefault() {} }));
    },
    querySelector(sel) { return find(this, sel); },
    querySelectorAll(sel) { return findAll(this, sel); },
  };
  return node;
}

function find(root, sel) {
  const all = findAll(root, sel);
  return all[0] || null;
}

function findAll(root, sel) {
  const out = [];
  const walk = (node) => {
    if (!node || !node.children) return;
    node.children.forEach((child) => {
      if (matches(child, sel)) out.push(child);
      walk(child);
    });
  };
  if (matches(root, sel)) out.push(root);
  walk(root);
  return out;
}

function matches(node, sel) {
  if (!node || !node.attrs) return false;
  if (sel.startsWith(".")) return (" " + (node.attrs.class || "") + " ").includes(" " + sel.slice(1) + " ");
  if (sel.startsWith("#")) return node.attrs.id === sel.slice(1);
  return node.attrs.tag === sel;
}

function page(slug, forgetOnly) {
  const forget = el({ tag: "button", class: "gate-forget" });
  const note = el({ tag: "p", class: "gate-note" });
  const open = el({ tag: "div", class: "gate-open" });
  open.children = [forget];
  const box = el({ tag: "div", id: "gate", class: "gate", "data-slug": slug });
  if (forgetOnly) box.attrs["data-forget-only"] = "1";
  const kids = [open, note];
  if (!forgetOnly) {
    const input = el({ tag: "input" });
    const button = el({ tag: "button" });
    const form = el({ tag: "form" });
    form.children = [input, button];
    form.hidden = false;
    kids.unshift(form);
  }
  box.children = kids;
  return { box, forget, note };
}

function run(slug, forgetOnly, seed) {
  const ui = page(slug, forgetOnly);
  const store = Object.assign({}, seed);
  const calls = [];
  const localStorage = {
    getItem(k) { return Object.prototype.hasOwnProperty.call(store, k) ? store[k] : null; },
    setItem(k, v) { store[k] = String(v); },
    removeItem(k) { delete store[k]; },
  };
  const document = {
    getElementById(id) { return id === "gate" ? ui.box : null; },
    querySelector(sel) { return find(ui.box, sel); },
    querySelectorAll(sel) { return findAll(ui.box, sel); },
  };
  const context = {
    document,
    localStorage,
    location: { search: "", href: "", replace() {} },
    fetch(url, opts) {
      calls.push({ url, body: opts && opts.body });
      const forget = String(url).indexOf("/__gate/forget") === 0;
      return Promise.resolve({ json: () => Promise.resolve(forget ? { ok: true } : { ok: false, unlocked: false }) });
    },
    console,
  };
  context.window = context;
  vm.createContext(context);
  vm.runInContext(source, context);
  ui.forget.click();
  return new Promise((resolve) => setTimeout(() => resolve({ store, calls, note: ui.note.textContent }), 20));
}

function assert(cond, msg) {
  if (!cond) {
    console.error("FAIL " + msg);
    process.exitCode = 1;
  } else {
    console.log("ok " + msg);
  }
}

(async () => {
  const access = JSON.stringify({ key: "ACCESS-KEY", product: "access", okAt: "2026-01-01T00:00:00.000Z", checkedAt: "2026-01-01T00:00:00.000Z" });
  const ownShared = JSON.stringify({ key: "OWN-SHARED", product: "own", okAt: "2026-01-01T00:00:00.000Z", checkedAt: "2026-01-01T00:00:00.000Z" });
  const boat = JSON.stringify({ key: "BOAT-KEY", product: "sub", okAt: "2026-01-01T00:00:00.000Z", checkedAt: "2026-01-01T00:00:00.000Z" });
  const people = JSON.stringify([{ id: "1", name: "Maya" }]);

  const cz = await run("conceptionzodiac", true, {
    carrierPressLicense: access,
    "unlocked:conceptionzodiac": "1",
    "unlocked:conceptionzodiac:access": "1",
    "unlocked:cancelled": "1",
    boatreadyLicense: boat,
    people,
  });
  assert(cz.calls.some((c) => c.url === "/__gate/forget" && c.body === JSON.stringify({ slug: "conceptionzodiac" })),
    "Conception Zodiac forget posts its own slug");
  assert(cz.store.carrierPressLicense === access, "Access key survives Conception Zodiac forget");
  assert(cz.store["unlocked:cancelled"] === "1", "another app unlock entry survives");
  assert(cz.store.boatreadyLicense === boat, "another app saved key survives");
  assert(!("unlocked:conceptionzodiac" in cz.store), "Conception Zodiac unlock entry is removed");
  assert(!("unlocked:conceptionzodiac:access" in cz.store), "Conception Zodiac access unlock entry is removed");
  assert(cz.store.people === people, "saved people survive");
  assert(cz.note === "Conception Zodiac's own key is gone from this browser. Keys for other Carrier Press apps were left alone.", "Conception Zodiac success message matches the narrower forget");

  const own = await run("conceptionzodiac", true, {
    carrierPressLicense: ownShared,
    "unlocked:conceptionzodiac": "1",
    people,
  });
  assert(own.store.carrierPressLicense === ownShared, "shared record with product own stays, because the page cannot tell which app owns it");

  const cancelled = await run("cancelled", false, {
    carrierPressLicense: access,
    "unlocked:cancelled": "1",
    "unlocked:cancelled:access": "1",
    people,
  });
  assert(!("carrierPressLicense" in cancelled.store), "Canceled forget still removes the shared record");
  assert(!("unlocked:cancelled" in cancelled.store), "Canceled forget still removes its unlock entry");
  assert(cancelled.store.people === people, "Canceled forget still leaves saved people");
  assert(cancelled.note === "Your key is gone from this browser.", "Canceled success message is unchanged");

  if (process.exitCode) process.exit(process.exitCode);
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
