"""Publish journal drafts on their date.

A post in posts/ with `draft: true` and a `date:` is a scheduled post: it was
written ahead (by a session or by the carrier-ops writer) and waits, unrendered,
until its day. This flips `draft: true` to `draft: false` for every draft dated
today or up to GRACE_DAYS before, so the next build renders it.

    python3 publish_due_drafts.py            # flip what is due, print the slugs
    python3 publish_due_drafts.py --dry-run  # print only

Run by .github/workflows/journal-publish.yml every morning (6 AM Central).

Two guards, and both STOP rather than publish:
  - A draft older than GRACE_DAYS is treated as abandoned, not late. It is
    reported and left alone, so an old half-written draft never goes live by
    surprise. Re-date it to publish it.
  - The house rules below. A due draft that breaks one is reported and left as
    a draft. The workflow turns any report into a failed run, which emails the
    repo owner.

"Today" is Central time (the author's), not UTC.
"""
import datetime, glob, re, sys
from zoneinfo import ZoneInfo
from _md import front_matter

GRACE_DAYS = 3

# The site's standing copy rules, checked mechanically. A match blocks
# publishing; it never edits the post.
RULES = [
    (re.compile("[—–]"), "em or en dash"),
    (re.compile(r"gutenberg", re.I), "names the public-domain source"),
    (re.compile(r"audio ?book", re.I), "says audiobook (Virtual Voice one-way door)"),
    (re.compile(r"best[- ]?sell", re.I), "best seller claim"),
    (re.compile(r"\$\s?\d"), "a price (the site shows no prices)"),
]


def main(dry):
    today = datetime.datetime.now(ZoneInfo("America/Chicago")).date()
    published, problems = [], []
    for path in sorted(glob.glob("posts/*.md")):
        text = open(path, encoding="utf-8").read()
        meta, body = front_matter(text)
        if str(meta.get("draft", "")).lower() != "true":
            continue
        try:
            when = datetime.date.fromisoformat(meta.get("date", ""))
        except ValueError:
            problems.append(f"{path}: draft has no valid date")
            continue
        if when > today:
            continue
        if (today - when).days > GRACE_DAYS:
            problems.append(f"{path}: draft dated {when} is more than {GRACE_DAYS} days old; "
                            "left as a draft (re-date it to publish)")
            continue
        broken = [label for rx, label in RULES
                  if rx.search(body) or rx.search(meta.get("title", "")) or rx.search(meta.get("summary", ""))]
        if broken:
            problems.append(f"{path}: not published, breaks house rules: {', '.join(broken)}")
            continue
        new = re.sub(r"(?m)^draft:\s*true\s*$", "draft: false", text, count=1)
        if new == text:
            problems.append(f"{path}: could not find the 'draft: true' line to flip")
            continue
        if not dry:
            open(path, "w", encoding="utf-8").write(new)
        published.append(meta.get("slug") or path)

    for s in published:
        print(f"PUBLISHED {s}")
    for p in problems:
        print(f"PROBLEM {p}")
    if not published and not problems:
        print("Nothing due today.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main("--dry-run" in sys.argv))
