"""Compare Bilge's pre-tokenizer with the Llama 3 / DBRX / Qwen 3.5 rules on Turkish text (vocabulary fixed).

    python tok_wiki.py <Bilge-9B-base tokenizer.json> <text file or BILGE-Wiki-Tr-Plus jsonl> out.json
Requires: tokenizers. Regexes are the ones llama.cpp uses for each pre-tokenizer type.
"""
import json
import re
import sys
from pathlib import Path

from tokenizers import Tokenizer

RULES = {
    "llama-bpe": r"(?i:'s|'t|'re|'ve|'m|'ll|'d)|[^\r\n\p{L}\p{N}]?\p{L}+|\p{N}{1,3}| ?[^\s\p{L}\p{N}]+[\r\n]*|\s*[\r\n]+|\s+(?!\S)|\s+",
    "dbrx": r"(?:'[sS]|'[tT]|'[rR][eE]|'[vV][eE]|'[mM]|'[lL][lL]|'[dD])|[^\r\n\p{L}\p{N}]?\p{L}+|\p{N}{1,3}| ?[^\s\p{L}\p{N}]+[\r\n]*|\s*[\r\n]+|\s+(?!\S)|\s+",
    "qwen35": r"(?i:'s|'t|'re|'ve|'m|'ll|'d)|[^\r\n\p{L}\p{N}]?[\p{L}\p{M}]+|\p{N}| ?[^\s\p{L}\p{M}\p{N}]+[\r\n]*|\s*[\r\n]+|\s+(?!\S)|\s+",
}


def tokenizer(tj, rule=None):
    d = json.loads(tj)
    if rule:
        d["pre_tokenizer"]["pretokenizers"][0]["pattern"]["Regex"] = rule
    return Tokenizer.from_str(json.dumps(d))


def texts(path):
    raw = Path(path).read_text(encoding="utf-8")
    if path.endswith(".jsonl"):
        return [re.sub(r"#?YÖNLENDİRME", "", json.loads(l)["text"]) for l in raw.splitlines() if l.startswith("{")]
    return [raw]


def main(tok_json, text_path, out):
    tj = Path(tok_json).read_text(encoding="utf-8")
    base = tokenizer(tj)
    docs = texts(text_path)
    words = [w for t in docs for w in re.findall(r"\S+", t)]
    apos = [w for w in words if re.search(r"\w['’]\w", w)]
    res = {"words": len(words), "apostrophe_words": len(apos)}
    for name, rule in RULES.items():
        t = tokenizer(tj, rule)
        n0 = sum(len(base.encode(x).ids) for x in docs); n1 = sum(len(t.encode(x).ids) for x in docs)
        diff = [w for w in words if base.encode(w).ids != t.encode(w).ids]
        diff_a = [w for w in apos if base.encode(w).ids != t.encode(w).ids]
        res[name] = {"tokens_bilge": n0, "tokens": n1, "token_increase_%": round(100 * (n1 - n0) / n0, 2),
                     "words_split_differently_%": round(100 * len(diff) / len(words), 2),
                     "apostrophe_words_split_differently_%": round(100 * len(diff_a) / max(len(apos), 1), 1)}
        print(name, res[name])
    json.dump(res, open(out, "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:4])
