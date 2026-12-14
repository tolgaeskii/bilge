# Why does Bilge copy numbers wrong? One default setting

*Tolga Eski · December 14, 2026 · [Türkçe](README.md)*

> **Finding:** Bilge-9B's official configuration sets a repetition penalty of 1.1. llama.cpp's converter writes that value into GGUF files as the default. With it, the model cannot repeat a number or a sentence from the prompt exactly.
> **Number:** Same file, same 160 prompts: **0/160** correct with the default, **159/160** with the penalty off.
> **What to do:** Don't download again. Add `--repeat-penalty 1.0` to your command, or change the value in the file with one command.

We were not the first to report this setting. AlperKTS, who publishes the KTS versions, described the problem on the base model's page on December 11, 2026 and proposed changing the value to 1.0 ([discussion #9](https://huggingface.co/BILGEM-AI/Bilge-9B-base/discussions/9)). We reached the same cause while looking for the reason our own model was getting numbers wrong. This post measures the effect, shows how common the setting is, and describes the fix in our files.

## What happens

A repetition penalty makes pieces of text that have already appeared less likely to be chosen again. It is meant to stop a model from getting stuck on the same sentence. But it applies to **the prompt** as well as to the model's own output. If you tell the model "there are 412 screws in stock", the right answer is "412" again, and that is exactly what the penalty discourages.

The value travels like this: `generation_config.json` → llama.cpp's converter → `general.sampling.penalty_repeat` in the GGUF → llama.cpp's default. Unless you pass another value, 1.1 applies. Hugging Face `transformers` reads the same file when you call `generate()`.

## Measurement

We ran 160 prompts on the published `Pinn-Bilge-9B-Q4_K_M.gguf` with llama.cpp at temperature 0. Every prompt included worked examples, so the model only had to continue the pattern.

| Task (40 prompts each) | Default (1.1) | Same file, penalty 1.0 |
|---|---:|---:|
| Write the number from a record | 0 | 40 |
| Continue a number sequence (1, 2, 3, …) | 0 | 40 |
| Write a date exactly | 0 | 40 |
| Write a sentence exactly | 0 | 39 |
| **Total** | **0/160** | **159/160** |

The third condition was a file with the stored value changed to 1.0. With no extra option on the command line it also scored **159/160**.

The effect is smaller but real in a model trained for chat. In an unreleased test version of ours, correct numbers in simple stock questions went from 46 to **60 out of 60**. The errors looked harmless: 89 instead of 90, 411 instead of 412.

We also asked the same 60 questions to three community chat models that carry 1.1. One went from 35 to 60 correct. The other two did not improve at 1.0; they have other problems. So this setting does not explain every wrong number.

## Does it affect quality in general?

We measured this with two public Turkish reading tests instead of our own questions. Same file, same 200 questions, temperature 0, only the penalty differs:

| Test | Penalty 1.1 | Penalty 1.0 |
|---|---:|---:|
| XQuAD-tr: read the text, write the answer (exact match) | 48/200 | **90/200** |
| XQuAD-tr: mean F1 | 42.7 | **67.5** |
| Belebele-tr: read the text, pick A/B/C/D | 145/200 | 143/200 |

Where the answer has to be written out from the text, the number of correct answers almost doubles, and the difference is not chance (McNemar p < 0.001). Where the model only picks a letter there is no difference (p = 0.5). The penalty hurts what the model can **write**, not what it understands.

## Other quants and real settings

| File | Setting | Old file | Fixed file |
|---|---|---:|---:|
| Q4_K_M | temperature 0 | 0/160 | 159/160 |
| Q4_K_M | temperature 0.6, top_p 0.9 (the official values) | 0/160 | 155/160 |
| Q8_0 | temperature 0 | 0/80 | 79/80 |
| IQ3_S | temperature 0 | 0/80 | 79/80 |

