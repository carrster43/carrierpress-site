/* The home page search box (build.py search_html). Two sources:
   1. Our books and apps, from the inline #ss-data JSON the generator writes, so
      the list cannot drift from the catalogue. Focus or click shows every
      product; typing narrows it. Each word typed must start a word in the title,
      the subline or the kind.
   2. Classics, from the static index under /pd/ (author 2026-11-23). It loads
      only once someone types, and only the pieces the typed words need. A
      classic comes back one of two ways:
        - FOR SALE (author 2026-12-07): we have built it as a Reader's Edition
          ebook. It shows its cover, its price and a Buy pill under "Classics
          for sale", and opens its own page, /classics/<slug>/.
        - MADE WHEN YOU BUY (author 2026-12-11): everything else in the index.
          A price and a Buy pill too, with a plain cover; it opens
          /classics/book/?b=<book number>&r=<rank>, where the shopper pays and
          the book is made on the spot. The index holds only books we may sell.
      Which is which comes from /pd/sale-search.json, fetched once, on the
      first classics lookup. If that file cannot be read, every classic is sold
      from /classics/book/, which can sell the ready made ones too. */
(function () {
  var q = document.getElementById("ss-q"), list = document.getElementById("ss-list"),
      status = document.getElementById("ss-status"), dataEl = document.getElementById("ss-data");
  if (!q || !list || !dataEl) return;
  var items;
  try { items = JSON.parse(dataEl.textContent); } catch (err) { return; }
  items.forEach(function (it, i) {
    it.id = "ss-o" + i;
    it.hay = " " + fold(it.t + " " + it.s + " " + it.k + " " + (it.x || ""));
    delete it.x;
  });
  var shown = [], active = -1;

  /* ---------- suggestions (author 2026-11-23, "put suggestions in the search bar") ----------
     Each one is checked to return results (our own books, or classics, or both).
     The empty box rotates them as its hint; focusing it lists the first few. */
  // "True crime" sits in the first five on purpose: it leads to our own American
  // Firsts (catalog.json shelf "search" words), the books we sell today.
  var SUGGEST = ["World War I", "True crime", "Sherlock Holmes", "Ghost stories", "Civil War",
                 "Jane Austen", "Pirates", "Mark Twain", "Ancient Egypt", "Murder mystery"];
  var hintAt = -1;
  setInterval(function () {
    if (document.activeElement === q || q.value) return;
    hintAt = (hintAt + 1) % SUGGEST.length;
    q.placeholder = "Try “" + SUGGEST[hintAt] + "”";
  }, 3200);

  // Lowercase, accents and punctuation off, so "Mabuse," and "mabuse" match.
  // Must agree with fold() in the index builder.
  function fold(s) {
    return s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^a-z0-9]+/g, " ");
  }

  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }
  function match() {
    // Each word typed must start a word somewhere: "king" finds The King in
    // Yellow, not "Making Things".
    var words = fold(q.value).split(" ").filter(Boolean);
    return items.filter(function (it) {
      return words.every(function (w) { return it.hay.indexOf(" " + w) !== -1; });
    });
  }

  /* ---------- classics (public domain index) ---------- */
  // PD_MAX caps the made when you buy list. SALE_MAX is its own, larger cap: a broad word
  // ("ghost") should list the titles a visitor can buy today, most read first,
  // and past the cap a "more" link opens the full list.
  var PD_MAX = 8, SALE_MAX = 20, PD_SHARD = 500, SALE_ALL = "/classics/#readers-editions", PRICE = "$7.99",
    // Every classic also comes as a Cast edition (author 2026-12-11, "Yes, $14.99").
    CAST = "Cast edition $14.99";
  // by: the author, or for a book with none "translated by ..." and the like (a record's fourth part).
  function formats(by, ebook) { return (by ? by + " \u00b7 " : "") + "Ebook " + ebook + " or " + CAST; }
  // Words the index leaves out (the index builder's stop list), plus one letter words, so
  // "World War I" asks only for "world" and "war".
  var STOP = {};
  ("a an and the of in on to for by with from at as or its it is be are was were this " +
   "that these those into over under upon about after before than then de la le du des et en")
    .split(" ").forEach(function (w) { STOP[w] = 1; });
  var wordFiles = {}, recFiles = {}, decoded = {};
  var pd = { query: null, sale: [], saleTotal: 0, items: [], pending: false }, timer = null;
  // { "<rank>": [book number, price, slug, blocked flag, title, author] }, built
  // by classics_sale.py from the same record files this script reads. Fetched
  // once. A failure is not remembered, so the next search tries again, and it
  // resolves to {} so nothing is shown as for sale that might not be.
  var salePromise = null;
  function getSale() {
    if (!salePromise) salePromise = fetch("/pd/sale-search.json").then(function (r) {
      if (!r.ok) throw new Error(r.status);
      return r.json();
    }).catch(function () { salePromise = null; return {}; });
    return salePromise;
  }

  function getJSON(cache, url) {
    if (!cache[url]) cache[url] = fetch(url).then(function (r) {
      if (!r.ok) throw new Error(r.status);
      return r.json();
    }).catch(function (err) { delete cache[url]; throw err; });
    return cache[url];
  }
  // Every rank whose book carries a word starting with `w`, sorted, no repeats.
  function ranksFor(shard, w) {
    if (decoded[w]) return decoded[w];
    var out = [];
    Object.keys(shard).forEach(function (tok) {
      // "devils" also finds "devil": few people type the apostrophe in Devil's.
      if (tok.lastIndexOf(w, 0) !== 0 && !(w.length > 3 && tok + "s" === w)) return;
      var prev = 0, d = shard[tok];
      for (var i = 0; i < d.length; i++) { prev += d[i]; out.push(prev); }
    });
    out.sort(function (a, b) { return a - b; });
    return (decoded[w] = out.filter(function (x, i) { return i === 0 || x !== out[i - 1]; }));
  }
  // Ranks found in every list, smallest (most read) first. ALL of them: a title
  // for sale can sit well below the eight most read matches, and the caller
  // applies the two caps.
  function intersect(lists) {
    lists.sort(function (a, b) { return a.length - b.length; });
    var sets = lists.slice(1).map(function (l) { var s = {}; l.forEach(function (x) { s[x] = 1; }); return s; });
    return lists[0].filter(function (x) { return sets.every(function (s) { return s[x]; }); });
  }
  // Names the index cannot spell: the "I" in World War I is one letter, so it is
  // dropped and "world war" alone also finds The War of the Worlds. The books
  // themselves are filed under the years, so search on those.
  var ALIAS = [[/\b(world war ii|ww ?ii|ww ?2|second world war)\b/g, "world war 1939"],
               [/\b(world war i|ww ?i|ww ?1|first world war|great war)\b/g, "world war 1914"]];
  function pdSearch(text) {
    var f = " " + fold(text).trim() + " ";
    ALIAS.forEach(function (a) { f = f.replace(a[0], a[1]); });
    var words = f.split(" ").filter(function (w) { return w.length >= 2 && !STOP[w]; });
    if (!words.length) return Promise.resolve({ sale: [], saleTotal: 0, items: [] });
    return Promise.all([getSale(), Promise.all(words.map(function (w) {
      return getJSON(wordFiles, "/pd/w/" + w.slice(0, 2) + ".json")
        .then(function (shard) { return ranksFor(shard, w); }, function () { return []; });
    }))]).then(function (got) {
      var onSale = got[0], sale = [], ranks = [], need = {}, ours = {};
      // A book on our own shelf is already in the results above, as ours. Its
      // row in the classics index stays out until the index is next rebuilt.
      (onSale.ours || []).forEach(function (r) { ours[r] = 1; });
      intersect(got[1]).forEach(function (r) {
        if (ours[r]) return;
        if (onSale[r]) sale.push(r);
        else if (ranks.length < PD_MAX) ranks.push(r);
      });
      // A title for sale carries its own title and author, so it needs no
      // record file. Only the made when you buy rows do.
      var saleItems = sale.slice(0, SALE_MAX).map(function (r, i) {
        var s = onSale[r];
        var ebook = "$" + Number(s[1]).toFixed(2);
        return { id: "ss-f" + i, k: "Sale", t: s[4], s: formats(s[5], ebook), p: "From " + ebook,
                 i: "/assets/classics/" + s[0] + ".jpg", u: "/classics/" + s[2] + "/" };
      });
      ranks.forEach(function (r) { need[Math.floor(r / PD_SHARD)] = 1; });
      return Promise.all(Object.keys(need).map(function (n) {
        return getJSON(recFiles, "/pd/r/" + n + ".json").then(function (recs) { return [n, recs]; });
      })).then(function (pairs) {
        var byShard = {};
        pairs.forEach(function (p) { byShard[p[0]] = p[1]; });
        return { sale: saleItems, saleTotal: sale.length, items: ranks.map(function (r, i) {
          var rec = byShard[Math.floor(r / PD_SHARD)][r % PD_SHARD];
          return { id: "ss-p" + i, k: "Classic", t: rec[1], s: formats(rec[2] || rec[3], PRICE), p: "From " + PRICE,
                   u: "/classics/book/?b=" + rec[0] + "&r=" + r };
        }) };
      }, function () {
        // The record files are unreachable but the sale list is not: still
        // show what can be bought.
        return { sale: saleItems, saleTotal: sale.length, items: [] };
      });
    });
  }
  function pdClear() { pd.sale = []; pd.saleTotal = 0; pd.items = []; }
  function queuePd() {
    var text = q.value.trim();
    if (text === pd.query) return;
    clearTimeout(timer);
    pd.query = text; pdClear();
    if (fold(text).replace(/ /g, "").length < 3) { pd.pending = false; return; }
    pd.pending = true;
    timer = setTimeout(function () {
      pdSearch(text).then(function (found) {
        if (q.value.trim() !== text) return;              // the visitor kept typing
        pd.sale = found.sale; pd.saleTotal = found.saleTotal; pd.items = found.items;
        pd.pending = false; render(true);
      }, function () {
        if (q.value.trim() !== text) return;
        pdClear(); pd.pending = false; render(true);      // index unreachable: our own results stand alone
      });
    }, 180);
  }

  /* ---------- autofill ----------
     Typing at the end of the box completes it in place, selected, like a browser
     address bar: keep typing to replace it, Backspace to drop it, Tab or the right
     arrow to take it. A suggestion or one of our titles that starts with what was
     typed wins; otherwise the last word completes to the commonest word in the
     classics index that starts with it. */
  function completion(typed) {
    var low = typed.toLowerCase();
    if (low.replace(/\s/g, "").length < 2) return Promise.resolve(null);
    var phrase = SUGGEST.concat(items.map(function (it) { return it.t; })).filter(function (p) {
      return p.length > typed.length && p.toLowerCase().lastIndexOf(low, 0) === 0;
    })[0];
    if (phrase) return Promise.resolve(phrase);
    if (!/[a-z0-9]$/i.test(typed)) return Promise.resolve(null);
    var words = fold(typed).trim().split(" "), w = words[words.length - 1];
    if (w.length < 2) return Promise.resolve(null);
    return getJSON(wordFiles, "/pd/w/" + w.slice(0, 2) + ".json").then(function (shard) {
      // A word the index already holds is finished ("carol"): never stretch it
      // into a commoner word ("carolina") and search for something not typed.
      if (shard[w]) return null;
      var best = null, most = 20;                    // ignore words fewer than 20 books carry
      Object.keys(shard).forEach(function (tok) {
        if (tok.length > w.length && tok.lastIndexOf(w, 0) === 0 && shard[tok].length > most) {
          best = tok; most = shard[tok].length;
        }
      });
      return best ? typed + best.slice(w.length) : null;
    }, function () { return null; });
  }
  function autofill(ev) {
    if (!ev || ev.inputType !== "insertText") return;   // never on delete or paste
    var typed = q.value;
    if (q.selectionStart !== typed.length) return;
    completion(typed).then(function (full) {
      if (!full || q.value !== typed || q.selectionStart !== typed.length) return;
      // A title or suggestion shows in its own casing ("The King in Yellow");
      // a single word completion is built on what was typed, so it keeps theirs.
      q.value = full;
      q.setSelectionRange(typed.length, q.value.length);
      render();
    });
  }

  // "Hardcover $23.99" -> the format small, then the amount; "$7.99" as it is.
  // Two parts so a phone can stack them and leave the title its width.
  function price(p) {
    var cut = p.lastIndexOf(" ");
    return cut < 0 ? esc(p) : "<small>" + esc(p.slice(0, cut)) + "</small> " + esc(p.slice(cut + 1));
  }
  function option(it) {
    if (it.fill) {
      return '<li class="ss-opt ss-sug" role="option" id="' + it.id + '" aria-selected="false">' +
        '<a href="/?q=' + encodeURIComponent(it.fill) + '" tabindex="-1">' +
        '<svg class="ss-sugico" viewBox="0 0 24 24" width="16" height="16" aria-hidden="true">' +
        '<circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2"/>' +
        '<path d="M15.5 15.5 21 21" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>' +
        '<span class="ss-txt"><strong>' + esc(it.fill) + "</strong></span></a></li>";
    }
    var img = it.k === "Classic" ? '<span class="ss-pdcover" aria-hidden="true"></span>'
      : it.i ? '<img src="' + esc(it.i) + '" alt="" loading="lazy" decoding="async" class="' +
          (it.k === "App" ? "ss-app" : "ss-cover") + '">' : '<span class="ss-noimg"></span>';
    // A price shows on classics only: ours from the catalogue (it.p, written by
    // build.py), and any Reader's Edition, which also gets the Buy pill.
    var sale = it.k === "Sale" || it.k === "Classic";
    return '<li class="ss-opt' + (sale ? " ss-sale" : "") + '" role="option" id="' + it.id +
      '" aria-selected="false">' +
      '<a href="' + esc(it.u) + '" tabindex="-1">' + img +
      '<span class="ss-txt"><strong>' + esc(it.t) + "</strong>" +
      (it.s ? "<small>" + esc(it.s) + "</small>" : "") + "</span>" +
      (it.p ? '<span class="ss-price">' + price(it.p) + "</span>" : "") +
      (sale ? '<span class="ss-buy">Buy</span>' : "") + "</a></li>";
  }
  function render(fromPd) {
    if (!fromPd) queuePd();
    var local = match();
    // An empty box leads with a few suggested searches, then every product.
    var sugs = q.value.trim() ? [] : SUGGEST.slice(0, 5).map(function (s, i) {
      return { id: "ss-s" + i, fill: s, k: "Try" };
    });
    shown = sugs.concat(local, pd.sale, pd.items);
    var keep = fromPd && active >= 0 ? active : -1;
    active = -1;
    q.removeAttribute("aria-activedescendant");
    var html = "", last = null;
    if (sugs.length) {
      html += '<li class="ss-group" role="presentation">Try a search</li>';
      sugs.forEach(function (it) { html += option(it); });
    }
    local.forEach(function (it) {
      if (it.k !== last) {
        html += '<li class="ss-group" role="presentation">' + esc(it.k === "App" ? "Apps" : it.k) + "</li>";
        last = it.k;
      }
      html += option(it);
    });
    if (pd.sale.length) {
      html += '<li class="ss-group" role="presentation">Classics for sale</li>';
      pd.sale.forEach(function (it) { html += option(it); });
      html += pd.saleTotal > pd.sale.length
        ? '<li class="ss-more" role="presentation"><a href="' + SALE_ALL + '" tabindex="-1">' +
            (pd.saleTotal - pd.sale.length) + " more for sale. See every Reader's Edition</a></li>"
        : '<li class="ss-note" role="presentation">Reader\'s Editions: the complete text with a new ' +
            "introduction. Ebook, in your inbox at once.</li>";
    }
    if (pd.items.length) {
      html += '<li class="ss-group" role="presentation">' + (pd.sale.length ? "More classics" : "Classics for sale") + "</li>";
      pd.items.forEach(function (it) { html += option(it); });
      html += '<li class="ss-note" role="presentation">The complete text with a new introduction. ' +
        "Buy it, and we make your ebook on the spot.</li>";
    } else if (pd.pending) {
      html += '<li class="ss-note" role="presentation">Searching every classic…</li>';
    }
    if (!shown.length && !pd.pending) html = '<li class="ss-empty" role="presentation">No match. Try a shorter word, or browse every shelf below.</li>';
    list.innerHTML = html;
    var n = local.length, f = pd.saleTotal + pd.items.length;
    status.textContent = (n || f)
      ? [n ? n + (n === 1 ? " product" : " products") : "", f ? f + (f === 1 ? " classic" : " classics") + " for sale" : ""]
          .filter(Boolean).join(", ")
      : pd.pending ? "" : "No matches";
    open();
    if (keep >= 0) setActive(keep);
  }
  function open() { list.hidden = false; q.setAttribute("aria-expanded", "true"); }
  function close() {
    list.hidden = true; q.setAttribute("aria-expanded", "false");
    q.removeAttribute("aria-activedescendant"); active = -1;
  }
  function setActive(n) {
    var opts = list.querySelectorAll(".ss-opt");
    if (!opts.length) return;
    if (active >= 0 && opts[active]) opts[active].setAttribute("aria-selected", "false");
    active = (n + opts.length) % opts.length;
    var el = opts[active];
    el.setAttribute("aria-selected", "true");
    q.setAttribute("aria-activedescendant", el.id);
    el.scrollIntoView({ block: "nearest" });
  }
  function fill(text) { q.value = text; q.focus(); q.setSelectionRange(text.length, text.length); render(); }
  function go(n) {
    var it = shown[n];
    if (!it) return;
    if (it.fill) fill(it.fill); else location.href = it.u;
  }

  q.addEventListener("focus", function () { render(); });
  q.addEventListener("click", function () { if (list.hidden) render(); });
  q.addEventListener("input", function (ev) { render(); autofill(ev); });
  q.addEventListener("keydown", function (ev) {
    var filled = q.selectionEnd > q.selectionStart && q.selectionEnd === q.value.length;
    if (ev.key === "Tab" && filled && !ev.shiftKey) {   // take the autofill
      ev.preventDefault(); q.setSelectionRange(q.value.length, q.value.length);
    }
    else if (ev.key === "ArrowDown") { ev.preventDefault(); if (list.hidden) render(); setActive(active + 1); }
    else if (ev.key === "ArrowUp") { ev.preventDefault(); if (list.hidden) render(); setActive(active - 1); }
    else if (ev.key === "Escape") { if (!list.hidden) { ev.preventDefault(); close(); } else { q.value = ""; } }
    else if (ev.key === "Enter") {
      if (active >= 0) { ev.preventDefault(); go(active); }
      else if (shown.length && q.value.trim()) { ev.preventDefault(); go(0); }
    }
  });
  list.addEventListener("mousedown", function (ev) { ev.preventDefault(); }); // keep focus while clicking
  list.addEventListener("click", function (ev) {      // a suggestion fills the box, it does not navigate
    var li = ev.target.closest && ev.target.closest(".ss-sug");
    if (!li) return;
    ev.preventDefault();
    var it = shown.filter(function (s) { return s.id === li.id; })[0];
    if (it) fill(it.fill);
  });
  // /?q=... (a suggestion link opened in a new tab, or a shared search) prefills the box.
  var pre = new URLSearchParams(location.search).get("q");
  if (pre) { q.value = pre.slice(0, 80); }
  document.addEventListener("click", function (ev) {
    if (!ev.target.closest || !ev.target.closest(".ss-form")) close();
  });
  q.addEventListener("blur", function () { setTimeout(function () {
    if (document.activeElement !== q) close();
  }, 120); });
})();
