# Lagün verileri ve Dell arşivi

21 Aralık 2026 tarihli öneri. Henüz Dell’e veri aktarılmadı. Eski konuşma dizinindeki `Simu` bağlantısının hedefi `Bilgisayar_Ders\Simu`. İkisi aynı dosyaları açar. Bağlantı üzerinden silinen bir dosya gerçek depodan da silinir.

## İlk envanter

Film hazırlanırken ölçülen yaklaşık mantıksal boyutlar. OneDrive çevrimiçi dosyaları ve dosya sistemi sıkıştırması nedeniyle diskte kullanılan gerçek alan değişebilir.

| Konum | Boyut | Öneri |
|---|---:|---|
| Projenin tamamı | 30,09 GiB | Aşağıdaki satırlar bu toplama dahildir. |
| `.git` | 9,80 GiB | Yerinde tut. Arşiv dışında ayrı bir Git yedeği bulundur. |
| `history/runs` | 7,15 GiB | Doğrulanmış ana kayıtları ve bağlarını yerinde tut. |
| `ufuk/journal` | 6,99 GiB | Tamamlanan çalışma kopyalarını Dell için ilk aday olarak değerlendir. |
| `Filmler` | 4,11 GiB | İzlenen filmleri yerel tut. Eski kurgu ve ara çıktıları arşive ayır. |

[Karşılaştırma sonucu](history/depo-karsilastirma.json) her iki dosyanın ayrı SHA-256 değerlerini içerir. 179 tamamlanmış yerel veritabanının şeması ve `meta`, `steps`, `anchors` tablolarındaki tüm satırlar Git’te takip edilen arşiv karşılıklarıyla eşleşti. Dosyaların fiziksel bayt dizileri farklıydı. Bu nedenle Dell’e gönderilecek her dosyayı kendi kaynak özetiyle karşılaştırmak gerekir. Salt okunur kontrolü tekrarlamak için `python -X utf8 -m ufuk.storage_audit` çalıştırılabilir.

179 kaydın toplamı 7.431.405.568 bayt, yaklaşık **6,92 GiB**. Bu değer ancak kopyalar güvenceye alındıktan ve bilgisayardaki ilgili çalışma kopyaları kaldırıldıktan sonra kazanılabilecek alanı gösterir. Dört `Lag-*.sqlite` canlı oturumu eşleşen kümede yok. Bunlar yerel kalacak. Sadece aktarmak alan açmaz.

## Önerilen sıra

1. Dell’de kaynakla aynı klasör düzeninde, otomatik çift yönlü eşitlemenin dışında bir arşiv ayır. Yeni deneyleri, açık dosyaları ve son kullanılan kayıtları bu bilgisayarda bırak.
2. Önce tamamlanmış bir bölümün SQLite dosyasını, kaynak sürümünü, bağımlı başlangıç kaydını ve dosya özetini **kopyala**. Kaynağa dokunma.
3. Hedefte dosya boyutunu ve SHA-256 değerini doğrula. Arşivden farklı bir konuma geri alarak SQLite bütünlüğünü ve başlangıç, orta, son adımların geri yüklenmesini dene.
4. Küçük pilot başarılı olduğunda 179 tamamlanmış çalışma kopyasını aynı yöntemle ele al. Her aktarımın kaynak, hedef, tarih, Git sürümü ve doğrulama sonucunu bir listede tut. Kopyaları kontrol etmeden yerel temizlik yapma.
5. Bağımsız ikinci yedek ve kullanıcının silme onayı olmadan hiçbir özgün kaydı kaldırma. OneDrive’da yer açma ve dosya silme işlemleri farklı sonuçlar doğurur. Aktif Git deposu, ana deney arşivi ve filmler bir bütün olarak kullanılabilir kalmalı.

İleride masaüstünde eski bir koşu seçildiğinde yalnızca istenen bölümün Dell’den yerel önbelleğe alınması düşünülebilir. Ağ kesildiğinde son indirilen deneyler ve bütün raporlar açılabilmeli. Bu davranış şu anda uygulanmadı.
