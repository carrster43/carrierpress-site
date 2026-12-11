/* Carrier Press analytics. Nothing loads until the visitor allows it.
   The measurement id is public, the same way a page's own address is.
   retailer_click fires for Amazon, Gumroad, and Cast. The link itself is not changed. */
(function () {
  var ID = "G-7NC9NMW1P3";
  var KEY = "cp-measure";
  var queue = [];
  var loaded = false;

  function choice() {
    try { return localStorage.getItem(KEY); } catch (e) { return null; }
  }
  function save(v) {
    try { localStorage.setItem(KEY, v); } catch (e) {}
  }
  function gtag() { window.dataLayer.push(arguments); }

  function load() {
    if (loaded) return;
    loaded = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = gtag;
    gtag("js", new Date());
    gtag("config", ID, { anonymize_ip: true });
    var s = document.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + ID;
    document.head.appendChild(s);
    queue.forEach(function (item) { send(item[0], item[1]); });
    queue = [];
  }

  function send(retailer, href) {
    if (!loaded || !window.gtag) return;
    window.gtag("event", "retailer_click", {
      retailer: retailer,
      link_url: String(href).slice(0, 500),
      page_path: location.pathname
    });
  }

  function retailerOf(href) {
    var u;
    try { u = new URL(href, location.href); } catch (e) { return ""; }
    var host = u.hostname.replace(/^www\./, "");
    function under(root) {
      return host === root || host.slice(-(root.length + 1)) === "." + root;
    }
    if (under("amazon.com")) return "amazon";
    if (under("gumroad.com")) return "gumroad";
    if (under("carrierlabs.org")) return "cast";
    if (u.pathname.indexOf("/cast/app") === 0) return "cast";
    return "";
  }

  document.addEventListener("click", function (e) {
    var a = e.target && e.target.closest ? e.target.closest("a[href]") : null;
    if (!a) return;
    var retailer = retailerOf(a.href);
    if (!retailer) return;
    if (choice() === "yes" || loaded) send(retailer, a.href);
    else if (choice() !== "no") queue.push([retailer, a.href]);
  }, true);

  function banner() {
    if (document.getElementById("cp-consent")) return;
    var box = document.createElement("div");
    box.id = "cp-consent";
    box.setAttribute("role", "dialog");
    box.setAttribute("aria-label", "Analytics");
    box.innerHTML =
      '<p>Allow a visit count so Carrier Press can see which pages are read. No ads, and nothing loads until you allow it.</p>' +
      '<button type="button" data-v="yes">Allow</button>' +
      '<button type="button" data-v="no">No thanks</button>';
    var css = document.createElement("style");
    css.textContent =
      "#cp-consent{position:fixed;z-index:50;left:12px;right:12px;bottom:12px;max-width:34rem;" +
      "margin:0 auto;background:#151a33;color:#f4f0e6;border-radius:8px;padding:14px 16px;" +
      "font:15px/1.45 system-ui,sans-serif;box-shadow:0 8px 28px rgba(0,0,0,.28)}" +
      "#cp-consent p{margin:0 0 10px}" +
      "#cp-consent button{font:600 14px/1 system-ui,sans-serif;margin:0 8px 0 0;padding:8px 14px;" +
      "border-radius:6px;border:1px solid #e8c84a;cursor:pointer}" +
      "#cp-consent button[data-v=yes]{background:#e8c84a;color:#151a33}" +
      "#cp-consent button[data-v=no]{background:transparent;color:#f4f0e6}";
    document.head.appendChild(css);
    box.addEventListener("click", function (e) {
      var b = e.target.closest ? e.target.closest("button") : null;
      if (!b) return;
      var v = b.getAttribute("data-v");
      save(v);
      box.remove();
      if (v === "yes") load();
      else queue = [];
    });
    document.body.appendChild(box);
  }

  if (choice() === "yes") load();
  else if (choice() !== "no") {
    if (document.body) banner();
    else document.addEventListener("DOMContentLoaded", banner);
  }
})();
