"""Quiet's Remove button must drop the offline copy and leave other apps alone.

    python3 -m unittest test_quiet_forget -v

Serves the real /apps/quiet/ page and assets/appgate.js from a local stand-in
gate. Installs a Quiet offline copy at /quiet/app/, presses Remove my key,
goes offline, and checks the journal page does not open. Also checks that
another app's service worker and the shared carrierPressLicense record survive.

Set APPGATE_JS to point the same checks at another copy of the script.
"""
import json
import os
import pathlib
import threading
import unittest
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

HERE = pathlib.Path(__file__).resolve().parent
APPGATE_JS = pathlib.Path(os.environ.get("APPGATE_JS", HERE / "assets" / "appgate.js"))
JOURNAL_MARK = "QUIET-JOURNAL-STANDIN-7e2d"
OTHER_MARK = "OTHER-APP-STANDIN-7e2d"
SHARED_KEY = json.dumps({
    "key": "ACCESS-KEY-STANDIN",
    "product": "access",
    "okAt": "2026-01-01T00:00:00.000Z",
    "checkedAt": "2026-01-01T00:00:00.000Z",
})
QUIET_KEY = "quiet-local-test-key-not-a-real-license"

QUIET_SW = """\
const CACHE = "quiet-offline-standin";
self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(CACHE).then((cache) => cache.addAll(["/quiet/app/", "/quiet/app/index.html"])));
  self.skipWaiting();
});
self.addEventListener("activate", (event) => {
  event.waitUntil(self.clients.claim());
});
self.addEventListener("fetch", (event) => {
  const request = event.request;
  if (request.method !== "GET") return;
  const url = new URL(request.url);
  if (url.origin !== self.location.origin || !url.pathname.startsWith("/quiet/app/")) return;
  if (url.pathname === "/quiet/app/sw.js") return;
  event.respondWith((async () => {
    try {
      const fresh = await fetch(request);
      return fresh;
    } catch (err) {
      const cache = await caches.open(CACHE);
      return (await cache.match(request)) ||
        (await cache.match("/quiet/app/")) ||
        (await cache.match("/quiet/app/index.html")) ||
        Response.error();
    }
  })());
});
"""

OTHER_SW = """\
const CACHE = "other-app-offline-standin";
self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(CACHE).then((cache) => cache.addAll(["/downpour/app/", "/downpour/app/index.html"])));
  self.skipWaiting();
});
self.addEventListener("activate", (event) => {
  event.waitUntil(self.clients.claim());
});
self.addEventListener("fetch", (event) => {
  event.respondWith(fetch(event.request).catch(() => caches.match(event.request)));
});
"""

QUIET_APP = """\
<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Quiet journal stand-in</title>
<script>
if ("serviceWorker" in navigator) {
  addEventListener("load", function () {
    navigator.serviceWorker.register("/quiet/app/sw.js", { scope: "/quiet/app/" }).catch(function () {});
  });
}
</script>
</head>
<body>
<h1>Quiet journal</h1>
<p id="mark">%s</p>
</body></html>
""" % JOURNAL_MARK

OTHER_APP = """\
<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Other app stand-in</title>
<script>
if ("serviceWorker" in navigator) {
  addEventListener("load", function () {
    navigator.serviceWorker.register("/downpour/app/sw.js", { scope: "/downpour/app/" }).catch(function () {});
  });
}
</script>
</head>
<body>
<h1>Other app</h1>
<p id="mark">%s</p>
</body></html>
""" % OTHER_MARK


class StandInHandler(SimpleHTTPRequestHandler):
    unlocked = False

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(HERE), **kwargs)

    def log_message(self, format, *args):
        return

    def _send(self, code, body, content_type="text/html; charset=utf-8", headers=None):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        if headers:
            for key, value in headers.items():
                self.send_header(key, value)
        self.end_headers()
        self.wfile.write(data)

    def _json(self, payload, headers=None):
        self._send(200, json.dumps(payload), "application/json", headers)

    def _read_json(self):
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b"{}"
        try:
            return json.loads(raw.decode("utf-8") or "{}")
        except json.JSONDecodeError:
            return {}

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        if path == "/__gate/status":
            slug = (parse_qs(parsed.query).get("slug") or [""])[0]
            unlocked = bool(self.unlocked and slug == "quiet")
            return self._json({"unlocked": unlocked})
        if path in ("/quiet/app", "/quiet/app/", "/quiet/app/index.html"):
            if not self.unlocked:
                self.send_response(302)
                self.send_header("Location", "/apps/quiet/?locked=1")
                self.end_headers()
                return
            return self._send(200, QUIET_APP)
        if path == "/quiet/app/sw.js":
            return self._send(200, QUIET_SW, "text/javascript; charset=utf-8")
        if path in ("/downpour/app", "/downpour/app/", "/downpour/app/index.html"):
            return self._send(200, OTHER_APP)
        if path == "/downpour/app/sw.js":
            return self._send(200, OTHER_SW, "text/javascript; charset=utf-8")
        if path == "/assets/appgate.js":
            return self._send(200, APPGATE_JS.read_bytes(), "text/javascript; charset=utf-8")
        return super().do_GET()

    def do_POST(self):
        parsed = urlparse(self.path)
        body = self._read_json()
        if parsed.path == "/__gate/unlock":
            if body.get("slug") == "quiet" and body.get("key") == QUIET_KEY:
                type(self).unlocked = True
                return self._json({"ok": True, "product": "own"})
            return self._json({"ok": False, "reason": "invalid"})
        if parsed.path == "/__gate/forget":
            if body.get("slug") == "quiet":
                type(self).unlocked = False
            return self._json({"ok": True})
        self._send(404, "not found", "text/plain")


