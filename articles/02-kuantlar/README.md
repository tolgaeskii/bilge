# Bilge-9B'nin 27 küçültülmüş sürümü: hangisi ne kadar kaliteli?

*Tolga Eski · Aralık 2026*

> **Bulgu:** Bilge-9B'yi IQ1_S'den Q8_0'a 27 seviyede küçülttük ve her birini asıl modelle karşılaştırdık. Türkçe metinle ayarlanmış küçültme, aynı boyutta asıl modelden sapmayı %29 azaltıyor.
> **Sayı:** Q4_K_M (5,5 GB) asıl modelle aynı sonraki kelimeyi %92,3 oranında seçiyor; IQ1_S (2,3 GB) yalnız %59,4.
> **Sınır:** Ölçüm tek bir metin türünde (Vikipedi) ve ham modelde yapıldı.

Bir modeli küçültmek (kuantizasyon), ağırlıklardaki sayıları daha az bitle saklamak demek. Dosya küçülür, daha küçük kartlara sığar ve hızlanır; karşılığında biraz kalite kaybedilir. Kaybın ne kadar olduğu modele ve dile göre değişir. Bilge için bunu ölçen bir çalışma görmediğimiz için tüm seviyeleri tek tek ölçtük.

## Nasıl ölçtük?

- **Model:** TÜBİTAK BİLGEM'in Bilge-9B-base modeli, safetensors aslından (SHA256 doğrulandı) llama.cpp'nin Bilge desteğini ekleyen commit'iyle (`5303dd9c`) dönüştürüldü.
- **Türkçe ayar (importance matrix):** Küçültme sırasında hangi ağırlıkların daha önemli olduğunu belirlemek için TÜBİTAK'ın [BILGE-Synthetic-Web](https://huggingface.co/datasets/BILGEM-AI/BILGE-Synthetic-Web) setinden (Apache 2.0) 250 × 512 parçalık Türkçe metin kullandık.
- **Ölçüm metni:** Ayarda kullanılmayan farklı bir kaynak: [BILGE-Wiki-Tr-Plus](https://huggingface.co/datasets/BILGEM-AI/BILGE-Wiki-Tr-Plus) (CC-BY 4.0), 400 bin karakter.
- **Ölçüler (llama.cpp `llama-perplexity`, bağlam 512):**
  - **KL ayrışımı (KLD):** Küçültülmüş modelin her adımdaki olasılık dağılımı asıl modelinkinden ne kadar uzak? Düşük olan iyi.
  - **Aynı ilk tahmin:** Küçültülmüş model, asıl modelin en olası gördüğü kelimeyi ne sıklıkla aynı seçiyor?
  - **Karmaşıklık (PPL):** Metni ne kadar iyi tahmin ediyor? Asıl model (BF16): 11,24.

## Sonuçlar

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../img/02-kuantlar-dark.png">
  <img alt="27 küçültme seviyesinde boyut ve asıl modelle aynı tahmin oranı" src="../img/02-kuantlar-light.png">
</picture>

| Sürüm | Boyut (GB) | KLD | Aynı ilk tahmin | PPL |
|---|---:|---:|---:|---:|
| IQ1_S | 2,26 | 0,927 | %59,4 | 27,49 |
| IQ1_M | 2,42 | 0,732 | %63,1 | 22,81 |
| IQ2_XXS | 2,69 | 0,377 | %70,9 | 16,03 |
| IQ2_XS | 2,93 | 0,278 | %74,0 | 14,60 |
| IQ2_S | 3,09 | 0,251 | %75,0 | 14,28 |
| IQ2_M | 3,31 | 0,178 | %78,3 | 13,23 |
| Q2_K_S | 3,35 | 0,158 | %80,3 | 13,07 |
| Q2_K | 3,57 | 0,120 | %82,5 | 12,56 |
| IQ3_XXS | 3,68 | 0,106 | %82,7 | 12,36 |
| Q3_K_S | 4,12 | 0,080 | %84,6 | 12,17 |
| IQ3_XS | 3,95 | 0,065 | %87,4 | 11,94 |
| IQ3_S | 4,14 | 0,050 | %88,6 | 11,73 |
| IQ3_M | 4,25 | 0,053 | %88,6 | 11,77 |
| Q3_K_M | 4,51 | 0,036 | %89,2 | 11,66 |
| Q3_K_L | 4,86 | 0,033 | %89,6 | 11,61 |
| Q4_0 | 5,25 | 0,027 | %90,2 | 11,57 |
| IQ4_XS | 5,00 | 0,018 | %91,7 | 11,41 |
| IQ4_NL | 5,26 | 0,018 | %91,9 | 11,41 |
| Q4_K_S | 5,27 | 0,017 | %92,1 | 11,45 |
| Q4_1 | 5,77 | 0,017 | %92,2 | 11,43 |
| Q4_K_M | 5,53 | 0,015 | %92,3 | 11,42 |
| Q5_0 | 6,31 | 0,012 | %93,0 | 11,37 |
| Q5_K_S | 6,29 | 0,010 | %93,4 | 11,34 |
| Q5_1 | 6,82 | 0,010 | %93,4 | 11,34 |
| Q5_K_M | 6,44 | 0,010 | %93,5 | 11,33 |
| Q6_K | 7,42 | 0,008 | %93,9 | 11,33 |
| Q8_0 | 9,60 | 0,002 | %97,3 | 11,26 |

## Gözlemler

**Kalite 4 bit civarında kırılıyor.** Q4 ve üstündeki sürümler asıl modelden pek ayrılmıyor (KLD 0,02'nin altında). 3 bitte kayıp belirginleşiyor, 2 bitin altında hızla büyüyor.

**Aynı boyutta "IQ" sürümleri genelde daha iyi.** IQ4_XS (5,00 GB), daha büyük olan Q4_0'dan (5,25 GB) belirgin şekilde iyi. IQ3_XS (3,95 GB) ise Q3_K_S'den (4,12 GB) iyi. Bu sürümler Türkçe ayar verisinden en çok yararlanan türler.

**Türkçe ayar işe yarıyor.** Aynı Q4_K_M'yi Türkçe ayarlı ve ayarsız ürettik:

| Q4_K_M | KLD | Aynı ilk tahmin | PPL |
|---|---:|---:|---:|
| Türkçe ayarlı | 0,0152 | %92,3 | 11,42 |
| Ayarsız | 0,0213 | %91,1 | 11,46 |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../img/02-imatrix-dark.png">
  <img alt="Türkçe ayarlı ve ayarsız Q4_K_M sapması" src="../img/02-imatrix-light.png">
</picture>

Türkçe ayar, asıl modelden sapmayı **%29** azaltıyor; dosya boyutu aynı.

## IQ1 ve IQ2: dürüst bir değerlendirme

IQ1_S, asıl modelle aynı sonraki kelimeyi yalnız %59 oranında seçiyor; karmaşıklık iki katından fazla artıyor. Bu seviyelerde model çok bilgi ve tutarlılık kaybediyor.

**Uygun değil:** Bilgi soruları, akıl yürütme, hesap, kod, uzun ve tutarlı metin, yanlış cevabın önemli olduğu her iş.

**Hâlâ işe yarayabilir:**
- **Çok küçük cihazlar:** IQ2_M (3,3 GB) daha büyük hiçbir şeyin sığmadığı 4 GB'lık kartlarda, eski dizüstülerde ya da 8 GB RAM'li, ekran kartsız makinelerde çalışır.
- **Kısa Türkçe metin tamamlama:** Bir cümleyi bitirmek, düzenleyicide sonraki kelimeleri önermek, insanın kontrol edeceği kısa bir ifade taslağı.
- **Kurulum ve entegrasyon testi:** Bir llama.cpp kurulumunun, bir istem şablonunun ya da bir uygulamanın uçtan uca çalıştığını az bellekle ve hızlıca denemek; sonra daha büyük sürüme geçmek.
- **Araştırma:** Düşük bitli küçültmenin Türkçe öncelikli bir modeli ve onun kelime bölme yapısını nasıl etkilediğini incelemek.
- **Kısa çıktılı kalıp işleri:** Etiketleme ya da biçim dönüştürme gibi örnekli işler; kendi örneklerinizde denedikten sonra.

Cihazınız IQ3_M'yi (4,25 GB) kaldırabiliyorsa, IQ2'den sonraki kalite sıçraması büyük: aynı ilk tahmin %78,3'ten %88,6'ya çıkıyor.

## Sınırlar

- Ölçüm tek metin türünde (Vikipedi) ve 512'lik bağlamla yapıldı. Uzun bağlam, sohbet ya da kod gibi işlerde sıralama değişebilir.
- Ham model ölçüldü. Sohbet türevlerinde küçültme kaybı farklı olabilir.
- Hız ölçmedik; sürümlerin hızı donanıma göre değişir.
- Türkçe ayarın faydasını yalnız Q4_K_M'de, ayarsız sürümle karşılaştırdık.

## Dosyalar ve tekrar üretme

- Dosyalar: [tolgaeskii/Pinn-Bilge-9B-GGUF](https://huggingface.co/tolgaeskii/Pinn-Bilge-9B-GGUF), 27 sürüm, BF16 ve Türkçe ayar dosyası (`imatrix-tr.gguf`); SHA256 listesi ekli.
- Ham sonuçlar: `data/quant_kld.json`
- Betikler: `scripts/`

---

*Bu çalışma bağımsız bir topluluk çalışmasıdır; TÜBİTAK veya TÜBİTAK BİLGEM ile bağlantılı değildir. Built with Bilge — https://bilge.gov.tr/license*
