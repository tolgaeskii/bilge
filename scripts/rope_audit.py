"""Which Bilge-9B repositories in transformers format hide rope_theta from transformers 4.x? Reads config.json only, writes totals only.

transformers 5 stores the value in rope_parameters; 4.x reads a top-level rope_theta and falls back to 10000.
    python rope_audit.py rope_audit.json
"""
import json
import sys
import time
import urllib.error
import urllib.request
from collections import Counter

API, H = "https://huggingface.co/api/models", {"User-Agent": "bilge-tools"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=60) as r:
        return json.loads(r.read(1 << 20) if "/resolve/" in url else r.read())


def main(out):
    c, dl = Counter(), Counter()
    for m in get(f"{API}?search=bilge-9b&limit=1000"):
        if "gguf" in m.get("tags", []) or m["id"].startswith("BILGEM-AI/"):
            continue
        try:
            d = get(f"https://huggingface.co/{m['id']}/resolve/main/config.json")
        except (urllib.error.HTTPError, ValueError) as e:
            c["no config.json or no access"] += 1
            continue
        if d.get("model_type") != "qwen3":
            c["other architecture"] += 1
            continue
        k = "top-level rope_theta present" if d.get("rope_theta") else "only in rope_parameters" if (d.get("rope_parameters") or {}).get("rope_theta") else "missing"
        c[k] += 1
        dl[k] += m.get("downloads") or 0
    r = {"date": time.strftime("%Y-%m-%d"), "repositories": dict(c), "downloads": dict(dl)}
    json.dump(r, open(out, "w", encoding="utf-8"), indent=1)
    print(json.dumps(r, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
