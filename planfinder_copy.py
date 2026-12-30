"""Plan Finder copy switches and helpers.

SIGNIN_NOTICE_ON is on by default. Flip it to False and rebuild to restore the
original sign-in sentences on support, privacy and licensing. The notice is
temporary: remove it when agent sign-in works again.
"""
import pathlib

# Temporary. On by default so the live pages say sign-in is unavailable.
# Set to False and rebuild to put the original sentences back.
SIGNIN_NOTICE_ON = True

SIGNIN_NOTICE = (
    "Agent sign-in is temporarily unavailable. "
    "The sample comparison is still available and uses invented data."
)

# First visible / metadata name on the marketing, support and privacy pages.
# Later mentions, footers and image alt text keep "Plan Finder".
PUBLIC_NAME = "Plan Finder by Carrier Labs"

SUPPORT_SIGNIN = "agency and role. Signing in is by an emailed code."
PRIVACY_SIGNIN = "we never see a password."
PRIVACY_PATH = pathlib.Path("planfinder/privacy/index.html")


def with_support_signin_notice(body):
    """Add or leave off the support-page notice, from the original sentence."""
    noticed = SUPPORT_SIGNIN + " " + SIGNIN_NOTICE
    body = body.replace(noticed, SUPPORT_SIGNIN)
    if SIGNIN_NOTICE_ON:
        if SUPPORT_SIGNIN not in body:
            raise SystemExit("planfinder support: sign-in sentence missing")
        body = body.replace(SUPPORT_SIGNIN, noticed, 1)
    return body


def sync_privacy():
    """Keep the hand-written privacy page in step with SIGNIN_NOTICE_ON."""
    if not PRIVACY_PATH.exists():
        raise SystemExit("planfinder privacy page is missing")
    text = PRIVACY_PATH.read_text(encoding="utf-8")
    noticed = PRIVACY_SIGNIN + " " + SIGNIN_NOTICE
    text = text.replace(noticed, PRIVACY_SIGNIN)
    if SIGNIN_NOTICE_ON:
        if PRIVACY_SIGNIN not in text:
            raise SystemExit("planfinder privacy: sign-in sentence missing")
        text = text.replace(PRIVACY_SIGNIN, noticed, 1)
    PRIVACY_PATH.write_text(text, encoding="utf-8")
    import page_ld
    page_ld.patch(PRIVACY_PATH)
