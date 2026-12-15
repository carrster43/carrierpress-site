/* Buying a classic (author 2026-12-11): pay first, and the book is made on the
   spot. Three places use this file:
     /classics/book/?b=<book number>&r=<rank>   the page for any classic in search
     /classics/your-book/?b=&o=                 a buyer's own page: watch it being made, download it
     /classics/<slug>/                          the Buy button on a title already made
   The gate (a Cloudflare Worker, not in this repo) answers /__gate/classics/:
     offer   can this visitor buy this book     buy    country check, then checkout
     order   how one order stands
   An order has a secret, made here before paying and carried through checkout.
   Only someone holding it can see that order, so the buyer's page loads no
   analytics and never puts the secret anywhere but the gate. */
(function () {
  var KEY = "cp-classics";
  function shelf() { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } }
  function keep(s) { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) {} }
  function lib(n) { return "lib_" + ("000000" + n).slice(-6); }
  function secret() {
    var a = new Uint8Array(18);
    crypto.getRandomValues(a);
    return btoa(String.fromCharCode.apply(null, a)).replace(/\+/g, "-").replace(/\//g, "_");
  }
  /* One open order per book: pressing Buy twice must not lose the first. */
  function orderFor(n, f) {
    var s = shelf(), o = s[n];
    f = f || "ebook";
    if (!o || o.done || (o.f || "ebook") !== f) o = { o: secret(), f: f };
    o.t = Date.now();
    s[n] = o; keep(s);
    return o.o;
  }
  function done(n) { var s = shelf(); if (s[n]) { s[n].done = 1; keep(s); } }
  function gate(path) { return fetch("/__gate/classics/" + path, { cache: "no-store" }).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }); }
  /* f "cast": the Cast edition (author 2026-12-11, $14.99), its own Gumroad product.
     f "pb" / "hc": a paperback or hardcover printed and posted in the US (author 2026-12-11),
     priced by the book's thickness; the gate picks the product. */
  var FORMATS = { cast: 1, pb: 1, hc: 1 };
  var KIND = { pb: "paperback", hc: "hardcover" };
  function buyUrl(n, o, f) { return "/__gate/classics/buy?book=" + lib(n) + "&o=" + o + (FORMATS[f] ? "&f=" + f : ""); }
  function money(c) { return "$" + (c / 100).toFixed(2); }
  /* A long book is printed as a set of volumes (author 2026-12-12), sent together in one parcel. */
  var COUNT = ["", "", "two", "three", "four", "five", "six"];
  function setWords(p) {
    var n = p.vols || 1;
    if (n < 2) return { label: "", size: "about " + p.pages + " pages" };
    var w = COUNT[n] || String(n);
    return { label: " set (" + w + " volumes)", size: "the complete book in " + w + " volumes, about " + p.pages + " pages in all" };
  }
  function yours(n, o) { return "/classics/your-book/?b=" + n + "&o=" + o; }
  function $(id) { return document.getElementById(id); }
  function show(id, on) { var e = $(id); if (e) e.hidden = !on; }
  function text(id, t) { var e = $(id); if (e) e.textContent = t; }
  // "24", "lib_000024" or "000024" -> 24
  function number(v) { var m = /^(?:lib_)?0*(\d{1,6})$/.exec(v || ""); return m ? parseInt(m[1], 10) : 0; }

  /* A Buy button. On a computer the checkout opens in its own tab and this one
     goes to the buyer's page. On a phone, and inside the browsers social apps
     carry, two tabs are one too many: the checkout opens here, and the buyer
     comes back by the link on the receipt or in the email. */
  function arm(a, n, f) {
    a.addEventListener("click", function (ev) {
      var o = orderFor(n, f);
      a.href = buyUrl(n, o, f);
      if (ev.metaKey || ev.ctrlKey || ev.shiftKey) return;
      var desk = window.matchMedia && matchMedia("(hover: hover) and (pointer: fine)").matches;
      if (!desk) { a.removeAttribute("target"); return; }
      a.target = "_blank"; a.rel = "noopener nofollow";
      setTimeout(function () { location.href = yours(n, o); }, 400);
    });
  }

  /* ---------- a title already made: /classics/<slug>/ ---------- */
  [].forEach.call(document.querySelectorAll('a.go[href^="/__gate/classics/buy?book="]'), function (a) {
    var n = number(new URL(a.href, location.href).searchParams.get("book"));
    if (!n) return;
    arm(a, n);
    // The Cast edition and the printed copies beside it, only when the gate
    // sells them for this book here (print: US visitors, books within the page tiers).
    gate("offer?book=" + lib(n)).then(function (f) {
      if (!f.ok || !a.parentNode) return;
      var at = a.parentNode.nodeName === "P" ? a.parentNode : a, add = [];
      function para(cls, txt) { var p = document.createElement("p"); if (cls) p.className = cls; if (txt) p.textContent = txt; add.push(p); return p; }
      function button(f2, label) {
        var c = document.createElement("a");
        c.className = "go"; c.rel = "nofollow"; c.href = buyUrl(n, "", f2); c.textContent = label;
        para("").appendChild(c); arm(c, n, f2);
      }
      if (f.cast) {
        button("cast", "Buy the Cast edition, " + money(f.cast));
        para("cp-fine", "Every character has a voice of their own, performed in your browser in Cast. The EPUB comes with it.");
      }
      if (f.print && f.print.pb && f.print.hc) {
        var set = setWords(f.print);
        button("hc", "Buy the hardcover" + set.label + ", " + money(f.print.hc));
        button("pb", "Buy the paperback" + set.label + ", " + money(f.print.pb));
        para("cp-fine", "A copy for your shelf, printed just for you: " + (f.print.size || "6 by 9 inches") + ", " + set.size +
          ", set in EB Garamond on cream paper. Shipping is added at checkout" + (f.print.ship ? ", from " + money(f.print.ship) : "") + ", at the speed you choose. Standard mail arrives in about two to three weeks.");
      }
      var after = at;
      add.forEach(function (node) { after.parentNode.insertBefore(node, after.nextSibling); after = node; });
    }).catch(function () {});
  });

  /* ---------- any classic: /classics/book/ ---------- */
  if ($("cb")) (function () {
    var p = new URLSearchParams(location.search), n = number(p.get("b")), r = parseInt(p.get("r"), 10);
    // credit: for a book with no author, what its translator or the like did.
    function name(t, by, credit) {
      ["cb-title", "cb-cover-title"].forEach(function (i) { text(i, t); });
      text("cb-by", by ? "by " + by : credit || ""); text("cb-cover-by", by);
      $("cb-cover").className = "cb-cover" + (t.length > 34 ? " long" : "");
      document.title = t + ", ebook, $7.99 | Carrier Press";
    }
    function only(id) { ["cb-wait", "cb-yes", "cb-country", "cb-no", "cb-closed"].forEach(function (x) { show(x, x === id); }); show("cb-cast", false); show("cb-print", false); }
    if (!n) { name("Pick a classic first", ""); only("cb-no"); return; }
    // The title from our own index, never from the link, so a crafted link
    // cannot put words on this page. The rank in an old link may have moved.
    var at = r >= 0 ? Math.floor(r / 500) : 0, known = false, title = "", by = "", credit = "";
    // The gate's title and author win, whichever answer lands first. An answer
    // with no author never takes away a name we already have.
    function heard(t, a, c, gates) {
      if (gates) { known = true; title = t; by = a || by; credit = c || credit; }
      else { if (!known) title = t; by = by || a || ""; credit = credit || c || ""; }
      name(title, by, credit);
    }
    (function next(tries) {
      if (!tries.length) return;
      fetch("/pd/r/" + tries[0] + ".json").then(function (x) { return x.ok ? x.json() : []; }).catch(function () { return []; }).then(function (recs) {
        for (var i = 0; i < recs.length; i++) if (recs[i][0] === n) { heard(recs[i][1], recs[i][2], recs[i][3]); return; }
        next(tries.slice(1));
      });
    })([at, at - 1, at + 1].filter(function (x) { return x >= 0; }));
    // The gate tries the book out while this page is read, so one that cannot be
    // made is never sold. Usually a second or two; past twelve we stop waiting.
    var asked = 0;
    (function ask() { gate("offer?book=" + lib(n)).then(function (f) {
      if (f.title) heard(f.title, f.author, f.credit, true);
      if (f.checking && ++asked < 10) { setTimeout(ask, 1200); return; }
      if (!f.ok) { only(f.reason === "country" ? "cb-country" : f.reason === "closed" ? "cb-closed" : "cb-no"); return; }
      var d = (f.price / 100).toFixed(2);
      text("cb-price", "$" + d);
      text("cb-when", f.ready ? "EPUB, DRM free, yours at once" : "EPUB, DRM free, made for you in a minute or two");
      show("cb-order", !f.ready);
      var a = $("cb-buy");
      a.textContent = "Buy the ebook, $" + d;
      a.href = buyUrl(n, "");
      arm(a, n);
      only("cb-yes");
      if (f.cast) {
        var cd = (f.cast / 100).toFixed(2), c = $("cb-cast-buy");
        text("cb-cast-price", "$" + cd);
        c.textContent = "Buy the Cast edition, $" + cd;
        c.href = buyUrl(n, "", "cast");
        arm(c, n, "cast");
        show("cb-cast", true);
      }
      // Paperback and hardcover: only when the gate offers them for this book here.
      if (f.print && f.print.pb && f.print.hc) {
        var set = setWords(f.print);
        ["hc", "pb"].forEach(function (k) {
          var b = $("cb-" + k + "-buy");
          b.textContent = "Buy the " + KIND[k] + set.label + ", " + money(f.print[k]);
          b.href = buyUrl(n, "", k);
          arm(b, n, k);
        });
        text("cb-print-what", "Paperback or hardcover, " + (f.print.size || "6 by 9 inches") + ", " + set.size);
        text("cb-print-ship", "Shipping is added at checkout" + (f.print.ship ? ", from " + money(f.print.ship) : "") + ", at the speed you choose. Standard mail arrives in about two to three weeks.");
        show("cb-print", true);
      }
    }).catch(function () { only("cb-closed"); }); })();
    // Somebody coming back from the checkout, or who bought this before.
    function mine() {
      var o = shelf()[n];
      if (o) gate("order?b=" + lib(n) + "&o=" + o.o).then(function (s) {
        if (/^(making|ready|printing|shipped)$/.test(s.state)) { $("cb-have-link").href = yours(n, o.o); show("cb-have", true); }
      }).catch(function () {});
    }
    mine();
    addEventListener("pageshow", function (ev) { if (ev.persisted) mine(); });
  })();

  /* ---------- a buyer's own page: /classics/your-book/ ---------- */
  if ($("yb")) (function () {
    var p = new URLSearchParams(location.search), n = number(p.get("b")), o = p.get("o");
    if (!/^[\w-]{16,64}$/.test(o || "")) o = null;
    if (!n || !o) {                    // came from the receipt: the newest order on this device
      var s = shelf();
      var k = Object.keys(s).sort(function (a, b) { return (s[b].t || 0) - (s[a].t || 0); })[0];
      if (k && number(k)) { n = number(k); o = s[k].o; }
    } else if (!shelf()[n]) { var mine = shelf(); mine[n] = { o: o, t: Date.now() }; keep(mine); }
    var STATES = ["yb-none", "yb-pay", "yb-make", "yb-print", "yb-ready", "yb-back", "yb-lost"];
    function only(id) { STATES.forEach(function (x) { show(x, x === id); }); }
    if (!n || !o) { only("yb-none"); return; }
    $("yb-again").href = buyUrl(n, o);
    var began = Date.now(), timer = null, misses = 0;
    function head(h, sub) { text("yb-h", h); text("yb-sub", sub || ""); }
    function paint(s) {
      misses = 0;
      var t = s.title || "Your book";
      document.title = (s.state === "ready" ? "Ready: " : "") + t + " | Carrier Press";
      text("yb-book", s.title ? s.title + (s.author ? " by " + s.author : s.credit ? ", " + s.credit : "") : "");
      if (s.state === "none") {
        head("Almost yours", "");
        show("yb-slow", Date.now() - began > 600000);
        only("yb-pay"); return wait(Date.now() - began < 180000 ? 3000 : 10000);
      }
      var kind = KIND[s.format];
      if (s.state === "printing" || s.state === "shipped") {
        var sent = s.state === "shipped", t0 = (s.tracking || [])[0] || {}, url = (t0.urls || [])[0];
        head(sent ? "Your " + kind + " is on its way" : "Your " + kind + " is being printed", "");
        show("yb-print-at", !sent); show("yb-print-sent", sent);
        var tr = $("yb-track"), ok = typeof url === "string" && /^https:\/\//.test(url);
        if (ok) tr.href = url;
        show("yb-track", ok);
        text("yb-track-no", !ok && t0.id ? "Tracking number" + (t0.carrier ? " (" + t0.carrier + ")" : "") + ": " + t0.id : "");
        done(n); only("yb-print"); return sent ? null : wait(30 * 60000);
      }
      if (s.state === "making") {
        head(kind ? "We are getting your " + kind + " ready for the printer" : "We are making your book", "Payment received, thank you. Stay here, or go: we will email you as well.");
        var at = s.stages.indexOf(s.stage);
        if (kind && at < 0) at = s.stages.length;      // the pages are made; now the printer's files
        [].forEach.call($("yb-steps").children, function (li, i) { li.className = i < at ? "ok" : i === at ? "now" : ""; });
        text("yb-clock", s.seconds > 150 ? "This one is taking longer than most. We are still on it." : "");
        only("yb-make"); return wait(2500);
      }
      if (s.state === "ready") {
        $("yb-get").href = s.link;
        var cast = typeof s.cast === "string" && s.cast.indexOf("https://carrierpress.com/cast/app/classic?") === 0;
        if (cast) $("yb-cast-go").href = s.cast;
        show("yb-cast", cast); show("yb-cast-note", cast);
        head(cast ? "Your Cast edition is ready" : "Your book is ready", "");
        var list = $("yb-more-list"), ed = s.editions || [];
        list.textContent = "";
        ed.forEach(function (x) {
          if (!/^https:\/\//.test(x.url)) return;
          var li = document.createElement("li"), a = document.createElement("a"), sp = document.createElement("span");
          a.href = x.url; a.textContent = x.label; sp.textContent = x.price + (x.note ? ". " + x.note : "");
          li.appendChild(a); li.appendChild(sp); list.appendChild(li);
        });
        show("yb-more", list.children.length > 0);
        done(n); only("yb-ready"); return wait(24 * 3600 * 1000);     // a page left open gets a fresh link
      }
      head(s.state === "refunding" ? "Your money is on its way back" : "We have refunded you in full", "");
      ["build", "country", "book", "print", "address"].forEach(function (w) { show("yb-why-" + w, (s.why || "build") === w); });
      done(n); only("yb-back");
      if (s.state === "refunding") wait(10000);
    }
    function ask() {
      clearTimeout(timer);
      gate("order?b=" + lib(n) + "&o=" + o).then(function (s) { if (!s.ok) throw new Error(s.reason); paint(s); })
        .catch(function () { if (++misses > 3) only("yb-lost"); wait(Math.min(30000, 3000 * misses)); });
    }
    function wait(ms) { clearTimeout(timer); timer = setTimeout(ask, Math.min(ms, 2000000000)); }
    document.addEventListener("visibilitychange", function () { if (!document.hidden) ask(); });
    only(""); head("One moment", "");
    ask();
  })();
})();
