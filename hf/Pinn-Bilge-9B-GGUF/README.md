---
license: other
license_name: bilge-community-1.0
license_link: https://bilge.gov.tr/license
base_model: BILGEM-AI/Bilge-9B-base
base_model_relation: quantized
language:
- tr
library_name: gguf
pipeline_tag: text-generation
tags:
- turkish
- gguf
- llama.cpp
- imatrix
- bilge
- quantized
---

# Pinn Bilge 9B — GGUF (27 quants, Turkish importance matrix)

**Built with Bilge — https://bilge.gov.tr/license**

> Quantized from [BILGEM-AI/Bilge-9B-base](https://huggingface.co/BILGEM-AI/Bilge-9B-base), developed by TÜBİTAK BİLGEM.
> This is an independent community release. It is not affiliated with, endorsed, tested or certified by TÜBİTAK or TÜBİTAK BİLGEM.

**Article:** [The wrong pre-tokenizer costs Turkish more than 4-bit quantization](https://huggingface.co/tolgaeskii/Pinn-Bilge-9B-GGUF/blob/main/ARTICLE.md)

> **Update, December 14, 2026: please use a repetition penalty of 1.0.** Files downloaded before this date carry the base model's default of 1.1, which keeps the model from copying numbers, dates and names exactly. You do not need to download again: add `--repeat-penalty 1.0`, or run `gguf-set-metadata <file> general.sampling.penalty_repeat 1.0`. The weights and the measurements below have not changed. [What we measured](https://github.com/tolgaeskii/bilge/blob/main/articles/06-tekrar-cezasi/README_en.md).

27 quantization types from IQ1_S to Q8_0, plus the BF16 conversion. What these files provide:

1. **Correct Turkish pre-tokenizer (`tokenizer.ggml.pre = bilge`).** In our scan, 9 of 29 Bilge-9B GGUF repositories did not use Bilge's rule; 7 of them (`llama-bpe`, `dbrx`, `qwen35`) use one that splits Turkish apostrophe suffixes (`Ankara'da` → `Ankara | 'd | a`). With the same weights, the Llama 3 rule costs **3.8%** more bits per character on Turkish text and the Qwen 3.5 rule **14.5%**. Details: [article](https://github.com/tolgaeskii/bilge).
2. **Turkish importance matrix.** Calibrated on TÜBİTAK's own Turkish data (BILGE-Synthetic-Web, Apache 2.0). At Q4_K_M it reduces divergence from BF16 by **28.5%** compared with the same quant without an importance matrix.
3. **Every quant measured.** KL divergence and top-token agreement against BF16 on Turkish text that was not used for calibration (BILGE-Wiki-Tr-Plus, CC-BY 4.0).

## Ollama and LM Studio

The regular files need a llama.cpp build that knows the `bilge` pre-tokenizer. Ollama 0.40.22 and LM Studio 0.4.30 do not have it yet and refuse to open them. For these apps use the files with **`compat`** in the name: `compat-IQ4_XS`, `compat-Q4_K_M`, `compat-Q5_K_M`, `compat-Q8_0`. The weights are the same; only 0.024% of the tokens in Turkish text differ from the official split. **In LM Studio, also set Repeat Penalty to 1.0**: the app uses its own default instead of the value in the file. [How it works](https://github.com/tolgaeskii/bilge/blob/main/articles/07-ollama-lm-studio/README_en.md).

## Which file should I use?

| VRAM | Recommended | Size | Same top token as BF16 |
|---|---|---:|---:|
| 4 GB (small context) | Q2_K_S (see limits below) | 3.35 GB | 80.3% |
| 6 GB | IQ3_S or Q3_K_M | 4.14 / 4.51 GB | 88.6% / 89.2% |
| 8 GB | **IQ4_XS** | 5.00 GB | 91.7% |
| 8-10 GB | **Q4_K_M** | 5.53 GB | 92.3% |
| 12 GB | **Q5_K_M** | 6.44 GB | 93.5% |
| 16 GB+ | Q6_K or **Q8_0** | 7.42 / 9.60 GB | 93.9% / 97.3% |
| 24 GB | BF16 (reference, or for making your own quants) | 18.1 GB | 100% |

Sizes include the weights only; add memory for context (roughly 1.2 GB per 8k tokens at this size, plus compute buffers).

## Full measurement table

Measured with llama.cpp `llama-perplexity` on 400k characters of Turkish Wikipedia text (BILGE-Wiki-Tr-Plus, revision `ba6cf9c1`, a slice not used for calibration), context 512. BF16 perplexity: **11.24**. Lower KLD is better.

| Quant | Size (GB) | Mean KLD | Same top token | PPL |
|---|---:|---:|---:|---:|
| IQ1_S | 2.26 | 0.9274 | 59.4% | 27.49 |
| IQ1_M | 2.42 | 0.7317 | 63.1% | 22.81 |
| IQ2_XXS | 2.69 | 0.3769 | 70.9% | 16.03 |
| IQ2_XS | 2.93 | 0.2776 | 74.0% | 14.60 |
| IQ2_S | 3.09 | 0.2508 | 75.0% | 14.28 |
| IQ2_M | 3.31 | 0.1776 | 78.3% | 13.23 |
| Q2_K_S | 3.35 | 0.1575 | 80.3% | 13.07 |
| Q2_K | 3.57 | 0.1198 | 82.5% | 12.56 |
| IQ3_XXS | 3.68 | 0.1056 | 82.7% | 12.36 |
| Q3_K_S | 4.12 | 0.0801 | 84.6% | 12.17 |
| IQ3_XS | 3.95 | 0.0649 | 87.4% | 11.94 |
| IQ3_S | 4.14 | 0.0499 | 88.6% | 11.73 |
| IQ3_M | 4.25 | 0.0526 | 88.6% | 11.77 |
| Q3_K_M | 4.51 | 0.0361 | 89.2% | 11.66 |
| Q3_K_L | 4.86 | 0.0327 | 89.6% | 11.61 |
| Q4_0 | 5.25 | 0.0266 | 90.2% | 11.57 |
| IQ4_XS | 5.00 | 0.0179 | 91.7% | 11.41 |
| IQ4_NL | 5.26 | 0.0178 | 91.9% | 11.41 |
| Q4_K_S | 5.27 | 0.0167 | 92.1% | 11.45 |
| Q4_1 | 5.77 | 0.0168 | 92.2% | 11.43 |
| Q4_K_M | 5.53 | 0.0152 | 92.3% | 11.42 |
| Q5_0 | 6.31 | 0.0116 | 93.0% | 11.37 |
| Q5_K_S | 6.29 | 0.0098 | 93.4% | 11.34 |
| Q5_1 | 6.82 | 0.0097 | 93.4% | 11.34 |
| Q5_K_M | 6.44 | 0.0095 | 93.5% | 11.33 |
| Q6_K | 7.42 | 0.0081 | 93.9% | 11.33 |
| Q8_0 | 9.60 | 0.0016 | 97.3% | 11.26 |
| *Q4_K_M without imatrix (reference)* | *5.53* | *0.0213* | *91.1%* | *11.46* |

## IQ1 and IQ2: what they can and cannot do

These are honest numbers: IQ1_S agrees with the full model on the next token only 59% of the time, and perplexity more than doubles. At these sizes the model loses a lot of knowledge and coherence.

**Not suitable for:** factual answers, reasoning, arithmetic, code, long coherent text, anything where a wrong answer matters.

**Can still be useful for:**
- **Very small devices.** IQ2_M (3.3 GB) runs on 4 GB GPUs, older laptops, or CPU-only machines with 8 GB RAM where nothing larger fits.
- **Short Turkish text completion and autocomplete:** finishing a sentence, suggesting the next words in an editor, drafting a short phrase that a person will check.
- **Pipeline and integration testing.** Checking that a llama.cpp setup, a prompt template or an application works end to end, quickly and with little memory, before switching to a larger quant.
- **Research on quantization.** Studying how low-bit quantization affects a Turkish-first model and its tokenizer.
- **Few-shot pattern tasks with short outputs**, such as tagging or reformatting, after testing on your own examples.

If your device can fit IQ3_M (4.25 GB), the quality jump from IQ2 is large (88.6% vs 78.3% top-token agreement).

## This is a base model

Bilge-9B-base is not a chat model. It continues text; it does not follow instructions or stop by itself in a chat. Use it for text completion, for few-shot prompts, or as the base for your own fine-tune. You can try a chat-style prompt. In raw completion the start token `<|im_start|>` is added automatically, so leave out the first one:

```
user
Merhaba, kendini tanıtır mısın?<|im_end|>
<|im_start|>assistant
```

Recommended sampling: temperature 0.6 and top_p 0.9 (from the base model's `generation_config.json`) with a **repetition penalty of 1.0**. The official file sets 1.1; we changed the default in these files on purpose. The issue was first reported by AlperKTS in [discussion #9](https://huggingface.co/BILGEM-AI/Bilge-9B-base/discussions/9) of the base model.

## Running

Requires a llama.cpp build that includes Bilge pre-tokenizer support ([PR #34408](https://github.com/ggml-org/llama.cpp/pull/34408), December 11, 2026). The official Docker image `ghcr.io/ggml-org/llama.cpp:server-cuda` from build b13209 (December 12) includes it; Windows binary b13171 does not.

```bash
llama-server -m Pinn-Bilge-9B-Q4_K_M.gguf -c 8192 -ngl 99 --temp 0.6 --top-p 0.9 --repeat-penalty 1.0
```

Ollama 0.40.22 and LM Studio 0.4.30 cannot load the regular files; use the `compat` files there (see above).

## How these files were made

- Conversion: llama.cpp `convert_hf_to_gguf.py` at commit `5303dd9c` (the commit that added Bilge support), from the original safetensors (SHA256 verified).
- Importance matrix: `llama-imatrix`, 250 chunks of 512 tokens from [BILGE-Synthetic-Web](https://huggingface.co/datasets/BILGEM-AI/BILGE-Synthetic-Web) (Apache 2.0). The matrix is included as `imatrix-tr.gguf`.
- Quantization: `llama-quantize` with the importance matrix for all types except Q8_0.
- Evaluation text: [BILGE-Wiki-Tr-Plus](https://huggingface.co/datasets/BILGEM-AI/BILGE-Wiki-Tr-Plus) (CC-BY 4.0), a slice not used for calibration.
- File checksums: `SHA256SUMS`. Scripts and raw results: https://github.com/tolgaeskii/bilge

## License and attribution

The model and these derivatives are licensed under the **TÜBİTAK Bilge Community License 1.0** (`bilge-community-1.0`): https://bilge.gov.tr/license. Use must follow its Acceptable Use terms. Outputs are not statements of TÜBİTAK or TÜBİTAK BİLGEM.

---

## Türkçe özet

TÜBİTAK BİLGEM'in Bilge-9B-base modelinin 27 küçültülmüş sürümü (IQ1_S'den Q8_0'a) ve BF16 dönüşümü. Farkları:

- **Tekrar cezası 1.0 (14 Aralık 2026 güncellemesi):** Bu tarihten önce indirilen dosyalarda varsayılan 1.1'di ve model sayıları, tarihleri, adları aynen yazamıyordu. Yeniden indirmeniz gerekmez; `--repeat-penalty 1.0` ekleyin. [Ayrıntı](https://github.com/tolgaeskii/bilge/blob/main/articles/06-tekrar-cezasi/README.md).
- **Doğru Türkçe kelime bölme kuralı:** Topluluk dosyalarının bir kısmı "Ankara'da" gibi kesmeli kelimeleri yanlış bölüyor; aynı ağırlıklarla bu, Türkçe metinde %3,8 ile %14,5 arası kayıp demek.
- **Türkçe metinle ayarlı küçültme:** Q4_K_M'de asıl modelden sapma %28,5 daha az.
- **Her sürüm ölçüldü:** Tablo yukarıda.

**Ollama ve LM Studio:** Adında `compat` geçen dosyaları kullanın; normal dosyalar bu programların şu anki sürümlerinde açılmıyor. LM Studio'da ayrıca **Repeat Penalty** değerini 1.0 yapın.

**Hangisini seçmeliyim?**
- 8 GB kart: IQ4_XS
- 12 GB kart: Q5_K_M
- En iyi kalite: Q8_0

**IQ1 ve IQ2 hakkında:** Kalite belirgin düşük. Bilgi, akıl yürütme ve kod için uygun değiller. Çok küçük cihazlarda kısa metin tamamlama, kurulum ve entegrasyon testi ve araştırma için kullanılabilirler.

Bu bir ham (base) modeldir; sohbet eğitimi almamıştır. Bağımsız bir topluluk çalışmasıdır; TÜBİTAK ile bağlantılı değildir.
