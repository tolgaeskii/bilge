# Bilge'nin Türkçe kesme eklerini nasıl okuduğu: topluluk GGUF dosyalarında gizli bir uyumsuzluk

*Tolga Eski · Aralık 2026 · [English](README_en.md)*

> **Bulgu:** 29 topluluk GGUF reposunun 9'u Bilge'nin kendi kelime bölme kuralını kullanmıyor; bunların 7'sindeki kural Türkçe kesme eklerini bölüyor.
> **Sayı:** Aynı ağırlıklarla bu 7 repodaki kurallar, Türkçe metinde karakter başına %3,8 ile %14,5 arası daha kötü tahmin demek.
> **Sınır:** Ölçüm Vikipedi metninde; sohbet kalitesine etkisi doğrudan ölçülmedi.

TÜBİTAK BİLGEM'in Bilge modeli, Türkçeyi kendine özgü bir kurala göre parçalara ayırıyor. Bu kural, "Ankara'da" ya da "İstanbul'dan" gibi kesme işaretli kelimelerdeki eki tek bir parça olarak tutuyor. Bilge yayınlandıktan sonraki ilk gün Hugging Face'e yüklenen GGUF dosyalarının bir kısmı ise bu kuralın yerine İngilizce için yazılmış başka bir kural kullanıyor. Bu dosyalarda model, eğitildiği biçimden farklı bir metin görüyor ve Türkçeyi ölçülebilir şekilde daha kötü tahmin ediyor.

Bu yazıda farkın ne olduğunu, ne kadar yaygın olduğunu, kaliteyi ne kadar etkilediğini ve nasıl düzeltileceğini anlatıyoruz. Ölçümlerin tamamı ve onları tekrar üretmek için gereken betikler bu repoda.

## Kısaca

