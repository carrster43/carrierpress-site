/* Consent banner and retailer_click. The tag in the head already set Consent
   Mode. This file does not change any link. */
(function () {
  var KEY = "cp-consent";

  function read() {
    try { return localStorage.getItem(KEY); } catch (e) { return null; }
  }
  function save(v) {
    try { localStorage.setItem(KEY, v); } catch (e) {}
  }
  function apply(v) {
    if (typeof window.gtag !== "function") return;
    window.gtag("consent", "update", {
      ad_storage: v,
      analytics_storage: v,
      ad_user_data: v,
      ad_personalization: v
    });
  }
  function under(host, root) {
    return host === root || host.slice(-(root.length + 1)) === "." + root;
  }
  function retailerOf(href) {
    var u;
    try { u = new URL(href, location.href); } catch (e) { return ""; }
    if (u.protocol !== "http:" && u.protocol !== "https:") return "";
    var host = u.hostname.replace(/^www\./, "");
    var path = u.pathname;
    if (under(host, "amazon.com") || /^amazon\.(co\.)?[a-z]{2}$/.test(host) || /^amazon\.com\.[a-z]{2}$/.test(host)) return "amazon";
    if (under(host, "gumroad.com")) return "gumroad";
    if (under(host, "carrierlabs.org")) return "cast";
    if (host === "carrierpress.com" && path.indexOf("/cast") === 0) return "cast";
    if (host === "books.apple.com" || host === "itunes.apple.com") return "apple_books";
    if (under(host, "kobo.com")) return "kobo";
    if (under(host, "barnesandnoble.com")) return "barnes_noble";
    if (host === "play.google.com") return "google_play";
    if (host && host !== "carrierpress.com") return "other";
    return "";
  }
  function pageSlug() {
    var parts = location.pathname.split("/").filter(Boolean);
    if (!parts.length) return "home";
    if (parts[0] === "books" && parts[1]) return parts[1];
    return parts[parts.length - 1].replace(/\.html$/, "");
  }

  document.addEventListener("click", function (e) {
    var a = e.target && e.target.closest ? e.target.closest("a[href]") : null;
    if (!a) return;
    var retailer = retailerOf(a.href);
    if (!retailer || typeof window.gtag !== "function") return;
    window.gtag("event", "retailer_click", {
      retailer: retailer,
      book: pageSlug(),
      link_url: String(a.href).slice(0, 500),
      transport_type: "beacon"
    });
  }, true);

  function banner() {
    if (read() === "granted" || read() === "denied") return;
    if (document.getElementById("cp-consent")) return;
    var box = document.createElement("div");
    box.id = "cp-consent";
    box.setAttribute("role", "region");
    box.setAttribute("aria-label", "Analytics choice");
    box.innerHTML = "<p id=\"cp-consent-t\">This site counts visits with Google Analytics. Accept keeps that on. Reject turns it off. The choice is saved in this browser.</p>"
      + "<button type=\"button\" data-v=\"granted\">Accept</button>"
      + "<button type=\"button\" data-v=\"denied\">Reject</button>";
    var css = document.createElement("style");
    css.textContent = "#cp-consent{position:fixed;z-index:40;left:12px;right:12px;bottom:12px;max-width:36rem;margin:0 auto;background:#151a33;color:#f4f0e6;border-radius:8px;padding:14px 16px;font:15px/1.45 system-ui,sans-serif;box-shadow:0 8px 28px rgba(0,0,0,.28)}"
      + "#cp-consent p{margin:0 0 10px}"
      + "#cp-consent button{font:600 14px/1 system-ui,sans-serif;margin:0 8px 0 0;padding:8px 14px;border-radius:6px;border:1px solid #e8c84a;cursor:pointer}"
      + "#cp-consent button[data-v=granted]{background:#e8c84a;color:#151a33}"
      + "#cp-consent button[data-v=denied]{background:transparent;color:#f4f0e6}"
      + "#cp-consent button:focus-visible{outline:2px solid #fff;outline-offset:2px}";
    document.head.appendChild(css);
    box.addEventListener("click", function (e) {
      var b = e.target.closest ? e.target.closest("button") : null;
      if (!b) return;
      var v = b.getAttribute("data-v");
      if (v !== "granted" && v !== "denied") return;
      save(v);
      apply(v);
      box.remove();
    });
    document.body.appendChild(box);
  }

  if (document.body) banner();
  else document.addEventListener("DOMContentLoaded", banner);
})();
