"""Verify the built Astro page over loopback without starting a browser."""
import functools
import http.server
import pathlib
import sys
import threading
import urllib.error
import urllib.request
from html.parser import HTMLParser

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lang = None
        self.tags = []
        self.title = []
        self.heading = []

    def handle_starttag(self, tag, attrs):
        if tag == "html":
            self.lang = dict(attrs).get("lang")
        if tag in ("main", "h1", "title"):
            self.tags.append(tag)

    def handle_endtag(self, tag):
        if self.tags and self.tags[-1] == tag:
            self.tags.pop()

    def handle_data(self, data):
        if self.tags == ["title"]:
            self.title.append(data)
        if self.tags == ["main", "h1"]:
            self.heading.append(data)

def run(directory):
    assert (directory / "index.html").is_file(), "Missing Astro build output"
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(directory))
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{server.server_port}"
        try:
            with opener.open(base + "/", timeout=3) as response:
                assert response.status == 200
                assert response.headers.get_content_type() == "text/html"
                page = Page()
                page.feed(response.read().decode("utf-8"))
                assert page.lang == "en"
                assert "".join(page.title).strip() == "Hello, World!"
                assert "".join(page.heading).strip() == "Hello, World!"
            with opener.open(urllib.request.Request(base + "/", method="HEAD"), timeout=3) as response:
                assert response.status == 200 and response.read() == b""
            try:
                with opener.open(base + "/missing-page-for-smoke", timeout=3):
                    raise AssertionError("Missing route unexpectedly returned content")
            except urllib.error.HTTPError as error:
                assert error.code == 404
                error.close()
        finally:
            server.shutdown()
            thread.join(3)
    print("Built Astro page: GET greeting, language and title; HEAD and 404 passed.")

if __name__ == "__main__":
    run(pathlib.Path(sys.argv[1]).resolve())