- Bilge'nin kelime bölme kuralı, Llama 3'ün kuralından İngilizce kesme eklerini (`'s`, `'t`, `'re`, `'ve`, `'m`, `'ll`, `'d`) ayıran bölüm çıkarılarak türetilmiş. Türkçe için doğru bir karar: Türkçede kesme işaretinden sonra gelen `d`, `t`, `s`, `m` ile başlayan ekler çok yaygın.
- Llama 3 kuralı kullanıldığında "Ankara'da" `Ankara | 'd | a` olarak bölünüyor. Bilge'nin kendi kuralında `Ankara | 'da`.
- TÜBİTAK'ın kendi Vikipedi veri setinden alınan 1,38 milyon kelimelik örnekte kelimelerin **%3,8'i** kesme işaretli. Llama 3 kuralı bunların **%32,1'ini** Bilge'den farklı bölüyor.
- Aynı model ağırlıklarını iki kuralla çalıştırdığımızda yanlış kural, Türkçe metinde karakter başına **%3,8** (Llama 3) ve **%14,5** (Qwen 3.5) daha fazla kayıp üretiyor.
- Hugging Face'teki 29 Bilge-9B GGUF reposunun **9'u** Bilge'nin kendi kuralını kullanmıyor. Bu repolar toplam indirmelerin yaklaşık **%45'ini** oluşturuyor. En çok indirilen iki sohbet sürümü de bunların arasında.

## Arka plan: kelime bölme kuralı neden önemli?

Bir dil modeli metni harf harf değil, parça parça okur. Metin önce kaba parçalara ayrılır, sonra bu parçalar modelin sözlüğündeki birimlere çevrilir. İlk adımdaki kuralı bir düzenli ifade (regex) belirler. Model eğitim boyunca hep bu kuralla bölünmüş metin görür. Kullanım sırasında farklı bir kural uygulanırsa model, eğitimde hiç görmediği ya da az gördüğü parça dizileriyle karşılaşır.

Bilge'nin `tokenizer.json` dosyasındaki kural şu:

```
[^\r\n\p{L}\p{N}]?\p{L}+|\p{N}{1,3}| ?[^\s\p{L}\p{N}]+[\r\n]*|\s*[\r\n]+|\s+(?!\S)|\s+
```

Llama 3'ün kuralı ise bunun başına İngilizce kesme eklerini ayıran bir bölüm ekliyor:

```
(?i:'s|'t|'re|'ve|'m|'ll|'d)|[^\r\n\p{L}\p{N}]?\p{L}+|...
```

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../img/01-bolme-dark.png">
  <img alt="Ankara'da kelimesinin Bilge ve Llama 3 kurallarıyla bölünmesi" src="../img/01-bolme-light.png">
</picture>

Bu bölüm İngilizcede "it's" ya da "we'd" gibi kısaltmaları doğru ayırır. Türkçede ise "Ankara'da"daki `'d`yi yakalar ve ekin geri kalanını (`a`) ayrı bir parçaya bırakır.

## Neden bu kadar dosya yanlış kuralı kullanıyor?

GGUF dosyası, hangi kelime bölme kuralının kullanılacağını `tokenizer.ggml.pre` alanında bir adla saklar. llama.cpp'nin dönüştürme aracı, tanımadığı bir kuralla karşılaşınca hata verir. Bilge 11 Aralık'ta yayınlandığında llama.cpp Bilge'nin kuralını tanımıyordu. Destek aynı gün eklendi ([PR #34408](https://github.com/ggml-org/llama.cpp/pull/34408), semihbceylan; kuralı ilk öneren yimila). Aynı PR'da farkın yönü daha küçük bir metinde ölçülmüştü: Q4_K_M'de perplexity 12,65'ten 14,67'ye çıkıyordu. O gün yayınlanan son Windows ikili sürümü (b13171) bu destekten önceye ait. Desteği içeren ilk resmi Docker imajı 12 Aralık tarihli b13209.

Dosyaları ilk saatlerde hazırlayanlar dönüştürme aracını çalıştırabilmek için kuralı bilinen bir adla değiştirdi. En sık seçilen ad `llama-bpe` (Llama 3 kuralı) oldu. Bazı dosyalarda `dbrx` ve `qwen35` adları kullanılmış. `dbrx` kuralı Llama 3 kuralıyla Türkçe metinde birebir aynı sonucu veriyor.

## Ölçüm 1: Metin ne kadar farklı bölünüyor?

**Metin.** TÜBİTAK BİLGEM'in [BILGE-Wiki-Tr-Plus](https://huggingface.co/datasets/BILGEM-AI/BILGE-Wiki-Tr-Plus) veri setinden (CC-BY 4.0, revizyon `ba6cf9c1`) ardışık bir bölüm: 2.563 makale, 10,55 milyon karakter, 1.379.987 kelime.

**Yöntem.** Bilge-9B'nin kendi sözlüğü ve birleştirme kuralları sabit tutuldu. Yalnız ilk adımdaki düzenli ifade değiştirildi. Her kelime ve her makale iki kuralla ayrı ayrı bölündü, sonuçlar karşılaştırıldı. Hugging Face `tokenizers` kütüphanesi kullanıldı.

| Kullanılan kural | GGUF'taki adı | Farklı bölünen kelime | Kesme işaretli kelimelerde fark | Toplam parça sayısı |
|---|---|---:|---:|---:|
| Bilge (doğru) | `bilge` | — | — | 2.211.196 |
| Llama 3 | `llama-bpe` | %1,22 | %32,1 | +%0,76 |
| DBRX | `dbrx` | %1,22 | %32,1 | +%0,76 |
| Qwen 3.5 | `qwen35` | %4,31 | %36,8 | +%4,97 |

Llama 3 ve DBRX kurallarında farklı bölünen kelimelerin %99'u kesme işaretli; Qwen 3.5'te bu pay %32. En sık bozulan ekler: `'da`, `'de`, `'te`, `'dan`, `'den`, `'daki`, `'ta`, `'deki`, `'dir`, `'ten`. Qwen 3.5 kuralı ayrıca sayıları tek tek rakamlara ayırıyor: Bilge "1450"yi `145 | 0` olarak, Qwen 3.5 kuralı `1 | 4 | 5 | 0` olarak bölüyor.

| Cümle | Bilge kuralı | Llama 3 kuralı |
|---|---|---|
| Ankara'da yaşıyorum | `Ankara` `'da` | `Ankara` `'d` `a` |
| İstanbul'dan geldim | `İstanbul` `'dan` | `İstanbul` `'d` `an` |
| Türkiye'nin başkenti Ankara'dır | `Ankara` `'dır` | `Ankara` `'d` `ır` |
| 11 Aralık'ta yayınlandı | `Aralık` `'ta` | `Aralık` `'t` `a` |

## Ölçüm 2: Kaliteyi ne kadar etkiliyor?

**Yöntem.** Aynı Q8_0 dosyasının üç kopyasını oluşturduk; ağırlıklar birebir aynı, yalnız `tokenizer.ggml.pre` alanı farklı (`bilge`, `llama-bpe`, `qwen35`). Her kopyayı llama.cpp `llama-perplexity` ile aynı Türkçe metinde çalıştırdık: Vikipedi setinden önceki ölçümle çakışmayan 400 bin karakter ve aynı metinden yalnız kesme işaretli cümlelerden oluşan 212 bin karakterlik bir alt küme.

Farklı kurallar aynı metni farklı sayıda parçaya böldüğü için parça başına karmaşıklık (perplexity) doğrudan karşılaştırılamaz. Bu yüzden sonucu **karakter başına bit** olarak veriyoruz: token sayısı × log2(perplexity) ÷ karakter sayısı. `llama-perplexity` her 512 parçalık pencerenin ikinci yarısını puanladığı için bu bir tahmindir. Düşük olan daha iyi.

| Kural | Genel metin (bit/karakter) | Fark | Kesmeli cümleler (bit/karakter) | Fark |
|---|---:|---:|---:|---:|
| Bilge (doğru) | 0,770 | — | 0,800 | — |
| Llama 3 (`llama-bpe`) | 0,800 | **+%3,8** | 0,835 | **+%4,3** |
| Qwen 3.5 (`qwen35`) | 0,882 | **+%14,5** | 0,934 | **+%16,8** |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../img/01-etki-dark.png">
  <img alt="Yanlış kuralın karakter başına kayıp artışı" src="../img/01-etki-light.png">
</picture>

Yanlış kural yalnız metni farklı bölmekle kalmıyor, modelin Türkçeyi tahmin etme başarısını da düşürüyor. Kayıp, kesme işaretli cümlelerde daha belirgin. Qwen 3.5 kuralındaki büyük kayıpta sayıların tek tek rakamlara bölünmesinin de payı var.

Karşılaştırma için: Aynı metinde Bilge-9B'yi Q8_0'dan Q4_K_M'ye küçültmek kaybı karakter başına yalnız yaklaşık %0,6 artırıyor. Yani Llama 3 kuralının maliyeti, modeli Q8_0'dan Q4_K_M'ye (boyutun %58'i) küçültmenin yaklaşık altı katı.

