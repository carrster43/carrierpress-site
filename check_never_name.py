"""Fail when any file in this repo names the public domain source.

    python3 check_never_name.py            # every tracked file + new untracked ones
    python3 check_never_name.py --quiet    # print only on failure

Run by .github/workflows/test.yml on every push and pull request.

WHY A WHOLE-REPO CHECK. The generators already refuse to WRITE a page that
names the source (make_guides, make_kiy_pages, publish_due_drafts, all through
copy_rules). That covers three generators. It does not cover a hand-edited
page, a JSON shard, a script, an asset's embedded metadata, or a file name.
GitHub Pages serves every tracked file, so each of those is a public page.

WHAT IS READ.
  - Every tracked file, plus untracked files git would add (so a local run
    catches a new file BEFORE its first commit). Ignored files are skipped.
  - The raw bytes, case folded. Binary files are read too: a cover image or a
    PDF can carry the word in its metadata.
  - The members of zip containers (.epub, .zip, .docx), unpacked in memory,
    because their text is compressed and the raw bytes would hide it.
  - Every path, since a file NAME is public too.

WHAT IS NOT READ. Compressed streams inside a PDF, and text drawn into the
pixels of an image. Nothing here can see those; a person has to.

The word itself is never spelled out in this file. It comes from copy_rules,
which assembles it from pieces. See that module's docstring.
"""
import io, subprocess, sys, zipfile

import copy_rules

ZIP_KINDS = (".epub", ".zip", ".docx", ".xlsx", ".pptx")
NEEDLE = copy_rules.SOURCE_WORD.encode("ascii")


def _files():
    out = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        check=True, capture_output=True).stdout
    return sorted({p for p in out.decode("utf-8").split("\0") if p})


def _has(data):
    return NEEDLE in data.lower()


def _zip_hits(path, data):
    hits = []
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            for name in z.namelist():
                if _has(name.encode("utf-8", "replace")) or _has(z.read(name)):
                    hits.append("%s -> %s" % (path, name))
    except zipfile.BadZipFile:
        hits.append("%s (not a readable zip, so it cannot be cleared)" % path)
    return hits


def scan(paths):
    """Every place the source is named, as plain strings. Empty means clean."""
    hits = []
    for p in paths:
        if _has(p.encode("utf-8", "replace")):
            hits.append("%s (in the file name)" % p)
        try:
            with open(p, "rb") as f:
                data = f.read()
        except (FileNotFoundError, IsADirectoryError):
            continue  # deleted in the working tree, or a submodule
        if _has(data):
            hits.append(p)
        if p.lower().endswith(ZIP_KINDS):
            hits += _zip_hits(p, data)
    return hits


def main(quiet):
    paths = _files()
    if not paths:
        print("check_never_name: git listed no files; refusing to call that a pass")
        return 1
    hits = scan(paths)
    if hits:
        print("check_never_name: the public domain source is named in %d place(s):" % len(hits))
        for h in hits:
            print("  " + h)
        print("Remove the word. In code, use copy_rules.SOURCE_RE; never spell it out.")
        return 1
    if not quiet:
        print("check_never_name: %d files read, the source is named in none" % len(paths))
    return 0


if __name__ == "__main__":
    sys.exit(main("--quiet" in sys.argv))
