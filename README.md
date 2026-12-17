# bilge

Open work on **Bilge**, the open-weight Turkish language model family released by TÜBİTAK BİLGEM: measurements, quantized builds, tooling and, soon, a Turkish chat and tool-use model.

**Built with Bilge** — https://bilge.gov.tr/license

> Independent community project. Not affiliated with, endorsed, tested or certified by TÜBİTAK or TÜBİTAK BİLGEM.

## Articles

| # | Article | Finding |
|---|---|---|
| 1 | How Bilge reads Turkish apostrophe suffixes ([EN](articles/01-kesme-ekleri/README_en.md) · [TR](articles/01-kesme-ekleri/README.md)) | 7 of 29 community Bilge-9B GGUFs use a pre-tokenizer rule that splits Turkish apostrophe suffixes (2 more differ in other ways); with the same weights this costs 3.8% (Llama 3 rule) to 14.5% (Qwen 3.5 rule) more bits per character on Turkish text. |
| 2 | 27 quantized versions of Bilge-9B ([EN](articles/02-kuantlar/README_en.md) · [TR](articles/02-kuantlar/README.md)) | Every quant from IQ1_S to Q8_0 measured against BF16; a Turkish importance matrix cuts divergence by 28.5% at Q4_K_M. |
| 3 | Which file for which card ([EN](articles/03-kart-rehberi/README_en.md) · [TR](articles/03-kart-rehberi/README.md)) | Practical guide: IQ4_XS for 8 GB, Q5_K_M for 12 GB, Q8_0 for 16 GB+. |
| 4 | What is inside 29 Bilge-9B GGUF repositories ([EN](articles/04-dosya-denetimi/README_en.md) · [TR](articles/04-dosya-denetimi/README.md)) | Identical vocabulary in all 29; 9 use the wrong pre-tokenizer, 24 have no SHA256 list, and only 1 of 10 chat templates accepts tools. |
| 5 | Designing a Turkish safety exam ([EN](articles/05-guvenlik-sinavi/README_en.md) · [TR](articles/05-guvenlik-sinavi/README.md)) | 738 cases with an ability check first: a model that cannot call tools is reported as not measurable, not as safe. |
| 6 | Why Bilge copies numbers wrong ([EN](articles/06-tekrar-cezasi/README_en.md) · [TR](articles/06-tekrar-cezasi/README.md)) | The official default repetition penalty (1.1) keeps the model from copying numbers and sentences: 0/160 with the default, 159/160 with 1.0. 20 of 37 other community GGUF repositories carry it, and so did ours. |
| 7 | Running Bilge in Ollama and LM Studio ([EN](articles/07-ollama-lm-studio/README_en.md) · [TR](articles/07-ollama-lm-studio/README.md)) | Regular Bilge GGUFs do not open there yet. Our compatible files do, and differ from the official split in 0.024% of tokens (2.25% with the common workaround). |
| 8 | Pinn Bilge Kağan Moğilyan compared with other Bilge chat models ([EN](articles/08-karsilastirma/README_en.md) · [TR](articles/08-karsilastirma/README.md)) | The only one of the Bilge-9B chat models we tested that completes tool tasks; 0% fooled by text attacks (others 17-38%), 50/55 history & literature, 58.1% GSM8K-TR. |

## Models

- [tolgaeskii/Pinn-Bilge-9B-GGUF](https://huggingface.co/tolgaeskii/Pinn-Bilge-9B-GGUF): 27 quants + BF16, correct `bilge` pre-tokenizer, Turkish importance matrix, SHA256 list, and compatible files for Ollama and LM Studio.

## Contents

| Folder | |
|---|---|
| `articles/` | write-ups with figures |
| `data/` | raw measurement results |
| `scripts/` | scripts for articles 1, 4, 6 and 7 and the figures; the quantization script and the safety exam cases are not public yet (`fix_pre.py` rewrites the pre-tokenizer field of an existing GGUF) |
| `hf/` | model card source |

Raw data for the measurements is in `data/`. Community GGUF files are untrusted input: open them in an isolated environment.

## License

Code: Apache License 2.0. Bilge models and their derivatives: TÜBİTAK Bilge Community License 1.0 (https://bilge.gov.tr/license). Evaluation text: BILGE-Wiki-Tr-Plus (CC-BY 4.0); calibration text: BILGE-Synthetic-Web (Apache 2.0), both by TÜBİTAK BİLGEM.
