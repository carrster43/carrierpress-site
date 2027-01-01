"""Shared visitor-count copy for carrierpress.com pages.

The Cloudflare Web Analytics paragraph stays as each page already wrote it.
Where that web claim does not yet name Google Analytics 4, the paragraph
below is inserted straight after it. One constant, so the wording cannot
drift between privacy, support, and labs pages.
"""

# Author wording for this correction. Do not paraphrase.
WEB_GA_PARAGRAPH = (
    "<p>The pages on carrierpress.com outside the app also count visits with "
    "Google Analytics 4. In the European Economic Area, the United Kingdom, "
    "and Switzerland, it sets no cookies unless you choose Accept. Everywhere "
    "else, it sets cookies unless you choose Reject. Either way, Google "
    "receives some information about the visit, such as the page address, the "
    "browser type, and clicks on links to stores. Google Signals and ad "
    "personalization are turned off.</p>"
)

# Previous shared wording. Pages must not keep it.
OLD_WEB_GA_PARAGRAPH = (
    "<p>The pages on carrierpress.com outside the app also count visits with "
    "Google Analytics 4. In the European Economic Area, the United Kingdom, "
    "and Switzerland that count stays off until you choose Accept. Everywhere "
    "else it is on until you choose Reject. When the count is on, Google sets "
    "cookies and receives the page address. Google Signals and ad "
    "personalization are turned off.</p>"
)

PRIVACY_GA_PARAGRAPH = (
    "<p>The same pages also count visits with Google Analytics 4. In the "
    "European Economic Area, the United Kingdom, and Switzerland, it sets no "
    "cookies unless you choose Accept. Everywhere else, it sets cookies unless "
    "you choose Reject. The banner is how you choose, and the choice is saved "
    "in this browser. Either way, Google receives some information about the "
    "visit, such as the page address, the browser type, and clicks on links to "
    "stores. Google Signals and ad personalization are turned off.</p>"
)

OLD_PRIVACY_GA_PARAGRAPH = (
    "<p>The same pages also count visits with Google Analytics 4. In the "
    "European Economic Area, the United Kingdom, and Switzerland that count "
    "stays off until you choose Accept. Everywhere else it is on until you "
    "choose Reject. The banner is how you choose, and the choice is saved in "
    "this browser. When the count is on, Google sets cookies and receives the "
    "page address. Google Signals and ad personalization are turned off.</p>"
)


def insert_after_cloudflare(html):
    """Keep the Cloudflare paragraph and add the GA paragraph after it.

    Idempotent. Leaves a page alone when Google Analytics 4 is already named
    after the Cloudflare paragraph, which is how /privacy/ is written.
    """
    if WEB_GA_PARAGRAPH in html:
        return html
    import re
    para = re.compile(
        r"<p>(?:(?!</p>).)*Cloudflare Web\s+Analytics(?:(?!</p>).)*</p>",
        re.S,
    )

    def repl(match):
        after = html[match.end():match.end() + 500]
        if "Google Analytics 4" in after:
            return match.group(0)
        return match.group(0) + "\n\n" + WEB_GA_PARAGRAPH

    return para.sub(repl, html)
