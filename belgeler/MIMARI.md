# Lagün · Kodun haritası

Bu sayfa kodun nasıl katmanlandığını, verinin nerede durduğunu ve bilinen teknik borçları özetler. Deney sonuçları [GECMIS.md](../GECMIS.md) içinde. Kurulum ve testler [README](../README.md) içinde.

## Katmanlar

Her yeni deney bir öncekinin kurallarını devralan bir alt sınıftır. Eski dünyalar kendi sınıflarıyla açıldığı için önceki deneyler değişmeden tekrarlanabilir. Zincir yukarıdan aşağıya doğru büyür.

| Katman | Sınıf | Dosya | Ne ekler |
|---|---|---|---|
| 2B laboratuvar | `World` | [world.py](../cekirdek/world.py) | Duvarlı alan, ışın görüşü, ses, koku |
| | `LabWorld` | [habitat.py](../cekirdek/habitat.py) | JSON senaryolar, tohumlu işlemci koşuları, kalıtsal hafıza |
| | `Arena` | [arena.py](../cekirdek/arena.py) | Duvarsız alan, 500 turluk seçilim karşılaşmaları |
| | `FreeWorld` | [arena_free.py](../cekirdek/arena_free.py) | Seçilimsiz serbest dünya |
| | `Ecosystem` | [ecosystem.py](../cekirdek/ecosystem.py) | Mevsimler, tohum bankası |
| Lagün | `Lagoon` | [lagoon.py](../cekirdek/lagoon.py) | Sürekli ekoloji, yumurta, yağ, leş |
| | `Tide` | [tide.py](../cekirdek/tide.py) | Tek üreme topluluğu, serbest beslenme |
| Boğaz | `Pool` | [reef/model.py](../reef/model.py) | Eşeyli üreme, iki yerel habitat |
| | `Sea` | [reef/ocean.py](../reef/ocean.py) | Sualtı arazisi, nişler, akıntılar |
| 3B | `Volume` | [pelagic/volume.py](../pelagic/volume.py) | Derinlik ekseni |
| Ufuk | `Fauna` | [ufuk/fauna.py](../ufuk/fauna.py) | Dört gövde biçimi |
| | `FoodWeb` | [ufuk/foodweb.py](../ufuk/foodweb.py) | Besin ağı ve mineraller |
| | `Web2`, `Web3` | [ufuk/web2.py](../ufuk/web2.py), [ufuk/web3.py](../ufuk/web3.py) | Hareketli küçük canlılar |
| | `OpenWeb` | [ufuk/ecology.py](../ufuk/ecology.py) | 160.000 sonrası açık ekoloji |
| | `Contest` | [ufuk/defense.py](../ufuk/defense.py) | Av ve savunma |
| | `Balanced` | [ufuk/balance.py](../ufuk/balance.py) | Denge uygulamaları |
| | `Wild` | [ufuk/wild.py](../ufuk/wild.py) | Işık, bulanıklık, momentum, yaralar |

`cekirdek/` içindeki modüller kısa adlarıyla içe aktarılır (`from brain import ...`). Eski kayıtlar bu adları beklediği için paket adı eklenmedi. `ufuk`, `reef`, `pelagic` ve `dallar` açılırken bu klasörü modül yoluna ekler. Kökteki bir dosyanın yeni klasörünü [cekirdek/duzen.py](../cekirdek/duzen.py) verir.

Sinir ağları ayrı bir zincirdir. [brain.py](../cekirdek/brain.py) içindeki `EvolvableBrain` temel ağdır. [ufuk/memory.py](../ufuk/memory.py) hafızayı, [ufuk/spikes.py](../ufuk/spikes.py) ateşleyen hücreleri, [ufuk/circuits.py](../ufuk/circuits.py) birikimli devreleri ekler. [ufuk/brain_lab.py](../ufuk/brain_lab.py) kayıtlı canlıların kopyalarıyla öğrenmeyi dünya ilerletmeden sınar.

