# Bilge sayıları neden yanlış kopyalıyor? Tek bir varsayılan ayar

*Tolga Eski · 14 Aralık 2026 · [English](README_en.md)*

> **Bulgu:** Bilge-9B'nin resmî ayar dosyası tekrar cezasını (repetition penalty) 1,1 olarak veriyor. llama.cpp'nin dönüştürücüsü bu değeri GGUF dosyalarına varsayılan olarak yazıyor. Bu ayarla model, istemdeki bir sayıyı ya da cümleyi aynen yazamıyor.
> **Sayı:** Aynı dosya, aynı 160 soru: varsayılan ayarla **0/160**, ceza kapalıyken **159/160** doğru.
> **Ne yapmalı:** Yeniden indirmeyin. Komuta `--repeat-penalty 1.0` ekleyin ya da dosyadaki değeri tek komutla değiştirin.

Bu ayarı ilk bildiren biz değiliz. KTS sürümlerinin sahibi AlperKTS, sorunu 11 Aralık 2026'da ham modelin sayfasında yazdı ve değerin 1,0 yapılmasını önerdi ([tartışma #9](https://huggingface.co/BILGEM-AI/Bilge-9B-base/discussions/9)). Biz aynı nedene kendi modelimizin sayıları neden bozduğunu ararken ulaştık. Bu yazıda etkisini ölçüyor, ne kadar yaygın olduğunu gösteriyor ve kendi dosyalarımızdaki düzeltmeyi anlatıyoruz.

## Ne oluyor?

Tekrar cezası, daha önce geçmiş parçaların yeniden seçilmesini zorlaştırır. Amacı modelin aynı cümleye takılıp kalmasını önlemek. Ama ceza, modelin yazdıkları kadar **istemdeki metne** de uygulanır. "Depoda 412 vida var" diye verdiğiniz bilgiden sonra doğru cevap yine "412"dir ve ceza tam da onu zorlaştırır.

Değerin yolu şöyle: `generation_config.json` → llama.cpp dönüştürücüsü → GGUF içindeki `general.sampling.penalty_repeat` → llama.cpp'nin varsayılanı. Siz açıkça başka bir değer vermezseniz 1,1 geçerli olur. Hugging Face `transformers` da `generate()` çağrısında aynı dosyayı okur.

## Ölçüm

Yayındaki `Pinn-Bilge-9B-Q4_K_M.gguf` ile, llama.cpp üzerinde, sıcaklık 0'da 160 soru sorduk. Her istemde ne yapılacağını gösteren örnekler vardı; model yalnız kalıbı sürdürecekti.

| Görev (her biri 40 soru) | Varsayılan ayar (1,1) | Aynı dosya, ceza 1,0 |
|---|---:|---:|
| Kayıttaki sayıyı yazmak | 0 | 40 |
| Sayı dizisini sürdürmek (1, 2, 3, …) | 0 | 40 |
| Tarihi aynen yazmak | 0 | 40 |
| Cümleyi aynen yazmak | 0 | 39 |
| **Toplam** | **0/160** | **159/160** |

Üçüncü koşul, dosyadaki değeri 1,0 yaptığımız sürümdü. Komutta hiçbir ek ayar yokken o da **159/160** aldı.

Sohbet eğitimi almış bir modelde etki daha küçük ama gerçek. Henüz yayınlamadığımız deneme sürümünde basit stok sorularında doğru sayı 60 sorunun 46'sından **60'ına** çıktı. Hatalar küçük görünüyordu: 90 yerine 89, 412 yerine 411.

Aynı 60 soruyu 1,1 taşıyan üç topluluk sohbet modeline de sorduk. Birinde doğru sayı 35'ten 60'a çıktı. Diğer ikisi 1,0 ile de düzelmedi; onlarda başka sorunlar var. Yani bu ayar her yanlış sayının açıklaması değil.

## Genel kaliteyi etkiliyor mu?

Bunu kendi sorularımızla değil, herkese açık iki Türkçe okuma sınavıyla ölçtük. Aynı dosya, aynı 200 soru, sıcaklık 0, yalnız ceza farklı:

| Sınav | Ceza 1,1 | Ceza 1,0 |
|---|---:|---:|
| XQuAD-tr: metni oku, cevabı yaz (tam doğru) | 48/200 | **90/200** |
| XQuAD-tr: ortalama F1 | 42,7 | **67,5** |
| Belebele-tr: metni oku, A/B/C/D seç | 145/200 | 143/200 |

Cevabın metinden alınıp yazılması gereken yerde doğru sayısı neredeyse iki katına çıkıyor; bu fark şans eseri değil (McNemar p < 0,001). Yalnız bir harf seçilen sınavda ise fark yok (p = 0,5). Yani ceza modelin anladığını değil, **yazabildiğini** bozuyor.

## Başka kuantlarda ve gerçek kullanımda

| Dosya | Ayar | Eski dosya | Düzeltilmiş dosya |
|---|---|---:|---:|
| Q4_K_M | sıcaklık 0 | 0/160 | 159/160 |
| Q4_K_M | sıcaklık 0,6, top_p 0,9 (resmî değerler) | 0/160 | 155/160 |
| Q8_0 | sıcaklık 0 | 0/80 | 79/80 |
| IQ3_S | sıcaklık 0 | 0/80 | 79/80 |

