"""Rewrite tokenizer.ggml.pre in a Bilge GGUF file to "bilge" (weights unchanged).

    python fix_pre.py <input.gguf> <output.gguf>

Requires the gguf package from a llama.cpp checkout that includes Bilge support (PR #34408):
    pip install <llama.cpp>/gguf-py
The output file needs a llama.cpp build with Bilge support to load.
Writes a new file; the input is never modified. Verifies the architecture is qwen3 or llama before writing.
"""
import sys
from pathlib import Path

import gguf


def main(src, dst):
    src, dst = Path(src), Path(dst)
    if dst.exists():
        sys.exit(f"refusing to overwrite {dst}")
    r = gguf.GGUFReader(src)
    arch = r.fields["general.architecture"].contents()
    if arch not in ("qwen3", "llama"):
        sys.exit(f"unexpected architecture {arch!r}; this script is for Bilge models")
    old = r.fields["tokenizer.ggml.pre"].contents() if "tokenizer.ggml.pre" in r.fields else None
    print(f"tokenizer.ggml.pre: {old!r} -> 'bilge'")
    w = gguf.GGUFWriter(dst, arch=arch, endianess=r.endianess)
    for f in r.fields.values():
        if f.name == "general.architecture" or f.name.startswith("GGUF."):
            continue
        value = "bilge" if f.name == "tokenizer.ggml.pre" else f.contents()
        if f.types[0] == gguf.GGUFValueType.ARRAY:
            w.add_key_value(f.name, value, f.types[0], sub_type=f.types[-1])
        else:
            w.add_key_value(f.name, value, f.types[0])
    for t in r.tensors:
        w.add_tensor_info(t.name, t.data.shape, t.data.dtype, t.data.nbytes, t.tensor_type)
    w.write_header_to_file()
    w.write_kv_data_to_file()
    w.write_ti_data_to_file()
    for t in r.tensors:
        w.write_tensor_data(t.data)
    w.close()
    print("written:", dst)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
