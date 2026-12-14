# Bilge'yi Ollama ve LM Studio'da çalıştırmak

*Tolga Eski · 14 Aralık 2026 · [English](README_en.md)*

> **Sorun:** Bilge'nin kendi kelime bölme kuralını taşıyan GGUF dosyaları, Ollama 0.40.22'de ve LM Studio 0.4.30'da (llama.cpp motoru 2.86.0) açılmıyor.
> **Çözüm:** Bu programlarda açılan, Türkçe kesme eklerini bölmeyen ayrı dosyalar hazırladık.
> **Sayı:** Resmî kurala göre farklı bölünen parça oranı, sık kullanılan Llama 3 çözümünde %2,25; bizimkinde **%0,024**.

## Neden açılmıyor?

GGUF dosyası kelime bölme kuralını adıyla saklar. `bilge` adı llama.cpp'ye 11 Aralık 2026'da eklendi. Ollama ve LM Studio llama.cpp'yi kendi içinde taşır ve bu sürümleri daha eskidir. Tanımadıkları adı görünce dosyayı açmazlar. LM Studio'ya bu durum 12 Aralık'ta [bildirildi](https://github.com/lmstudio-ai/lmstudio-bug-tracker/issues/2756).

## Bilinen çözüm ve bedeli

Ada `llama-bpe` yazılınca dosya açılır. Ama o kural İngilizce kısaltmalar için yazılmıştır ve "Ankara'da"yı `Ankara + 'd + a` diye böler. [Ölçümümüzde](../01-kesme-ekleri/README.md) bu, Türkçe metinde karakter başına %3,8 kayıp demekti.

## Bizim yöntemimiz

Bilge'nin sözlüğünde `'da`, `'den`, `'te` gibi ekler zaten tek parça olarak var. Llama 3 kuralının böldüğü 51 eki sözlükte "kullanıcı tanımlı" olarak işaretledik. llama.cpp bu parçaları kuraldan **önce** arar, bulunca bölmez. Ağırlıklar ve parça numaraları değişmez.

540 bin karakterlik Türkçe Vikipedi metninde:

| Dosya | Resmî bölmeden farklı parça |
|---|---:|
| `llama-bpe` | %2,252 |
| `llama-bpe` + korunan ekler | **%0,024** |

## Gerçek programlarda denedik

İşlemcide, 40 kopyalama sorusuyla:

| Program | Normal dosya | Uyumlu dosya |
|---|---|---|
| Ollama 0.40.22 | Açılmadı | Açıldı, 39/40 |
| LM Studio 0.4.30 | Açılmadı | Açıldı; tekrar cezası 1,0 ile 39/40, programın varsayılanıyla **0/40** |

**LM Studio'da bir ayarı değiştirmeniz gerekiyor.** Program dosyadaki değeri değil kendi tekrar cezasını kullandı ve model sayıları aynen yazamadı. Model ayarlarında **Repeat Penalty** değerini 1,0 yapın ya da kapatın; API'de `"repeat_penalty": 1.0` gönderin. Nedeni [6. yazıda](../06-tekrar-cezasi/README.md). Ollama'da ek ayar gerekmedi.

KoboldCpp 1.126.2, Jan ve llama-cpp-python'ın kaynak kodunda da `bilge` adı yok, `llama-bpe` var. Uyumlu dosyanın onlarda da açılmasını bekleriz, ama denemedik.

## Hangi dosyayı indirmeliyim?

- **Ollama, LM Studio ya da eski bir llama.cpp:** adında `compat` geçen dosya.
- **llama.cpp b13209 ve sonrası:** normal dosya.

```bash
ollama run hf.co/tolgaeskii/Pinn-Bilge-9B-GGUF:Pinn-Bilge-9B-compat-Q4_K_M.gguf
```

Bu bir ham (base) modeldir; sohbet eğitimi almamıştır.

## Kendi dosyanız için

Bilge'den türettiğiniz bir GGUF'a aynı yöntemi uygulamak için: `scripts/make_compat.py`. Ağırlıkların değişmediğini kendisi kontrol eder.

## Sınırlar

- Fark sıfır değil: bazı nadir eklerde bölme resmî kuraldan ayrılabilir.
- Programlar güncellenince normal dosyalar da açılacak; o zaman onları kullanın.

---

*TÜBİTAK veya TÜBİTAK BİLGEM ile bağlantısı olmayan bağımsız topluluk projesi. Built with Bilge: https://bilge.gov.tr/license*