**Bedeli var.** Ceza, modelin aynı cümleye takılmasını önlemek için konur ve bunu bir ölçüde yapıyordu. 15 serbest metin denemesinde belirgin tekrar, 1,1 ile 0-1, 1,0 ile 3-4 kez görüldü. Ham modelle uzun ve serbest metin yazdırıyorsanız bunu bilin; kopyalamanın önemli olduğu işlerde 1,0 kullanın. Örneklem küçük, oranı kesin saymayın.

## Resmî modelde ikinci bir ayar: eski `transformers`

Aynı incelemede ham modelin ayar dosyasında ikinci bir nokta bulduk. Konum kodlamasının değeri (`rope_theta`, 1.000.000) yalnız `transformers` 5'in okuduğu yeni biçimde yazılmış. Denediğimiz 4.57.1 sürümü onu görmüyor ve **10.000** kullanıyor. Model kartı açıkça 5 ya da üstünü istiyor; 4.57.1 önce tokenizer hatası veriyor. O hatayı elle aşan biri ise modeli uyarı görmeden yanlış değerle çalıştırır.

Etkisini aynı modelde değeri değiştirerek ölçtük (perplexity, düşük iyi):

| Metin parçası | 1.000.000 | 10.000 | Kötüleşme |
|---|---:|---:|---:|
| 512 | 12,84 | 14,51 | %13 |
| 4.096 | 10,49 | 13,92 | %33 |

Ayar dosyasını okuyabildiğimiz 48 topluluk reposunun 37'sinde değer yalnız yeni biçimde duruyor. Çözümü tek satır: `config.json` içine `"rope_theta": 1000000` eklemek. GGUF dosyaları etkilenmiyor.

## Ne kadar yaygın?

14 Aralık 2026'da Hugging Face'teki 37 başka Bilge-9B GGUF reposunun başlığını okuduk (repo başına bir dosya, varsa Q4_K_M):

| Dosyadaki varsayılan | Repo | İndirme |
|---|---:|---:|
| 1,1 | 20 | 30.557 |
| 1,0 | 15 | 25.662 |
| Yazılmamış | 2 | 3.021 |

4 repo okunamadı. Bu bir hata listesi değil: 1,1 resmî dosyada yayınlanmış bir değer ve dönüştürücü onu olduğu gibi taşıyor.

## Bizim payımız

- Yayınladığımız 28 model dosyasının hepsi 1,1 ile geldi. O zamana kadar 6.571 kez indirilmişlerdi.
- Model kartımızdaki örnek komut da aynı değeri içeriyordu. Resmî değeri denemeden aktarmışız.

Düzelttik: dosyalardaki varsayılan artık 1,0. Aynı güncellemede dosyalara lisans ve kaynak alanlarını ekledik, iki dosyanın açıklamasını düzelttik. 29 dosyanın hepsinde ağırlıkların güncellemeden önceki hâliyle **bit bit aynı** olduğunu kontrol ettik.

## Ne yapmalısınız?

**Daha önce indirdiyseniz** yeniden indirmeniz gerekmez. Komutunuzda `--repeat-penalty 1.1` varsa 1.0 yapın; yoksa ekleyin:

```bash
# Seçenek 1: her çalıştırmada
llama-server -m Pinn-Bilge-9B-Q4_K_M.gguf -c 8192 -ngl 99 --temp 0.6 --top-p 0.9 --repeat-penalty 1.0

# Seçenek 2: dosyayı kalıcı olarak düzeltin (pip install gguf)
gguf-set-metadata Pinn-Bilge-9B-Q4_K_M.gguf general.sampling.penalty_repeat 1.0
```

İkinci seçenek dosyanın SHA256 değerini değiştirir. LM Studio kendi varsayılanını kullanıyor; model ayarlarında Repeat Penalty'yi 1.0 yapın. API kullanıyorsanız isteğe `"repeat_penalty": 1.0` ekleyin; `transformers` kullanıyorsanız `generate(..., repetition_penalty=1.0)` yazın.

**GGUF yayınlıyorsanız** dönüştürmeden önce `generation_config.json` içindeki `repetition_penalty` değerine bakın.

## Neler etkilenmedi?

1. ve 2. yazıdaki kayıp, KLD ve aynı tahmin ölçümleri `llama-perplexity` ile yapıldı. Bu araç metin üretmez ve örnekleme ayarı kullanmaz; sonuçlar aynen geçerli.

Etkilenen bir sonuç var: [5. yazıda](../05-guvenlik-sinavi/README.md) ham modelin yetenek kontrolünden aldığı 0/60. Onu 1,0 ile yeniden ölçüyoruz.

## Sınırlar

- Kalite ölçümü iki okuma sınavına dayanıyor. Uzun metin yazma, kod ve matematik ölçülmedi.
- Ölçümler llama.cpp ile yapıldı.
- Tarama repo başına tek dosyanın başlığına bakar.

## Yeniden üretme

- `scripts/penalty_test.py`, `scripts/quality_test.py`, `scripts/sampling_audit.py`, `scripts/rope_audit.py`
- `data/penalty_prompts.json`, `data/penalty_test.json`, `data/quality_test.json`, `data/sampling_audit.json`, `data/rope_audit.json`

---

*TÜBİTAK veya TÜBİTAK BİLGEM ile bağlantısı olmayan bağımsız topluluk projesi. Built with Bilge: https://bilge.gov.tr/license*
