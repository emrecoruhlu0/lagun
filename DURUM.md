# Projenin durumu

26 Aralık 2026 · Dal `codex/fizik-belgesel` · Son deney verisi `6e0f059`

Yeni bir sohbete buradan başla. Çalışma kuralları [AGENTS.md](AGENTS.md), kodun haritası [MIMARI.md](belgeler/MIMARI.md), bütün deneyler [GECMIS.md](GECMIS.md), sıradaki fikirler [FIKIRLER.md](belgeler/FIKIRLER.md), eklentilerin ölçülen etkisi [Etkiler.html](raporlar/Etkiler.html) içinde.

## Son yapılanlar

| Tarih | İş | Commit |
|---|---|---|
| 21 Aralık | Proje temizliği: `requirements.txt`, `run_tests.py`, MIMARI.md, `eski/` | `c8eb469`, `521f3d9`, `68a89fb` |
| 21 Aralık | Av ve savunma deneyinin yedi akışla tekrarı, 14 çift | `2ac32d1`–`ec3985c` |
| 21 Aralık | Gecmis.html kayıpsız sütunlu paketleme, 115 → 62 MB | `246d010` |
| 21 Aralık | Kamuflaj kontrol deneyi, 28 koşu. Kamuflaj avı azaltıyor ama seçildiğine dair kanıt yok | `b82e4fe`–`670729e` |
| 21 Aralık | Eklenebilecekler listesi ve etki sayfası | `76f5472`, `670729e` |
| 22 Aralık | Denge kuralları tek tek kapatılabilir, tepe avcı eklendi | `1106568` |
| 22 Aralık | Tepe avcı ve kural çıkarma deneyi, 84 koşu | `25dc9d1`–`9b9dc35` |
| 25 Aralık | Rust çekirdeği, koşular yaklaşık 2 kat hızlı | `7c29b52` |
| 25 Aralık | Beyin laboratuvarı ve dengenin üç parçası, 42 koşu | `2a46d04` |
| 26 Aralık | Beyinde yol, kota türleri, büyük süzücü, parazit, 98 koşu | `6b1b8e1`, `7b1d70c` |
| 26 Aralık | Zehirli bitki, tat öğrenme, yumuşak kotayla uzun koşu, 40 koşu | `c3e91ea`, `47ef61a` |
| 26 Aralık | Kota başka başlangıçlarda, 30 koşu | `066b9e0`, `c5bd6dc` |
| 26 Aralık | Zehirden kaçınmayı öğrenen beyin devresi, 42 koşu | `abff347`, `6e0f059` |

## Son deneylerin sonucu

26 Aralık, ölçüler koşulardan önce yazıldı:

