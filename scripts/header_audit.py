"""Audit the headers of Bilge-9B GGUF repositories: no weights are downloaded, chat templates are never executed.

    python pre_scan.py scan.json            # builds the repository list (names stay on your machine)
    python header_audit.py scan.json header_audit.json

Reads one file per repository over HTTP Range and writes totals only (no repository names).
"""
import hashlib
import json
import re
import sys
import urllib.parse
import urllib.request
from collections import Counter

import gguf_header as gh

API = "https://huggingface.co/api/models"
LOCAL_PATH = re.compile(r"(?<![a-z])([A-Za-z]:[\\/](?!/)|(?<![\w.:/])/(home|Users|root|mnt|workspace|content|tmp|data|kaggle|opt)/)")


def array_hash(r):
    sub, n = r.num("I"), r.num("Q")
    if n > gh.MAX_ARRAY:
        raise gh.HeaderError("array too long")
    h = hashlib.sha256()
    if sub in gh.TYPES:
        h.update(r.take(n * gh.struct.calcsize(gh.TYPES[sub])))
    elif sub == 8:
        for _ in range(n):
            m = r.num("Q")
            if m > gh.MAX_STR:
                raise gh.HeaderError("string too long")
            h.update(m.to_bytes(8, "little") + r.take(m))
    else:
        raise gh.HeaderError("nested array")
    return f"{n}:{h.hexdigest()[:16]}"


def read(url):
    r = gh._Reader(url)
    if r.take(4) != b"GGUF" or r.num("I") not in (2, 3):
        raise gh.HeaderError("not a supported GGUF file")
    r.num("Q")
    n_kv = r.num("Q")
    if n_kv > gh.MAX_KEYS:
        raise gh.HeaderError("too many keys")
    kv = {}
    for _ in range(n_kv):
        k, t = r.string(), r.num("I")
        kv[k] = array_hash(r) if t == 9 else gh._value(r, t)
    return kv


def main(scan, out):
    c, same, downloads, skipped = Counter(), {}, Counter(), 0
    for row in json.load(open(scan, encoding="utf-8")):
        repo = row["repo"]
        try:
            with gh.OPENER.open(urllib.request.Request(f"{API}/{repo}", headers={"User-Agent": "bilge-tools"}), timeout=60) as h:
                d = json.load(h)
            files = [s["rfilename"] for s in d["siblings"]]
            f = row.get("file") or row.get("dosya")
            if f not in files:
                f = next(x for x in files if x.endswith(".gguf") and "mmproj" not in x.lower())
            kv = read(f"https://huggingface.co/{repo}/resolve/{d['sha']}/{urllib.parse.quote(f)}")
        except (gh.HeaderError, OSError, StopIteration, KeyError) as e:
            skipped += 1
            print("skipped:", type(e).__name__)
            continue
        card, t = d.get("cardData") or {}, kv.get("tokenizer.chat_template") or ""
        right, chatml = kv.get("tokenizer.ggml.pre") == "bilge", "<|im_start|>" in t
        for k in ("tokenizer.ggml.tokens", "tokenizer.ggml.token_type", "tokenizer.ggml.merges", "tokenizer.ggml.eos_token_id", "qwen3.context_length"):
            same.setdefault(k, Counter())[str(kv.get(k))] += 1
        downloads["all"] += d.get("downloads") or 0
        downloads["wrong_pre"] += 0 if right else d.get("downloads") or 0
        for name, hit in {
            "repositories": True, "pre_correct": right, "chat_template": bool(t), "template_accepts_tools": "tools" in t,
            "wrong_pre_with_template": bool(t) and not right, "wrong_pre_without_template": not t and not right,
            "chatml": chatml, "chatml_with_auto_bos": chatml and kv.get("tokenizer.ggml.add_bos_token") is True,
            "imatrix_recorded": "quantize.imatrix.file" in kv, "sha256_list": any("sha256" in x.lower() for x in files),
            "license_in_card": bool(card.get("license") or card.get("license_name")),
            "license_in_gguf": bool(kv.get("general.license") or kv.get("general.license.name")),
            "pickle_files": any(x.endswith((".bin", ".pt", ".pth", ".ckpt", ".pkl")) for x in files),
            "script_files": any(x.endswith((".py", ".sh", ".bat", ".ps1", ".exe", ".dll")) for x in files),
            "local_path_in_metadata": any(isinstance(v, str) and k != "tokenizer.chat_template" and LOCAL_PATH.search(v) for k, v in kv.items()),
        }.items():
            c[name] += bool(hit)
    result = {"skipped": skipped, "counts": dict(c), "downloads": dict(downloads), "distinct_values": {k: len(v) for k, v in same.items()}}
    json.dump(result, open(out, "w", encoding="utf-8"), indent=1)
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    # positive control: the path pattern must match a known path and ignore URLs
    assert LOCAL_PATH.search("/home/user/x") and LOCAL_PATH.search("C:\\Users\\x") and not LOCAL_PATH.search("https://a.b/data/x")
    main(*sys.argv[1:3])
