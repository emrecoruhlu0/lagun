# Projenin durumu

23 Aralık 2026 · Dal `codex/fizik-belgesel` · Son deney commiti `9b9dc35`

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

## Son deneyin sonucu

[Ayrıntılar](GECMIS.md#tepe-avcı-ve-denge-kurallarının-çıkarma-deneyi). Altı kol, iki deniz, yedi akış, 160.000–162.000. Ana ölçüler koşulardan önce yazıldı.

- **Yavru alanları** dengeyi taşıyor. Çıkarılınca zooplankton 413'ten 86'ya düştü, bir küçük grup yok oldu, 14 / 14.
- **Sürü ve ava katılma** küçük avı biraz azaltıyor, 14 çiftin 11'inde.
- **Besin değiştirme** ve **üreme alanı** 2.000 adımda hiçbir ölçüde etki göstermedi.
- **Tepe avcı** 14 koşunun hepsinde tutundu, 12'den 23–45 bireye çıktı. Küçük yüzücüleri 14 / 14 azalttı. 2.000. adımda sayısı hâlâ artıyordu.

## Süren iş

Kullanıcı 22 Aralık'ta önerilen sırayı onayladı: yedek, geçmiş sayfası, uzun koşu, farklı başlangıçlar, parazit. Ön kayıt [FIKIRLER.md](FIKIRLER.md) içinde, kod `5010a7e`.

- **Bitti:** Dell yedeği ([DEPOLAMA.md](DEPOLAMA.md)) ve `Gecmis.html` sayfasının bölünmesi (`f517296`, `c5afd7c`).
- **Durduruldu:** Koşular kullanıcının isteğiyle durduruldu. Yeniden başlatmadan önce sor. Parazitte 14 koşunun 10'u tamam. 5'i `history/runs` içinde ama commitlenmedi, 5'i `ufuk/journal` içinde ve `freeze_run` bekliyor. Eksik dört koşu: iki denizde `162097` ve `162113`. Farklı başlangıçlar (20 koşu) ve uzun koşu (80 bölüm) başlamadı.
- **Parazit sonucundan önce:** Birkaç `V-Abl-full` kaydının yeni kodla baştan sona aynı çıktığını doğrula. Karşılaştırma onlara dayanıyor. 25 Aralık: `162011` akışında iki denizin kaydı aynı çıktı (`ufuk.nursery_parts --check`).

- **Kuramsal inceleme (23 Aralık):** Koşu açılmadan yapıldı. Sıra değişti: beyin laboratuvarı ve dengeyi üç parçaya ayırma öne alındı. İkisinin ön kaydı [FIKIRLER.md](FIKIRLER.md#yeni-iki-deney-ön-kayıt) içinde. Beyin laboratuvarının kodu hazır ([ufuk/brain_lab.py](ufuk/brain_lab.py)), hızlı öğrenen üçüncü düzen de eklendi, asıl deneyi çalıştırılmadı. Denge deneyinin kodu da hazır ([ufuk/nursery_parts.py](ufuk/nursery_parts.py)), koşuları başlamadı.

## Bekleyen kararlar

1. Beyin laboratuvarının asıl deneyinin ne zaman çalıştırılacağı: `python -X utf8 -m ufuk.brain_lab --run -j 4`, yaklaşık 5 dakika.
2. Denge deneyinin 42 koşusunun ne zaman başlatılacağı: `python -X utf8 -m ufuk.nursery_parts --run -j 4`. Parazitin eksik dört koşusu da bekliyor.
3. `ufuk/journal` içindeki 179 fazla yerel kopyanın silinmesi, yaklaşık 7 GB. Dört `Lag-*` canlı oturumu ve yeni `V-Para-*` kayıtları kalır.

## Dikkat edilecekler

- **Hızlı yol.** `ufuk.experiment --fast`, `ufuk.nursery_parts` ve `ufuk.brain_lab` Rust çekirdeğini kullanır, `rustc` ister. Sonuç Python ile birebir aynıdır. Kayıt dahil bir adım dört paralel koşuda 144 ms yerine 78 ms sürer. Koşu başına bir çekirdek ve 250 MB bellek, açılışta kısa süre 630 MB. Elektrik kesilirse son 50 adıma kadar kayıt kaybolur. Derlenen dosya `ufuk/journal/native` içindedir, silinirse yeniden derlenir.
- **Gecmis.html** artık 0,3 MB. Koşuların verisi `Gecmis-veri` klasöründe, ikisi yan yana durmalı.
- **Disk.** C: sürücüsünde 142 GB boş yer var (25 Aralık). Bir 2.000 adımlık koşu arşivde yaklaşık 36 MB tutar. `.git` her arşivlenen koşunun bir kopyasını saklar.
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