def start_server():
    StandInHandler.unlocked = False
    server = ThreadingHTTPServer(("127.0.0.1", 0), StandInHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


class QuietForgetOffline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            from playwright.sync_api import sync_playwright
        except ImportError as exc:
            raise unittest.SkipTest("playwright is required: pip install playwright") from exc
        cls._playwright = sync_playwright().start()
        launch_kwargs = {"headless": True}
        chrome = pathlib.Path("/usr/bin/google-chrome")
        if chrome.exists():
            launch_kwargs["channel"] = "chrome"
        cls._browser = cls._playwright.chromium.launch(**launch_kwargs)

    @classmethod
    def tearDownClass(cls):
        cls._browser.close()
        cls._playwright.stop()

    def setUp(self):
        self.server = start_server()
        self.origin = "http://127.0.0.1:%s" % self.server.server_address[1]
        self.context = self._browser.new_context()
        self.page = self.context.new_page()

    def tearDown(self):
        self.context.close()
        self.server.shutdown()
        self.server.server_close()

    def _wait_for_worker(self, scope_path):
        self.page.wait_for_function(
            """(scopePath) => navigator.serviceWorker.getRegistrations().then((regs) =>
                regs.some((reg) => {
                  try { return new URL(reg.scope).pathname === scopePath; }
                  catch (e) { return false; }
                }) && !!navigator.serviceWorker.controller
            )""",
            arg=scope_path,
            timeout=15000,
        )

    def test_quiet_forget_drops_offline_copy_and_leaves_shared_key(self):
        page = self.page
        page.goto(self.origin + "/apps/quiet/", wait_until="domcontentloaded")
        page.fill("#gate-key", QUIET_KEY)
        page.click("#gate form button[type=submit]")
        page.wait_for_url("**/quiet/app/**", timeout=15000)
        page.wait_for_selector("#mark")
        self.assertIn(JOURNAL_MARK, page.inner_text("body"))
        self._wait_for_worker("/quiet/app/")

        page.goto(self.origin + "/downpour/app/", wait_until="domcontentloaded")
        page.wait_for_selector("#mark")
        self.assertIn(OTHER_MARK, page.inner_text("body"))
        page.wait_for_function(
            """() => navigator.serviceWorker.getRegistrations().then((regs) =>
                regs.some((reg) => {
                  try { return new URL(reg.scope).pathname === "/downpour/app/"; }
                  catch (e) { return false; }
                })
            )""",
            timeout=15000,
        )

        page.goto(self.origin + "/apps/quiet/", wait_until="domcontentloaded")
        page.evaluate(
            """(shared) => { localStorage.setItem("carrierPressLicense", shared); }""",
            SHARED_KEY,
        )
        page.wait_for_selector(".gate-forget", state="visible", timeout=15000)
        page.click(".gate-forget")
        page.wait_for_function(
            """() => {
              const note = document.querySelector(".gate-note");
              return note && note.textContent.indexOf("gone from this browser") >= 0;
            }""",
            timeout=15000,
        )

        state = page.evaluate(
            """async () => {
              const regs = await navigator.serviceWorker.getRegistrations();
              const scopes = regs.map((reg) => {
                try { return new URL(reg.scope).pathname; } catch (e) { return reg.scope; }
              });
              const cachesNow = await caches.keys();
              return {
                shared: localStorage.getItem("carrierPressLicense"),
                unlocked: localStorage.getItem("unlocked:quiet"),
                scopes,
                caches: cachesNow,
              };
            }"""
        )
        self.assertEqual(state["shared"], SHARED_KEY, "shared key used by other apps must survive")
        self.assertIsNone(state["unlocked"], "Quiet unlock flag should be cleared")
        self.assertIn("/downpour/app/", state["scopes"], "another app's service worker must survive")
        self.assertNotIn("/quiet/app/", state["scopes"], "Quiet worker with scope /quiet/app/ must be unregistered")
        self.assertTrue(
            all(not name.startswith("quiet-offline-") for name in state["caches"]),
            "every quiet-offline-* cache must be deleted, still had %s" % state["caches"],
        )
        self.assertIn("other-app-offline-standin", state["caches"], "another app's cache must survive")

        self.context.set_offline(True)
        try:
            page.goto(self.origin + "/quiet/app/", wait_until="domcontentloaded")
            body = page.inner_text("body")
        except Exception:
            # No worker and no network: the journal page cannot open.
            body = ""
        self.assertNotIn(
            JOURNAL_MARK,
            body,
            "offline /quiet/app/ still opened the journal after Remove my key",
        )


if __name__ == "__main__":
    unittest.main()