## Hugging Face'teki dosyaların durumu

12 Aralık 2026 itibarıyla Hugging Face'te bulunan ve Qwen3 mimarisini taşıyan 29 Bilge-9B GGUF reposunun `tokenizer.ggml.pre` alanını okuduk. Dosyaları indirmeden, yalnız başlık bölümünü okuyarak yaptık.

| `tokenizer.ggml.pre` | Repo sayısı | İndirme |
|---|---:|---:|
| `bilge` (doğru) | 20 | 11.175 |
| `llama-bpe` | 5 | 6.821 |
| `dbrx` | 1 | 1.444 |
| `qwen35` | 1 | 645 |
| diğer (`ufakzeka`, `zonos3`) | 2 | 221 |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../img/01-repolar-dark.png">
  <img alt="Bilge-9B GGUF repolarının kural ve indirme dağılımı" src="../img/01-repolar-light.png">
</picture>

Kural başına repo ve indirme sayıları `data/pre_scan.json` dosyasında. Repo adı vermiyoruz.

## Ne yapmalı?

**Kullanıcılar için.** İndirdiğiniz Bilge GGUF dosyasının `tokenizer.ggml.pre` alanına bakın. Değer `bilge` değilse, Türkçe metinde model eğitildiği biçimden farklı bir girdi görüyor demektir. `bilge` değerini taşıyan dosyalar, Bilge desteği olan bir llama.cpp sürümü gerektirir. Doğru kuralı taşıyan, 27 küçültme seviyesinde ölçülmüş dosyalarımız: [Pinn-Bilge-9B-GGUF](https://huggingface.co/tolgaeskii/Pinn-Bilge-9B-GGUF).

**Dosya hazırlayanlar için.** llama.cpp'nin güncel ana dalı Bilge'nin kuralını tanıyor. Dönüştürmeyi bu dalla yeniden yapmak yeterli. Dosyayı yeniden hazırlamadan düzeltmek isteyenler için yalnız bu alanı değiştiren küçük bir betik paylaşıyoruz (`scripts/fix_pre.py`); ağırlıklara dokunmaz.

**Eğitim yapanlar için.** Sohbet ya da talimat eğitimi Hugging Face `transformers` ile ve özgün `tokenizer.json` değiştirilmeden yapıldıysa model eğitim sırasında Bilge'nin doğru kuralını görmüştür. Sorun yalnız GGUF dosyasında ortaya çıkar: eğitim doğru kuralla, kullanım yanlış kuralla yapılır. Bu yüzden düzeltme yeniden eğitim istemez; yalnız GGUF dosyasındaki alanın değişmesi yeter.

## Sınırlar

- Ölçüm metni Vikipedi. Sohbet, haber ya da teknik metinde kesme işaretli kelime oranı ve dolayısıyla kayıp farklı olabilir.
- Kaliteyi karakter başına tahmin kaybıyla ölçtük. Sohbet modellerinin cevap kalitesine etkisini doğrudan (örneğin soru-cevap sınavıyla) ölçmedik.
- Ölçüm ham modelle (Bilge-9B-base) yapıldı. Sohbet türevlerinde de aynı yönde etki beklenir, ama büyüklüğü ayrıca ölçülmedi.
- `bilge` değerini taşıyan dosyaların hangi programlarda (Ollama, LM Studio ve diğerleri) sorunsuz açıldığını henüz doğrulamadık.

## Tekrar üretmek için

- Kelime bölme karşılaştırması: `scripts/tok_wiki.py`
- Kalite etkisi: `scripts/pre_effect.py`
- Hugging Face taraması: `scripts/pre_scan.py`
- Sonuçlar: `data/tokenizer_wiki.json`, `data/pre_effect_bpc.json`, `data/pre_scan.json`

---

*Bu çalışma bağımsız bir topluluk çalışmasıdır; TÜBİTAK veya TÜBİTAK BİLGEM ile bağlantılı değildir. Built with Bilge — https://bilge.gov.tr/license*
