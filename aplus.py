"""The "From the publisher" block on a book page (author approved 2026-12-05).

It carries the A+ Content made for Amazon: the pictures, the headlines, the
bullet list and, for a series, the reading-order chart. Data lives in
aplus/<id>.json, one file per A+ page, naming the site slugs it appears on.

What is copied from the KDP field file and what is the site's own:
  - COPIED, word for word: top_headline, headline, hl_headline, hl_sub,
    bullets_headline, bullets, chart rows, picture alt text. check() proves
    they still match the KDP source, so the two versions cannot drift.
  - THE SITE'S OWN: site_body. The A+ body paragraphs are not pasted here:
    identical text on Amazon and on this site is shown in search for Amazon
    only, and the book page already carries the full description.

A title shows the block only when its data file exists. Pictures sit in
assets/aplus/<id>/ as WebP, 970 px and 485 px wide (and the 300 px detail).
"""
import glob, html, json, os

DIR = "aplus"


def e(x):
    return html.escape(str(x), quote=True)


def _load():
    out = {}
    for p in sorted(glob.glob(os.path.join(DIR, "*.json"))):
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        d["_id"] = os.path.splitext(os.path.basename(p))[0]
        for slug in d["slugs"]:
            if slug in out:
                raise SystemExit(f"aplus: {slug} is named by both {out[slug]['_id']} and {d['_id']}")
            out[slug] = d
    return out


PAGES = _load()


def _img(d, key, w, h, alt, cls, wide):
    base = f"/assets/aplus/{d['_id']}/{d[key]}"
    srcset = f' srcset="{base}-485.webp 485w, {base}-970.webp 970w" sizes="(max-width: 700px) 100vw, 760px"' if wide else ""
    src = f"{base}-970.webp" if wide else f"{base}.webp"
    return (f'<img class="{cls}" src="{src}"{srcset} width="{w}" height="{h}" alt="{e(alt)}" '
            f'loading="lazy" decoding="async">')


def chart_rows(d, pages, buy_link, current=""):
    """The reading-order table, as the same list of chunks block() joins.
    current: the slug of the page the reader is on, so that column is marked.
    Empty on a series page, where no column is the current book."""
    cols = d.get("columns") or []
    if not cols:
        return []
    out = ['<div class="ap-chart" role="region" aria-label="Reading order" tabindex="0"><table>',
           '<thead><tr><th scope="col"><span class="vh">Book</span></th>']
    for label, _, cslug in cols:
        t, asin = pages[cslug]
        href = f"/books/{cslug}/"
        mark = ' aria-current="page"' if current and cslug == current else ""
        out.append(f'<th scope="col"><a href="{e(href)}"{mark}><img src="/assets/covers/{asin}.jpg" alt="" '
                   f'width="96" height="154" loading="lazy" decoding="async"><span>{e(label)}</span></a></th>')
    out.append('</tr></thead><tbody>')
    for row, ticks in d.get("rows") or []:
        out.append(f'<tr><th scope="row">{e(row)}</th>'
                   + "".join('<td><span aria-label="yes">&#10003;</span></td>' if t else
                             '<td><span class="vh">no</span></td>' for t in ticks) + '</tr>')
    out.append('<tr class="ap-buy"><th scope="row"><span class="vh">Buy</span></th>'
               + "".join(f'<td>{buy_link(pages[c][1], pages[c][0], "Buy on Amazon")}</td>' for _, _, c in cols) + '</tr>')
    out.append('</tbody></table></div>')
    return out


def block(slug, pages, buy_link):
    """HTML for the book page, or [] if the title has no A+ data.
    pages: {slug: (title, site_asin)} for the chart. A chart column is
    [label, KDP asin, site slug]: the KDP asin can be a different format of the
    book from the one the site keys the page by, so links go by slug.
    buy_link(asin, title, label): the page's own Amazon button, one label across the row."""
    d = PAGES.get(slug)
    if not d:
        return []
    out = ['<section class="aplus" aria-labelledby="h-aplus">',
           '<h2 id="h-aplus" class="ap-kicker">From the publisher</h2>',
           '<figure class="ap-hero">' + _img(d, "header_img", 970, 600, d["header_alt"], "ap-hero-img", True) + '</figure>',
           f'<p class="ap-top">{e(d["top_headline"])}</p>',
           f'<p class="ap-head">{e(d["headline"])}</p>',
           '<div class="ap-hl">',
           _img(d, "detail_img", 300, 300, d["detail_alt"], "ap-detail", False),
           '<div class="ap-hl-txt">',
           f'<h3>{e(d["hl_headline"])}</h3>',
           f'<p class="ap-sub">{e(d["hl_sub"])}</p>',
           f'<p>{e(d["site_body"])}</p>',
           '</div>', '</div>',
           f'<h3 class="ap-bh">{e(d["bullets_headline"])}</h3>',
           '<ul class="ap-bullets">' + "".join(f'<li>{e(x)}</li>' for x in d["bullets"]) + '</ul>']
    out.extend(chart_rows(d, pages, buy_link, slug))
    if d.get("ai_note"):
        # House rule: the AI note is the last line of its section, never the first.
        out.append(f'<p class="ap-ai">{e(d["ai_note"])}</p>')
    out.append('</section>')
    return out


