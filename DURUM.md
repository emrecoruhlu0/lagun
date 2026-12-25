# Projenin durumu

25 Aralık 2026 · Dal `codex/fizik-belgesel` · Son deney verisi `2a46d04`

Yeni bir sohbete buradan başla. Çalışma kuralları [AGENTS.md](AGENTS.md), kodun haritası [MIMARI.md](MIMARI.md), bütün deneyler [GECMIS.md](GECMIS.md), sıradaki fikirler [FIKIRLER.md](FIKIRLER.md), eklentilerin ölçülen etkisi [Etkiler.html](Etkiler.html) içinde.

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

## Son deneylerin sonucu

25 Aralık, iki deney. Ölçüler koşulardan önce yazıldı.

- **[Dengeyi kota taşıyor](GECMIS.md#yavru-alanlarının-üç-parçası).** Kota kalkınca zooplankton 14 / 14 tükendi, küçük yüzücü yaklaşık 10 katına çıktı. Erken bölünmenin etkisi %1,4, sığınakta fark bulunmadı.
- **[Canlılar laboratuvar görevini öğrenemiyor](GECMIS.md#beyin-laboratuvarı).** Hiçbir düzende fark yok, 10 kat hızlı öğrenmede de. Dönüşü besleyen hücreler görevde susuyor.

22 Aralık, [tepe avcı ve kural çıkarma](GECMIS.md#tepe-avcı-ve-denge-kurallarının-çıkarma-deneyi): sürü küçük avı biraz azaltıyor (11 / 14). Besin değiştirme ve üreme alanı 2.000 adımda etki göstermedi. Tepe avcı 14 koşunun hepsinde tutundu, 12'den 23–45 bireye çıktı.

## Süren iş

Kullanıcı 22 Aralık'ta önerilen sırayı onayladı: yedek, geçmiş sayfası, uzun koşu, farklı başlangıçlar, parazit. Ön kayıt [FIKIRLER.md](FIKIRLER.md) içinde, kod `5010a7e`.

- **Bitti:** Dell yedeği ([DEPOLAMA.md](DEPOLAMA.md)) ve `Gecmis.html` sayfasının bölünmesi (`f517296`, `c5afd7c`).
- **Durduruldu:** Koşular kullanıcının isteğiyle durduruldu. Yeniden başlatmadan önce sor. Parazitte 14 koşunun 10'u tamam. 5'i `history/runs` içinde ama commitlenmedi, 5'i `ufuk/journal` içinde ve `freeze_run` bekliyor. Eksik dört koşu: iki denizde `162097` ve `162113`. Farklı başlangıçlar (20 koşu) ve uzun koşu (80 bölüm) başlamadı.
- **Parazit sonucundan önce:** Birkaç `V-Abl-full` kaydının yeni kodla baştan sona aynı çıktığını doğrula. Karşılaştırma onlara dayanıyor. 25 Aralık: `162011` akışında iki denizin kaydı aynı çıktı (`ufuk.nursery_parts --check`).

- **Kuramsal inceleme (23 Aralık):** Beyin laboratuvarı ve dengeyi üç parçaya ayırma öne alındı. İkisi de 25 Aralık'ta bitti.

## Bekleyen kararlar

1. Sıradaki adım: daha yumuşak kota ya da ağda ışından dönüşe yol. İkisi de [FIKIRLER.md](FIKIRLER.md#sırada) içinde.
2. Parazitin eksik dört koşusunun ne zaman tamamlanacağı.
3. `ufuk/journal` içindeki 179 fazla yerel kopyanın silinmesi, yaklaşık 7 GB. Dört `Lag-*` canlı oturumu ve yeni `V-Para-*` kayıtları kalır.

## Dikkat edilecekler

- **Hızlı yol.** `ufuk.experiment --fast`, `ufuk.nursery_parts` ve `ufuk.brain_lab` Rust çekirdeğini kullanır, `rustc` ister. Sonuç Python ile birebir aynıdır. Kayıt dahil bir adım dört paralel koşuda 144 ms yerine 78 ms sürer. Koşu başına bir çekirdek ve 250 MB bellek, açılışta kısa süre 630 MB. Elektrik kesilirse son 50 adıma kadar kayıt kaybolur. Derlenen dosya `ufuk/journal/native` içindedir, silinirse yeniden derlenir.
- **Gecmis.html** artık 0,3 MB. Koşuların verisi `Gecmis-veri` klasöründe, ikisi yan yana durmalı.
- **Disk.** C: sürücüsünde 142 GB boş yer var (25 Aralık). Bir 2.000 adımlık koşu arşivde yaklaşık 36 MB tutar. `.git` her arşivlenen koşunun bir kopyasını saklar.
- **Parazit kayıtları ve geçmiş sayfası.** `python -m ufuk.timeline` seçenek almaz, hemen çalışır ve `history/runs` içindeki her kaydı sayfaya ekler. 25 Aralık'taki sayfa yarım parazit kayıtları dışarıda bırakılarak üretildi. Parazit bitmeden komutu düz çalıştırma.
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
