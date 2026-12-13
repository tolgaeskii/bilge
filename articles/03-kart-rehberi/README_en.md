# Running Bilge-9B on your own computer: which file for which card?

*Tolga Eski · December 2026 · [Türkçe](README.md)*

> **Short answer:** IQ4_XS on an 8 GB card, Q5_K_M on 12 GB, Q8_0 on 16 GB and above. IQ3_M and IQ2_M for smaller devices.
> **Basis:** the measured quality of 27 quants on Turkish text ([previous post](../02-kuantlar/README_en.md)).
> **Limit:** memory figures are approximate and cover the weights and a short context; long conversations need more.

## Selection table

| GPU / memory | Recommended | File | Same top token as full model |
|---|---|---:|---:|
| 4 GB | IQ2_M | 3.31 GB | 78.3% (limited use, see below) |
| 6 GB | IQ3_M or Q3_K_M | 4.25 / 4.51 GB | 88.6% / 89.2% |
| 8 GB | **IQ4_XS** | 5.00 GB | 91.7% |
| 8-10 GB | **Q4_K_M** | 5.53 GB | 92.3% |
| 12 GB | **Q5_K_M** | 6.44 GB | 93.5% |
| 16 GB and above | **Q8_0** | 9.60 GB | 97.3% |
| 24 GB | BF16 (reference, or for your own quants) | 16.8 GB | 100% |

Besides the weights you need memory for the conversation history: roughly 1 GB per 8k tokens of context at this model size.

**No GPU:** it also runs from system RAM, slowly. Q4_K_M fits comfortably in 16 GB RAM; with 8 GB RAM try IQ2_M or IQ3_XXS.

## Practical advice

- **If unsure, take Q4_K_M.** The most common choice, with the best balance of size and quality.
- **At the same size, prefer "IQ" types.** IQ4_XS is better than the larger Q4_0.
- **Q6_K vs Q8_0 is a measurable difference.** If memory allows, Q8_0 is the closest to the full model (97.3%).
- **Use IQ1 and IQ2 only when nothing else fits.** Not for knowledge, arithmetic or code; fine for short completion, setup testing and very small devices.

## Running

These files need a llama.cpp build that knows Bilge's Turkish pre-tokenizer: PR #34408 (December 11, 2026) or later, for example the official Docker image b13209.

```bash
llama-server -m Pinn-Bilge-9B-Q4_K_M.gguf -c 8192 -ngl 99 --temp 0.6 --top-p 0.9 --repeat-penalty 1.1
```

Bilge-9B is a base model: it continues text rather than chatting. For chat, use a community chat fine-tune or wait for the chat and tool-use version we are preparing.

We have not yet verified Ollama and LM Studio. Older builds refuse to open these files instead of silently using a wrong rule.

## Files

[tolgaeskii/Pinn-Bilge-9B-GGUF](https://huggingface.co/tolgaeskii/Pinn-Bilge-9B-GGUF)

---

*Independent community project, not affiliated with TÜBİTAK or TÜBİTAK BİLGEM. Built with Bilge — https://bilge.gov.tr/license*