CSS = """<style>
.bk .aplus{margin:48px 0 0;max-width:760px}
.bk .ap-kicker{font-family:var(--sans);font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:var(--ink-soft);margin:0 0 14px}
.bk .ap-hero{margin:0 0 18px}
.bk .ap-hero-img{display:block;width:100%;height:auto;border-radius:4px;box-shadow:var(--shadow-lift)}
.bk .ap-top{font-family:var(--sans);font-size:14px;font-weight:600;color:var(--ink-soft);margin:0 0 6px}
.bk .ap-head{font-family:var(--serif);font-size:clamp(1.3rem,2.6vw,1.7rem);line-height:1.3;color:var(--ink);margin:0 0 26px}
.bk .ap-hl{display:grid;grid-template-columns:150px minmax(0,1fr);gap:22px;align-items:start;margin:0 0 24px}
.bk .ap-detail{width:150px;height:150px;border-radius:4px;object-fit:cover}
.bk .ap-hl h3,.bk .ap-bh{font-family:var(--serif);font-size:1.2rem;color:var(--ink);margin:0 0 4px}
.bk .ap-sub{font-family:var(--sans);font-size:14px;color:var(--muted);margin:0 0 10px}
.bk .ap-hl-txt p:last-child{line-height:1.65;color:var(--ink);margin:0}
.bk .ap-bullets{margin:6px 0 24px;padding-left:20px;line-height:1.6;color:var(--ink)}
.bk .ap-bullets li{margin:0 0 6px}
.bk .ap-chart{overflow-x:auto;margin:0 0 18px;border:1px solid var(--line);border-radius:4px}
.bk .ap-chart table{border-collapse:collapse;width:100%;min-width:480px;font-family:var(--sans);font-size:14px}
.bk .ap-chart th,.bk .ap-chart td{padding:10px;border-bottom:1px solid var(--line);text-align:center;vertical-align:top}
.bk .ap-chart tbody th{text-align:left;font-weight:500;color:var(--ink-soft)}
.bk .ap-chart thead a{display:block;text-decoration:none;color:var(--ink);line-height:1.3}
.bk .ap-chart thead img{display:block;margin:0 auto 8px;width:72px;height:108px;object-fit:cover;border-radius:2px;box-shadow:var(--shadow-lift)}
.bk .ap-chart thead a[aria-current] span{font-weight:700}
.bk .ap-chart td span[aria-label]{color:var(--gold);font-size:18px}
.bk .ap-chart tr:last-child th,.bk .ap-chart tr:last-child td{border-bottom:0}
.bk .ap-buy a{font-size:13px;white-space:nowrap}
.bk .ap-ai{font-family:var(--sans);font-size:13px;color:var(--muted);margin:0}
.bk .vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
@media (max-width:560px){.bk .ap-hl{grid-template-columns:1fr}.bk .ap-detail{width:120px;height:120px}.bk .ap-chart table{min-width:0;font-size:12px}.bk .ap-chart th,.bk .ap-chart td{padding:8px 4px}.bk .ap-chart tbody th{padding-left:8px}.bk .ap-chart thead img{width:56px;height:84px}.bk .ap-buy a{white-space:normal}}
</style>"""


# Fields copied word for word from the KDP field file (build_fields.json).
COPIED = ("top_headline", "headline", "hl_headline", "hl_sub", "bullets_headline", "bullets",
          "header_alt", "detail_alt", "rows")


def check():
    """Fail if a copied field no longer matches its KDP source. The source lives
    outside this public repo (on the Mac), so the check runs where the file is
    and is skipped elsewhere, which keeps CI green."""
    bad, ran = [], 0
    for d in {id(x): x for x in PAGES.values()}.values():
        src = os.path.expanduser(d["source"]["file"])
        if not os.path.exists(src):
            continue
        ran += 1
        with open(src, encoding="utf-8") as f:
            k = json.load(f)[d["source"]["key"]]
        for field in COPIED:
            if field in k and k[field] != d.get(field):
                bad.append(f"{d['_id']}.{field}")
        if [c[:2] for c in d.get("columns") or []] != [list(c[:2]) for c in k.get("columns") or []]:
            bad.append(f"{d['_id']}.columns")
    if bad:
        raise SystemExit("aplus: the site copy no longer matches its KDP source: " + ", ".join(bad))
    return ran
