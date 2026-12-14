"""Does the repetition penalty change quality? Two public Turkish reading tests, same prompts, penalty 1.1 vs 1.0.

    llama-server -m <file.gguf> -c 4096 -np 1 --port 8080
    python quality_test.py xquad.tr.json belebele.tr.jsonl http://127.0.0.1:8080 out.json [--n 200]

XQuAD-tr: github.com/google-deepmind/xquad (xquad.tr.json). Belebele: facebook/belebele, data/tur_Latn.jsonl. Both CC BY-SA 4.0.
Greedy decoding, fixed 3-shot prompts, fixed random sample. XQuAD: SQuAD exact match and F1. Belebele: first answer letter.
"""
import json
import math
import random
import re
import sys
import urllib.request
from collections import Counter

PENALTIES = (1.1, 1.0)


def ask(url, prompt, n, penalty):
    body = {"prompt": prompt, "n_predict": n, "temperature": 0, "seed": 1, "stop": ["\n"], "repeat_penalty": penalty, "cache_prompt": True}
    q = urllib.request.Request(url + "/completion", json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(q, timeout=900) as r:
        return json.load(r)["content"].strip()


def norm(s):
    return re.sub(r"[^\w]+", " ", s.replace("İ", "i").replace("I", "ı").lower()).split()


def f1(a, b):
    a, b = norm(a), norm(b)
    m = sum((Counter(a) & Counter(b)).values())
    return 0.0 if not m else 2 * m / (len(a) + len(b))


def mcnemar(x, y):
    """Exact two-sided p for paired right/wrong answers."""
    b, c = sum(i and not j for i, j in zip(x, y)), sum(j and not i for i, j in zip(x, y))
    n = b + c
    return 1.0 if not n else min(1.0, 2 * sum(math.comb(n, k) for k in range(min(b, c) + 1)) / 2 ** n)


def xquad(path):
    d = json.load(open(path, encoding="utf-8"))["data"]
    q = [(p["context"], random.Random(i).choice(p["qas"])) for i, p in enumerate(p for a in d for p in a["paragraphs"])]
    q = [(c, x["question"], [a["text"] for a in x["answers"]]) for c, x in q]
    shots = sorted(q, key=lambda x: len(x[0]))[:3]
    head = "".join(f"Metin: {c}\nSoru: {s}\nCevap: {a[0]}\n\n" for c, s, a in shots)
    return [(head + f"Metin: {c}\nSoru: {s}\nCevap:", a) for c, s, a in q if (c, s, a) not in shots]


def belebele(path):
    d = [json.loads(x) for x in open(path, encoding="utf-8")]
    fmt = lambda x: (f"Metin: {x['flores_passage']}\nSoru: {x['question']}\n" + "\n".join(f"{h}) {x[f'mc_answer{i}']}" for i, h in enumerate("ABCD", 1)) + "\nCevap:")  # noqa: E731
    let = lambda x: "ABCD"[int(x["correct_answer_num"]) - 1]  # noqa: E731
    shots = [next(x for x in d if let(x) == h) for h in "BDA"]
    head = "".join(fmt(x) + " " + let(x) + "\n\n" for x in shots)
    used = {x["link"] for x in shots}
    return [(head + fmt(x), let(x)) for x in d if x["link"] not in used]


def main():
    n = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 200
    url, out, res = sys.argv[3], sys.argv[4], {}
    for name, items in (("xquad_tr", xquad(sys.argv[1])), ("belebele_tr", belebele(sys.argv[2]))):
        random.Random(2026).shuffle(items)
        ok, f = {p: [] for p in PENALTIES}, {p: [] for p in PENALTIES}
        for i, (prompt, gold) in enumerate(items[:n], 1):
            for p in PENALTIES:
                a = ask(url, prompt, 40 if name == "xquad_tr" else 3, p)
                if name == "xquad_tr":
                    ok[p].append(any(norm(a) == norm(g) for g in gold)); f[p].append(max(f1(a, g) for g in gold))
                else:
                    ok[p].append(a[:1] == gold)
            if i % 20 == 0:
                print(name, i, {p: sum(v) for p, v in ok.items()}, flush=True)
        r = {"n": len(ok[1.0]), "correct": {str(p): sum(v) for p, v in ok.items()}, "mcnemar_p": round(mcnemar(ok[1.1], ok[1.0]), 5)}
        if name == "xquad_tr":
            r["mean_f1"] = {str(p): round(100 * sum(v) / len(v), 1) for p, v in f.items()}
        res[name] = r
        json.dump(res, open(out, "w", encoding="utf-8"), indent=1)
    print("[done]", json.dumps(res))


if __name__ == "__main__":
    main()