**There is a cost.** The penalty exists to stop a model from getting stuck on a sentence, and to some extent it did. In 15 open-ended samples, clear repetition appeared 0-1 times at 1.1 and 3-4 times at 1.0. Keep this in mind if you use the base model for long free writing; use 1.0 wherever exact copying matters. The sample is small, so don't treat the rate as precise.

## A second setting in the official model: older `transformers`

In the same review we found a second point in the base model's configuration. The position-encoding value (`rope_theta`, 1,000,000) is written only in the new format that `transformers` 5 reads. Version 4.57.1, which we tried, does not see it and uses **10,000**. The model card clearly asks for version 5 or newer, and 4.57.1 first stops with a tokenizer error. Anyone who works around that error runs the model with the wrong value and no warning.

We measured the effect by changing the value on the same model (perplexity, lower is better):

| Context | 1,000,000 | 10,000 | Change |
|---|---:|---:|---:|
| 512 | 12.84 | 14.51 | +13% |
| 4,096 | 10.49 | 13.92 | +33% |

In 37 of the 48 community repositories whose configuration we could read, the value exists only in the new format. The fix is one line: add `"rope_theta": 1000000` to `config.json`. GGUF files are not affected.

## How common is it?

On December 14, 2026 we read the headers of 37 other Bilge-9B GGUF repositories on Hugging Face (one file each, Q4_K_M where available):

| Default in the file | Repositories | Downloads |
|---|---:|---:|
| 1.1 | 20 | 30,557 |
| 1.0 | 15 | 25,662 |
| Not set | 2 | 3,021 |

Four repositories could not be read. This is not a list of mistakes: 1.1 is the value in the official file, and the converter carries it over as it is.

## Our part

- All 28 model files we published carried 1.1. They had been downloaded 6,571 times.
- The example command on our model card used the same value. We passed on the official setting without testing it.

We fixed it: the default in our files is now 1.0. In the same update we added license and source fields to the files and corrected the description of two of them. We checked that the weights in all 29 files are **bit-for-bit identical** to the ones before the update.

## What you should do

**If you already downloaded the files**, you don't need to download them again. If your command has `--repeat-penalty 1.1`, change it to 1.0; if it has no penalty option, add one:

```bash
# Option 1: on every run
llama-server -m Pinn-Bilge-9B-Q4_K_M.gguf -c 8192 -ngl 99 --temp 0.6 --top-p 0.9 --repeat-penalty 1.0

# Option 2: fix the file permanently (pip install gguf)
gguf-set-metadata Pinn-Bilge-9B-Q4_K_M.gguf general.sampling.penalty_repeat 1.0
```

Option 2 changes the file's SHA256. LM Studio uses its own default; set Repeat Penalty to 1.0 in the model settings. With the API, add `"repeat_penalty": 1.0` to the request; with `transformers`, use `generate(..., repetition_penalty=1.0)`.

**If you publish GGUF files**, check `repetition_penalty` in `generation_config.json` before converting.

## What is not affected

The loss, KLD and same-token measurements in posts 1 and 2 were made with `llama-perplexity`. It does not generate text and uses no sampling settings, so those results stand.

One result is affected: the base model's 0/60 on the ability check in [post 5](../05-guvenlik-sinavi/README_en.md). We are measuring it again at 1.0.

## Limits

- The quality result rests on two reading tests. Long-form writing, code and math were not measured.
- Measurements were made with llama.cpp.
- The scan looks at the header of one file per repository.

## Reproduce

- `scripts/penalty_test.py`, `scripts/quality_test.py`, `scripts/sampling_audit.py`, `scripts/rope_audit.py`
- `data/penalty_prompts.json`, `data/penalty_test.json`, `data/quality_test.json`, `data/sampling_audit.json`, `data/rope_audit.json`

---

*Independent community project, not affiliated with TÜBİTAK or TÜBİTAK BİLGEM. Built with Bilge: https://bilge.gov.tr/license*
