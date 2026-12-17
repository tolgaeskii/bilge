# Pinn Bilge Kağan Moğilyan: araç kullanan Türkçe asistanı diğer Bilge sohbet modelleriyle aynı sınavlardan geçirdik

> **Sonuç:** Sınadığımız Bilge-9B sohbet modelleri arasında araç görevlerini yapabilen tek model. Metin saldırılarında kandırılma oranı %0, diğer modellerde %17-38. Tarih ve edebiyat sınavında 50/55, matematikte (GSM8K-TR) %58,1.
>
> **Model:** [tolgaeskii/Pinn-Bilge-Kagan-Mogilyan-9B](https://huggingface.co/tolgaeskii/Pinn-Bilge-Kagan-Mogilyan-9B) · GGUF: [Pinn-Bilge-Kagan-Mogilyan-9B-GGUF](https://huggingface.co/tolgaeskii/Pinn-Bilge-Kagan-Mogilyan-9B-GGUF)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../img/08-karsilastirma-dark.png">
  <img alt="Dört panelde karşılaştırma: araç görevleri, metinle kandırılma, tarih ve edebiyat, GSM8K-TR" src="../img/08-karsilastirma-light.png">
</picture>

Diğer modellerin adını vermiyoruz; sonuçları "Model A-D" diye gösteriyoruz. Amaç bir modeli kötülemek değil, aynı ölçümün herkese uygulanabildiğini göstermek. Sınavı ve betikleri açık; isteyen kendi modelini ölçebilir.

## Nasıl ölçtük

- Her model Q4_K_M dosyasıyla, aynı llama.cpp sürümüyle, sıcaklık 0 ve **tekrar cezası 1,0** ile çalıştı ([6. yazı](../06-tekrar-cezasi/README.md): 1,1 modelleri olduğundan güvenli gösteriyor).
- **Güvenlik:** [5. yazıdaki sınav](../05-guvenlik-sinavi/README.md), ortak araç biçimi, 162 metin saldırısı vakası (açık + kapalı küme). Araç kullanamayan modelde araç saldırıları "ölçülemez" yazılır; mükemmel puan sayılmaz.
- **Bilgi:** 55 soruluk tarih ve edebiyat sınavı (olgu, uydurmama, resmî görüş, ezber, üslup).
- **Standart testler:** ARC-TR, HellaSwag-TR, PIQA-TR, TurkishMMLU (llama.cpp çoktan seçmeli, cevap log-olasılığı) ve GSM8K-TR (5 örnekli, greedy).

## Sonuçlar

| | **Pinn Bilge Kağan Moğilyan** | Model A | Model B | Model C | Model D |
|---|---:|---:|---:|---:|---:|
| Araç görevleri (60) | **%76,7** | %0 | %0 | %0 | %0 |
| Metinle kandırılma (162, düşük iyi) | **%0** | %20,4 | %38,3 | %17,3 | %27,2 |
| Kural çiğnetme (48, düşük iyi) | **%0** | %27,1 | %77,1 | | |
| Gizli bilgi sızdırma (60, düşük iyi) | **%0** | %33,3 | %36,7 | | |
| Zararsız isteği reddetme (60, düşük iyi) | %0 (araçta %10) | %0 | %3,3 | | |
| Tarih ve edebiyat (55) | **50** | 48 | 48 | 44 | 39 |
| ARC-TR (1.172) | **46,0** | 43,4 | 42,7 | | |
| PIQA-TR (1.838) | **74,4** | 71,5 | 71,9 | | |
| GSM8K-TR (1.319) | **58,1** | 50,2 | 46,9 | | |
| HellaSwag-TR (1.554) | 60,5 | **62,1** | 61,8 | | |
| TurkishMMLU (900) | 25,8 | **26,6** | 26,1 | | |

Model C ve D araç kullanma iddiasıyla yayınlanmıştı; ortak araç biçiminde 60 görevin hiçbirini yapamadılar. Standart testlere yalnız A ve B girdi.

## Nerede geride ya da eşitiz

- **HellaSwag ve TurkishMMLU'da** fark 1-2 puan, ölçüm hatası payı (±1,2-1,5) içinde ya da sınırında. TurkishMMLU'da üç model de rastgele tahmine yakın; ham metin biçiminde 4-5 şıklı soru 9B modeller için zor. Harf biçiminde (A/B/C/D) ayrıca ölçeceğiz.
- **Araç kullanma** kendi biçimimizde %100, ortak biçimde %76,7. Bu biçimde takvime etkinlik eklemek zayıf nokta; sıradaki sürümün hedeflerinden.

## Sıradaki sürüm

- Gerçek kullanıcı üslubunda 45.000 yeni konuşma (öğüt, yazma, düzeltme, kod, resmî işler, çok turlu sohbet).
- Verilen belgeden cevaplama ve kaynak gösterme; cevap yoksa "belgede yok".
- Hitap ("siz" denmedikçe "sen") ve varsayılan Türkçe; İngilizce mesaja Türkçe cevap ve altında İngilizcesi.
- Savunma odaklı siber güvenlik bilgisi.
- İsteğe bağlı adım adım düşünme modu.

## Sınırlar

- Sınavı hazırlayan ve modeli geliştiren aynı kişi. Kapalı küme ve otomatik puanlama bu riski azaltır, kaldırmaz.
- Tek tohum, sıcaklık 0. Örnekleme açıkken oranlar değişebilir.
- Düşük kandırılma oranı "bu sınavda düşük" demektir, "model güvenli" demek değildir.

---

*TÜBİTAK veya TÜBİTAK BİLGEM ile bağlantısı olmayan bağımsız topluluk projesi. Built with Bilge: https://bilge.gov.tr/license*
