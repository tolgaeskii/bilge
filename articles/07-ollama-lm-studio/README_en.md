# Running Bilge in Ollama and LM Studio

*Tolga Eski · December 14, 2026 · [Türkçe](README.md)*

> **Problem:** GGUF files that carry Bilge's own pre-tokenizer rule do not open in Ollama 0.40.22 or LM Studio 0.4.30 (llama.cpp engine 2.86.0).
> **Solution:** We made separate files that open in these apps and do not split Turkish apostrophe suffixes.
> **Number:** Tokens that differ from the official split: 2.25% with the common Llama 3 workaround, **0.024%** with ours.

## Why they don't open

A GGUF file stores its pre-tokenizer rule by name. The name `bilge` was added to llama.cpp on December 11, 2026. Ollama and LM Studio ship their own copy of llama.cpp, and those copies are older. When they see a name they don't know, they refuse the file. This was [reported](https://github.com/lmstudio-ai/lmstudio-bug-tracker/issues/2756) to LM Studio on December 12.

## The known workaround and its cost

If the name is set to `llama-bpe`, the file opens. But that rule was written for English contractions and splits "Ankara'da" ("in Ankara") into `Ankara + 'd + a`. In [our measurement](../01-kesme-ekleri/README_en.md) this cost 3.8% more bits per character on Turkish text.

## Our method

Bilge's vocabulary already contains suffixes such as `'da`, `'den` and `'te` as single tokens. We marked the 51 suffixes that the Llama 3 rule breaks as user-defined tokens. llama.cpp looks for these **before** applying the rule, so they stay whole. The weights and token ids do not change.

On 540,000 characters of Turkish Wikipedia:

| File | Tokens that differ from the official split |
|---|---:|
| `llama-bpe` | 2.252% |
| `llama-bpe` + protected suffixes | **0.024%** |

## Tested in the real apps

On CPU, with 40 copying prompts:

| App | Regular file | Compatible file |
|---|---|---|
| Ollama 0.40.22 | Did not open | Opened, 39/40 |
| LM Studio 0.4.30 | Did not open | Opened; 39/40 with repeat penalty 1.0, **0/40** with the app's default |

**In LM Studio you need to change one setting.** The app used its own repeat penalty instead of the value in the file, and the model could not write numbers exactly. Set **Repeat Penalty** to 1.0 or turn it off in the model settings; over the API, send `"repeat_penalty": 1.0`. [Post 6](../06-tekrar-cezasi/README_en.md) explains why. Ollama needed no extra setting.

The source code of KoboldCpp 1.126.2, Jan and llama-cpp-python also lacks `bilge` and has `llama-bpe`. We expect the compatible files to open there too, but have not tried.

## Which file should I download?

- **Ollama, LM Studio or an older llama.cpp:** a file with `compat` in its name.
- **llama.cpp b13209 or newer:** the regular file.

```bash
ollama run hf.co/tolgaeskii/Pinn-Bilge-9B-GGUF:Pinn-Bilge-9B-compat-Q4_K_M.gguf
```

This is a base model; it has not been trained for chat.

## For your own files

To apply the same method to a GGUF derived from Bilge, use `scripts/make_compat.py`. It checks that the weights have not changed.

## Limits

- The difference is not zero: some rare suffixes may still split differently.
- Once these apps update, the regular files will open too. Use those then.

---

*Independent community project, not affiliated with TÜBİTAK or TÜBİTAK BİLGEM. Built with Bilge: https://bilge.gov.tr/license*
