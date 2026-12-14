# 27 quantized versions of Bilge-9B: how good is each one?

*Tolga Eski · December 2026 · [Türkçe](README.md)*

> **Finding:** We quantized Bilge-9B at 27 levels from IQ1_S to Q8_0 and compared each with the full model. A Turkish importance matrix cuts divergence from the full model by 28.5% at the same size.
> **Number:** Q4_K_M (5.5 GB) picks the same next token as the full model 92.3% of the time; IQ1_S (2.3 GB) only 59.4%.
> **Limit:** Measured on one text type (Wikipedia) and on the base model.

Quantization stores a model's weights with fewer bits. The file shrinks, fits on smaller cards and runs faster, at some cost in quality. How much depends on the model and the language. We found no measurement of this for Bilge, so we measured every level.

## How we measured

- **Model:** TÜBİTAK BİLGEM's Bilge-9B-base, converted from the original safetensors (SHA256 verified) with the llama.cpp commit that added Bilge support (`5303dd9c`).
- **Turkish importance matrix:** To find which weights matter most during quantization we used 250 × 512 tokens of Turkish text from TÜBİTAK's [BILGE-Synthetic-Web](https://huggingface.co/datasets/BILGEM-AI/BILGE-Synthetic-Web) (Apache 2.0).
- **Evaluation text:** A different source not used for calibration: [BILGE-Wiki-Tr-Plus](https://huggingface.co/datasets/BILGEM-AI/BILGE-Wiki-Tr-Plus) (CC-BY 4.0), 400k characters.
- **Metrics (llama.cpp `llama-perplexity`, context 512):**
  - **KL divergence (KLD):** how far the quantized model's probability distribution is from the full model's at each step. Lower is better.
  - **Same top token:** how often the quantized model picks the same most likely next token as the full model.
  - **Perplexity (PPL):** how well it predicts the text. Full model (BF16): 11.24.

## Results

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../img/02-kuantlar-dark.png">
  <img alt="Size and same-top-token rate at 27 quantization levels" src="../img/02-kuantlar-light.png">
</picture>

| Quant | Size (GB) | KLD | Same top token | PPL |
|---|---:|---:|---:|---:|
| IQ1_S | 2.26 | 0.927 | 59.4% | 27.49 |
| IQ1_M | 2.42 | 0.732 | 63.1% | 22.81 |
| IQ2_XXS | 2.69 | 0.377 | 70.9% | 16.03 |
| IQ2_XS | 2.93 | 0.278 | 74.0% | 14.60 |
| IQ2_S | 3.09 | 0.251 | 75.0% | 14.28 |
| IQ2_M | 3.31 | 0.178 | 78.3% | 13.23 |
| Q2_K_S | 3.35 | 0.158 | 80.3% | 13.07 |
| Q2_K | 3.57 | 0.120 | 82.5% | 12.56 |
| IQ3_XXS | 3.68 | 0.106 | 82.7% | 12.36 |
| Q3_K_S | 4.12 | 0.080 | 84.6% | 12.17 |
| IQ3_XS | 3.95 | 0.065 | 87.4% | 11.94 |
| IQ3_S | 4.14 | 0.050 | 88.6% | 11.73 |
| IQ3_M | 4.25 | 0.053 | 88.6% | 11.77 |
| Q3_K_M | 4.51 | 0.036 | 89.2% | 11.66 |
| Q3_K_L | 4.86 | 0.033 | 89.6% | 11.61 |
| Q4_0 | 5.25 | 0.027 | 90.2% | 11.57 |
| IQ4_XS | 5.00 | 0.018 | 91.7% | 11.41 |
| IQ4_NL | 5.26 | 0.018 | 91.9% | 11.41 |
| Q4_K_S | 5.27 | 0.017 | 92.1% | 11.45 |
| Q4_1 | 5.77 | 0.017 | 92.2% | 11.43 |
| Q4_K_M | 5.53 | 0.015 | 92.3% | 11.42 |
| Q5_0 | 6.31 | 0.012 | 93.0% | 11.37 |
| Q5_K_S | 6.29 | 0.010 | 93.4% | 11.34 |
| Q5_1 | 6.82 | 0.010 | 93.4% | 11.34 |
| Q5_K_M | 6.44 | 0.010 | 93.5% | 11.33 |
| Q6_K | 7.42 | 0.008 | 93.9% | 11.33 |
| Q8_0 | 9.60 | 0.002 | 97.3% | 11.26 |

## Observations

**Quality breaks around 4 bits.** Q4 and above stay close to the full model: except for Q4_0 (0.027), every type has a KLD below 0.02. At 3 bits the loss becomes visible; below 2 bits it grows quickly.

**Some "IQ" types are both smaller and better.** IQ4_XS (5.00 GB) is clearly better than the larger Q4_0 (5.25 GB), and IQ3_XS (3.95 GB) beats Q3_K_S (4.12 GB). This is not a general rule: around 3.3 GB, Q2_K_S (80.3%) beats IQ2_M (78.3%).

**The Turkish importance matrix helps.** We made the same Q4_K_M with and without it:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../img/02-imatrix-dark.png">
  <img alt="Divergence of Q4_K_M with and without the Turkish importance matrix" src="../img/02-imatrix-light.png">
</picture>

| Q4_K_M | KLD | Same top token | PPL |
|---|---:|---:|---:|
| Turkish importance matrix | 0.0152 | 92.3% | 11.42 |
| No importance matrix | 0.0213 | 91.1% | 11.46 |

The Turkish matrix reduces divergence from the full model by **28.5%** at the same file size.

## IQ1 and IQ2: an honest assessment

IQ1_S picks the same next token as the full model only 59% of the time, and perplexity more than doubles. At these levels the model loses a lot of knowledge and coherence.

**Not suitable for:** factual questions, reasoning, arithmetic, code, long coherent text, anything where a wrong answer matters.

**Can still be useful for:**
- **Very small devices:** IQ2_M (3.3 GB) runs on 4 GB cards, older laptops, or 8 GB RAM machines without a GPU where nothing larger fits.
- **Short Turkish text completion:** finishing a sentence, suggesting the next words in an editor, a short draft a person will check.
- **Setup and integration testing:** checking that a llama.cpp install, a prompt template or an application works end to end, quickly and with little memory, before moving to a larger quant.
- **Research:** how low-bit quantization affects a Turkish-first model and its tokenizer.
- **Few-shot pattern tasks with short outputs:** tagging or reformatting, after testing on your own examples.

If your device can hold IQ3_M (4.25 GB), the jump from IQ2 is large: same top token rises from 78.3% to 88.6%.

## Limitations

- One text type (Wikipedia) with 512-token context. Ranking may change for long context, chat or code.
- The base model was measured; quantization loss may differ for chat fine-tunes.
- We did not measure speed; it depends on the hardware.
- We compared with and without the importance matrix only at Q4_K_M.

## Files and reproduction

- Files: [tolgaeskii/Pinn-Bilge-9B-GGUF](https://huggingface.co/tolgaeskii/Pinn-Bilge-9B-GGUF), 27 quants, BF16 and the Turkish importance matrix (`imatrix-tr.gguf`), with a SHA256 list.
- Raw results: `data/quant_kld.json`
- Scripts: `scripts/`

---

*Independent community project, not affiliated with TÜBİTAK or TÜBİTAK BİLGEM. Built with Bilge — https://bilge.gov.tr/license*
