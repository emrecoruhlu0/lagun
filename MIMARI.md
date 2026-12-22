# Lagün · Kodun haritası

Bu sayfa kodun nasıl katmanlandığını, verinin nerede durduğunu ve bilinen teknik borçları özetler. Deney sonuçları [GECMIS.md](GECMIS.md) içinde. Kurulum ve testler [README](README.md) içinde.

## Katmanlar

Her yeni deney bir öncekinin kurallarını devralan bir alt sınıftır. Eski dünyalar kendi sınıflarıyla açıldığı için önceki deneyler değişmeden tekrarlanabilir. Zincir yukarıdan aşağıya doğru büyür.

| Katman | Sınıf | Dosya | Ne ekler |
|---|---|---|---|
| 2B laboratuvar | `World` | [world.py](world.py) | Duvarlı alan, ışın görüşü, ses, koku |
| | `LabWorld` | [habitat.py](habitat.py) | JSON senaryolar, tohumlu işlemci koşuları, kalıtsal hafıza |
| | `Arena` | [arena.py](arena.py) | Duvarsız alan, 500 turluk seçilim karşılaşmaları |
| | `FreeWorld` | [arena_free.py](arena_free.py) | Seçilimsiz serbest dünya |
| | `Ecosystem` | [ecosystem.py](ecosystem.py) | Mevsimler, tohum bankası |
| Lagün | `Lagoon` | [lagoon.py](lagoon.py) | Sürekli ekoloji, yumurta, yağ, leş |
| | `Tide` | [tide.py](tide.py) | Tek üreme topluluğu, serbest beslenme |
| Boğaz | `Pool` | [reef/model.py](reef/model.py) | Eşeyli üreme, iki yerel habitat |
| | `Sea` | [reef/ocean.py](reef/ocean.py) | Sualtı arazisi, nişler, akıntılar |
| 3B | `Volume` | [pelagic/volume.py](pelagic/volume.py) | Derinlik ekseni |
| Ufuk | `Fauna` | [ufuk/fauna.py](ufuk/fauna.py) | Dört gövde biçimi |
| | `FoodWeb` | [ufuk/foodweb.py](ufuk/foodweb.py) | Besin ağı ve mineraller |
| | `Web2`, `Web3` | [ufuk/web2.py](ufuk/web2.py), [ufuk/web3.py](ufuk/web3.py) | Hareketli küçük canlılar |
| | `OpenWeb` | [ufuk/ecology.py](ufuk/ecology.py) | 160.000 sonrası açık ekoloji |
| | `Contest` | [ufuk/defense.py](ufuk/defense.py) | Av ve savunma |
| | `Balanced` | [ufuk/balance.py](ufuk/balance.py) | Denge uygulamaları |
| | `Wild` | [ufuk/wild.py](ufuk/wild.py) | Işık, bulanıklık, momentum, yaralar |

Sinir ağları ayrı bir zincirdir. [brain.py](brain.py) içindeki `EvolvableBrain` temel ağdır. [ufuk/memory.py](ufuk/memory.py) hafızayı, [ufuk/spikes.py](ufuk/spikes.py) ateşleyen hücreleri, [ufuk/circuits.py](ufuk/circuits.py) birikimli devreleri ekler.

Ufuk katmanları bir dünyaya `install(...)` işleviyle takılır. Bu işlev kayıttaki kural sürümünü kontrol eder ve nesnenin sınıfını değiştirir, örneğin `p.__class__ = Wild`. Kaydedilmiş bir dünya geri yüklenirken aynı sıra tekrarlanır.

[dallar](dallar) ve [ufuk/world.py](ufuk/world.py) kolları arşivlenmiş kontrol noktalarından başlatır. Kaynak kayıtlara geri yazmaz.

## Veri nerede

| Konum | İçerik | Git |
|---|---|---|
| `history/runs/*.sqlite` | Doğrulanmış, mühürlenmiş adım günlükleri | Evet. Üzerine yazılmaz |
| `history/*.json`, `history/*.csv` | Arşivden yeniden hesaplanan ölçümler | Evet |
| `ufuk/journal/` | Yeni yerel koşuların günlükleri | Hayır |
| `ufuk/experiments/` | Toplu koşuların ek çıktıları | Hayır |
| `**/saves/` | Canlı oturum kayıtları | Hayır |
| `reef/experiments/`, `pelagic/runs/`, `dallar/runs/` | Eski deneylerin kayıtları | Evet |
| Kökteki `.html`, `.mp4`, `.png` | Raporlar, kayıtlar ve filmler | Evet |
| Kökteki `.zip` | Eski çevrimdışı paketler | Git LFS |

