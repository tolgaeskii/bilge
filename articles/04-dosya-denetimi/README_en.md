# 29 repositories in two days: what is inside the Bilge-9B GGUF files?

*Tolga Eski · December 2026 · [Türkçe](README.md)*

> **Finding:** All 29 repositories carry an identical vocabulary, and nothing in the headers we read looked suspicious. The problems are in settings: 9 use the wrong pre-tokenizer rule and 24 have no SHA256 list.
> **Number:** Of the 10 repositories with a chat template, 1 has a template that supports tools.
> **Limit:** We read the header of one file per repository. We did not examine the weights, and this post does not say the files are safe.

A GGUF file holds more than weights. The vocabulary, pre-tokenizer rule, chat template, stop token and license sit at the start of the file. If one of them is wrong, the model still loads and writes text, and users tend to blame the model.

On December 13, 2026 we read the headers of 29 Bilge-9B GGUF repositories on Hugging Face without downloading weights. Results are aggregated and this post names no repository.

## Results

| Check | Result |
|---|---|
| Vocabulary, token types and merges | identical in 29/29 (compared by hash) |
| Stop token `<\|im_end\|>`, context length 40,960 | same in 29/29 |
| Pre-tokenizer rule `bilge` | correct in 20/29, wrong in 9/29 |
| Chat template present | 10/29 |
| Template accepts tool definitions | 1/29 |
| Importance matrix recorded in the file | 10/29 |
| SHA256 list | 5/29 |
| License in the model card | 29/29 |
| License inside the GGUF | 21/29 |
| Pickle files (`.bin`, `.pt`, `.ckpt`) | 0/29 |
| Script files in the repository | 2/29 (`.sh`; read before running) |
| Local folder paths in metadata | 0/29 |

## What this means

**All repositories carry the same vocabulary.** Remapping a special token to other text is a change that can hide at file level. The hash of all 144,000 entries is the same in 29 repositories.

**A different rule appears in both chat versions and base files.** It is in 4 of the 10 repositories with a chat template and 5 of the 19 without one; the sample is small, so we draw no conclusion from the gap. We measured its cost in the [first post](../01-kesme-ekleri/README_en.md). On December 13 these 9 repositories accounted for 36% of 41,360 downloads.

**The start token can be added twice.** Bilge's start token is `<|im_start|>`, which is also the first token of a ChatML template. In 7 of the 8 repositories that use ChatML, the "add start token automatically" setting is on. If the application does not remove the duplicate, the text begins with two `<|im_start|>` tokens. Whether that happens depends on the application, and we did not measure the effect.

**Tool use is almost absent.** If the template does not pass tool definitions to the model, an application's tool support has nothing to work with. A template that does pass them does not show that the model can use them. That has to be measured separately.

**Verifying a download takes extra work in most repositories.** Hugging Face shows the SHA256 of large files on the file page, but 24 repositories have no ready-made list.

## Short checklist for publishers

1. Set `tokenizer.ggml.pre` to `bilge`.
2. For chat versions, put the template inside the file.
3. If the template begins with `<|im_start|>`, check the automatic start token setting.
4. Add a SHA256 list.
5. Write the license into the GGUF field too.
6. Check the default repetition penalty (`general.sampling.penalty_repeat`); for Bilge it should be 1.0. [Post 6](../06-tekrar-cezasi/README_en.md) explains why.

## Method

Headers were read with HTTP Range requests. Community files were treated as untrusted input, so the reader limits total bytes, string length, array size and number of keys. Chat templates were scanned as text and never executed.

## Limits

- One file per repository (Q4_K_M where available). Other quants in the same repository may differ.
- Behavior hidden in the weights cannot be seen from the header.
- Numbers are from December 13, 2026; repositories may have changed since.

## Reproduce

- Script: `scripts/header_audit.py`
- Results: `data/header_audit.json`

---

*Independent community project, not affiliated with TÜBİTAK or TÜBİTAK BİLGEM. Built with Bilge: https://bilge.gov.tr/license*
