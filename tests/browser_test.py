"""Browser tests for the scanner UI (assets/scanner.*), driven with Playwright and the installed Chrome.

Run: python -m tests.browser_test        (starts its own Streamlit server on port 8597)
Needs: pip install playwright   (uses the Chrome already on the machine, no browser download)
Checks, at desktop and phone width: both examples give the right verdict, an empty form shows a hint,
typed HTML is shown as plain text and never runs, unreadable text gets no verdict, no page errors.
"""
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
PORT = 8597
URL = f"http://localhost:{PORT}"


def start_server():
    proc = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", "app.py", "--server.headless", "true", "--server.port", str(PORT)],
        cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    for _ in range(60):
        try:
            urllib.request.urlopen(URL, timeout=1)
            return proc
        except OSError:
            time.sleep(1)
    proc.kill()
    raise RuntimeError("Streamlit did not start")


def scan(page, fill=None, sample=None):
    if sample:  # the example buttons fill the form and scan straight away
        page.locator(f"[data-sample='{sample}']").click()
        return
    for name, text in (fill or {}).items():
        page.locator(f"[name='{name}']").fill(text)
    page.locator(".go").click()


def run_viewport(browser, width, height):
    errors = []
    page = browser.new_page(viewport={"width": width, "height": height})
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(URL)
    page.locator(".go").wait_for(timeout=120_000)

    page.locator(".go").click()  # empty form
    assert "at least one field" in page.locator(".hint").inner_text()

    cases = [
        ({"sample": "scam"}, "Likely fraudulent"),
        ({"sample": "real"}, "Looks real"),
        ({"fill": {"description": "<img src=x onerror=window.__xss=1> software engineer python"}}, None),
        ({"fill": {"description": "\u0627\u0631\u062f\u0648 \u0645\u062a\u0646 !!!"}}, "Cannot judge this text"),
    ]
    for kwargs, verdict in cases:
        page.locator("[data-act='new']").click() if page.locator(".verdict:visible").count() else None
        for name in ("title", "company_profile", "description", "requirements", "benefits"):
            page.locator(f"[name='{name}']").fill("")
        scan(page, **kwargs)
        page.locator(".verdict:visible").wait_for(timeout=30_000)
        if verdict:
            assert page.locator(".verdict").inner_text() == verdict, (kwargs, page.locator(".verdict").inner_text())
        else:  # HTML typed by the user must stay text
            assert page.evaluate("window.__xss") is None and page.locator(".marked img").count() == 0
    assert not errors, errors
    page.close()


def main():
    server = start_server()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome")
            for width, height in ((1280, 900), (390, 844)):
                run_viewport(browser, width, height)
                print(f"ok at {width}x{height}")
            browser.close()
        print("BROWSER TESTS PASSED")
    finally:
        server.kill()


if __name__ == "__main__":
    main()