**Hızlı yol.** [ufuk/native.py](../ufuk/native.py), sinir ağının [Rust çekirdeğini](../ufuk/circuits.rs) derler ve bağlar. Bir süreçte `accelerate()` çağrılmadıkça her şey Python ile çalışır. Çekirdek yalnız `regions` kipini üstlenir. [ufuk/circuits.py](../ufuk/circuits.py) asıl tanımdır, birinde yapılan değişiklik ötekinde de yapılmalı ve `ufuk.test_native` geçmelidir.

[ufuk/balance.py](../ufuk/balance.py) içindeki `nurseries` kuralı üç parçaya ayrılabilir: `quota`, `early_split`, `refuge`. [ufuk/nursery_parts.py](../ufuk/nursery_parts.py) bu parçaları tek tek çıkaran deneyi yürütür ve çözümler.

[ufuk/series.py](../ufuk/series.py), bir kuralı eklenmiş veya değiştirilmiş kolları arşivdeki tam denge kayıtlarıyla karşılaştırır: yumuşak ve kısmi kotalar (`QUOTAS`), parazit, [büyük süzücü](../ufuk/filterer.py), [zehirli bitki ve tat öğrenme](../ufuk/toxin.py), [öğrenen tat devresi](../ufuk/palate.py). [ufuk/long_run.py](../ufuk/long_run.py) yumuşak kotayı daha uzun sürdürür, [ufuk/other_starts.py](../ufuk/other_starts.py) kotayı başka başlangıçlarda sınar. [ufuk/brain_path.py](../ufuk/brain_path.py), laboratuvardaki canlılara ışından dönüşe giden bir yol ekler.

Ufuk katmanları bir dünyaya `install(...)` işleviyle takılır. Bu işlev kayıttaki kural sürümünü kontrol eder ve nesnenin sınıfını değiştirir, örneğin `p.__class__ = Wild`. Kaydedilmiş bir dünya geri yüklenirken aynı sıra tekrarlanır.

[dallar](../dallar) ve [ufuk/world.py](../ufuk/world.py) kolları arşivlenmiş kontrol noktalarından başlatır. Kaynak kayıtlara geri yazmaz.

## Veri nerede

| Konum | İçerik | Git |
|---|---|---|
| `history/runs/*.sqlite` | Doğrulanmış, mühürlenmiş adım günlükleri | Evet. Üzerine yazılmaz |
| `history/*.json`, `history/*.csv` | Arşivden yeniden hesaplanan ölçümler | Evet |
| `ufuk/journal/` | Yeni yerel koşuların günlükleri | Hayır |
| `ufuk/experiments/` | Toplu koşuların ek çıktıları | Hayır |
| `**/saves/` | Canlı oturum kayıtları | Hayır |
| `reef/experiments/`, `pelagic/runs/`, `dallar/runs/` | Eski deneylerin kayıtları | Evet |
| `raporlar/`, `medya/` | HTML raporlar, videolar ve görseller | Evet |
| `veri/` | 2B dönemin tabloları, senaryoları ve kayıtları | Evet |
| `paketler/*.zip` | Eski çevrimdışı paketler | Git LFS |

[DEPOLAMA.md](DEPOLAMA.md) boyutları ve arşivleme önerisini içerir.

## Bir deneyin yolu

1. Kodu commitle. Günlük o anki Git sürümünü kaydeder.
2. `python -m ufuk.experiment` veya canlı istasyonla koşuyu başlat. Günlük `ufuk/journal` altına yazılır.
3. Tamamlanan koşuyu `python -m ufuk.freeze_run KAYIT_ADI` ile doğrula ve `history/runs` içine al.
4. Sonuçları [GECMIS.md](../GECMIS.md) içinde özetle.
5. `python -m ufuk.timeline` ile [Gecmis.html](../raporlar/Gecmis.html) görünümünü yenile. `python -m ufuk.check_history` ile kontrol et.
6. `python run_tests.py --all -j 4` ile testleri çalıştır.

