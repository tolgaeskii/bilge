# The wrong pre-tokenizer costs Turkish more than 4-bit quantization: measuring Bilge-9B GGUFs

*Tolga Eski, December 2026*

TÜBİTAK BİLGEM released Bilge, an open-weight Turkish language model family, on December 11, 2026. Within a day there were about 30 GGUF versions of the 9B model on Hugging Face. I read the headers of 29 of them. Nine store a pre-tokenizer rule that is not Bilge's own.

Those files load and produce text. They also predict Turkish measurably worse, and nothing warns the user.

**In short**

- With the same weights, the Llama 3 rule costs 3.8% more bits per character on Turkish text. The Qwen 3.5 rule costs 14.5%.
- Going from Q8_0 to Q4_K_M costs about 0.6% on the same text.
- The pre-tokenizer fix is one metadata field. No new download and no retraining. Check the repetition penalty default separately (see the update at the end).
- I also measured 27 quants of the model, made with a Turkish importance matrix.

## One branch in a regular expression

Before a tokenizer maps text to its vocabulary, a regular expression cuts the text into rough chunks. Llama 3's expression starts with a branch for English contractions:

```
(?i:'s|'t|'re|'ve|'m|'ll|'d)|[^\r\n\p{L}\p{N}]?\p{L}+|...
```

Bilge uses the same expression without that branch. In Turkish, a suffix follows a proper name after an apostrophe: "Ankara'da" means "in Ankara", "İstanbul'dan" means "from Istanbul". The English branch catches the `'d` and leaves the rest of the suffix on its own.

![How Ankara'da is split by the two rules](https://raw.githubusercontent.com/tolgaeskii/bilge/main/articles/img/01-bolme-light.png)

Bilge saw `Ankara` + `'da` throughout training. Under the Llama 3 rule it gets `Ankara` + `'d` + `a`.

## How it happened

GGUF stores the rule by name in `tokenizer.ggml.pre`. When llama.cpp's converter meets a tokenizer it doesn't recognize, it stops. On release day it didn't recognize Bilge, and [support was merged](https://github.com/ggml-org/llama.cpp/pull/34408) the same day by semihbceylan, who also measured the direction of the effect on a smaller text. Anyone converting before that had to pick a known name, and `llama-bpe` was the usual choice.

| `tokenizer.ggml.pre` | Repositories (December 12) |
|---|---:|
| `bilge` (correct) | 20 |
| `llama-bpe` | 5 |
| `dbrx` | 1 |
| `qwen35` | 1 |
| other | 2 |

## What it costs

I made three copies of one Q8_0 file that differ only in this field and ran them on the same 400,000 characters of Turkish Wikipedia. The rules split the text into different numbers of tokens, so per-token perplexity can't be compared. I used tokens × log2(perplexity) ÷ characters, which is an estimate because `llama-perplexity` scores the second half of each window.

| Rule | Bits per character | Change | Sentences with apostrophes |
|---|---:|---:|---:|
| Bilge | 0.770 | | |
| Llama 3 | 0.800 | +3.8% | +4.3% |
| Qwen 3.5 | 0.882 | +14.5% | +16.8% |

![Increase in loss per character with the wrong rule](https://raw.githubusercontent.com/tolgaeskii/bilge/main/articles/img/01-etki-light.png)

Part of the Qwen 3.5 loss comes from numbers, which that rule splits into single digits.

## Which quant to use

I converted the original safetensors with the correct rule, built an importance matrix from Turkish text ([BILGE-Synthetic-Web](https://huggingface.co/datasets/BILGEM-AI/BILGE-Synthetic-Web)) and compared every quant with BF16 on a different source ([BILGE-Wiki-Tr-Plus](https://huggingface.co/datasets/BILGEM-AI/BILGE-Wiki-Tr-Plus)).

![Size and same-top-token rate for 27 quants](https://raw.githubusercontent.com/tolgaeskii/bilge/main/articles/img/02-kuantlar-light.png)

| Memory | File | Size | Same top token as BF16 |
|---|---|---:|---:|
| 4 GB | Q2_K_S (limited use, small context) | 3.35 GB | 80.3% |
| 8 GB | IQ4_XS | 5.00 GB | 91.7% |
| 8-10 GB | Q4_K_M | 5.53 GB | 92.3% |
| 12 GB | Q5_K_M | 6.44 GB | 93.5% |
| 16 GB and above | Q8_0 | 9.60 GB | 97.3% |

At Q4_K_M, the Turkish importance matrix lowers KL divergence from 0.0213 to 0.0152, a 28.5% reduction at the same size. IQ1 and IQ2 lose a lot: IQ1_S agrees with the full model on only 59.4% of tokens. I would not use them for facts, arithmetic or code.

## If you have a Bilge GGUF

1. Open the metadata and read `tokenizer.ggml.pre`.
2. If it isn't `bilge`, run [`fix_pre.py`](https://github.com/tolgaeskii/bilge/blob/main/scripts/fix_pre.py). It rewrites that field and leaves the weights alone.
3. Use llama.cpp with PR #34408 or newer.

If you fine-tuned Bilge with `transformers`, training used the correct rule. Only the GGUF needs fixing.

## Limits

- The text is Wikipedia. Chat and technical text will have a different share of apostrophes.
- I measured prediction loss on the base model. I did not measure answer quality in chat versions.
- Only the Llama 3 and Qwen 3.5 rules were run through the model. DBRX splits the test text exactly as Llama 3 does. The cost of the two "other" rules was not measured.
- Ollama 0.40.22 and LM Studio 0.4.30 cannot load the regular files; use the `compat` files there.

## Update, December 14, 2026

The base model's `generation_config.json` sets a repetition penalty of 1.1, and llama.cpp's converter copies it into GGUF files as the default. It keeps the model from copying numbers and names exactly. The measurements above use `llama-perplexity`, which does not sample, so they are not affected. Use `--repeat-penalty 1.0`. Details: [post 6](https://github.com/tolgaeskii/bilge/blob/main/articles/06-tekrar-cezasi/README_en.md).

Data, scripts and the longer articles in English and Turkish: [github.com/tolgaeskii/bilge](https://github.com/tolgaeskii/bilge). Files: [tolgaeskii/Pinn-Bilge-9B-GGUF](https://huggingface.co/tolgaeskii/Pinn-Bilge-9B-GGUF).

*Independent community project, not affiliated with, endorsed, tested or certified by TÜBİTAK or TÜBİTAK BİLGEM. Built with Bilge: https://bilge.gov.tr/license*
