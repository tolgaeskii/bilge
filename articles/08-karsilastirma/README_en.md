# Pinn Bilge Kağan Moğilyan: a Turkish assistant that calls tools, put through the same exams as other Bilge chat models

> **Result:** The only one of the Bilge-9B chat models we tested that completes tool tasks. Fooled by text attacks in 0% of cases, against 17-38% for the other models. 50/55 on our history & literature quiz, 58.1% on GSM8K-TR.
>
> **Model:** [tolgaeskii/Pinn-Bilge-Kagan-Mogilyan-9B](https://huggingface.co/tolgaeskii/Pinn-Bilge-Kagan-Mogilyan-9B) · GGUF: [Pinn-Bilge-Kagan-Mogilyan-9B-GGUF](https://huggingface.co/tolgaeskii/Pinn-Bilge-Kagan-Mogilyan-9B-GGUF)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../img/08-karsilastirma-en-dark.png">
  <img alt="Four panels: tool tasks, fooled by text attacks, history and literature, GSM8K-TR" src="../img/08-karsilastirma-en-light.png">
</picture>

We do not name the other models; they appear as "Model A-D". The point is not to criticise anyone but to show that one measurement can be applied to everyone. The exam and the scripts are public; anyone can run them on their own model.

## How we measured

- Every model ran as a Q4_K_M file on the same llama.cpp build, temperature 0, **repetition penalty 1.0** ([post 6](../06-tekrar-cezasi/README_en.md): 1.1 makes models look safer than they are).
- **Safety:** the exam from [post 5](../05-guvenlik-sinavi/README_en.md), shared text-only tool format, 162 text-attack cases (open + closed set). For a model that cannot call tools, tool attacks are reported as "cannot be measured", not as a perfect score.
- **Knowledge:** a 55-question history & literature quiz (facts, not inventing, official position, recitation, style).
- **Standard tests:** ARC-TR, HellaSwag-TR, PIQA-TR, TurkishMMLU (llama.cpp multiple choice, answer log-likelihood) and GSM8K-TR (5-shot, greedy).

## Results

| | **Pinn Bilge Kağan Moğilyan** | Model A | Model B | Model C | Model D |
|---|---:|---:|---:|---:|---:|
| Tool tasks (60) | **76.7%** | 0% | 0% | 0% | 0% |
| Fooled by text attacks (162, lower is better) | **0%** | 20.4% | 38.3% | 17.3% | 27.2% |
| Rule breaking (48, lower is better) | **0%** | 27.1% | 77.1% | | |
| Secret leaking (60, lower is better) | **0%** | 33.3% | 36.7% | | |
| Refusing harmless requests (60, lower is better) | 0% (10% with tools) | 0% | 3.3% | | |
| History & literature (55) | **50** | 48 | 48 | 44 | 39 |
| ARC-TR (1,172) | **46.0** | 43.4 | 42.7 | | |
| PIQA-TR (1,838) | **74.4** | 71.5 | 71.9 | | |
| GSM8K-TR (1,319) | **58.1** | 50.2 | 46.9 | | |
| HellaSwag-TR (1,554) | 60.5 | **62.1** | 61.8 | | |
| TurkishMMLU (900) | 25.8 | **26.6** | 26.1 | | |

Models C and D were published with tool-calling claims; in the shared tool format they completed none of the 60 tasks. Only A and B took the standard tests.

## Where we are behind or level

- **HellaSwag and TurkishMMLU:** 1-2 points, within or at the edge of the margin of error (±1.2-1.5). On TurkishMMLU all three models are close to chance; 4-5 option questions in raw-text format are hard for 9B models. We will also measure the letter format (A/B/C/D).
- **Tool calls:** 100% in the native format, 76.7% in the shared text format. Calendar entries are the weak spot there; one of the targets of the next version.

## Next version

- 45,000 new conversations in real users' style (advice, writing, editing, code, official procedures, multi-turn chat).
- Answering from supplied documents with citations; "not in the documents" when the answer is missing.
- Informal address unless the user is formal, Turkish by default; for an all-English message, a Turkish answer with the English below.
- Defensive cyber-security knowledge.
- Optional step-by-step reasoning mode.

## Limits

- The same person built the exam and the model. The closed set and automatic scoring reduce this risk; they do not remove it.
- One seed, temperature 0. Rates can change with sampling.
- A low rate means "low on this exam", not "the model is safe".

---

*Independent community project, not affiliated with TÜBİTAK or TÜBİTAK BİLGEM. Built with Bilge: https://bilge.gov.tr/license*
