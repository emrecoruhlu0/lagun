# Projenin durumu

22 Aralık 2026 · Dal `codex/fizik-belgesel` · Son deney commiti `9b9dc35`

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

## Bekleyen kararlar

Kullanıcıya soruldu, henüz yanıt yok.

1. **Tepe avcıyla uzun koşu.** En az 10.000 adım. Soru: tepe avcı nüfusu dengeleniyor mu, küçük yüzücüyü tüketiyor mu? Aynı akışlarla `full` ve `apex` kolları yeterli. Başlangıç olarak `V-Abl-{full|apex}-{deniz}-{akış}-160000-162000` kayıtlarının 162.000. adımı kullanılabilir. Bu durumda karşılaştırmada önceki 2.000 adımın da sayılacağını açıkla.
2. **Dell'e yedek.** Ayrıntılar [DEPOLAMA.md](DEPOLAMA.md) içinde. Öneri: önce 12 GB'lık `history/runs` arşivi Dell'e doğrulanarak kopyalansın. Sonra `ufuk/journal` içindeki 179 fazla yerel kopya silinsin, yaklaşık 7 GB. Dört `Lag-*` canlı oturumu kalır. Kullanıcı onayı olmadan hiçbir şey aktarılmaz ve silinmez.

## Dikkat edilecekler

- **Gecmis.html 99 MB.** GitHub 100 MB üzerini kabul etmez. Bir sonraki büyük deneyden önce sayfa koşu gruplarına bölünmeli ya da eski koşular özet olarak gömülmeli. Depo şu an hiçbir yere gönderilmiyor.
- **Disk.** C: sürücüsünde 24 GB boş yer var. Bir 2.000 adımlık koşu arşivde yaklaşık 36 MB tutar, `.git` her yenilenen Gecmis.html için yeni bir kopya saklar.
- **Bellek.** `python -m ufuk.timeline` en çok 3 işçiyle çalışır. 6 işçi belleği aştı. Deney koşuları 9–10 paralel işle, `OMP_NUM_THREADS=1` ile çalıştı.
- **Kaynak özeti.** Bir koşunun `source_hash` değeri bütün `.py` dosyalarını kapsar. Koşular başlarken `.py` dosyası değiştirme. Kodu koşulardan önce commitle.
- **Başka ajan.** Aynı ağaçta Codex de commit atabilir. Commitlerde dosya yollarını açıkça ver.

## Sık kullanılan komutlar

```
python -X utf8 run_tests.py --all -j 6
python -X utf8 -m ufuk.experiment --journal history/runs/V-Web3-{deniz}-155000-160000.sqlite --at 160000 --steps 2000 --balance 4 [--apex | --without KURAL] --future AKIŞ --name AD
python -X utf8 -m ufuk.freeze_run AD
python -X utf8 -m ufuk.effects
python -X utf8 -m ufuk.timeline
python -X utf8 -m ufuk.check_history
```

Tam test takımı 6 işle yaklaşık 6 dakika sürer. Etki sayfası yaklaşık 10 saniye, geçmiş görünümü birkaç dakika.
