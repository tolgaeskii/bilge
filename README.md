# bilge-tr

Open work on **Bilge**, the open-weight Turkish language model family released by TÜBİTAK BİLGEM: measurements, quantized builds, tooling and a Turkish tool-use model.

**Built with Bilge** — https://bilge.gov.tr/license

> This is an independent community project. It is not affiliated with, endorsed, tested or certified by TÜBİTAK or TÜBİTAK BİLGEM.

## Planned work

| # | Topic | Status |
|---|---|---|
| 1 | How community GGUF builds split Turkish apostrophe suffixes (`Ankara'da`, `İstanbul'dan`) | in progress |
| 2 | Full quant ladder of Bilge-9B (IQ1_S → Q8_0) with a Turkish importance matrix, measured against BF16 | in progress |
| 3 | Turkish safety test set and comparison of Bilge variants | planned |
| 4 | Bilge-9B with Turkish chat and tool calling | planned |

Every claim in this repository comes with the script and data needed to reproduce it.

---

# bilge-tr (Türkçe)

TÜBİTAK BİLGEM'in açık ağırlıklı Türkçe dil modeli ailesi **Bilge** üzerine açık çalışmalar: ölçümler, küçültülmüş sürümler, araçlar ve araç kullanabilen Türkçe bir model.

> Bağımsız bir topluluk çalışmasıdır; TÜBİTAK veya TÜBİTAK BİLGEM ile bağlantılı değildir, onların onayını, testini veya sertifikasını taşımaz.

Her iddia, tekrar üretmek için gereken betik ve veriyle birlikte paylaşılır.

## License

Code in this repository: Apache License 2.0. Bilge models and their derivatives: TÜBİTAK Bilge Community License 1.0 (https://bilge.gov.tr/license).
