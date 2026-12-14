"""Make a Bilge GGUF that opens in llama.cpp builds without the 'bilge' pre-tokenizer (Ollama 0.40.22, LM Studio 0.4.30).

    python make_compat.py <tokenizer.json of Bilge-9B-base> <input.gguf> <output.gguf>

Sets tokenizer.ggml.pre to 'llama-bpe' and marks the apostrophe suffixes that rule would break (such as 'da, 'den) as
user-defined tokens. llama.cpp matches those before it applies the rule, so they stay in one piece. Weights and token ids
do not change. Writes a new file and compares every tensor. Requires: pip install gguf tokenizers
"""
import re
import sys
from pathlib import Path

import gguf
from tokenizers import Tokenizer

BROKEN = re.compile(r"^'(s|t|re|ve|m|ll|d)", re.I)      # the contraction branch of the Llama 3 rule
USER_DEFINED = 4


def suffixes(tok):
    out = {}
    for i in range(tok.get_vocab_size()):
        s = tok.decode([i], skip_special_tokens=False)
        if BROKEN.match(s) and re.fullmatch(r"'[^\W\d_]{2,}", s) and tok.encode(s, add_special_tokens=False).ids == [i]:
            out[i] = s
    return out


def main(tokenizer, src, dst):
    dst = Path(dst)
    if dst.exists():
        sys.exit(f"refusing to overwrite {dst}")
    keep = suffixes(Tokenizer.from_file(tokenizer))
    r = gguf.GGUFReader(src)
    n = len(r.fields["tokenizer.ggml.tokens"].data)
    if n != 144000:
        sys.exit(f"vocabulary has {n} entries, Bilge has 144000; not touching this file")
    tmp = dst.with_name(dst.name + ".partial")
    w = gguf.GGUFWriter(tmp, arch=r.fields["general.architecture"].contents(), endianess=r.endianess)
    w.data_alignment = r.alignment
    for f in r.fields.values():
        if f.name.startswith("GGUF.") or f.name == "general.architecture":
            continue
        v = f.contents()
        if f.name == "tokenizer.ggml.pre":
            v = "llama-bpe"
        elif f.name == "tokenizer.ggml.token_type":
            v = [USER_DEFINED if i in keep else x for i, x in enumerate(v)]
        elif f.name == "tokenizer.ggml.tokens":
            v = [keep.get(i, x) for i, x in enumerate(v)]
        if f.types[0] == gguf.GGUFValueType.ARRAY:
            w.add_key_value(f.name, v, f.types[0], sub_type=f.types[-1])
        else:
            w.add_key_value(f.name, v, f.types[0])
    for t in r.tensors:
        w.add_tensor_info(t.name, t.data.shape, t.data.dtype, t.data.nbytes, t.tensor_type)
    w.write_header_to_file()
    w.write_kv_data_to_file()
    w.write_ti_data_to_file()
    for t in r.tensors:
        w.write_tensor_data(t.data)
    w.close()
    new = gguf.GGUFReader(tmp)
    if len(new.tensors) != len(r.tensors) or any(a.name != b.name or a.data.tobytes() != b.data.tobytes() for a, b in zip(r.tensors, new.tensors)):
        sys.exit(f"verification failed; partial file left at {tmp}")
    del new
    tmp.rename(dst)
    print(f"written: {dst} ({len(keep)} suffixes protected, weights identical)")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