- **[Canlılar zehirden kaçınmayı beyin devresiyle öğrendi](GECMIS.md#zehri-beyinle-öğrenmek).** Ana canlı yaklaşık %24 arttı, zehirli öğün payı 0,30'dan 0,22'ye indi. Bugünkü öğrenme hızında nüfusa etki bulunmadı.
- **[Zooplanktonu küçük yüzücünün kotası koruyor](GECMIS.md#kota-nasıl-ve-kimi-sınırlıyor).** Yumuşak kota da topluluğu taşıyor. Tepe avcı kotanın yerini tutmadı.
- **[Kota bulguları 10 başka başlangıçta da çıktı](GECMIS.md#yumuşak-kota-uzun-sürede-ve-başka-başlangıçlarda).** Yumuşak kota 8.000 adımda da taşıdı, ama ana canlı yaklaşık %20 azaldı.
- **[Yol eklenince canlılar laboratuvarda öğrendi](GECMIS.md#beyinde-yol).** 296 canlının 286'sı. Bugünkü öğrenme hızı yetmiyor.
- **[Zehirli dünyada tat öğrenme ana canlıyı artırdı](GECMIS.md#zehirli-bitki-ve-tat-öğrenme).** Etkinin çoğu Boğazlar'da.
- **[Büyük süzücü tutundu, parazitin etkisi bulunmadı](GECMIS.md#büyük-süzücü-ve-parazit).**

25 Aralık, iki deney. Ölçüler koşulardan önce yazıldı.

- **[Dengeyi kota taşıyor](GECMIS.md#yavru-alanlarının-üç-parçası).** Kota kalkınca zooplankton 14 / 14 tükendi, küçük yüzücü yaklaşık 10 katına çıktı. Erken bölünmenin etkisi %1,4, sığınakta fark bulunmadı.
- **[Canlılar laboratuvar görevini öğrenemiyor](GECMIS.md#beyin-laboratuvarı).** Hiçbir düzende fark yok, 10 kat hızlı öğrenmede de. Dönüşü besleyen hücreler görevde susuyor.

22 Aralık, [tepe avcı ve kural çıkarma](GECMIS.md#tepe-avcı-ve-denge-kurallarının-çıkarma-deneyi): sürü küçük avı biraz azaltıyor (11 / 14). Besin değiştirme ve üreme alanı 2.000 adımda etki göstermedi. Tepe avcı 14 koşunun hepsinde tutundu, 12'den 23–45 bireye çıktı.

## Süren iş

Süren koşu yok. 22 Aralık'ta onaylanan sıradan kalan: tepe avcıyla uzun koşu (80 bölüm) ve yavru alanlarının farklı başlangıçları (20 koşu) başlamadı. 26 Aralık'taki başka başlangıçlar deneyi kotayı sınadı, onun yerine geçmez.

## Bekleyen kararlar

1. Sıradaki adım. Öneri: öğrenme hızını evrime açmak. Üç aday [FIKIRLER.md](belgeler/FIKIRLER.md#sırada) içinde.
2. Yumuşak kotanın yeni varsayılan olup olmayacağı. Ana canlıdaki azalma açıklanmadan önerilmez.
3. `ufuk/journal` içindeki eski 179 fazla yerel kopyanın silinmesi, yaklaşık 7 GB. 25–26 Aralık koşularının kopyaları da orada, onların doğrulanmış arşivi `history/runs` içinde. Dört `Lag-*` canlı oturumu kalır.

## Dikkat edilecekler

- **Klasör düzeni.** 26 Aralık 2026'da kök dizindeki dosyalar türlerine göre klasörlere taşındı, tablo [README](README.md#klasörler) içinde. Taşımadan önceki commitlerde dosyalar köktedir. Yeni rapor `raporlar/`, görsel `medya/`, belge `belgeler/` içine konur.
- **Hızlı yol.** `ufuk.experiment --fast`, `ufuk.nursery_parts` ve `ufuk.brain_lab` Rust çekirdeğini kullanır, `rustc` ister. Sonuç Python ile birebir aynıdır. Kayıt dahil bir adım dört paralel koşuda 144 ms yerine 78 ms sürer. Koşu başına bir çekirdek ve 250 MB bellek, açılışta kısa süre 630 MB. Elektrik kesilirse son 50 adıma kadar kayıt kaybolur. Derlenen dosya `ufuk/journal/native` içindedir, silinirse yeniden derlenir.
- **Gecmis.html** artık 0,3 MB. `raporlar/` içinde, koşuların verisi `raporlar/Gecmis-veri` klasöründe, ikisi yan yana durmalı.
- **Disk.** C: sürücüsünde yaklaşık 105 GB boş yer var (26 Aralık). Bir 2.000 adımlık koşu arşivde yaklaşık 36 MB tutar. `.git` her arşivlenen koşunun bir kopyasını saklar.
- **Geçmiş sayfası.** `python -m ufuk.timeline` seçenek almaz, hemen çalışır ve `history/runs` içindeki her kaydı sayfaya ekler. Yarım bir seri arşivdeyken çalıştırma.
- **Bellek.** `python -m ufuk.timeline` en çok 3 işçiyle çalışır. 6 işçi belleği aştı. Deney koşuları 9–10 paralel işle, `OMP_NUM_THREADS=1` ile çalıştı.
- **Kaynak özeti.** Bir koşunun `source_hash` değeri bütün `.py` dosyalarını kapsar. Koşular başlarken `.py` dosyası değiştirme. Kodu koşulardan önce commitle.
- **Başka ajan.** Aynı ağaçta Codex de commit atabilir. Commitlerde dosya yollarını açıkça ver.

## Sık kullanılan komutlar

```
python -X utf8 run_tests.py --all -j 6
python -X utf8 -m ufuk.experiment --journal history/runs/V-Web3-{deniz}-155000-160000.sqlite --at 160000 --steps 2000 --balance 4 [--apex | --without KURAL | --without-part PARÇA] --future AKIŞ --name AD --fast
python -X utf8 -m ufuk.freeze_run AD
python -X utf8 -m ufuk.effects
python -X utf8 -m ufuk.timeline
python -X utf8 -m ufuk.check_history
```

Tam test takımı 6 işle yaklaşık 6 dakika sürer. Etki sayfası yaklaşık 10 saniye, geçmiş görünümü birkaç dakika.
