"""Check eCal's basic functions automatically. Run before each release:

    python tests/run_checks.py

Presses the app's real buttons in a hidden Microsoft Edge window (see checks.html) and
checks that the version is the same in every file. Exits with code 1 if anything fails.
"""
import functools
import html
import http.server
import re
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
sys.stdout.reconfigure(encoding="utf-8")


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def versions_match():
    found = {}
    for name in ("js/app.js", "sw.js", "docs/build_guide.py", "docs/build_test_plan.py"):
        m = re.search(r"""VERSION = ['"](?:ec-)?([\d.]+)['"]""", (ROOT / name).read_text(encoding="utf-8"))
        found[name] = m[1] if m else "not found"
    ok = len(set(found.values())) == 1 and "not found" not in found.values()
    print("ok    Same version in every file" if ok else f"FAIL  Versions differ: {found}")
    return ok


def app_checks():
    handler = functools.partial(Handler, directory=str(ROOT))
    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, \
            tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        page = subprocess.run(
            [EDGE, "--headless", "--disable-gpu", f"--user-data-dir={profile}", "--virtual-time-budget=20000",
             "--dump-dom", f"http://127.0.0.1:{server.server_port}/tests/checks.html"],
            capture_output=True, encoding="utf-8", timeout=90).stdout
        server.shutdown()
    m = re.search(r'<pre id="report">(.*?)</pre>', page, re.S)
    report = html.unescape(m[1]) if m else "FAIL  Edge did not return a report"
    print(report)
    return "RESULT: all" in report


results = [versions_match(), app_checks()]
sys.exit(0 if all(results) else 1)
