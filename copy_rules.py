"""House copy rules that more than one generator enforces. One home, no copies.

THE NEVER-NAME RULE. Many of our classics are built from public domain texts.
The edition is ours (introduction, cover, design); where the raw text came from
is never named on this site, and that source's own catalogue numbers are never
shown. Our own `lib_` numbers are fine.

THIS REPO IS PUBLIC AND GITHUB PAGES SERVES EVERY TRACKED FILE, this one
included. So the word is never written out here either: the pattern is put
together from pieces when the module loads. A search of this file for the whole
word finds nothing, while the compiled pattern still matches it in any case.
Do not "tidy" the pieces back into one string. check_never_name.py fails the
build if anybody does.

    import copy_rules
    if copy_rules.names_source(page_html):
        raise SystemExit("...")
"""
import re

# Lower case, in pieces. See the docstring before touching this line.
SOURCE_WORD = "".join(("gu", "ten", "berg"))

SOURCE_RE = re.compile(SOURCE_WORD, re.I)

SOURCE_LABEL = "names the public-domain source"


def names_source(text):
    """True when `text` names the source, in any letter case."""
    return bool(SOURCE_RE.search(text or ""))
