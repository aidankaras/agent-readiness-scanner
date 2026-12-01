"""Polite HTTP fetching (stdlib only). Respects robots.txt for our own UA, rate-limits, caches per run."""
import json, time, urllib.request, urllib.error, urllib.robotparser, urllib.parse
from dataclasses import dataclass

UA = "agent-readiness-scanner/0.5 (+https://github.com/aidankaras/agent-readiness-scanner)"


@dataclass
class Resp:
    url: str
    status: int
    ctype: str = ""
    text: str = ""

    @property
    def ok(self):
        return 200 <= self.status < 300


class Fetcher:
    def __init__(self, delay=1.0, timeout=15, max_bytes=3_000_000):
        self.delay, self.timeout, self.max_bytes = delay, timeout, max_bytes
        self._last = 0.0
        self._cache = {}
        self._posts = {}
        self._robots = {}

    def allowed(self, url):
        p = urllib.parse.urlsplit(url)
        origin = f"{p.scheme}://{p.netloc}"
        if p.path == "/robots.txt":
            return True
        if origin not in self._robots:
            rp = urllib.robotparser.RobotFileParser()
            r = self._raw(origin + "/robots.txt")
            if r.ok:
                rp.parse(r.text.splitlines())
            elif 400 <= r.status < 500:
                rp.parse([])  # RFC 9309 2.3.1.3: robots.txt unavailable (4xx) -> crawler may access everything
            else:
                rp.disallow_all = True  # RFC 9309 2.3.1.4: unreachable (5xx, network error) -> assume full disallow
            self._robots[origin] = rp
        return self._robots[origin].can_fetch(UA, url)

    def get(self, url):
        if url in self._cache:
            return self._cache[url]
        if not self.allowed(url):
            r = Resp(url, -2, text="blocked by robots.txt for scanner UA")
        else:
            r = self._raw(url)
        self._cache[url] = r
        return r

    def post_json(self, url, payload, headers=None):
        """POST a JSON body: one request, cached per run, same robots.txt and rate-limit rules as GET."""
        body = json.dumps(payload, separators=(",", ":"))
        key = (url, body)
        if key in self._posts:
            return self._posts[key]
        if not self.allowed(url):
            r = Resp(url, -2, text="blocked by robots.txt for scanner UA")
        else:
            h = {"Content-Type": "application/json"}
            h.update(headers or {})
            r = self._send(url, body.encode("utf-8"), h)
        self._posts[key] = r
        return r

    def _raw(self, url):
        if url in self._cache:
            return self._cache[url]
        r = self._send(url)
        self._cache[url] = r
        return r

    def _send(self, url, data=None, headers=None):
        wait = self.delay - (time.monotonic() - self._last)
        if wait > 0:
            time.sleep(wait)
        self._last = time.monotonic()
        h = {"User-Agent": UA, "Accept": "*/*"}
        h.update(headers or {})
        req = urllib.request.Request(url, data=data, headers=h, method="GET" if data is None else "POST")
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as f:
                body = f.read(self.max_bytes)
                return Resp(f.geturl(), f.status, f.headers.get("Content-Type", ""), body.decode("utf-8", "replace"))
        except urllib.error.HTTPError as e:
            body = e.read(200_000).decode("utf-8", "replace") if e.fp else ""
            return Resp(url, e.code, e.headers.get("Content-Type", "") if e.headers else "", body)
        except Exception as e:  # network error, timeout, TLS
            return Resp(url, -1, text=f"{type(e).__name__}: {e}")


class FixtureFetcher:
    """Serves files from a fixture dir: path '/a/b.json' -> dir/'a__b.json'. Missing -> 404.
    A POST is answered from '<key>.post' (status 200; SSE if the file starts with 'event:' or 'data:', else JSON)."""

    def __init__(self, base, root):
        import pathlib
        self.base, self.root = base.rstrip("/"), pathlib.Path(root)

    def allowed(self, url):
        return True

    @staticmethod
    def _key(url):
        p = urllib.parse.urlsplit(url)
        key = (p.path.strip("/") or "index").replace("/", "__")
        if p.query:
            key += "__" + p.query.replace("=", "-").replace("&", "_")
        return key

    def get(self, url):
        if url.startswith(self.base):
            key = self._key(url)
            f = self.root / key
            if f.exists():
                ct = "application/json" if key.endswith(".json") or "well-known" in key else "text/html"
                return Resp(url, 200, ct, f.read_text())
        return Resp(url, 404, "text/html", "not found")

    def post_json(self, url, payload, headers=None):
        if url.startswith(self.base):
            f = self.root / (self._key(url) + ".post")
            if f.exists():
                text = f.read_text()
                ct = "text/event-stream" if text.lstrip().startswith(("event:", "data:")) else "application/json"
                return Resp(url, 200, ct, text)
        return Resp(url, 404, "text/html", "not found")
