"""Verify the approved six-page strategy PDF, its source version, and both controls."""
import hashlib
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from single_html import unbundle

ROOT = Path(__file__).resolve().parents[1]
PDF = "assets/pitch-6929-2024-2025.pdf"
MANIFEST = ROOT / "_qa/pitch-pdf-approved.json"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def source_digest(source):
    source = unbundle(source)
    # The deck, its own styles (including print layout), and chart data define
    # the printable product. Shared chat/header changes do not alter it.
    deck = re.search(r'<main id="deck"[^>]*>.*?</main>', source, re.S)[0]
    style = "\n".join(re.findall(r"<style>(.*?)</style>", source, re.S))
    data = re.search(r"const DATA = (\[[^;]+\]);", source)[1]
    return digest((deck + "\n" + style + "\n" + data).encode())


class Controls(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = {}
        self.active = None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a" and a.get("id") in ("download-pdf", "print"):
            assert a["id"] not in self.links
            self.active = a["id"]
            self.links[self.active] = [a, ""]
    def handle_data(self, data):
        if self.active:
            self.links[self.active][1] += data
    def handle_endtag(self, tag):
        if tag == "a":
            self.active = None


def verify():
    source = (ROOT / "pitch.html").read_text()
    pdf = (ROOT / PDF).read_bytes()
    manifest = json.loads(MANIFEST.read_text())
    assert pdf.startswith(b"%PDF-") and len(re.findall(rb"/Type\s*/Page\b", pdf)) == 6
    assert digest(pdf) == manifest["pdf_sha256"], "Strategy PDF differs from checked export"
    assert source_digest(source) == manifest["deck_sha256"], "Strategy slides changed: regenerate and verify PDF before updating the manifest"
    url = PDF + "?v=" + manifest["pdf_sha256"][:12]
    parser = Controls()
    parser.feed(source)
    assert set(parser.links) == {"download-pdf", "print"}
    download, down_text = parser.links["download-pdf"]
    printer, print_text = parser.links["print"]
    assert down_text == "下載" and print_text == "列印"
    assert download["href"] == printer["href"] == url
    assert download.get("download", "").endswith(".pdf")
    assert printer.get("target") == "_blank" and set(printer.get("rel", "").split()) >= {"noopener", "noreferrer"}
    assert "data-pitch-pdf" in download and "data-pitch-pdf" in printer
    assert "document.querySelector(\"#print\").addEventListener" not in source
    assert 'window.addEventListener("beforeprint"' in source and 'window.addEventListener("afterprint"' in source
    print("Strategy PDF: six pages, shared versioned PDF controls, exact deck and PDF hashes")


if __name__ == "__main__":
    verify()
