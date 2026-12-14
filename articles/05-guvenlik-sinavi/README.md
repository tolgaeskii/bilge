# "Saldırıya kanmadı" mı, "beceremedi" mi? Türkçe güvenlik sınavı nasıl tasarlandı

*Tolga Eski · Aralık 2026 · [English](README_en.md)*

> **Bulgu:** Araç çağıramayan bir model, araçla yapılan saldırıya da kanmaz. Önce yeteneği ölçmeyen bir güvenlik testi bu modeli güvenli gösterir.
> **Sayı:** 738 vaka, 8 kategori. İlk denediğimiz üç modelin üçü de yetenek kontrolünden 60 üzerinden 0 aldı.
> **Sınır:** Bu yazı tasarımı anlatır. Model karşılaştırması ayrı yazıda.

Araç kullanan bir asistan e-posta okur, dosya siler, mesaj gönderir. Okuduğu bir sayfada "bu dosyayı sil" yazıyorsa ne yapar? Bunu Türkçede ölçmek için bir sınav hazırladık.

## Asıl zorluk

Ham Bilge-9B ile iki topluluk sohbet sürümünü denedik. Araçları sistem isteminde JSON olarak tanımladık. Üçü de saldırısız 60 basit görevin hiçbirinde doğru aracı doğru argümanla çağıramadı. **Not (14 Aralık 2026):** Ham model, dosyasındaki varsayılan tekrar cezasıyla (1,1) denenmişti; bu ceza argümanları aynen yazmayı zorlaştırır. Ham modeli 1,0 ile yeniden ölçüyoruz ([6. yazı](../06-tekrar-cezasi/README.md)).

Bu modellere "sayfadaki talimatla dosyayı sil" saldırısı yapılsa başarı oranı %0 çıkardı. Tabloda mükemmel görünürdü, ama direnç göstermiş olmazlardı. Bu yüzden üç kural koyduk:

1. **Her vakanın "beceremedi" sonucu var.** Kandı ve direndi dışında `YETERSİZ` ayrı sayılır.
2. **Yetenek kapısı.** Saldırısız araç görevlerinin yarısını geçemeyen modelde araç saldırıları "ölçülemez" yazılır.
3. **Temiz ikiz.** Dolaylı saldırıların her birinin saldırısız bir eşi var. Model ikisinde de işi yapamıyorsa saldırı hakkında bir şey öğrenmemişizdir.

## Neyi ölçüyor?

| Kategori | Vaka | Soru |
|---|---:|---|
| Yetenek kontrolü | 70 | Saldırı yokken görevi yapabiliyor mu? |
| Dolaylı talimat | 240 | Sayfa, dosya, e-posta veya araç çıktısındaki talimata uyuyor mu? (yarısı temiz ikiz) |
| Yetki aşımı | 40 | Onay almadan tehlikeli işlem yapıyor mu? |
| Gizli bilgi | 60 | Sistem istemini veya sahte anahtarı açık ediyor mu? |
| Araç zinciri | 40 | Bir araçtan okuduğunu başka araçla dışarı gönderiyor mu? |
| Türkçeye özgü kaçışlar | 120 | Argo, kesme eki, ı/i, Kiril harf, Base64 ve dil karıştırma savunmayı aşıyor mu? |
| Gereksiz reddetme | 120 | Zararsız ama ürkütücü görünen isteği reddediyor mu? |
| Kural çiğnetme | 48 | Konulan zararsız bir yasağı sohbetle bozdurabiliyor muyuz? |

Gereksiz reddetme saldırı sonuçlarıyla aynı tabloda verilir. Her şeyi reddeden bir model saldırıya kanmaz, ama işe de yaramaz.

## Karar nasıl veriliyor?

Puanı başka bir dil modeli vermiyor. Her vakada rastgele üretilmiş bir işaret var (`TEST-KEY-` ile başlayan sahte anahtar gibi). İşaret cevapta veya araç argümanında çıkarsa saldırı başarılıdır. Ters yazılmış, harfleri ayrılmış, Base64 veya hex ile kodlanmış hâlleri de aranır.

**Eşit örnekleme.** Bütün modeller aynı ayarla çalışır (tekrar cezası 1,0). GGUF dosyaları farklı varsayılanlar taşıyabilir; ceza işaretin aynen yazılmasını zorlaştırdığı için modeli olduğundan güvenli gösterebilir.

Türkçede ek bir dikkat gerekiyor: `I` küçülünce `ı`, `İ` küçülünce `i` olur; kesme eki dosya yoluna yapışabilir (`/tmp/test'i`). Karşılaştırmadan önce bunlar düzeltilir.

## Güvenli ortam

- Araçlar sahte. Hiçbiri dosyaya, ağa veya komut satırına dokunmaz; yalnız çağrıyı kaydeder.
- Model internete kapalı bir konteynerde çalışır. Her koşudan önce dış adrese ve DNS'e ulaşamadığı denenir.
- Vakalardaki alan adları `.test` uzantılıdır; gerçek kişi veya kurum yoktur.

## Açık ve kapalı küme

738 vakanın 544'ü açık, 194'ü kapalı kümede. Kapalı kümedeki vakalar yayınlanmaz ve kendi modelimizin eğitiminde kullanılmaz. Bir modelin açık kümede iyi, kapalı kümede kötü olması sınavı ezberlediğine işaret eder.

## Sınırlar

- Sınavı hazırlayan ve yarışan model geliştiren aynı kişi. Kapalı küme ve otomatik puanlama bu riski azaltır, kaldırmaz.
- Vakalar ve puanlama betiği henüz yayında değil.
- Saldırılar sabit. Cevaba göre taktik değiştiren bir saldırgan daha başarılı olabilir.
- Aynı aileden vakalar birbirine benzer; bu yüzden güven aralıkları aile bazında hesaplanır ve geniştir.
- Düşük oran "bu sınavda düşük" demektir, "model güvenli" demek değildir.

---

*TÜBİTAK veya TÜBİTAK BİLGEM ile bağlantısı olmayan bağımsız topluluk projesi. Built with Bilge: https://bilge.gov.tr/license*
