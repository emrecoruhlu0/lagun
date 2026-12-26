# Lagün verileri ve Dell arşivi

**22 Aralık 2026 · İlk yedek tamamlandı.** `history/runs` içindeki 332 kayıt (12.429.799.424 bayt) Dell'de `~/projeler/Simu-arsiv/history/runs` klasörüne kopyalandı. 332 dosyanın SHA-256 değeri Dell'de yeniden hesaplandı ve [yerel listeyle](../history/dell-yedek.sha256) eşleşti. Dell'den geri alma denemesi yapılmadı. Sonradan eklenen koşular bu yedekte yok. Bu bilgisayardan hiçbir şey silinmedi, `ufuk/journal` kopyalarını silmek için kullanıcı onayı gerekir.

**24 Aralık 2026 · Üç büyük film taşındı.** `Derine-uzun.mp4`, `Derine.mp4` ve `Devralinan-soy.mp4` (toplam 3,0 GB) Dell’de `~/veri/simu/Filmler` klasörüne kopyalandı, SHA-256 değerleri eşleşti ve kullanıcının isteğiyle bu bilgisayardan kaldırıldı. Lagün bunları Dell’den akıtır. [Ayrıntılar](../Filmler/VERI_NEREDE.md).

Aşağısı 21 Aralık 2026 tarihli öneridir.

**22 Aralık 2026 kontrolü.** Dell'e `ssh dell` ile VDS üzerinden bağlanılabiliyor. Bağlantı Windows'un kendi OpenSSH istemcisiyle, yani PowerShell'den çalışıyor. Git Bash'in `ssh` istemcisi VDS'de anahtar hatası veriyor. Dell'de 303 GB boş yer var, bu projeye ait bir klasör yok. Şu an `history/runs` 12 GB ve bu bilgisayar dışında kopyası yok. `ufuk/journal` 7 GB, 183 dosya. Dört `Lag-*` dışındakilerin arşivde karşılığı var. Önerilen yeni sıra: önce `history/runs` arşivi Dell'de ayrı bir klasöre, örneğin `~/projeler/Simu-arsiv`, kopyalansın ve her dosyanın SHA-256 değeri iki tarafta karşılaştırılsın. Fazla yerel kopyalar ancak bundan sonra ve kullanıcı onayıyla silinsin. Kullanıcı henüz karar vermedi. Eski konuşma dizinindeki `Simu` bağlantısının hedefi `Bilgisayar_Ders\Simu`. İkisi aynı dosyaları açar. Bağlantı üzerinden silinen bir dosya gerçek depodan da silinir.

## İlk envanter

Film hazırlanırken ölçülen yaklaşık mantıksal boyutlar. OneDrive çevrimiçi dosyaları ve dosya sistemi sıkıştırması nedeniyle diskte kullanılan gerçek alan değişebilir.

| Konum | Boyut | Öneri |
|---|---:|---|
| Projenin tamamı | 30,09 GiB | Aşağıdaki satırlar bu toplama dahildir. |
| `.git` | 9,80 GiB | Yerinde tut. Arşiv dışında ayrı bir Git yedeği bulundur. |
| `history/runs` | 7,15 GiB | Doğrulanmış ana kayıtları ve bağlarını yerinde tut. |
| `ufuk/journal` | 6,99 GiB | Tamamlanan çalışma kopyalarını Dell için ilk aday olarak değerlendir. |
| `Filmler` | 4,11 GiB | İzlenen filmleri yerel tut. Eski kurgu ve ara çıktıları arşive ayır. |

[Karşılaştırma sonucu](../history/depo-karsilastirma.json) her iki dosyanın ayrı SHA-256 değerlerini içerir. 179 tamamlanmış yerel veritabanının şeması ve `meta`, `steps`, `anchors` tablolarındaki tüm satırlar Git’te takip edilen arşiv karşılıklarıyla eşleşti. Dosyaların fiziksel bayt dizileri farklıydı. Bu nedenle Dell’e gönderilecek her dosyayı kendi kaynak özetiyle karşılaştırmak gerekir. Salt okunur kontrolü tekrarlamak için `python -X utf8 -m ufuk.storage_audit` çalıştırılabilir.

179 kaydın toplamı 7.431.405.568 bayt, yaklaşık **6,92 GiB**. Bu değer ancak kopyalar güvenceye alındıktan ve bilgisayardaki ilgili çalışma kopyaları kaldırıldıktan sonra kazanılabilecek alanı gösterir. Dört `Lag-*.sqlite` canlı oturumu eşleşen kümede yok. Bunlar yerel kalacak. Sadece aktarmak alan açmaz.

## Önerilen sıra

1. Dell’de kaynakla aynı klasör düzeninde, otomatik çift yönlü eşitlemenin dışında bir arşiv ayır. Yeni deneyleri, açık dosyaları ve son kullanılan kayıtları bu bilgisayarda bırak.
2. Önce tamamlanmış bir bölümün SQLite dosyasını, kaynak sürümünü, bağımlı başlangıç kaydını ve dosya özetini **kopyala**. Kaynağa dokunma.
3. Hedefte dosya boyutunu ve SHA-256 değerini doğrula. Arşivden farklı bir konuma geri alarak SQLite bütünlüğünü ve başlangıç, orta, son adımların geri yüklenmesini dene.
4. Küçük pilot başarılı olduğunda 179 tamamlanmış çalışma kopyasını aynı yöntemle ele al. Her aktarımın kaynak, hedef, tarih, Git sürümü ve doğrulama sonucunu bir listede tut. Kopyaları kontrol etmeden yerel temizlik yapma.
5. Bağımsız ikinci yedek ve kullanıcının silme onayı olmadan hiçbir özgün kaydı kaldırma. OneDrive’da yer açma ve dosya silme işlemleri farklı sonuçlar doğurur. Aktif Git deposu, ana deney arşivi ve filmler bir bütün olarak kullanılabilir kalmalı.

İleride masaüstünde eski bir koşu seçildiğinde yalnızca istenen bölümün Dell’den yerel önbelleğe alınması düşünülebilir. Ağ kesildiğinde son indirilen deneyler ve bütün raporlar açılabilmeli. Bu davranış şu anda uygulanmadı.

## GitHub kopyası

26 Aralık 2026'da deponun ayıklanmış bir kopyası GitHub'a hazırlandı. Yerel depo değişmedi. Ham kayıtlar 20 GB'ı aştığı ve GitHub 100 MB'tan büyük dosya kabul etmediği için geçmişten iki şey çıkarıldı: `history/runs` ve 70 MB'tan büyük dosya sürümleri (`Gecmis.html` eski sürümleri). Kopyada commit numaraları farklıdır, bu nedenle yerel daldan doğrudan `git push` yapılmaz. Aynı ayıklama ayrı bir çıplak kopyada tekrarlanır:

```
git clone --bare --shared Simu yayin.git
cd yayin.git
git filter-repo --force --invert-paths --path history/runs/ --strip-blobs-bigger-than 70M --prune-empty never --prune-degenerate never
```

`Simu` klasöründe `git filter-repo` çalıştırma, yerel geçmişi yeniden yazar.
