"""Scan Bilge-9B GGUF repositories on Hugging Face and record tokenizer.ggml.pre (header only, no weights).

    python pre_scan.py out.json
"""
import json
import re
import sys
import urllib.parse
import urllib.request

from gguf_header import HeaderError, OPENER, read_header

API = "https://huggingface.co/api/models"
REPO = re.compile(r"^[\w.-]+/[\w.-]+$")


def get(url):
    with OPENER.open(urllib.request.Request(url, headers={"User-Agent": "bilge-tools"}), timeout=60) as r:
        return json.load(r)


def main(out):
    repos = {}
    for q in ("Bilge-9B", "Bilge 9B gguf", "bilge-9b"):
        for m in get(f"{API}?search={urllib.parse.quote(q)}&limit=100&full=true"):
            if REPO.match(m["id"]) and ("gguf" in (m.get("tags") or []) or m["id"].lower().endswith("gguf")):
                repos[m["id"]] = m.get("downloads") or 0
    rows = []
    for repo, downloads in sorted(repos.items(), key=lambda x: -x[1]):
        d = get(f"{API}/{repo}")
        files = [s["rfilename"] for s in d["siblings"] if s["rfilename"].endswith(".gguf") and "mmproj" not in s["rfilename"].lower()]
        if not files:
            continue
        f = next((x for x in files if "Q4_K_M" in x), files[0])
        try:
            _, _, kv = read_header(f"https://huggingface.co/{repo}/resolve/{d['sha']}/{urllib.parse.quote(f)}")
        except (HeaderError, OSError) as e:
            print(repo, "skipped:", type(e).__name__)
            continue
        if kv.get("general.architecture") != "qwen3":
            continue
        pre = str(kv.get("tokenizer.ggml.pre"))[:64]
        rows.append({"repo": repo, "downloads": downloads, "pre": pre, "file": f, "sha": d["sha"][:12]})
        print(repo, downloads, pre)
    json.dump(rows, open(out, "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
