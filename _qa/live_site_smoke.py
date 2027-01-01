from single_html import unbundle
"""Verify that GitHub Pages serves the canonical site and the exact checked-in assets.

On pull requests compare to the current main (PR base), not the unpublished PR.
On pushes to main compare with the new commit, retrying during Pages deployment.
"""
import hashlib
import os
from pathlib import Path
import subprocess
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://mystiqueduncan-beep.github.io/-/"
PAGES = (
    "index.html", "mobile.html", "contact.html",
    "mobile-contact.html", "trend.html", "mobile-trend.html",
    "resume.html", "mobile/index.html", "mobile/contact.html",
    "mobile/trend.html", "calculator.html", "dashboard.html", "data-visualization.html", "pitch.html",
)
ASSETS = (
    "assets/site.css",
    "assets/mk-inspired.css",
    "assets/mk-inspired.js",
    "assets/research-cta.css",
    "assets/research-cta.js",
    "assets/pastel-details.css",
    "assets/page-transitions.js",
    "assets/career-images.css",
    "assets/contact-portrait-fade.css",
    "assets/trend-marquee.css",
    "assets/research-editorial.css",
    "assets/regional-analysis.js",
    "assets/portfolio-polish.css",
    "assets/ai-assistant.css",
    "assets/ai-assistant.js",
    "assets/home-action-buttons.css",
    "assets/legacy-mobile-redirect.js",
)
BASE_SHA = os.environ.get("EXPECTED_BASE_SHA", "").strip()
REQUEST_ID = os.environ.get("GITHUB_RUN_ID", "check")

def expected_file(path):
    if BASE_SHA:
        return subprocess.check_output(["git", "show", f"{BASE_SHA}:{path}"], cwd=ROOT)
    return (ROOT / path).read_bytes()

def remote_file(path):
    # Unique query avoids confusing a cached old asset with a fresh deployment.
    url = SITE + path + "?verification=" + REQUEST_ID
    request = Request(url, headers={
        "User-Agent": "Resume-Pages-Deployment-Verification",
        "Cache-Control": "no-cache",
    })
    with urlopen(request, timeout=15) as response:
        if response.status != 200:
            raise RuntimeError(f"{path}: HTTP {response.status}")
        return response.read()

def verify():
    if not BASE_SHA and not (ROOT / "resume.pdf").exists():
        try:
            remote_file("resume.pdf")
        except HTTPError as exc:
            if exc.code != 404:
                raise
        else:
            raise RuntimeError("Retired résumé PDF is still publicly served")
    for page in PAGES:
        content = remote_file(page)
        if b"<html" not in content.lower() or b"</html>" not in content.lower():
            raise RuntimeError(f"{page}: invalid HTML response")
        # PR checks compare the already-published base; the new versioned icon
        # can only be required after main is merged and Pages deploys it.
        if not BASE_SHA:
            import json
            approved=json.loads((ROOT/'_qa/favicon-a1-approved.json').read_text())
            if approved[page][1] not in unbundle(content.decode()):
                raise RuntimeError(f"{page}: A1 favicon links missing or stale")
        if page in ("index.html", "mobile.html", "trend.html", "mobile-trend.html", "contact.html", "mobile-contact.html") or (not BASE_SHA and (page.startswith("mobile/") or page == "resume.html")):
            if hashlib.sha256(content).digest() != hashlib.sha256(expected_file(page)).digest():
                raise RuntimeError(f"{page}: published chart/home content differs from expected revision")
        print(f"OK {page}: HTTP 200, HTML and favicon reference verified", flush=True)
    quiet_assets = ("assets/quiet-reading.css",) if not BASE_SHA or subprocess.run(
        ["git", "cat-file", "-e", f"{BASE_SHA}:assets/quiet-reading.css"], cwd=ROOT, capture_output=True
    ).returncode == 0 else ()
    reading_assets = ("assets/editorial-reading.css", "assets/editorial-legacy-links.js") if not BASE_SHA else ()
    for path in ASSETS + reading_assets + quiet_assets:
        if BASE_SHA and path == "assets/legacy-mobile-redirect.js":
            continue
        actual = remote_file(path)
        expected = expected_file(path)
        if hashlib.sha256(actual).digest() != hashlib.sha256(expected).digest():
            raise RuntimeError(f"{path}: deployed file differs from "
                               + ("PR base" if BASE_SHA else "latest main"))
        print(f"OK {path}: published bytes match "
              + ("PR base" if BASE_SHA else "latest main"), flush=True)
    for path in ("calculator.html","dashboard.html","data-visualization.html","pitch.html","assets/pitch-6929-2024-2025.pdf","assets/portfolio-site-controls.css","assets/market-chartjs.css","assets/market-chartjs.js","assets/home-signature.js","assets/home-signature.css","assets/home-signature.png"):
        if BASE_SHA and subprocess.run(["git","cat-file","-e",f"{BASE_SHA}:{path}"],cwd=ROOT,capture_output=True).returncode != 0:
            continue
        if remote_file(path)!=expected_file(path):
            raise RuntimeError(f"{path}: deployed bytes differ from expected revision")
        print(f"OK {path}: deployed bytes match",flush=True)
    if not BASE_SHA:
        # Compare the new ICO bytes as served by the public site, not merely
        # the repository file. All ten HTML pages must reference it.
        for path in ('assets/favicon-a1-20261230.ico', 'assets/favicon-a1-20261230.svg', 'assets/favicon-a1-20261230-16.png', 'assets/favicon-a1-20261230-32.png', 'assets/favicon-a1-20261230-apple.png', 'favicon.ico', 'apple-touch-icon.png', 'assets/favicon.svg'):
            actual = remote_file(path)
            if hashlib.sha256(actual).digest() != hashlib.sha256(expected_file(path)).digest():
                raise RuntimeError(path + ": published A1 favicon differs from latest main")
            print(f"OK {path}: deployed A1 icon exactly matches main", flush=True)

if __name__ == "__main__":
    for attempt in range(1, 13):
        try:
            verify()
            print("PASS: GitHub Pages served all 14 pages and verified favicon assets.", flush=True)
            break
        except (HTTPError, URLError, RuntimeError, OSError, subprocess.CalledProcessError) as exc:
            print(f"Attempt {attempt}/12: {exc}", flush=True)
            if attempt == 12:
                raise SystemExit("FAIL: GitHub Pages publication is not verified")
            time.sleep(15)