[DEPOLAMA.md](DEPOLAMA.md) boyutları ve arşivleme önerisini içerir.

## Bir deneyin yolu

1. Kodu commitle. Günlük o anki Git sürümünü kaydeder.
2. `python -m ufuk.experiment` veya canlı istasyonla koşuyu başlat. Günlük `ufuk/journal` altına yazılır.
3. Tamamlanan koşuyu `python -m ufuk.freeze_run KAYIT_ADI` ile doğrula ve `history/runs` içine al.
4. Sonuçları [GECMIS.md](GECMIS.md) içinde özetle.
5. `python -m ufuk.timeline` ile [Gecmis.html](Gecmis.html) görünümünü yenile. `python -m ufuk.check_history` ile kontrol et.
6. `python run_tests.py --all -j 4` ile testleri çalıştır.

## Bilinen teknik borçlar

21 Aralık 2026 incelemesinde bulundu. Hiçbiri doğrulanmış bir sonucu değiştirmiyor. Yeni bir mekanizma eklemeden önce dikkate alınmalı.

- **Derin kalıtım zinciri.** Bir davranışın hangi katmandan geldiğini bulmak için 18 sınıfa bakmak gerekebilir. Yeni kurallar mümkünse ayrı, sınanabilir işlevler olarak eklenmeli.
- **Global rastgele sayı üreteci.** Kalıtım ve hareket Python'un ortak `random` durumunu kullanır, örneğin [reef/inheritance.py](reef/inheritance.py). Kontrol noktaları bu durumu saklar ve `load` onu geri yazar. Bugünkü sunucular bu durumu korur: [reef/viewer.py](reef/viewer.py) her komutu tek kilitle sıraya koyar. [ufuk/station.py](ufuk/station.py) dünyayı yalnızca hesap iş parçacığında geri yükler ve ilerletir. Tarayıcı istekleri RNG'ye dokunmayan okuyucular kullanır, örneğin `scope.read_specimen`. Yeni bir istek bu kuralı bozup aynı süreçte `restore` veya `load` çağırırsa çalışan koşunun sırası değişir ve `freeze_run` tekrarı tutmaz.
- **İsimsiz katsayılar.** Fizik ve ekoloji katsayılarının çoğu satır içinde sayı olarak yazılı, örneğin [ufuk/wild.py](ufuk/wild.py) içindeki ışık ve bulanıklık değerleri. Bir değeri değiştirmek eski sonuçları değiştirir. Bu yüzden sabitleri adlandırırken değerler korunmalı.
- **Büyük üretilmiş dosyalar.** [Gecmis.html](Gecmis.html) 21 Aralık 2026'da 115 MB'den 62 MB'ye indi. Aynı gün 28 yeni koşuyla 72 MB, 22 Aralık'ta 84 çıkarma koşusuyla 99 MB (95 MiB) oldu. [ufuk/columns.py](ufuk/columns.py) aynı alanın değerlerini yan yana koyar ve kayıpsız sıkıştırır. 181 koşudaki 479.436 satır ile yoğunluk haritaları eski sayfayla tarayıcıda birebir eşleşti. Her yenilemede Git'e yine yeni bir kopya girer. GitHub 100 MB üzerindeki dosyaları kabul etmez, bu sınıra çok yaklaşıldı. Bir sonraki büyük deneyden önce sayfa koşu gruplarına bölünmeli ya da eski koşular özet olarak gömülmeli. `history/runs` 12 GB. Git sıkıştırması bu dosyalarda yer kazandırmıyor.
- **Uzak yedek yok.** Depo yalnızca bu bilgisayarda ve OneDrive klasöründe. Bağımsız bir Git yedeği önerilir. Dell'e yedek planı [DEPOLAMA.md](DEPOLAMA.md) içinde.
- **İstatistiksel tekrar eksik.** Karşılaştırmaların çoğu tek tohum ve tek soy geçmişine dayanır. GECMIS.md bunu her deneyde belirtiyor. İlk örnek olarak [av ve savunma deneyi](GECMIS.md#yedi-akışla-tekrar) yedi akışla tekrarlandı. [ufuk/contest_replicates.py](ufuk/contest_replicates.py) eşleştirilmiş farkları ve Wilcoxon testini hesaplar. Diğer deneyler için de aynı düzen kullanılabilir. Akışlar aynı kuruculardan başladığı için farklı başlangıçlarla tekrar hâlâ eksik.

## Eski belgeler

[eski/](eski) klasörü ilk 2B sürümün CUDA notlarını ve ilk öneri listesini saklar. `main.py`, `config.py` ve `world.py` ile birlikte o çalışma yolunu anlatırlar. Güncel modele ait değillerdir.
