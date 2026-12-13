"""Same weights, different pre-tokenizer: bits per character on Turkish text.

    python pre_effect.py <model Q8_0.gguf> <text.txt> <llama.cpp bin dir> <Bilge tokenizer.json> out.json
Makes temporary copies of the GGUF with tokenizer.ggml.pre = llama-bpe / qwen35 (weights unchanged), runs
llama-perplexity on each, and normalizes by characters (token counts differ between rules, so per-token PPL alone
is not comparable). Requires the gguf package from a llama.cpp checkout with Bilge support, and tokenizers.
"""
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import gguf
from tok_wiki import RULES, tokenizer


def with_pre(src, dst, pre):
    r = gguf.GGUFReader(src)
    w = gguf.GGUFWriter(dst, arch=r.fields["general.architecture"].contents(), endianess=r.endianess)
    for f in r.fields.values():
        if f.name == "general.architecture" or f.name.startswith("GGUF."):
            continue
        v = pre if f.name == "tokenizer.ggml.pre" else f.contents()
        if f.types[0] == gguf.GGUFValueType.ARRAY:
            w.add_key_value(f.name, v, f.types[0], sub_type=f.types[-1])
        else:
            w.add_key_value(f.name, v, f.types[0])
    for t in r.tensors:
        w.add_tensor_info(t.name, t.data.shape, t.data.dtype, t.data.nbytes, t.tensor_type)
    w.write_header_to_file(); w.write_kv_data_to_file(); w.write_ti_data_to_file()
    for t in r.tensors:
        w.write_tensor_data(t.data)
    w.close()


def ppl(binary, model, text):
    p = subprocess.run([str(binary), "-m", str(model), "-f", str(text), "-ngl", "99", "-c", "512", "-b", "512"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    m = re.search(r"Final estimate: PPL = ([\d.]+)", p.stdout + p.stderr)
    if not m:
        raise RuntimeError("llama-perplexity failed")
    return float(m.group(1))


def main(model, text, bindir, tok_json, out):
    exe = Path(bindir) / ("llama-perplexity.exe" if sys.platform == "win32" else "llama-perplexity")
    tj = Path(tok_json).read_text(encoding="utf-8")
    chars = len(Path(text).read_text(encoding="utf-8"))
    rows = {}
    with tempfile.TemporaryDirectory() as tmp:
        for pre in ("bilge", "llama-bpe", "qwen35"):
            m = Path(model) if pre == "bilge" else Path(tmp) / f"{pre}.gguf"
            if pre != "bilge":
                with_pre(model, m, pre)
            n = len(tokenizer(tj, RULES.get(pre)).encode(Path(text).read_text(encoding="utf-8")).ids)
            v = ppl(exe, m, text)
            rows[pre] = {"ppl": v, "tokens": n, "chars": chars, "bits_per_char": round(n * math.log2(v) / chars, 4)}
            if pre != "bilge":
                m.unlink()
    for pre in rows:
        rows[pre]["increase_%"] = round(100 * (rows[pre]["bits_per_char"] / rows["bilge"]["bits_per_char"] - 1), 2)
    print(json.dumps(rows, indent=1))
    json.dump(rows, open(out, "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:6])
