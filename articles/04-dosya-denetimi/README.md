# İki günde 29 repo: Bilge-9B GGUF dosyalarının içinde ne var?

*Tolga Eski · Aralık 2026 · [English](README_en.md)*

> **Bulgu:** 29 reponun hepsinde sözlük birebir aynı ve incelenen başlıklarda şüpheli bir şey yok. Sorunlar ayarlarda: 9 repoda kelime bölme kuralı yanlış, 24 repoda SHA256 listesi yok.
> **Sayı:** Sohbet şablonu olan 10 repodan yalnız 1'inin şablonu araç kullanmayı destekliyor.
> **Sınır:** Repo başına tek dosyanın başlığı okundu. Ağırlıklar incelenmedi; bu yazı "dosyalar güvenli" demez.

Bir GGUF dosyası yalnız ağırlık taşımaz. Sözlük, kelime bölme kuralı, sohbet şablonu, durma belirteci ve lisans da dosyanın başındadır. Bunlardan biri yanlışsa model yine açılır ve yazı üretir; kullanıcı sorunu çoğu zaman modelin kendisinden sanır.

13 Aralık 2026'da Hugging Face'teki 29 Bilge-9B GGUF reposunun başlıklarını ağırlıkları indirmeden okuduk. Sonuçları toplu veriyoruz, bu yazıda repo adı vermiyoruz.

## Sonuçlar

| Kontrol | Sonuç |
|---|---|
| Sözlük, belirteç türleri ve birleştirme listesi | 29/29 birebir aynı (özet değeriyle karşılaştırıldı) |
| Durma belirteci `<\|im_end\|>`, bağlam uzunluğu 40.960 | 29/29 aynı |
| Kelime bölme kuralı `bilge` | 20/29 doğru, 9/29 yanlış |
| Sohbet şablonu | 10/29 repoda var |
| Araç tanımı kabul eden şablon | 1/29 |
| Importance matrix bilgisi dosyada yazılı | 10/29 |
| SHA256 listesi | 5/29 |
| Lisans model kartında | 29/29 |
| Lisans GGUF'un içinde | 21/29 |
| Pickle dosyası (`.bin`, `.pt`, `.ckpt`) | 0/29 |
| Repoda betik dosyası | 2/29 (`.sh`; çalıştırmadan önce okunmalı) |
| Metadata'da yerel klasör yolu | 0/29 |

## Ne anlama geliyor?

**Sözlük bütün repolarda aynı.** Özel belirteçlerin başka bir metne bağlanması, dosya düzeyinde gizlenebilecek bir değişikliktir. 144.000 girdinin özeti 29 repoda aynı.

**Farklı kural hem sohbet sürümlerinde hem ham dosyalarda var.** Şablonu olan 10 reponun 4'ünde, şablonu olmayan 19 reponun 5'inde kural Bilge'ninki değil; örneklem küçük olduğu için aradaki farktan sonuç çıkarmıyoruz. Yanlış kuralın maliyetini [ilk yazıda](../01-kesme-ekleri/README.md) ölçmüştük. 13 Aralık'ta bu 9 repo toplam 41.360 indirmenin %36'sını alıyordu.

**Başlangıç belirteci iki kez eklenebilir.** Bilge'de başlangıç belirteci `<|im_start|>`, yani ChatML şablonunun da ilk belirteci. ChatML kullanan 8 reponun 7'sinde "başa otomatik ekle" ayarı açık. Uygulama yinelenen belirteci ayıklamazsa metin iki `<|im_start|>` ile başlar. Bunun olup olmadığı uygulamaya bağlı; etkisini ölçmedik.

**Araç kullanımı neredeyse hiç yok.** Şablon araç tanımını modele iletmiyorsa uygulamanın araç desteği de devreye girmez. Şablonun desteklemesi ise modelin bunu yapabildiğini göstermez; o ayrıca ölçülmeli.

**İndirdiğiniz dosyayı doğrulamak çoğu repoda zahmetli.** Hugging Face büyük dosyaların SHA256 değerini dosya sayfasında gösterir, ama 24 repoda hazır bir liste yok.

## Dosya yayınlayanlar için kısa liste

1. `tokenizer.ggml.pre` alanı `bilge` olsun.
2. Sohbet sürümünde şablonu dosyanın içine koyun.
3. Şablon `<|im_start|>` ile başlıyorsa başa otomatik ekleme ayarını kontrol edin.
4. SHA256 listesi ekleyin.
5. Lisansı GGUF alanına da yazın.
6. Tekrar cezası varsayılanına (`general.sampling.penalty_repeat`) bakın; Bilge'de 1,0 olsun. Nedeni [6. yazıda](../06-tekrar-cezasi/README.md).

## Yöntem

Başlıklar HTTP Range isteğiyle okundu. Topluluk dosyaları güvenilmeyen girdi sayıldığı için okuyucuda toplam bayt, metin uzunluğu, dizi boyu ve anahtar sayısı sınırlı. Sohbet şablonları çalıştırılmadı, yalnız metin olarak tarandı.

## Sınırlar

- Her repoda tek dosya okundu (varsa Q4_K_M). Aynı repodaki başka kuantlar farklı olabilir.
- Ağırlıklara gizlenmiş bir davranış başlıktan görülemez.
- Sayılar 13 Aralık 2026'ya ait; repolar değişmiş olabilir.

## Yeniden üretme

- Betik: `scripts/header_audit.py`
- Sonuçlar: `data/header_audit.json`

---

*TÜBİTAK veya TÜBİTAK BİLGEM ile bağlantısı olmayan bağımsız topluluk projesi. Built with Bilge: https://bilge.gov.tr/license*
