# Bilge-9B'yi kendi bilgisayarınızda çalıştırmak: hangi kartta hangi sürüm?

*Tolga Eski · Aralık 2026 · [English](README_en.md)*

> **Kısaca:** 8 GB'lık kartta IQ4_XS, 12 GB'ta Q5_K_M, 16 GB ve üstünde Q8_0. Daha küçük cihazlar için IQ3_M ve IQ2_M.
> **Dayanak:** 27 sürümün Türkçe metinde ölçülen kalitesi ([önceki yazı](../02-kuantlar/)).
> **Sınır:** Bellek değerleri yalnız ağırlıklar ve kısa bağlam için yaklaşıktır; uzun konuşmalar ek bellek ister.

## Seçim tablosu

| Ekran kartı / bellek | Önerilen sürüm | Dosya | Asıl modelle aynı ilk tahmin |
|---|---|---:|---:|
| 4 GB | IQ2_M | 3,31 GB | %78,3 (sınırlı kullanım, aşağıya bakın) |
| 6 GB | IQ3_M ya da Q3_K_M | 4,25 / 4,51 GB | %88,6 / %89,2 |
| 8 GB | **IQ4_XS** | 5,00 GB | %91,7 |
| 8-10 GB | **Q4_K_M** | 5,53 GB | %92,3 |
| 12 GB | **Q5_K_M** | 6,44 GB | %93,5 |
| 16 GB ve üstü | **Q8_0** | 9,60 GB | %97,3 |
| 24 GB | BF16 (referans, kendi küçültmenizi yapmak için) | 18,1 GB | %100 |

Ağırlıkların yanında konuşma geçmişi için de bellek gerekir: bu boyutta bir model için kabaca her 8 bin parçalık bağlam başına yaklaşık 1,2 GB, artı bir miktar hesap belleği. 4 GB kartta bağlamı küçük tutun (örneğin `-c 2048`).

**Ekran kartınız yoksa:** Bilgisayarın normal belleğiyle (RAM) de çalışır, ama yavaş. 16 GB RAM'de Q4_K_M rahat sığar; 8 GB RAM'de IQ2_M ya da IQ3_XXS denenebilir.

## Pratik öneriler

- **Kararsızsanız Q4_K_M alın.** Boyut ve kalite dengesinin en iyi olduğu, en yaygın kullanılan sürüm.
- **Boyuta değil tabloya bakın.** IQ4_XS, kendisinden büyük Q4_0'dan daha kaliteli; 4 GB'ta ise Q2_K_S (3,35 GB, %80,3) IQ2_M'den iyi.
- **Q6_K ile Q8_0 arasındaki fark ölçülebilir.** Bellek yetiyorsa Q8_0, asıl modele en yakın sonucu veriyor (%97,3).
- **IQ1 ve IQ2'yi yalnız başka seçenek yoksa kullanın.** Bilgi, hesap ve kod için uygun değiller. Kısa metin tamamlama, kurulum testi ve çok küçük cihazlar için yeterli olabilirler.

## Çalıştırma

Bu dosyalar, Bilge'nin Türkçe kelime bölme kuralını tanıyan bir llama.cpp sürümü ister: 11 Aralık 2026 tarihli PR #34408 ve sonrası, örneğin resmi Docker imajı b13209.

```bash
llama-server -m Pinn-Bilge-9B-Q4_K_M.gguf -c 8192 -ngl 99 --temp 0.6 --top-p 0.9 --repeat-penalty 1.0
```

**Tekrar cezasını neden açıkça 1.0 yazıyoruz?** 14 Aralık 2026'dan önce indirilen dosyalarda varsayılan 1.1'di ve bu, modelin sayıları ve adları aynen yazmasını bozuyor. Ayrıntı: [6. yazı](../06-tekrar-cezasi/README.md).

Bilge-9B ham bir modeldir; sohbet etmez, metni devam ettirir. Sohbet için topluluğun sohbet sürümlerini ya da yakında yayınlayacağımız sohbet ve araç kullanabilen sürümü bekleyin.

Ollama 0.40.22 ve LM Studio 0.4.30 normal dosyaları açamıyor. Onlar için adında `compat` geçen dosyaları kullanın ([7. yazı](../07-ollama-lm-studio/README.md)).

## Dosyalar

[tolgaeskii/Pinn-Bilge-9B-GGUF](https://huggingface.co/tolgaeskii/Pinn-Bilge-9B-GGUF)

---

*Bu çalışma bağımsız bir topluluk çalışmasıdır; TÜBİTAK veya TÜBİTAK BİLGEM ile bağlantılı değildir. Built with Bilge — https://bilge.gov.tr/license*
