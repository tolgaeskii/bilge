"""Read GGUF metadata over HTTP Range without downloading weights. Hardened for untrusted files:
total byte budget, string/array/key-count limits, depth limit, Range (206) check.

    from gguf_header import read_header
    version, n_tensors, kv = read_header("https://huggingface.co/<repo>/resolve/<sha>/<file>.gguf")
"""
import struct
import urllib.request

BUDGET = 64 << 20          # bytes read per file at most
MAX_STR = 16 << 20
MAX_ARRAY = 2_000_000
MAX_KEYS = 10_000
TYPES = {0: "B", 1: "b", 2: "H", 3: "h", 4: "I", 5: "i", 6: "f", 7: "?", 10: "Q", 11: "q", 12: "d"}
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


class HeaderError(Exception):
    pass


class _Reader:
    def __init__(self, url):
        self.url, self.buf, self.pos = url, bytearray(), 0

    def _fetch(self, n):
        start = len(self.buf)
        if start + n > BUDGET:
            raise HeaderError("header exceeds byte budget")
        req = urllib.request.Request(self.url, headers={"User-Agent": "bilge-tools", "Range": f"bytes={start}-{start + max(n, 8 << 20) - 1}"})
        with OPENER.open(req, timeout=90) as r:
            if r.status != 206 or not (r.headers.get("Content-Range") or "").startswith(f"bytes {start}-"):
                raise HeaderError("server ignored Range request")
            data = r.read(min(max(n, 8 << 20), BUDGET - start) + 1)
        if not data:
            raise HeaderError("unexpected end of file")
        self.buf += data

    def take(self, n):
        while self.pos + n > len(self.buf):
            self._fetch(self.pos + n - len(self.buf))
        b = bytes(self.buf[self.pos:self.pos + n]); self.pos += n
        return b

    def num(self, f):
        return struct.unpack("<" + f, self.take(struct.calcsize(f)))[0]

    def string(self, keep=True):
        n = self.num("Q")
        if n > MAX_STR:
            raise HeaderError("string too long")
        b = self.take(n)
        return b.decode("utf-8", "replace") if keep else None


def _value(r, t, depth=0):
    if t == 8:
        return r.string()
    if t == 9:
        if depth >= 2:
            raise HeaderError("nested array too deep")
        sub, n = r.num("I"), r.num("Q")
        if n > MAX_ARRAY:
            raise HeaderError("array too long")
        if sub in TYPES:                                      # numeric arrays: skip, keep only the length
            r.take(n * struct.calcsize(TYPES[sub]))
            return f"<array {n}>"
        if sub == 8:
            for _ in range(n):
                r.string(keep=False)
            return f"<string array {n}>"
        return [_value(r, sub, depth + 1) for _ in range(n)]
    if t not in TYPES:
        raise HeaderError(f"unknown value type {t}")
    return r.num(TYPES[t])


def read_header(url):
    r = _Reader(url)
    if r.take(4) != b"GGUF":
        raise HeaderError("not a GGUF file")
    version = r.num("I")
    if version not in (2, 3):
        raise HeaderError(f"unsupported GGUF version {version}")
    n_tensors, n_kv = r.num("Q"), r.num("Q")
    if n_kv > MAX_KEYS:
        raise HeaderError("too many keys")
    kv = {}
    for _ in range(n_kv):
        k = r.string()
        kv[k] = _value(r, r.num("I"))
    return version, n_tensors, kv
