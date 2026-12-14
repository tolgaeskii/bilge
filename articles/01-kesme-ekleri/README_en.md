# How Bilge reads Turkish apostrophe suffixes: a hidden mismatch in community GGUF files

*Tolga Eski · December 2026 · [Türkçe](README.md)*

> **Finding:** 9 of 29 community GGUF repositories of Bilge-9B do not use Bilge's own pre-tokenizer rule; in 7 of them the rule splits Turkish apostrophe suffixes.
> **Number:** With the same weights, the rules in those 7 repositories mean 3.8% to 14.5% worse prediction per character on Turkish text.
> **Limit:** Measured on Wikipedia text; the effect on chat quality was not measured directly.

TÜBİTAK BİLGEM's Bilge model splits Turkish text with its own pre-tokenizer rule. That rule keeps the suffix of an apostrophe word, such as "Ankara'da" ("in Ankara") or "İstanbul'dan" ("from Istanbul"), together as one piece. Some of the GGUF files uploaded to Hugging Face in the first day after Bilge's release replace that rule with one written for English. In those files the model sees text split differently from how it was trained, and it predicts Turkish measurably worse.

This post describes the difference, how common it is, how much it costs and how to fix it. All measurements, and the scripts to reproduce them, are in this repository.

## Summary

- Bilge's pre-tokenizer rule is Llama 3's rule with the branch that splits off English contractions (`'s`, `'t`, `'re`, `'ve`, `'m`, `'ll`, `'d`) removed. That is the right choice for Turkish, where suffixes starting with `d`, `t`, `s` and `m` after an apostrophe are very common.
- With the Llama 3 rule, "Ankara'da" is split as `Ankara | 'd | a`. With Bilge's own rule it is `Ankara | 'da`.
- In a 1.38-million-word sample of TÜBİTAK's own Turkish Wikipedia dataset, **3.8%** of words contain an apostrophe. The Llama 3 rule splits **32.1%** of those differently from Bilge.
- Running the same weights with both rules, the wrong rule costs **3.8%** (Llama 3) and **14.5%** (Qwen 3.5) more bits per character on Turkish text.
- **9 of 29** Bilge-9B GGUF repositories on Hugging Face do not use Bilge's rule. Together they account for about **45%** of downloads, including the two most downloaded chat fine-tunes.

## Background: why the pre-tokenizer rule matters

A language model reads text in pieces, not letters. The text is first cut into rough chunks by a regular expression, and those chunks are then mapped to units in the model's vocabulary. The model sees text split by this rule throughout training. If a different rule is applied at inference time, the model meets sequences of pieces it rarely or never saw during training.

The rule in Bilge's `tokenizer.json`:

```
[^\r\n\p{L}\p{N}]?\p{L}+|\p{N}{1,3}| ?[^\s\p{L}\p{N}]+[\r\n]*|\s*[\r\n]+|\s+(?!\S)|\s+
```

Llama 3's rule adds an English contraction branch at the front:

```
(?i:'s|'t|'re|'ve|'m|'ll|'d)|[^\r\n\p{L}\p{N}]?\p{L}+|...
```

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../img/01-bolme-dark.png">
  <img alt="How Ankara'da is split by the Bilge and Llama 3 rules" src="../img/01-bolme-light.png">
</picture>

That branch correctly separates English contractions like "it's" or "we'd". In Turkish it catches the `'d` in "Ankara'da" and leaves the rest of the suffix (`a`) as a separate piece.

## Why so many files use the wrong rule

A GGUF file stores the pre-tokenizer rule by name in the `tokenizer.ggml.pre` field. llama.cpp's conversion script stops with an error when it meets a tokenizer it does not recognize. When Bilge was released on December 11, llama.cpp did not know Bilge's rule. Support was added the same day ([PR #34408](https://github.com/ggml-org/llama.cpp/pull/34408) by semihbceylan; yimila proposed the rule first). That PR had already measured the direction of the effect on a smaller text: perplexity of a Q4_K_M rose from 12.65 to 14.67. The last Windows binary release that day (b13171) predates it; the first official Docker image with support is b13209 from December 12.

People preparing files in the first hours replaced the rule with a known name so the conversion would run. The most common choice was `llama-bpe` (the Llama 3 rule). Some files use `dbrx` or `qwen35`. On Turkish text, `dbrx` gives exactly the same result as the Llama 3 rule.

## Measurement 1: how differently is the text split?

**Text.** A contiguous slice of TÜBİTAK BİLGEM's [BILGE-Wiki-Tr-Plus](https://huggingface.co/datasets/BILGEM-AI/BILGE-Wiki-Tr-Plus) dataset (CC-BY 4.0, revision `ba6cf9c1`): 2,563 articles, 10.55 million characters, 1,379,987 words.

**Method.** Bilge-9B's vocabulary and merges were kept fixed; only the regular expression was changed. Every word and every article was split with both rules and compared, using the Hugging Face `tokenizers` library.

| Rule | Name in GGUF | Words split differently | Difference on apostrophe words | Total pieces |
|---|---|---:|---:|---:|
| Bilge (correct) | `bilge` | — | — | 2,211,196 |
| Llama 3 | `llama-bpe` | 1.22% | 32.1% | +0.76% |
| DBRX | `dbrx` | 1.22% | 32.1% | +0.76% |
| Qwen 3.5 | `qwen35` | 4.31% | 36.8% | +4.97% |

With the Llama 3 and DBRX rules, 99% of the words that split differently contain an apostrophe; with Qwen 3.5 the share is 32%. The most often broken are `'da`, `'de`, `'te`, `'dan`, `'den`, `'daki`, `'ta`, `'deki`, `'dir`, `'ten`. The Qwen 3.5 rule also splits numbers into single digits: Bilge splits "1450" as `145 | 0`, the Qwen 3.5 rule as `1 | 4 | 5 | 0`.

| Sentence | Bilge rule | Llama 3 rule |
|---|---|---|
| Ankara'da yaşıyorum ("I live in Ankara") | `Ankara` `'da` | `Ankara` `'d` `a` |
| İstanbul'dan geldim ("I came from Istanbul") | `İstanbul` `'dan` | `İstanbul` `'d` `an` |
| Türkiye'nin başkenti Ankara'dır ("Ankara is Türkiye's capital") | `Ankara` `'dır` | `Ankara` `'d` `ır` |
| 11 Aralık'ta yayınlandı ("released on 11 December") | `Aralık` `'ta` | `Aralık` `'t` `a` |

## Measurement 2: how much does it cost?

**Method.** We made three copies of the same Q8_0 file. The weights are identical; only `tokenizer.ggml.pre` differs (`bilge`, `llama-bpe`, `qwen35`). Each copy was run with llama.cpp `llama-perplexity` on the same Turkish text: 400k characters from the Wikipedia set that do not overlap the first measurement, plus a 212k-character subset made only of sentences containing apostrophe words.

Because the rules split the same text into a different number of pieces, per-token perplexity is not directly comparable. We therefore report **bits per character**: tokens × log2(perplexity) ÷ characters. `llama-perplexity` scores the second half of each 512-token window, so this is an estimate. Lower is better.

| Rule | General text (bits/char) | Change | Apostrophe sentences (bits/char) | Change |
|---|---:|---:|---:|---:|
| Bilge (correct) | 0.770 | — | 0.800 | — |
| Llama 3 (`llama-bpe`) | 0.800 | **+3.8%** | 0.835 | **+4.3%** |
| Qwen 3.5 (`qwen35`) | 0.882 | **+14.5%** | 0.934 | **+16.8%** |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../img/01-etki-dark.png">
  <img alt="Increase in loss per character with the wrong rule" src="../img/01-etki-light.png">
</picture>

The wrong rule does not only split text differently; it makes the model worse at predicting Turkish. The loss is larger in sentences with apostrophe words. Part of the Qwen 3.5 loss comes from splitting numbers into single digits.

For comparison: on the same text, going from Q8_0 to Q4_K_M raises the loss per character by only about 0.6%. The Llama 3 rule costs about six times as much as going from Q8_0 to Q4_K_M (58% of the size).

## State of the files on Hugging Face

As of December 12, 2026 we read the `tokenizer.ggml.pre` field of the 29 Bilge-9B GGUF repositories on Hugging Face that use the Qwen3 architecture, reading only the file header, without downloading weights.

| `tokenizer.ggml.pre` | Repositories | Downloads |
|---|---:|---:|
| `bilge` (correct) | 20 | 11,175 |
| `llama-bpe` | 5 | 6,821 |
| `dbrx` | 1 | 1,444 |
| `qwen35` | 1 | 645 |
| other (`ufakzeka`, `zonos3`) | 2 | 221 |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../img/01-repolar-dark.png">
  <img alt="Pre-tokenizer and download distribution of Bilge-9B GGUF repositories" src="../img/01-repolar-light.png">
</picture>

Repository and download counts per rule are in `data/pre_scan.json`. We do not name repositories.

## What to do

**Users.** Check the `tokenizer.ggml.pre` field of the Bilge GGUF you downloaded. If it is not `bilge`, the model sees Turkish input split differently from how it was trained. Files with `bilge` need a llama.cpp build with Bilge support. Our files with the correct rule, measured at 27 quantization levels: [Pinn-Bilge-9B-GGUF](https://huggingface.co/tolgaeskii/Pinn-Bilge-9B-GGUF).

**People publishing files.** Current llama.cpp recognizes Bilge's rule; reconverting is enough. To fix a file without reconverting, `scripts/fix_pre.py` rewrites only that field and does not touch the weights.

**People fine-tuning.** If the chat or instruction training was done with Hugging Face `transformers` and the original `tokenizer.json`, the model saw Bilge's correct rule during training. The problem appears only in the GGUF file, so the fix needs no retraining: only the field in the GGUF file has to change.

## Limitations

- The text is Wikipedia. Chat, news or technical text may contain a different share of apostrophe words, and so a different loss.
- We measured quality as prediction loss per character. We did not measure the effect on answer quality of chat models directly, for example with a question-answering benchmark.
- The measurement used the base model (Bilge-9B-base). Chat fine-tunes should be affected in the same direction, but the size was not measured.
- We have not yet verified which applications (Ollama, LM Studio and others) open files with `bilge` without problems.

## Reproduce

- Tokenization comparison: `scripts/tok_wiki.py`
- Quality effect: `scripts/pre_effect.py`
- Hugging Face scan: `scripts/pre_scan.py`
- Results: `data/tokenizer_wiki.json`, `data/pre_effect_bpc.json`, `data/pre_scan.json`

---

*Independent community project, not affiliated with TÜBİTAK or TÜBİTAK BİLGEM. Built with Bilge — https://bilge.gov.tr/license*
