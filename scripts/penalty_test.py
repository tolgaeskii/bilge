"""Can the model copy numbers, dates and sentences from the prompt? Runs data/penalty_prompts.json against llama-server.

    llama-server -m <file.gguf> -c 2048 -np 1 --port 8080
    python penalty_test.py ../data/penalty_prompts.json http://127.0.0.1:8080            # use the default stored in the file
    python penalty_test.py ../data/penalty_prompts.json http://127.0.0.1:8080 --penalty 1.0
    options: --temperature 0.6 --top-p 0.9
"""
import argparse
import json
import urllib.request


def post(url, body):
    q = urllib.request.Request(url + "/completion", json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(q, timeout=900) as r:
        return json.load(r)["content"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("prompts")
    p.add_argument("url")
    p.add_argument("--penalty", type=float)
    p.add_argument("--temperature", type=float, default=0.0)
    p.add_argument("--top-p", type=float)
    a = p.parse_args()
    score = {}
    for x in json.load(open(a.prompts, encoding="utf-8"))["prompts"]:
        body = {"prompt": x["prompt"], "n_predict": 60 if x["task"] == "sentence" else 14, "stop": ["\n"], "temperature": a.temperature, "seed": 1}
        if a.penalty is not None:
            body["repeat_penalty"] = a.penalty
        if a.top_p is not None:
            body["top_p"] = a.top_p
        c, e = post(a.url, body).strip(), x["expected"]
        s = score.setdefault(x["task"], [0, 0])
        s[0] += c.startswith(e) and not c[len(e):len(e) + 1].isdigit()
        s[1] += 1
    print(json.dumps({"correct": sum(s[0] for s in score.values()), "total": sum(s[1] for s in score.values()),
                      "by_task": {k: f"{s[0]}/{s[1]}" for k, s in score.items()}}))


if __name__ == "__main__":
    main()