## Bilinen teknik borçlar

21 Aralık 2026 incelemesinde bulundu. Hiçbiri doğrulanmış bir sonucu değiştirmiyor. Yeni bir mekanizma eklemeden önce dikkate alınmalı.

- **Derin kalıtım zinciri.** Bir davranışın hangi katmandan geldiğini bulmak için 18 sınıfa bakmak gerekebilir. Yeni kurallar mümkünse ayrı, sınanabilir işlevler olarak eklenmeli.
- **Global rastgele sayı üreteci.** Kalıtım ve hareket Python'un ortak `random` durumunu kullanır, örneğin [reef/inheritance.py](../reef/inheritance.py). Kontrol noktaları bu durumu saklar ve `load` onu geri yazar. Bugünkü sunucular bu durumu korur: [reef/viewer.py](../reef/viewer.py) her komutu tek kilitle sıraya koyar. [ufuk/station.py](../ufuk/station.py) dünyayı yalnızca hesap iş parçacığında geri yükler ve ilerletir. Tarayıcı istekleri RNG'ye dokunmayan okuyucular kullanır, örneğin `scope.read_specimen`. Yeni bir istek bu kuralı bozup aynı süreçte `restore` veya `load` çağırırsa çalışan koşunun sırası değişir ve `freeze_run` tekrarı tutmaz.
- **İsimsiz katsayılar.** Fizik ve ekoloji katsayılarının çoğu satır içinde sayı olarak yazılı, örneğin [ufuk/wild.py](../ufuk/wild.py) içindeki ışık ve bulanıklık değerleri. Bir değeri değiştirmek eski sonuçları değiştirir. Bu yüzden sabitleri adlandırırken değerler korunmalı.
- **Büyük üretilmiş dosyalar.** Çözüldü, 22 Aralık 2026. [Gecmis.html](../raporlar/Gecmis.html) 99 MB olmuştu. Artık 0,3 MB, her koşunun verisi `raporlar/Gecmis-veri/KOŞU.js` dosyasında duruyor ve koşu seçildiğinde yükleniyor. 293 koşunun verisi eski sayfadakiyle birebir aynı. Yenilemede yalnız değişen koşuların dosyası yazılır, Git'e de yalnız onlar girer. Sayfayı taşırken klasörü de yanına al. [ufuk/columns.py](../ufuk/columns.py) sıkıştırması değişmedi. `history/runs` 12 GB. Git sıkıştırması bu dosyalarda yer kazandırmıyor.
- **Uzak yedek yok.** Depo yalnızca bu bilgisayarda ve OneDrive klasöründe. `history/runs` arşivinin doğrulanmış kopyası 22 Aralık 2026'da Dell'e alındı, ayrıntılar [DEPOLAMA.md](DEPOLAMA.md) içinde. Bağımsız bir Git yedeği hâlâ önerilir.
- **İstatistiksel tekrar eksik.** Karşılaştırmaların çoğu tek tohum ve tek soy geçmişine dayanır. GECMIS.md bunu her deneyde belirtiyor. İlk örnek olarak [av ve savunma deneyi](../GECMIS.md#yedi-akışla-tekrar) yedi akışla tekrarlandı. [ufuk/contest_replicates.py](../ufuk/contest_replicates.py) eşleştirilmiş farkları ve Wilcoxon testini hesaplar. Diğer deneyler için de aynı düzen kullanılabilir. Akışlar aynı kuruculardan başladığı için farklı başlangıçlarla tekrar hâlâ eksik.

## Eski belgeler

[eski/](../eski) klasörü ilk 2B sürümün CUDA notlarını ve ilk öneri listesini saklar. `main.py`, `config.py` ve `world.py` ile birlikte o çalışma yolunu anlatırlar. Güncel modele ait değillerdir.
