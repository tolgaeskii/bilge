"""Which default repetition penalty do Bilge GGUF files carry? Reads headers over HTTP Range, writes totals only (no names).

    python sampling_audit.py sampling_audit.json
"""
import json
import sys
import time
import urllib.parse
import urllib.request
from collections import Counter

import gguf_header as gh

API = "https://huggingface.co/api/models"
KEY = "general.sampling.penalty_repeat"


def get(url):
    with gh.OPENER.open(urllib.request.Request(url, headers={"User-Agent": "bilge-tools"}), timeout=60) as h:
        return json.load(h)


def penalty(url):
    """(architecture, default repetition penalty or None). Reads the header until the key is found, otherwise to the end."""
    r = gh._Reader(url)
    if r.take(4) != b"GGUF" or r.num("I") not in (2, 3):
        raise gh.HeaderError("not a supported GGUF file")
    r.num("Q")
    arch, value = None, None
    for _ in range(min(r.num("Q"), gh.MAX_KEYS)):
        k, t = r.string(), r.num("I")
        v = gh._value(r, t)
        if k == "general.architecture":
            arch = v
        if k == KEY:
            value = round(v, 3)
        if arch and value is not None:
            break
    return arch, value


def main(out):
    repos = {m["id"]: m for m in get(f"{API}?search=bilge&filter=gguf&limit=1000")}
    c, dl, skipped, own = Counter(), Counter(), 0, {}
    for repo in sorted(repos):
        if "9b" not in repo.lower():
            continue
        try:
            d = get(f"{API}/{repo}")
            files = [s["rfilename"] for s in d["siblings"] if s["rfilename"].endswith(".gguf")
                     and not any(x in s["rfilename"].lower() for x in ("mmproj", "imatrix"))]
            f = next((x for x in files if "q4_k_m" in x.lower()), None) or files[0]
            arch, v = penalty(f"https://huggingface.co/{repo}/resolve/{d['sha']}/{urllib.parse.quote(f)}")
        except (gh.HeaderError, OSError, IndexError, KeyError) as e:
            skipped += 1
            print("skipped:", type(e).__name__)
            continue
        if arch != "qwen3":
            continue
        k = "not set" if v is None else str(v)
        if repo.startswith("tolgaeskii/"):  # our own repository is reported separately
            own = {"default_repeat_penalty": k, "downloads": d.get("downloads")}
            continue
        c[k] += 1
        dl[k] += d.get("downloads") or 0
    r = {"repos": sum(c.values()), "default_repeat_penalty": dict(c), "downloads": dict(dl), "skipped": skipped, "own": own, "date": time.strftime("%Y-%m-%d")}
    json.dump(r, open(out, "w", encoding="utf-8"), indent=1)
    print(json.dumps(r))


if __name__ == "__main__":
    main(sys.argv[1])
