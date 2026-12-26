# Lagün · Deneyleri izleme ve tekrarlama

[Çevrimdışı geçmiş](raporlar/Gecmis.html) · [Canlı geçmiş](baslat/Lagun-Gecmis.cmd) · [3B laboratuvar](baslat/Lagun-Ufuk.cmd) · [Önceki Ufuk sonuçları](belgeler/UFUK.md)

[İki başlangıç · 3B belgesel](raporlar/Belgesel.html) · [Fizik, algı ve deney düzeni](belgeler/FIZIK-VE-CEKIM.md) · [Kurucu deneyleri](#kurucu-deneyleri)

[Denge · 200.000](raporlar/Denge-200000.html) · [Düzen ve bulgular](#denge-deneyi) · [Gözlem defteri](#gözlem-defteri)

[Av ve savunma · 162.000](raporlar/Av-Savunma.html) · [Deney düzeni ve bulgular](#av-ve-savunma)

[3, 6 ve 12 turu karşılaştır](raporlar/Beyin-Deneyi.html) · [İletim turu deneyi](#iletim-turu-deneyi)

[75.000. adım ve hafıza deneyleri](raporlar/Evrim-75000.html) · [Yeni bulgular](#sinirsel-hafıza-ve-kalıtım)

[75.500. adım ve ateşleme dizileri](raporlar/Atim-75500.html) · [Yöntem](#ateşleme-ve-öğrenme)

[80.000. adım ve sekiz mekanizma](raporlar/Devre-80000.html) · [Yöntem ve bulgular](#snn-dünyalarında-nesiller)

[Kim kimi yedi?](raporlar/Besin-Agi.html) · [Besin ağı deneyi](#besin-ağı-deneyi)

## İlk bakış

1. `Gecmis.html` dosyasını güncel bir tarayıcıda aç. Kopyada 130 seri ve toplam 378.300 adım bulunur. 39.000 adım arşivden yeniden hesaplandı, 339.300 adım deneylerde kaydedildi. Başlangıç gözlemleri adım sayısına dahil değildir.
2. Üst menüden **A · Referans · 1.024 · Deney** seç. Ölçümü **Bitki** yap. 66.266. adımda bitki sayısı 1.878’e iniyor. Bir adım ileri veya geri giderek olayları ve konum dağılımını karşılaştır.
3. **Nüfus sınırı ve besin** tablosunun son sütununda 66.611’e tıkla. 4.096 sınırındaki koşuda o anda 14 bitki kalıyor. Canlı sayısındaki düşüşü görmek için ölçümü **Canlı nüfusu** yap.
4. Yeni oturumları ve en güncel Git geçmişini görmek için `Lagun-Gecmis.cmd` dosyasını çalıştır. **Bu adımdan devam et** seçili adımdan bağımsız bir dünya açar. Ara adımların geri yüklenmesi işlemci hızına ve en yakın kontrol noktasına bağlı olarak birkaç dakika sürebilir. Tekrarı başlatınca yeni bir günlük oluşur.
5. `Lagun-Ufuk.cmd` içinden **Yumurta dahil üst sınır** değerini seçip **Yeni kol aç** düğmesine bas. Sınır, o anki canlı ve yumurta toplamının altına inemez. Eski kayıtlar başlangıçtaki kurallarla açılır. Sunucuyu kapatırken komut penceresinde Ctrl+C kullan.

Çevrimdışı kopyada yoğunluk haritası 20 × 12 hücreli. Canlı geçmişte birey konumları görüntülenir. Tarayıcıda açık olan aynı sunucunun 3B görünümü tek dünyayı yönetir. Farklı bir geçmişi açınca önceki oturumun günlüğü korunur.

## 506 nereden geliyordu?

Eski 150 × 90 denizin sınırı `round(135 × 150 × 90 / 3600) = 506` idi. Ufuk 300 × 180’e genişlediğinde bitki kapasitesi 3.752’ye çıktı. Hayvan ve bekleyen yumurta toplamının sınırı eski değerinde kaldı. Aynı alan oranı yeni haritada 2.025 verir. **506 eski koşuları karşılaştırmak için varsayılan, 1.024 yeni denemeler için önerim.** 4.096 bu sürümün test edilen yazılım tavanı. Bilgisayarın mutlak üst sınırını ölçmedik.

Üreme için gereken enerji eşiği `118 + 145 × (dolu yer / sınır)²`. Dolayısıyla sınır yükseldiğinde aynı nüfusta eşik de düşer. Bu deneylerde aynı anda hem yer sayısı hem de nüfusa bağlı üreme baskısı değişiyor.

### Aynı A kaydından 1.000 adımlık dört koşu

66.000. adımda 505 canlı, 1 yumurta ve 3.737 bitki vardı. Başlangıç dosyalarını açıp yalnızca kapasitenin değiştiğini kontrol ettik. Canlı eklenmedi. En yüksek nüfus ve son nüfus sütunları yumurtaları içermez.

| Sınır | En yüksek nüfus | Son nüfus + yumurta | Doğum | Ölüm | En az bitki | Son bitki | Son ort. enerji |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 506 | 506 | 506 + 0 | 165 | 164 | 3.659 | 3.724 | 271,49 |
| 1.024 | 1.024 | 1.023 + 1 | 746 | 228 | 1.878 | 3.436 | 256,45 |
| 2.025 | 1.822 | 1.345 + 5 | 1.742 | 902 | 15 | 34 | 87,42 |
| 4.096 | 2.002 | 1.151 + 7 | 2.014 | 1.368 | 14 | 31 | 71,98 |

2.025 ve 4.096 kollarında nüfus tavana varmadan geriledi. Her iki kolda da besin ve enerji azaldı. 1.024 kolunda bitkiler toparlandı ancak 1.000 adımın 650’sinde kapasiteye ulaşıldı. Bu tek başlangıç ve kısa süre, kalıcı dengeyi veya türleşmeyi göstermeye yetmez. Dört koşuda da yeni tür oluştuğu iddiasında bulunmuyoruz.

### İşlemci yükü

Ryzen 7 7840HS, 32 GB bellek, RTX 4060 Laptop. İşlemciyle her ölçüm için 100 adım koştuk. Yalnızca bu hız ölçümünde başlangıç nüfusu, canlıların kopyaları farklı konumlara yerleştirilerek sınırı doldurdu. Süreler 3B çizimi ve SQLite yazımını dışarıda bırakır. Arka plandaki arşiv hesapları hızları etkilemiş olabilir.

| Başlangıç kapasitesi | Ortalama ms/adım | Adım/s |
|---:|---:|---:|
| 506 | 52,03 | 19,22 |
| 1.024 | 113,42 | 8,82 |
| 2.025 | 226,74 | 4,41 |
| 4.096 | 435,07 | 2,30 |

Kapasite değişince görüş alanına düşen bitkiler, eşleşmeler ve üreme yalıtımı ölçümü de maliyeti etkiler. Bunlar ekran yenileme hızları değildir. GPU seçeneği F2’nin görüş taramasına özeldir. [Ham zamanlar](history/capacity.json) ve [deney denetimi](history/audit.json) ayrı tutuldu.

## Beyinler gerçekte kaç ara nörondan yararlanıyor?

Canlı 3B izleyicide **Sinir ağı** ekranındaki sarı halkalar, bir duyudan çıkışa seçilen tur sayısı içinde ulaşan sıfırdan farklı bağlantı yollarındaki ara nöronları gösterir. Grafikteki bütün bağlantılar görünür. Simülasyonun karar kuralı değişmedi.

Bağlantı sayısından ayrı olarak, her canlı için kaydedilmiş tek bir karar girdisini sabit tutup her ara nöronun giden bağlantılarını sırayla susturduk. Beş çıkıştan en az birinde mutlak fark 0,000001’i aşarsa o nöronu etkili saydık. Toplam 280.570 ayrı deneme yapıldı. A, F2, G ağları 66.000. adıma ait. Bu ağlara verilen karar girdileri bir kopyada ilerletilen 66.001. adımdan, V girdileri ise 69.000. adımdan geliyor.

| Kol | Canlı | Ara nöron ortancası | Üç turda ulaşabilenlerin ortancası | O kararı değiştirenlerin ortancası | Hiçbirini tek başına susturmak kararı değiştirmedi |
|---|---:|---:|---:|---:|---:|
| A | 505 | 139 | 2 | 1 | 216 |
| F2 | 503 | 139 | 2 | 1 | 226 |
| G | 501 | 138 | 2 | 0 | 275 |
| V | 504 | 140 | 2 | 1 | 184 |

V kolunda **#12475** için 140 ara nörondan 34 ve 96 numaralı düğümler ayrı ayrı susturulduğunda en büyük çıktı farkları sırasıyla 0,97565 ve 0,01679 oldu. Tek bir karar, nöronun canlı ömrü boyunca gereksiz olduğunu göstermez. Duyular çıkışlara doğrudan da bağlanabilir. [Birey bazında ölçümler](history/routes.json) · [Ölçüm kodu](ufuk/routes.py)

Ölçümü yinelemek için proje kökünde `python -X utf8 -m ufuk.routes` komutu çalıştırılır. Program yapı ve karar verilerini okur, bütün sonuçları JSON olarak standart çıktıya yazar. Özgün kararları değiştirmez.

## Ne kadar geriye gidebiliyoruz?

| Kayıt | Kapsam | Nasıl elde edildi |
|---|---|---|
| 2B, önceki 3B ve dallar | Paketlerdeki özgün kayıt, video, rapor ve kontrol noktaları | Kaydedilmeyen eski ara adımlar ve düzenleme zamanları bilinmiyor |
| Ufuk A, F2, G | Her birinde 54.000 – 66.000 | 12 ayrı bölüm, toplam 36.000 adım yeniden hesaplandı |
| V gövde biçimleri | 66.000 – 69.000 | 3.000 adım yeniden hesaplandı |
| Dört kapasite koşusu | Her birinde 66.000 – 67.000 | 4.000 adım çalışırken kaydedildi ve bağımsız tekrarlandı |
| Üç beyin koşusu | Her birinde 69.000 – 70.000 | 3.000 adım çalışırken kaydedildi ve bağımsız tekrarlandı |
| Üç uzun devam koşusu | Her birinde 70.000 – 75.000 | 15.000 adım, her 1.000 adımda tam kontrol noktası |
| Hafıza, enerji ve kalıtım | Sekiz kolda 70.000 – 71.000 | 8.000 adım kaydedildi ve tekrarlandı |
| Ateşleme ve plastisite | Dört kolda 75.000 – 75.500 | 2.000 adım kaydedildi ve tekrarlandı |
| SNN nesilleri | Üç kolda 75.500 – 80.000 | 13.500 adım kaydedildi ve tekrarlandı |
| Birikimli devreler | Sekiz kolda 75.500 – 75.600 | 800 adım kaydedildi ve tekrarlandı |
| Birleşik dünya | 75.600 – 77.000 | 1.400 adım kaydedildi ve tekrarlandı |
| Besin ağı ve kontrol | İki kolda 77.000 – 77.600 | 1.200 adım kaydedildi ve tekrarlandı |

Yeniden hesaplanan her 3.000 adımlık bölümde başlangıç dahil 31 eski gözlemle karşılaştırma yapıldı. Her bölümün sonundaki tam dosya, özgün sıkıştırılmış kayda bayt bayt eşit çıktı. Aradaki her adımın özgün ölçümü mevcut değildi. Yeni 34 deneyin her adımında günlük değerleri, konumlar ve imzalar yeniden oynatılan dünyayla karşılaştırıldı. Son tam dosyalar eşleşti.

### Günlükte ne var?

- Yeni Ufuk canlı, komut satırı ve toplu koşuları `ufuk/journal` altında benzersiz bir SQLite dosyası açar. Başlangıç, üst sınır, kol, kaynak sürümü, ortam, tohum, varsa önceki koşu ve ilk tam durum kaydedilir. Başlangıç dosyasına geri yazılmaz. Toplu koşuların ek çıktıları `ufuk/experiments` altında kalır.
- Her adımda nüfus, yumurta, bitki, enerji, derinlik, en ileri nesil, doğum ve ölüm sayaçları, birey kimlikleri ve üç eksenli konumlar bulunur. Konumlar yüzde bir birime yuvarlanır. Yumurtaların ebeveynleri, çıkış zamanı, eşleşme denemeleri ve V gövde sayıları da ilgili adımda yer alır. Üreme yalıtımı eski ritmiyle 100 adımda bir ölçülür.
- Her adıma tam dünya veya video yazılmıyor. Adım imzası gözlemleri ve hareket, enerji, yaş gibi tam hassasiyetli değerleri kapsar. Tam durum, rastgele sayı üreteçleriyle birlikte kontrol noktalarında saklanır. Geri yükleme en yakın noktadan hesaplayıp adım imzalarını karşılaştırır. Uyuşmazlıkta durur. Canlıda başlangıç, elle kaydetme ve yaklaşık her 1.000 adımda tam kayıt vardır.
- Yeni oturumlar bilgisayarda otomatik tutulur ve canlı geçmişte görünür. Tarayıcıdaki bütün kullanıcı oturumlarını otomatik olarak Git’e veya internete aktarmıyoruz. Kalıcı Git geçmişi için doğrulanmış koşuyu ayrıca arşivliyoruz. Geçmiş kayıtları arttıkça disk tüketimi de büyür. İlk 17 günlük yaklaşık 235 MiB yer tutuyor.

## Yeniden çalıştırma

Proje kökünde Python 3.13, NumPy 2.2.6 ve SciPy 1.16.3 ile sınandı. Hız ölçümü için `psutil`, arayüz testi için Playwright ve Chrome kullanıldı. Yeni bir kayıtla başlayıp sonra 66.121. adımdan ayrı deney açmak için örnek iki bağımsız komut aşağıda.

```powershell
python -X utf8 -m ufuk.experiment --arm A --at 66000 --limit 1024 --steps 1000
python -X utf8 -m ufuk.experiment --journal history/runs/A-1024-66000-67000.sqlite --at 66121 --limit 2025 --steps 1000
```

Tamamlanmış bir yerel koşuyu kalıcı geçmişe almak için `python -m ufuk.freeze_run KAYIT_ADI` çalıştırılır. `KAYIT_ADI` dosyanın uzantısız adıdır. Komut tutarlılığı denetler, adımları tekrarlar ve yeni dosyayı `history/runs` içine koyar. Var olan kaydı ezmez. Ardından ilgili dosya ve deney notları ayrı bir Git güncellemesine alınır.

```powershell
python -X utf8 -m ufuk.audit
python -X utf8 -m ufuk.audit --repeat
python -X utf8 -m ufuk.timeline
python -X utf8 -m ufuk.check_history
python -X utf8 -m ufuk.check_history --live
python -X utf8 -m unittest discover -v
```

`audit --repeat` yeni deneyleri de baştan oynatarak `history/audit.json` özetini yeniler. `timeline` yalnızca kalıcı verilerle `Gecmis.html` üretir. Git bölümü dosya üretildiği andaki son 100 değişikliği gösterir. Canlı geçmiş açılışta güncel listeyi alır.

## Geliştirme geçmişi

`Simu` klasörü `Bilgisayar_Ders` altına taşındı. Eski klasör yolu aynı konuma yönlenen bir Windows dizin bağlantısıdır. Taşıma sırasında 850 dosyanın SHA-256 değerleri eşleşti. Bunlardan 751 tanesinin taşınan sürümdeki Git veya LFS içeriği de tek tek doğrulandı. Kalan 99 dosya Python’un ürettiği geçici önbelleklerdi. [Taşıma listesi](history/migration.sha256), [paketlerin tarihleri ve özetleri](history/releases.json), [ilk 17 günlüğün özetleri](history/archive.sha256) ve [test çıktısı](history/tests.log) saklanıyor.

İlk sekiz Git kaydı özgün ZIP paketlerinden sırasıyla oluşturulan sürüm kesitleridir. Paketler arasındaki ara düzenlemeleri veya gerçek geliştirme tarihlerini geri getirmez. Git tarihleri içe aktarma zamanını gösterir. `arsiv/01-paket` ile `arsiv/08-ufuk` arasındaki etiketler kesitlere, `donum/tasinan-proje` tüm taşınmış çalışmaya işaret eder. ZIP dosyaları yerel Git LFS içindedir. Yedek alırken gizli `.git` dizini, LFS nesneleri ve yerel günlükler de gerekir.

```powershell
git log --oneline --decorate
git diff --stat arsiv/06-3d arsiv/08-ufuk
git diff donum/tasinan-proje HEAD -- ufuk/world.py pelagic/volume.py reef/isolation.py
```

## İletim turu deneyi

[Deney ekranı](raporlar/Beyin-Deneyi.html) · [Bireylerin ham sonuçları](history/decisions.json) · [İmzalar](history/rounds.sha256) · [Karşılaştırma kodu](ufuk/decisions.py)

### Aynı girdide tek karar

2.013 ağın her biri için duyu girdisi, görsel bellekten gelen değerler, nöronlar ve ağırlıklar sabit. Her ölçüm sıfır ara durumdan başladı. A, F2 ve G için 66.001, V için 69.000. adımdaki girdileri kullandık. Üç turlu ara nöron etkileri önceki kaydın tamamıyla eşleşti. Tablodaki etkili nöronlar, tek tek susturulduklarında en az bir ham çıktıda 0,000001’den büyük mutlak fark oluşturan ara nöronlardır.

| Tur | Çıkış yolundaki ara nöron ortancası | Etkili ara nöron ortancası | Atılım | Feromon | Ses | Son turda fark > 0,05 |
|---:|---:|---:|---:|---:|---:|---:|
| 3 | 2 | 1 | 0 | 0 | 1 | 601 |
| 6 | 11 | 6 | 19 | 2 | 172 | 1.189 |
| 12 | 57 | 38 | 236 | 2 | 467 | 1.287 |

Atılım, feromon ve ses sütunları 0,5 eşiğini geçen canlı sayısını gösterir. Son sütun seçilen son turu bir önceki turla karşılaştırır. Örneğin 12. turda 1.287 canlının en az bir çıkışı 11. tura göre 0,05’ten fazla değişti. Bu tek fark, çevrim veya kalıcı kararsızlık kanıtı sayılmaz.

| Karşılaştırma | Beş çıkıştan en az birinde mutlak fark > 0,05 | Dönüşte fark > 0,05 | İtkide fark > 0,05 | Atılım açıldı veya kapandı | Ses açıldı veya kapandı |
|---|---:|---:|---:|---:|---:|
| 3 → 6 | 1.430 (%71,0) | 1.245 | 150 | 19 | 171 |
| 3 → 12 | 1.949 (%96,8) | 1.653 | 485 | 236 | 466 |
| 6 → 12 | 1.881 (%93,4) | 1.454 | 395 | 225 | 437 |

0,05 burada küçük sayısal değişimleri ayırmak için seçilen raporlama eşiği. Gerçek hareketi yönelim, metabolizma, gövde biçimi ve çevre de etkiler. Örneğin V kolundaki #12302 için ham dönüş sırasıyla 0, −0,559 ve +0,581 oldu. 12 turda atılım 0,904’e ulaştı. #12475 için etkili ara nöron sayısı 2, 18 ve 35 oldu.

V kolunun 68.930–69.000 aralığındaki 71 kararda giriş kaydı eksiksiz olan aynı 491 canlıyı yeniden inceledik. Bu 34.861 eşlenmiş gözlemin 23.048’inde 6 tur, 33.793’ünde 12 tur, 3 tura göre 0,05’ten fazla fark verdi. Adımların çoğunda fark görülen canlı sayıları sırasıyla 333 ve 479. Tarihsel girdileri tekrar kullandık. Bu gözlemler birbirinden bağımsız örnekler sayılmaz.

### Farklı kararlar birikince

`V-69000.ufuk.gz` dosyasından her seferinde aynı canlılar, 2 yumurta, 3.664 bitki, 506 sınırı ve rastgele sayı üreteçlerinin aynı durumuyla başladık. Açılmış başlangıç dosyalarında biçim sürümü ve tur sayısı dışındaki alanları eşitlik için kontrol ettik. İlk hareketten itibaren çevre ve sonraki girdiler dünyalar arasında farklılaşabilir. Tur sayısı her kolda yavrular için de sabit tutuldu. Ek iletim için metabolik maliyet eklemedik.

| Tur | En düşük canlı | Son canlı + yumurta | Doğum | Ölüm | İlk 504’ten yaşayan | Son ortalama enerji | En ileri nesil |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 497 | 505 + 1 | 164 | 163 | 344 | 275,91 | 121 |
| 6 | 482 | 504 + 2 | 266 | 266 | 273 | 249,17 | 122 |
| 12 | 362 | 497 + 7 | 748 | 755 | 95 | 173,26 | 122 |

12 turda 69.197. adımda nüfus 362’ye indi. Son 497 canlının 402’si sonradan yumurtadan çıktı. Bitki sayısı bu dünyada 3.559’un altına inmedi. Bu deney ölüm nedenlerini birbirinden ayırmıyor. 12 turda en çok ara nöron etkili olurken en düşük başlangıç grubu sağkalımı görüldü. Tek V başlangıcından uzun süreli uyum sonucu çıkaramayız. Bu ağlar geçmişte üç turlu kurallar altında evrimleşti.

**Öneri** olarak 3 turu referans ve varsayılan bıraktık. Daha fazla ara nöron kullanımıyla nüfus devamlılığını birlikte değerlendirmek için 6 turu ayrı kolda daha uzun izlemek uygun. 12 tur deney seçeneği olarak açık.

### Ekran ve tekrar

`Lagun-Ufuk.cmd` içinden **Sinir ağı** ekranını açıp 3, 6 ve 12 düğmeleri arasında geçiş yap. Önizleme seçili kararı aynı girdilerle yeniden hesaplar. Dünyayı değiştirmek için **Beyin iletimi** menüsünden tur sayısını seçip **Yeni kol aç** düğmesine bas. Yeni kayıtlar tur sayısını korur. Eski dosyalar otomatik olarak 3 turla açılır. 6 ve 12 turlu dosyalarda farklı sürüm kullanılır, böylece eski okuyucu sessizce 3 turda ilerletemez.

```powershell
New-Item -ItemType Directory -Path ufuk/experiments -Force
python -X utf8 -m ufuk.decisions ufuk/experiments/kararlar-tekrar.json
python -X utf8 -m ufuk.experiment --arm V --at 69000 --rounds 3 --steps 1000
python -X utf8 -m ufuk.experiment --arm V --at 69000 --rounds 6 --steps 1000
python -X utf8 -m ufuk.experiment --arm V --at 69000 --rounds 12 --steps 1000
python -X utf8 -m ufuk.study
python -X utf8 -m ufuk.timeline
python -X utf8 -m ufuk.check_study
```

Karar analizini yeniden çalıştırırken çıktı için yeni bir dosya adı kullan. Komutlar bağımsız kayıt açar. `ufuk.study` ile `ufuk.timeline` kalıcı arşivi görüntüler.

## Sinirsel hafıza ve kalıtım

[75.000. adım ve sekiz kısa deney](raporlar/Evrim-75000.html) · [Sayısal sonuçlar](history/adaptation.json) · [11 günlüğün SHA-256 değerleri](history/continuations.sha256) · [Test kaydı](history/tests.log)

### 70.000 – 75.000 arasında ne değişti?

Üç dünya 69.000. adımda aynı V kaydından ayrıldı. Her birini kendi 70.000. adımından, sabit tur sayısıyla 5.000 adım daha ilerlettik. Yeni sinirsel hafıza, iletim maliyeti ve tur kalıtımı kapalıydı. Tohum 53127, yumurtalar dahil nüfus sınırı 506 ve besin kuralları ortaktı. Kolların 70.000. adımdaki canlıları ve besin dağılımları farklıydı.

| Tur | İlk canlı + yumurta | İlk bitki | Son canlı + yumurta | Doğum | Ölüm | Ortanca nesil | Son en yüksek nesil |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 505 + 1 | 3.747 | 504 + 2 | 765 | 766 | 115 → 118 | 125 |
| 6 | 504 + 2 | 3.737 | 503 + 3 | 781 | 782 | 115 → 121 | 127 |
| 12 | 497 + 7 | 3.740 | 503 + 3 | 1.128 | 1.122 | 115 → 121 | 127 |

Başlangıçta yaşayan bireylerin hiçbiri son adıma kadar hayatta kalmadı. Başlangıç canlılarını ve o anda zaten oluşmuş yumurtaları sıfır kabul ederek her yavruda iki ebeveynden uzun olan soy zincirine bir halka ekledik. En uzun zincirler sırasıyla 7, 8 ve 8 halkaya ulaştı. Nesiller birbiriyle örtüşüyor.

6 ve 12 turda son canlı sayısı aynı olsa da 12 turda 340 fazla ölüm ve 347 fazla doğum gerçekleşti. Birey başına ortalama son enerji 6 turda 279,1, 12 turda 239,5 oldu. 12 turda ok yüzgeçlilerin sayısı 68’den 33’e inerken vatozlar 183’ten 194’e, balonlar 98’den 133’e çıktı. 6 turda ok yüzgeçliler 123’ten 130’a yükseldi.

Her 100 adımda bir yapılan 50 ölçümün tamamında üç kol da `diverged` düzeyinde kaldı. Model bu ölçümlerde ayrı tür eşiğine ulaşmadı. Tek tohum ve her ayarda tek soy geçmişiyle bir tur sayısının genel üstünlüğünü belirleyemeyiz. Nüfus sınırına yakınlık da salt son nüfus üzerinden çıkarım yapmayı zorlaştırıyor.

### Bir canlı neyi hatırlıyor?

Her ara nöron bir önceki kararların etkisini taşıyan bir değer tutar. Bir kararın bütün iletim turlarında aynı eski değer kullanılır. Nöronun girişine `katsayı × eski iz` eklenir ve ardından `tanh` uygulanır. Son tur bittikten sonra iz bir kez güncellenir.

`yeni iz = 0,80 × eski iz + 0,20 × son turdaki etkinlik`

Böylece 12 tur kullanan bir canlı bir adımda hafızasını 12 kez güncellemez. Örneğin başlangıç izi sıfırken son etkinlik 1 olursa iz 0,20 olur. Bir sonraki kararda hafif ayar girdiye 0,005, güçlü ayar 0,05 ekler. Duyu ve çıkış nöronlarında iz yoktur. Önceki görsel hafıza mekanizması ayrıca çalışır. Kayıt yüklenirken izler korunur, yavrular sıfır izle başlar.

### Aynı başlangıçtan ilk 1.000 adım

Her tur sayısı için kendi 70.000. adımına döndük. Kontrol sütunları uzun koşuların ilk 1.000 adımını kapsar. Aynı turdaki bütün deneylerde başlangıç canlıları, yumurtalar, konumlar, besin ve tohum aynıydı. Hafif ve güçlü hafızada ilk kararın ardından konumlar, sayılar ve enerji ilgili kontrolle eşleşti.

| Başlangıç turu | Hafıza kapalı | Hafif | Güçlü | Hafif + maliyet | Hafif + maliyet + kalıtım |
|---:|---:|---:|---:|---:|---:|
| 6 · ölüm | 156 | 298 | 783 | 299 | 290 |
| 6 · en az canlı | 498 | 487 | 319 | 484 | 484 |
| 12 · ölüm | 270 | 499 | 682 | 525 | 514 |
| 12 · en az canlı | 494 | 457 | 370 | 454 | 455 |

Güçlü iz açılınca 6 turlu nüfus 319’a kadar düştü ve 365 canlıyla bitirdi. Hafif izde de iki kolda ölüm sayısı kontrolün üzerine çıktı. Eski kurallarda evrimleşen beyinlerin hafızaya ilk tepkisini ölçtük. Uzun vadede hafızaya uyum sağlayıp sağlayamayacakları açık. Mevcut dünyalarda varsayılan ayar kapalı kaldı.

Maliyetli deneylerde her kararda `0,00001 × bağlantı sayısı × tur sayısı` kadar enerji düşülür. Kalıtım deneyinde yavru iki ebeveynden birinin tur sayısını eşit olasılıkla alır. %4 olasılıkla komşu seçeneğe geçer (3 ↔ 6 ↔ 12). Bu katsayılar deney için seçildi. 71.000. adımda yaşayanların dağılımı şöyleydi.

| Başlangıç | 3 tur | 6 tur | 12 tur |
|---:|---:|---:|---:|
| 6 tur | 5 | 497 | 3 |
| 12 tur | 0 | 22 | 477 |

Bu sayılara hem mutasyon hem de yavrulara aktarım katkıda bulunabilir. Farklı tur sayıları ortaya çıktı. Kalıcı seçilim avantajını değerlendirmek için daha uzun ve tekrarlı koşular gerekiyor.

### Canlı izleme ve tekrar

[Lagün Ufuk](baslat/Lagun-Ufuk.cmd) içinde **Beyin iletimi** ve **Sinirsel hafıza** ayarlarını seçip **Yeni kol aç** düğmesine bas. En az iki adım ilerletip duraklat. Bir canlı seçip **Sinir ağı** panelinde **İzi yok say** ve **İzi geri getir** ile aynı duyusal girdiler altında kararın ne kadar değiştiğine bak. Bu önizleme dünyayı ilerletmez ve canlının izini silmez.

`--brain-mode` seçenekleri `plain` (kapalı), `soft` (0,025), `trace` (0,25), `cost` (hafif ve maliyetli) ve `inherit` (hafif, maliyetli ve kalıtsal). İlk iki komut yeni yerel günlük açar. Sonraki komutlar kalıcı arşivlerden analiz ve görünümleri yeniden üretir.

```powershell
python -X utf8 -m ufuk.experiment --journal history/runs/V-R6-69000-70000.sqlite --at 70000 --steps 5000
python -X utf8 -m ufuk.experiment --journal history/runs/V-R12-69000-70000.sqlite --at 70000 --brain-mode soft --steps 1000
python -X utf8 -m ufuk.adaptation
python -X utf8 -m ufuk.evolution
python -X utf8 -m ufuk.timeline
```

Her yeni kolun başlangıç kaydı, kod sürümü, parametreleri ve adım günlüğü saklandı. Uzun koşularda her 1.000 adımda tam kayıt alındı. Bağımsız tekrarlar günlüklerle ve tam kayıtlarla eşleşti. 6 ve 12 tur için 74.015. ara adımı ve kalıtsal kolların son durumları ayrıca geri yüklendi.

## Ateşleme ve öğrenme

[Bir kararın altı turu](raporlar/Atim-75500.html) · [Ham ölçümler ve dosya imzaları](history/pulse.json) · [Nöron modeli](ufuk/spikes.py) · [Ölçüm kodu](ufuk/pulse_study.py)

### NEAT ve SNN arasındaki ilişki

[Stanley ve Miikkulainen’in NEAT çalışması](https://nn.cs.utexas.edu/downloads/papers/stanley.ec02.pdf) bir ağın hem bağlantı düzenini hem ağırlıklarını evrimleştirir. Küçük bir ağla başlar. Tarihsel işaretler ortak kökenli genleri çaprazlama sırasında eşleştirir. Benzer genomların gruplar içinde rekabet etmesi yeni yapıları başlangıçta korur. Lagün’de yavru bir ebeveynin ağ yapısını alır. Ortak kökenli ara nöronlar eşleştirilip uygun bağlantı ağırlıkları diğer ebeveynden de alınabilir. Mutasyonlar hücre ve bağlantı ekleyip çıkarabilir. Özgün NEAT’in bağlantı bazlı yenilik kaydı ve uyumluluk mesafesine dayalı üreme kotaları burada uygulanmıyor. Dünyadaki üreme izolasyonunu ayrıca ölçüyoruz.

SNN, sinyali belirli zamanlarda üretilen atımlarla taşır. [Neuronal Dynamics’teki sızıntılı bütünleştir ve ateşle modeli](https://neuronaldynamics.epfl.ch/online/Ch1.S3.html) bu deneydeki ara nöronların çıkış noktası. NEAT benzeri bir evrim süreci bu hücrelerin bağlantılarını da değiştirebilir. Bu sürümde duyular ve motor çıkışlar sürekli değer taşır. Ara nöronlar ateşler. Biyolojik zaman, voltaj veya iyon kanalları için kalibrasyon yapılmadı.

### Dört geliştirme aşaması

1. **Hücre özellikleri**. Her ara nöronun zarında önceki değerden kalan miktar, eşik, duyarlılık, ateşlemeye uyum süresi, öğrenme katsayısı ve atım maliyeti kalıtsaldır. Başlangıç değerleri sırasıyla 0,76, 0,70, 1,00, 0,88, 0,003 ve 0,00010. Ortak köken işaretleri göz sayısı değişse de hücreleri eşleştirir. Yeni hücreler temel değerlerle başlar. Mutasyonlar sınırlı aralıklarda işler. Her turda hücre gelen sinyalleri zar değerine ekler. Eşiğe ulaşınca tek atım üretir, zar sıfırlanır ve hücre bir tur dinlenir. Yakın zamanda ateşlemek eşiği geçici olarak yükseltir. Son atım, zar ve uyum durumu sonraki karara taşınır.
2. **Hebb plastisitesi**. Her turda bağlantının taşıdığı kaynak etkinliği ile o sinyali alan hedefin yeni etkinliği çarpılır. Altı turun ortalaması yerel öğrenme katsayısıyla çarpılır. Bir ara nörona değmeyen doğrudan duyu ve motor bağlantıları sabittir. Her kararda öğrenilmiş farkın 0,999’u korunur. Fark en fazla ±0,60 olabilir. Toplam ağırlık işaretini korur ve ±5 sınırları içinde kalır.
3. **Ödülle öğrenme**. [Üç faktörlü öğrenme yaklaşımından](https://www.frontiersin.org/journals/neural-circuits/articles/10.3389/fncir.2018.00053/full) yararlandık. Bağlantıya özgü geçici iz önceki değerin %85’ini ve son eşleşmenin %15’ini taşır. Yemek, enerji değişimi, açlık ve yumurta üretimi adım sonundaki ödülü etkiler. Üreme yatırımı kayıp hesabından düşülür. Ayrı bir yaralanma olayı bulunmadığından iki birimi aşan enerji kaybını ek ceza için yaklaşık gösterge olarak seçtik. Ödül −1 ile 1 arasındadır. Yalnızca işaretlenmiş bağlantılara etki eder.
4. **Kalıtım ve yaşam deneyimi**. Etkin ağırlık genetik değerle o yaşamda biriken farkın toplamıdır. Yavrular zar, atım, uyum, geçici iz ve öğrenilmiş farkları sıfırdan başlatır. Normal kayıt ve devam tüm değerleri korur. SNN öğrenme kipleri arasında yeni kol açmak hücre genlerini koruyup bireysel durumu sıfırlar. SNN dışına çıkmak bu yeni hücre özelliklerini kapatır. SNN deneylerinde tur sayısı kol genelinde sabittir. Önceki kalıtsal tur deneyi ayrı bir seçenektir.

### 75.000 – 75.500

`donum/evrim-75000` etiketi önceki sürümü korur. `06c23f7` sürümünde dört kolu da `history/runs/V-R6-70000-75000.sqlite` sonundan başlattık. Her kolda 503 canlı, 3 yumurta, 3.712 bitki, 506 sınır, 53127 tohumu ve 6 iletim turu vardı. Yeni model bilgisini çıkarınca başlangıç dosyaları kaynakla bayt bayt eşleşti. SNN kollarında atım maliyeti ortak, eski kontrolde bu ek maliyet yok. Her kol 505 canlı ve 1 yumurta ile bitti.

| Kol | Doğum | Ölüm | Otlanma | Son ortalama enerji | Atım | Öğrenilmiş farkı olan bağ |
|---|---:|---:|---:|---:|---:|---:|
| Eski sürekli ağ | 69 | 67 | 6.982 | 278,15 | — | — |
| Yalnız ateşleme | 66 | 64 | 7.505 | 286,39 | 4.190.357 | 0 |
| Hebb | 66 | 64 | 7.478 | 286,19 | 4.431.785 | 8.068 |
| Ödüllü | 65 | 63 | 7.407 | 285,44 | 4.235.328 | 8.013 |

Son durumdan her canlıya dört standart uyaran verdik. Hız 0,4, enerji 0,6 ve koku sıfır. Boş görüş, en solda besin, en sağda besin ve ses ayrı ayrı denendi. Her seferinde aynı başlangıç durumunun iki kopyasından birinde öğrenilmiş farkları kaldırdık. Ölçümler dünyayı ilerletmedi.

| En az bir uyaranda değişen birey | Yalnız ateşleme | Hebb | Ödüllü |
|---|---:|---:|---:|
| Ateşleme dizisi | 0 | 350 | 41 |
| Herhangi bir turdaki motor farkı > 0,05 | 0 | 19 | 0 |
| Altı turun ortalamasındaki fark > 0,05 | 0 | 5 | 0 |
| Son turdaki motor farkı > 0,05 | 0 | 1 | 0 |

Gerçek motor komutu son turdan okunur. Ortalama yalnızca alternatif bir okuma denemesi. Hebb kolunda #13673’ün ham dönüş komutu 0’dan 0,49867’ye çıktı. Ödüllü kolda en büyük son tur farkı yaklaşık 0,000322 oldu. Eşik raporlama içindir. Bu karşılaştırma geçmiş deneyimin konum ve zar durumunda bıraktığı etkileri koruyor. Doğal girdilerin tümünü kapsamıyor. Tek tohumdaki 500 adım uzun vadeli öğrenme avantajını ölçmeye yetmiyor.

### Ekran ve tekrar

[Lagün Ufuk](baslat/Lagun-Ufuk.cmd) içinde **Sinirsel hafıza** menüsünden SNN seçeneklerinden birini seç. **Yeni kol aç** ile başla ve birkaç adım ilerlet. **Sinir ağı** içinde sütunlara basarak tur seç. Sarı halkalar o turdaki gerçek atımları gösterir. Bir ara nörona basarak son zar değerini, sonraki eşiği ve öğrenilmiş ağırlıkları incele. Gösterilen ağırlıklar o kararda kullanılan değerlerdir. Ödül kararın sonunda hesaplanır.

```powershell
python -X utf8 -m ufuk.experiment --journal history/runs/V-R6-70000-75000.sqlite --at 75000 --brain-mode reward --steps 500
python -X utf8 -m ufuk.pulse_study
python -X utf8 -m ufuk.pulse_report --check --history
```

İlk komut yeni günlük açar. `plain`, `lif`, `hebb` ve `reward` seçeneklerini ayrı ayrı deneyebilirsin. Son iki komut kalıcı dört arşivden analiz ve raporu yeniden üretir. Dört deney `ufuk.freeze_run` ile adım adım tekrarlandı. Tüm imzalar ve son tam kayıtlar eşleşti.

## SNN dünyalarında nesiller

[80.000. adıma kadar karşılaştır](raporlar/Devre-80000.html) · [Sayısal sonuçlar ve SHA-256 değerleri](history/circuits.json) · [Devreler](ufuk/circuits.py) · [Soy ve deney analizi](ufuk/circuit_study.py)

### Eski kurallarla 4.500 adım daha

`b4863f4` sürümündeki üç dünya kendi `history/runs/V-R6-{lif,hebb,reward}-75000-75500.sqlite` son durumundan kesintisiz ilerledi. Her birinde 6 tur, 53127 tohumu, 506 sınır, 505 canlı ve bir yumurta vardı. İlk 500 adım boyunca yolları ayrılmıştı. Bitki sayıları sırasıyla 3.739, 3.741 ve 3.737 idi. Eski sürüm `donum/atesleme-75500` etiketinde duruyor.

| Dünya | Ortanca nesil | En yüksek nesil | En uzun yeni zincir | Doğum | Ölüm | Son nüfus | Son ortalama enerji |
|---|---:|---:|---:|---:|---:|---:|---:|
| LIF | 121 → 126 | 127 → 132 | 6 | 677 | 679 | 503 | 273,02 |
| Hebb | 122 → 127 | 127 → 131 | 6 | 667 | 670 | 502 | 279,97 |
| Ödüllü | 121 → 127 | 128 → 131 | 7 | 686 | 689 | 502 | 278,42 |

Başlangıç bireyleri ve önceden oluşmuş yumurtalar için zincir uzunluğu sıfır. Her yeni yavruda uzun ebeveyn zincirine bir eklenir. Son durumdaki ortanca zincir üç kolda da üç halka. Başlangıç canlılarının hiçbiri kalmadı. Her kolda 100 adım aralıkla alınan 45 ölçümün tamamı `diverged` düzeyinde kaldı. Model ayrı tür eşiği saptamadı.

Hebb kolunda şerit biçimi 122’den 169’a yükseldi ve vatozlar 130’dan 106’ya indi. Altı kalıtsal hücre parametresinden en az biri kurucu varsayılanından farklı olan ara nöronların payı üç kolda yaklaşık %8’den %86’ya çıktı. Bu ölçüm küçük mutasyonları da içerir. Öğrenilmiş ağırlıklar bu hesaba girmez. Tek tohum, yakın nüfus sınırı ve farklılaşmış başlangıçlar genel bir başarı sıralaması için yetersiz.

### Sekiz mekanizma

`553c917` sürümünde her aşamayı aynı LIF kaydından, 75.500. adımda bağımsız başlattık. Ortak genom, zar, atım ve uyum durumları ile çevre eşleşti. Her deney 100 adım sürdü. Her aşama öncekileri içerir. Süreler ve katsayılar simülasyon için seçildi.

1. `motor` son turlara daha yüksek ağırlık veren, karar başına sıfırlanan normalize ortalama kullanır. Önceki katkı her tur 0,8 ile çarpılır.
2. `polarity` ara hücrenin çıkışlarını tek işarete bağlar. İlk tip, mevcut çıkış ağırlıkları toplamından türetilir. Tip ortak köken işaretleriyle aktarılır ve mutasyona açıktır.
3. `stdp` ara hücre çiftlerinde atım sırasına göre bağ büyüklüğünü değiştirir. İz her tur 0,72 ile azalır. Eşzamanlı çift tek başına etki yaratmaz. Duyu ve motor sınırlarında Hebb kuralı çalışır. [Atım zamanlamasıyla ilgili deneysel çalışma](https://pubmed.ncbi.nlm.nih.gov/9852584/)
4. `delay` kalıtsal 1–3 turluk iletim gecikmesi kullanır. Yoldaki atımlar sonraki karara taşınır.
5. `prune` 64 karar boyunca sessiz kalan ve ağırlık büyüklüğü 0,25 altındaki iç bağlantıları değerlendirir. Duyudan motor çıkışına erişim kaybolmayacaksa iletimi o yaşam boyunca kapatır.
6. `modulate` ödül ve olumsuz sonuçların izlerini farklı sürelerde tutar. Ödül öğrenme değişimini, sıkıntı uyarılabilirliği düzenler. Bunlar soyut model sinyalleridir.
7. `consolidate` aynı yönde sekiz tutarlı değişimden sonra güncel ağırlığın bir bölümünü yavaş unutulan belleğe taşır. Öğrenme yavruya aktarılmaz.
8. `regions` doğrudan motor çıkışına bağlanan hücrelere motor, kalan doğrudan duyu alıcılarına duyu, diğerlerine ilişkilendirme görevi verir. Duyu hücreleri hızlı tepki verir, ilişkilendirme hücreleri daha uzun süre biriktirir. Bu görev ayrımı modelde tanımlandı.

Gecikme ve budama kolları arasında 100 adımda 3 atım farkı vardı. Saklanan konumlar (0,01 birim), nüfus, yumurta, ortalama enerji, doğum, ölüm, otlanma ve bitki sayıları eşleşti. 6.435 bağlantı budandı. Uzun süreli hafıza eklendiğinde bu ölçümlerden ilk fark 75.546. adımda görüldü.

### Birleşik dünya

`d93e679` sürümünde sekizinci deneyi `V-R6-regions-75500-75600.sqlite` sonundan 77.000. adıma taşıdık. Başlangıçta 504 canlı, 2 yumurta ve 3.736 bitki vardı. 1.400 yeni adımda 238 doğum, 237 ölüm kaydedildi. Ortanca nesil 122’den 123’e, en yüksek nesil 127’den 130’a çıktı. 271 başlangıç bireyi kaldı. Son durumda 6.673 bağlantı budanmıştı, 8.049 bağlantıda uzun süreli ağırlık izi vardı. Bu sayılar bir öğrenme avantajını kanıtlamaz.

Her deney için bağımsız tekrar, adım gözlemleri ve tam kontrol noktaları karşılaştırıldı. Yeni devreler kayıt biçimi 5 kullanır. Aynı aşamayı sürdürmek tüm bireysel durumu korur. Farklı bir yeni aşamaya geçiş zar, atım ve uyumu taşır, deneyime bağlı ağırlıkları, gecikme kuyruklarını ve budama geçmişini sıfırlar.

```powershell
python -X utf8 -m ufuk.experiment --journal history/runs/V-R6-lif-75000-75500.sqlite --at 75500 --brain-mode regions --steps 100
python -X utf8 -m ufuk.experiment --journal history/runs/V-R6-regions-75600-77000.sqlite --at 77000 --steps 100
python -X utf8 -m ufuk.circuit_study
python -X utf8 -m ufuk.circuit_report --check
```

İlk iki komut ayrı yerel günlük açar. Son ikisi arşivlenmiş dünyaları analiz edip raporu yeniden üretir.

## Lagün masaüstü

Windows'ta proje klasöründen `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Lagun-Kur.ps1` komutu geçerli kullanıcının masaüstüne **Lagün** kısayolunu kurar. Kurucu aynı adda farklı bir kısayol bulursa ona dokunmaz. [Lagun-Masaustu.cmd](Lagun-Masaustu.cmd) doğrudan aynı uygulamayı açar. İkisi de projenin Python bağımlılıklarının yüklü olduğu ortamı kullanır.

### Başlatma ve izleme

1. Masaüstünde **Lagün** simgesine çift tıkla. Tarayıcı yalnızca bu bilgisayarda çalışan giriş ekranını açar. Aynı proje için ikinci tıklama var olan sunucuya bağlanır.
2. **Hızlı başlat** seçili başlangıçtan bağımsız bir kayıt açar. Kayıtlı tercih yoksa 77.600. adımdaki besin ağıyla başlar. Varsayılan süre 500 adım, hız saniyede en çok 4 adımdır. Ayar satırında 100, 500, 1.000 veya 5.000 adım seçilebilir. Sakin hız saniyede bir adımla sınırlıdır. Tam hızda motor hesaplama ve kayıt işlemlerinin izin verdiği kadar ilerler.
3. **Canlı izle** deney sürerken veya duraklatılmışken açılır. Tek bir masaüstü deneyi çalışır. İkinci bir pencere sadece yayınlanan konumları görür. Girişten **Oturumu yönet** ile hızı değiştirebilir, duraklatabilir, sürdürebilir veya kaydedip bitirebilirsin.
4. 3B dünyayı sürükleyerek döndür, sağ tuşla taşı ve tekerlekle yakınlaş. Canlıya tıklayıp **Takip et** ile izleyebilirsin. Seçim yoksa odak noktasına en yakın canlı seçilir. **Genel** tüm dünyaya döner. **Bitkiler** yalnızca görüntüyü değiştirir. **2B** aynı oturumun üstten görünümüdür. WebGL 2 yoksa kendiliğinden açılır.
5. **Canlı izle** aynı zamanda `ufuk/journal` içinde günlüğü ilerleyen diğer Ufuk oturumlarını algılar. İlk okumadan sonra yeni bir kayıt görmesi gerekir. Bu oturumlar salt okunur 2B konum haritasında açılır. Sağdaki **3B** düğmesi aynı haritanın deniz tabanını ve üç boyutlu konumları yükler. Renk derinliği gösterir. Konumlar 0,01 birim hassasiyetle kaydedilir. Bireylerin boyutu ve biçimi bu görünümde temsilidir. Yüzme yönü ardışık adımlar arasındaki konum farkından çıkarılır. Adım günlüğü bitki, yumurta ve leş konumlarını içermez. Bitki ve yumurta sayılarını üst panelde görebilirsin. 2B’ye dönmek veya girişe çıkmak grafik bağlamını kapatır. Gizli sekmede otomatik sorgular durur. Kayıt bölümleri arasında yalnızca önceki dosyanın adı, son adımı, kolu ve son durum özeti eşleşen tek bir açık devam kaydı varsa bağlantı aktarılır. Birden fazla oturum varsa listeden seçim yapılır.
6. **Lagün** düğmesi girişe döner. Tüm pencereleri kapatınca çalışan deney hedefine kadar sürer. Duraklatılmış bir deney son bağlantıdan 10 dakika sonra kaydedilip sonlandırılır. Boştaki sunucu 3 dakika sonra kapanır.

| Başlangıç | Adım | Özgün kayıt |
|---|---:|---|
| Besin ağı | 77.600 | V-Web-77000-77600 |
| Besin ağı · İlk adım | 77.000 | V-R6-regions-75600-77000 üstüne yeni özellikler |
| Beyin bölgeleri | 77.000 | V-R6-regions-75600-77000 |
| Ödüllü öğrenme | 80.000 | V-R6-reward-75500-80000 |
| Hebb öğrenmesi | 80.000 | V-R6-hebb-75500-80000 |
| Yalnız ateşleme | 80.000 | V-R6-lif-75500-80000 |
| Bitki evrimi | 66.000 | F2 kontrol noktası |
| Sosyal öğrenme | 66.000 | G kontrol noktası |

### Kayıtlar

**Kaldığın yerden sürdür**, son masaüstü kaydının son adımından yeni bir günlük başlatır. Hız ve ek adım sayısı geçerli ayarlardan gelir. Son kaydın adına tıklayınca o günlüğün zaman çizgisi açılır. **Deney geçmişi** önceki kayıtları da gösterir. Yeni adımları almak için geçmiş sekmesini yenile. Ara adımdan ayrı bir kol açmak ve nöronları incelemek için [tam laboratuvarı](baslat/Lagun-Gecmis.cmd) kullan.

Her oturumun `ufuk/journal/Lag-*.sqlite` günlüğünde ilk durum, her adımın gözlemleri, her 250 adımda ve bitişte tam kontrol noktası saklanır. Masaüstü oturumları yerel kalır. Eski arşivler ve 2B / 3B başlatıcılar korunur. Masaüstü uygulamasının ilk sürümü `donum/lagun-masaustu` etiketinde saklanır. Arayüzü sınamak için açılan kısa oturumlar geçici klasörlerde çalıştırıldı ve deney sonuçlarına eklenmedi.

### Doğrulama

`python -X utf8 -m unittest ufuk.test_station` altı başlangıcı, eşzamanlı açılışı, dış oturumları, kaynak kaydın korunmasını ve sürdürmeyi sınar. Chrome ve Playwright bulunan ortamda `python -X utf8 -m ufuk.check_desktop` iki pencereli izlemeyi, görünüm değişimini, geçmişi ve WebGL 2 olmadığında 2B haritayı kontrol eder. Başlatma hataları Windows'ta `%LOCALAPPDATA%\Lagun\desktop.log` dosyasına yazılır.

## Besin ağı deneyi

[Av kayıtlarını ve enerji paylarını incele](raporlar/Besin-Agi.html) · [Yeni dünya](raporlar/Gecmis.html#run=V-Web-77000-77600) · [Kontrol](raporlar/Gecmis.html#run=V-Base-77000-77600) · [Sayısal sonuçlar](history/food_web.json)

### Başlangıç ve yöntem

`d8e138c` sürümünde iki kolu aynı `V-R6-regions-75600-77000.sqlite` kaydından başlattık. 505 canlı, 1 yumurta, 3.697 bitki ve 20 leş vardı. İki kol da 300 × 180 × 30 dünyayı, 506 canlı ve yumurta sınırını, 3.752 bitki sınırını ve altı turlu bölgesel sinir ağını kullandı. Harita tohumu 53127. Kontrolün başlangıç dosyası önceki son kayda birebir eşittir. Bu kontrolün üstüne yalnızca besin ağı kurulduğunda deney kolunun başlangıç dosyası da birebir elde edilir.

Her iki kol 77.000 – 77.600 arasında, bir gece-gündüz döngüsü boyunca ilerledi. İlk gözlem dahil her kolda 601 satır var. Bağımsız tekrarlar tüm adım gözlemlerini ve tam kontrol noktalarını doğruladı. Eski sürümün başlangıçtan itibaren ilk 10 adımı da kod değişikliği öncesi kaydedilen gözlemler ve son durumla eşleşti.

### Modelin kuralları

- 77.000. adımda mevcut canlılara ve yumurtaya ayrı bir rastgele sayı dizisiyle dokuz özellik verildi. Tohum 771205. Filtreleme, diş, hayvansal besin sindirimi, yumurta arama, koku, takip, sabır, iş birliği ve tehlike algısı bağımsız başlangıç değerleri taşır. Bu başlangıç çeşitliliği deney sırasında evrimleşmiş sayılmaz. Her yeni yavru her özelliği iki ebeveyninden birinden alır. Yavrunun mutasyon oranı değişim olasılığını belirler.
- Besin ve tehdit sinyalleri görme ışınlarını, dönüşü ve dalışı etkiler. Sinir ağı hareketi üretir. Hedef puanlama, yakalama, kaçış ve paylaşım kuralları modelde tanımlıdır. Kalıtsal özellikler, vücut biçimi, açlık, yakınlık ve duyular bu kararları değiştirir. Başlangıç popülasyonunun avlanma yasağı kontrol kolunda korunur.
- Fitoplankton süzülebilir veya tek tek yenebilir. Yosun ve dip bitkisi sudaki derinliğe ve konuma göre ayrılır. Bireyler leş, yumurta ve canlı av da tüketebilir. Yakın akraba kontrolü birey ve iki ebeveynin kimliklerini kullanır. Avın enerjisi paylaşılır, kalan kısmı leşe ve organik atığa aktarılır. Sindirilemeyen enerji yerel atığa katılır.
- Takipte hareket artar. Pusuda canlı yavaşlar, dip yakınlığı gizlenmeyi kolaylaştırır. Ortak av için aynı hedefe ayrı ayrı yönelen ve yakalama uzaklığına gelen iki veya üç birey gerekir. Paylaşım ham enerjiyi eşit böler. Sindirim verimleri farklı olabilir.
- Ayrıştırıcılar 20 × 12 hücrede yerel mikrobiyal kütle olarak temsil edilir. Her hücre 8 mineral, 1 organik atık ve 0,25 ayrıştırıcı kütlesiyle başlar. Bir yeni bitki bir mineral tüketir. Işık, mevsim ve yerel stok büyümeyi etkiler. Dışarıdan mineral girişi ve kayıplar bulunur. Model açık bir sistemdir. Sayısal katsayılar simülasyon için seçildi.
- Canlı ekranındaki diyet, alınan enerjiye dayanır. Eski katkılar her adımda 0,995 ile çarpılır. Toplam 2 birimin altındaysa diyet belirsizdir. Bir kaynak en az %60 pay alırsa o kaynak baskındır. Dip bitkileri ve yosun bu ölçümde birlikte değerlendirilir. Fitoplankton baskınsa bunun en az yarısını süzerek alanlar filtreleyici sayılır. Geri kalan bireyler karma diyet grubundadır. Renk ve diyet etiketi davranışı belirlemez.
- Günlük her öğünün alıcısını, türünü, varsa av veya yumurta kimliğini, kazanılan enerjiyi, yöntemi ve hücreyi kaydeder. Yumurta olayları dokuz özelliği ve mutasyona uğrayanları içerir. Tam kayıtlar sürüm 6 kullanır. Eski 1–5 biçimleri aynı kurallarla yüklenir.

### Ölçülen sonuçlar

| Ölçüm | Kontrol | Besin ağı |
|---|---:|---:|
| Son canlı + yumurta | 502 + 4 | 499 + 7 |
| Doğum / ölüm | 92 / 95 | 315 / 321 |
| Son ortalama enerji | 278,70 | 262,28 |
| En düşük bitki sayısı | 3.662 | 3.180 |
| Son ortanca nesil | 124 | 125 |
| En yüksek nesil | 130 | 131 |

240 avın 112'si takip, 127'si pusu, biri ortak avdı. Ortak av iki öğün oluşturdu. 151 farklı canlı en az bir avdan pay aldı. 37 avın daha önce kendisi de avlanmıştı. Ayrıca 62 leş öğünü ve 12 yumurta tüketimi kaydedildi. Bitkisel kaynaklar mideye giren toplam enerjinin yaklaşık %95,3'ünü sağladı. Son gözlemde yalnızca bir birey avcı ağırlıklı diyete sahipti.

Dokuz yeni özellikte 464 mutasyon görüldü. Bu özelliklerin en az birinde değişim taşıyan 241 yavru yumurtadan çıktı, 179'u dönem sonunda yaşıyordu. Başlangıç bireylerini ve o sırada mevcut yumurtayı sıfır saydığımızda son nüfustaki en uzun yeni ebeveyn zinciri iki halkaydı. Tehlike algısı ortalaması 0,488'den 0,562'ye çıktı. Avlanan 164 başlangıç bireyinde 0,360, hayatta kalan 263 başlangıç bireyinde 0,543 idi. Bu özellik kaçışı ve yakalanma olasılığını doğrudan etkilediği için sonuç modelin seçim kurallarına bağlıdır.

Her iki kolda 100 adım aralıklı altı ölçüm de `diverged` düzeyinde kaldı. Ayrı tür eşiği aşılmadı. Birden çok kural aynı anda değişti. Bu tek deney uzun vadeli türleşmeyi, avcılığın kalıcılığını veya tek bir özelliğin bağımsız etkisini göstermiyor.

### Tekrarlama

```powershell
python -X utf8 -m ufuk.experiment --journal history/runs/V-R6-regions-75600-77000.sqlite --at 77000 --steps 600
python -X utf8 -m ufuk.experiment --journal history/runs/V-R6-regions-75600-77000.sqlite --at 77000 --steps 600 --food-web
python -X utf8 -m ufuk.food_study
```

İlk iki komut bağımsız yerel günlük açar. Son komut doğrulanmış iki arşiv kaydından etkileşimli raporu ve JSON özetini yeniden üretir.

## Gece koşusundan dört av

[3B av anları](raporlar/Av-Anlari.html) · [Video](medya/Av-Anlari.mp4) · [Ortak avın temas karesi](history/Ortak-av-77618.png)

18 Aralık 2026 gecesi ilerleyen `V-Web-77600-80000` koşusunun başından dört örnek seçildi. Turuncu avcıları, turkuaz avı gösteriyor. Sarı küre yumurta. Tablodaki enerji, öğün kaydında her avcıya ayrılan paydır.

| Adım | Kayıttaki olay | Avcı | Hedef | Enerji |
|---|---|---|---|---|
| 77.618 | Ortak av | #14145 ve #14316 | #14522 | 36,59 ve 52,57 |
| 77.625 | Pusu | #14367 | #13986 | 57,66 |
| 77.636 | Takip | #14464 | #14325 | 62,83 |
| 77.654 | Yumurta baskını | #14353 | #14615 | 44,80 |

İlk olayda iki avcı aynı öğünden pay aldı. Günlük bu olayı `pack` olarak sınıflandırdı. Bu örnek tek başına bilinçli iş birliğini veya kalıtsal uzmanlaşmayı göstermez.

### Görüntülerin kaynağı

`V-Web-77000-77600` arşivinin 77.600. adımındaki durumdan ayrı bir süreçte ilerledik. Başlangıç özeti devam kaydıyla, 77.600–77.658 arasındaki 59 adımın doğrulama değerleri de gece günlüğüyle bire bir eşleşti. Temas sırasında hedefin konumunu kaydettik. Kimlik ve enerji paylarını öğün günlüğünden aldık. Canlı koşunun ayarları değişmedi.

Her sahne temastan yedi adım önce başlar ve iki adım sonrasına kadar gider. Kamera, açıklayıcı renkler, temas anındaki duraklama ve adımlar arasındaki yumuşatılmış hareket sunum için eklendi. 3B tekrar çevrimdışı açılabilir. Canlı konum haritasından bağımsızdır.

`python -X utf8 -m ufuk.moments` adım özetlerini kontrol eder ve HTML dosyasını üretir. Önce arşivi arar, arşiv henüz oluşmadıysa yerel gece günlüğünü salt okunur açar. `python -X utf8 -m ufuk.check_moments` dört sahneyi çevrimdışı sınar. Aynı komuta `--film` eklendiğinde Chrome, Playwright ve FFmpeg ile video ve kapak karesi `history/.work` içine yazılır.

## Besin ağı dünyasında 100.000 adım

**18 Aralık 2026 · V kolu** — [100.000. adıma git](raporlar/Gecmis.html#run=V-Web-98000-100000) · [Ölçümler ve bireyler](history/food_web_100000.json) · [Dört avın 3B tekrarı](raporlar/Av-Anlari.html)

Koşu İstanbul saatiyle 08.29'da 100.000. adıma ulaştı. **Avcılar kısa süreli uzmanlaştı, 23 ortak av gerçekleşti ve yeni bir türleşme saptanmadı.** Bu sonuçlar aynı dünyanın tek devamına ait. Kalıtsal bir avcı soyunun oluştuğunu ya da grupların önceden iş bölümü yaptığını göstermek için yeterli kanıt yok.

Başlangıç noktası `history/runs/V-Web-77000-77600.sqlite` dosyasının 77.600. adımıydı. `donum/besin-agi-77600` sürümündeki 300 × 180 × 30 dünyada harita tohumu 53127, besin ağı tohumu 771205, canlı ve yumurta sınırı 506, bitki sınırı 3.752 idi. Beyin altı iletim turlu bölgesel SNN olarak kaldı. Tek süreç, aynı dünya ve aynı rastgele sayı dizileriyle devam etti.

| Ölçüm | 77.600 | 100.000 |
|---|---:|---:|
| Canlı | 499 | 503 |
| Yumurta | 7 | 3 |
| Bitki | 3.738 | 2.807 |
| Yaşayanların ortanca nesli | 125 | 153 |
| En yüksek nesil | 131 | 159 |
| Ortalama tehlike algısı | 0,562 | 0,968 |
| Gözlenen üreme yalıtımı | 0,463 | 0,246 |

77.601–100.000 arasındaki 22.400 adımda 5.678 yavru çıktı, 5.674 canlı öldü. Nüfus 491–506, bitki sayısı 2.281–3.750 arasında kaldı. Kapasite sayacı 17.160 adım arttı. Avlanmadaki değişimi tek başına tehlike algısına bağlayamayız.

### Avdan kazanılan enerji ve kalıcılık

Canlı avdan gelen enerji, kaydedilen altı besin kaynağının toplamına bölündü. Leş ve yumurta ayrı tutuldu. Paylaşılan bir avda her bireye yalnızca kendi enerji payı yazıldı. 324.224 beslenme kaydındaki toplam 9.003.851,42 enerji biriminin 205.228,82'si (%2,28) canlı avdan geldi.

| Dönem | Ayrı av | Avdan pay alan birey | Avın enerji payı | Adım başına ortalama avcı sayısı | Ortalama gözlenen yalıtım |
|---|---:|---:|---:|---:|---:|
| 77.601–83.200 | 1.291 | 520 | %2,81 | 1,40 | 0,443 |
| 83.201–88.800 | 908 | 361 | %2,10 | 0,75 | 0,397 |
| 88.801–94.400 | 844 | 364 | %2,01 | 0,43 | 0,287 |
| 94.401–100.000 | 965 | 412 | %2,18 | 0,45 | 0,273 |

Bireyler birden çok dönemde görünebilir. Tüm aralıkta 1.490 farklı birey avdan enerji aldı. Bunların 37'si en az 10 başarılı ava katıldı. En çok ava katılan #15275, 19 avdan toplam besin enerjisinin %41,02'sini elde etti.

- **Yakın geçmiş.** Model her adımda eski besin paylarını 0,995 ile çarpar. Toplam ağırlıklı enerji en az 2, canlı avın payı en az %60 ise birey avcı sayılır. 77.600'deki başlangıç değerleriyle öğünleri birleştirince 22.400 adımın tamamında kaydedilen avcı sayısı yeniden elde edildi. Öğünlerin dört ondalığa yuvarlanması hiçbir sınıflandırmayı belirsiz bırakmadı.
- **Kesintisiz süre.** 145 birey toplam 194 dönemde avcı sınıfındaydı. Bu aralıkta gözlenen ortanca süre 64 adımdı. Yalnızca iki dönem 400 adımı geçti. #13972, 78.284–78.781 arasında 498 adım, #15275 ise 80.260–80.663 arasında 404 adım boyunca avcı kaldı. 100.000. adımdaki tek avcı #19692'nin tüm gözlem aralığındaki enerji payı %32,49'du.
- **Tüm dönem ve yaşam boyu.** Tek öğünle %100 çıkan bireyleri ayırmak için en az 10 beslenme kaydı aradık. Bu koşulu sağlayan 5.452 birey arasında en yüksek pay 29 öğünde 13 avla #13972'ye aitti (%56,94). Hiçbiri dönem toplamında %60'a ulaşmadı. Bu bireylerin 4.660'ı hem yumurtadan çıktı hem öldü. Bu alt grubun bütün yaşamı kayda girdi.
- **Zaman içinde değişim.** #13972'nin art arda 400'er adımlık dört dönemdeki payları %16,72, %68,55, %63,79 ve %75,31 oldu. #16467'nin 85.201'den itibaren beş dönemdeki payları %60,07, %61,75, %0, %67,24 ve %60,07 idi. Bu iki birey, en az beş öğün ve iki av koşuluyla arka arkaya iki dönemde %60'a ulaşan tek örneklerdi. Pencereleri 200 adım kaydırınca yine iki örnek çıktı, fakat ikincisi #14652 oldu. Bu nedenle kalıcılığı değerlendirirken kesintisiz süre ve yaşam boyu payı birlikte kullandık.

### Avların sonuçları

| Yöntem | Başarı | Deneme | Başarı oranı |
|---|---:|---:|---:|
| Takip | 1.876 | 15.567 | %12,05 |
| Pusu | 2.109 | 8.615 | %24,48 |
| Ortak av | 23 | 44 | %52,27 |
| Toplam | 4.008 | 24.226 | %16,54 |

77.600'deki birikimli 240 av (112 takip, 127 pusu, 1 ortak) ve 1.072 deneme başlangıç olarak çıkarıldı. 100.000'deki sayaç 4.248 av gösterdi. Her hedefin öldüğü adımı ve kimliğini kontrol ettik. Tek avcının gerçekleştirdiği 3.985 av ve iki canlının paylaştığı 23 av, toplam 4.031 bireysel enerji kaydı oluşturdu.

Ortak avlarda 44 farklı bireyden 23 farklı ikili oluştu. #14145 ve #17535 ikişer kez başarılı oldu, her seferinde eşleri değişti. İlk ortak avda #14145 ve #14316, 77.618'de #14522'yi avladı. Sonuncusunda #20447 ve #19326, 99.748'de #20179'u avladı. Günlük başarısız denemelerin katılımcılarını ayrı ayrı kaydetmiyor. Modelde aynı hedefi bağımsız algılayan yeterince yakın bireyler, takım eğilimleri 0,44'ü geçince güçlerini birleştirebiliyor. Yalnızca 44 deneme ve modelin güç avantajı nedeniyle gözlenen yüksek oran öğrenilmiş koordinasyonu kanıtlamıyor.

### Üreme yalıtımı

Her 100 adımda bir ölçülen **224 örneğin tamamı `diverged`** durumundaydı. Bu durum ekolojik ayrışmayı gösterir. Beş koşulun birlikte sağlandığı süre sıfırdı. Sayaçta görülen tek eski türleşme olayı 36.400. adımdan geliyor.

| Ölçüt | Model eşiği | Gece sonucu |
|---|---|---|
| Ekolojik kümeler | Her grupta en az 6 yetişkin, ortalama farkı ≥ 0,35, çekirdek aralığı ≥ 0,08 | Ortalama farkı en çok 0,295. Çekirdek aralığı en çok 0,081. Birlikte geçilmedi. |
| Akraba olmayan bireylerde beklenen yalıtım | ≥ 0,85 | En çok 0,602. Sonda 0,314. |
| Gözlenen yalıtım | ≥ 0,85 | En çok 0,476 (77.800). Sonda 0,246. |
| Karşılaşma | Temas, en az 20 gruplar arası deneme, 12 farklı çift, her iki grup içinde en az 8 başarı | 224 ölçümde de sağlandı. |
| Yavru zinciri | Her iki grupta temas sonrası en az 2 nesil | 224 ölçümde de sağlandı. |
| Kalıcılık | Bütün koşullar kesintisiz 1.200 adım | 0 adım |

Gözlenen yalıtım, gruplar arası kabul oranının grup içi kabul oranına bölümünü 1'den çıkarır. Son 2.000 adımda gruplar arasında 231/341 (%67,74), grup içinde 276/307 (%89,90) eşleşme başarılıydı. Tüm gece boyunca doğrudan olay kayıtlarında 3.083 gruplar arası denemenin 1.743'ü başarılıydı. Örtüşen ölçüm pencereleri toplanmadı.

### Gece kaydının doğrulanması

Sekiz dosyanın sınırları 77.600, 80.000, 83.000, 86.000, 89.000, 92.000, 95.000, 98.000 ve 100.000. Önceki 600 adımlık kaydın sonu dahil her başlangıçta ebeveyn adı, SHA-256, sayaçlar ve konumlar karşılaştırıldı. Her dosyanın ilk satırı komşu bölümle ortak olduğundan sonuçlara ikinci kez eklenmedi. İlk başlangıç özeti `165157b03772d87bd12c7f12ac8314d7878525aab8adec19b94956b8b00a5c52`, son durum özeti `f4125bd3784b` ile başlıyor.

Gece 01.00'de açılan süreçte ilk dosyanın sürümü `2ac92b2`. Daha sonra açılan dosyalardaki Git sürümü `1f997ab`. Bu arada Lagün izleyicisi, video tekrarı ve testler kayda girdi. Simülasyon kuralları değişmedi. Koşu yeni bir tohumla başlatılmadı.

1. Gece `ufuk.freeze_run --until` ilk bölümü doğruladı. Sonraki yedi bölümün denetimi kontrol noktası uyuşmazlığı bildirdi. Sabah bu yedi bölümü normal `python -X utf8 -m ufuk.freeze_run KAYIT_ADI` ile ayrı ayrı yeniden oynattık. Her adımın gözlemi, özeti ve konumları eşleşti. Normal denetim 89.000–92.000 ve 98.000–100.000 bölümlerini de arşivledi. Diğer beşinde son durumun paketlenmiş baytları ilk denemede uyuşmadı.
2. JSON'da bazı listelerin sayı türü korunmuyor. Örneğin 81.000'de #15395'in besin düzeyi aynıyken `as_np` listesindeki `level` işareti farklıydı. Bazı örneklerde son basamakta yaklaşık 4,44 × 10⁻¹⁶ fark vardı. Bunun için doğruluk eşiğini gevşetmedik.
3. Ayrı doğrulama süreçlerinde başlangıç değerlerini koruyarak eksik sayı türlerini sınadık. [Ölçüm dosyasındaki](history/food_web_100000.json) `float64_replay` listesi her eşleşmenin başlangıcını, sonunu ve yöntemini gösterir. `m` mikrop dizisi elemanlarını, `s` leş miktarlarını, `r` besin düzeyi NumPy tipinde olup leş payı pozitif olan bireylerin o payını bellekte `numpy.float64` olarak okur. Bu denetimlerin her birinde başlangıç tekrar paketlendiğinde özgün baytları vermesi gerekiyordu.
4. 84.000 ve 90.000'e kadar olan son biner adım `mr`, 93.000'e kadar olan son bin adım `msr` ile de oynatıldı. Bu üç ek denetim, tek başına `m` ile farklı çıkan ara durumları birebir üretti. Her kontrol noktası için tam SHA-256 eşleşmesi ve her adımda satır eşitliği aradık. Kopyalarda SQLite bütünlük denetimi, kaynakla tüm tabloların eşitliği ve sınır kontrolleri uygulandı. Sekiz bölüm `88c7c63` ile arşivlendi. Yerel ve arşivlenmiş kayıtlardan ayrı ayrı hesaplanan sonuçlar birebir eşleşti. Ham kayıtlar, çalışma kodu ve simülasyon kuralları değiştirilmedi. Standart okuyucunun tek başına bu sayı türlerini her zaman geri getirememesi tekrar üretim açısından bir sınırlama olarak duruyor.

## Boğazlar Denizi ve tür takibi

[İki haritayı ve grupları karşılaştır](raporlar/Turler.html) · [Boğazlar adım günlüğü](raporlar/Gecmis.html#run=V-Straits-100000-102400) · [Ufuk kontrolü](raporlar/Gecmis.html#run=V-Reference-100000-102400) · [3B görüntü](history/Bogazlar-100545.png) · [Ölçümler](history/straits.json)

18 Aralık 2026'da iki kol da aynı 100.000. adımdan 102.400. adıma ilerledi. **Yeni türleşme saptanmadı.** Son ölçümde gözlenen üreme yalıtımı Boğazlar'da %36,51, Ufuk'ta %29,70 oldu. Bu iki tekil koşu arasındaki 6,80 yüzde puanlık fark, coğrafyanın etkisini tek başına kanıtlamaz. Ortanca nesil başlangıçta 153, deney sonunda sırasıyla 156 ve 157 idi.

### Aynı başlangıç, iki sabit harita

Önceki sürüm `donum/besin-agi-100000` etiketinde korundu. Deney kodu `ae05a46`. Kaynak `history/runs/V-Web-98000-100000.sqlite` içindeki 100.000. adım. Kaynağın SHA-256 özeti `f4125bd3784b788189e1e71244cce42ae7631a7c86b016820e0a25eb8e61a34c`. Her iki kolda V besin ağı, altı turlu bölgesel SNN, 300 × 180 × 30 dünya, 506 canlı ve yumurta sınırı, 3.752 bitki sınırı, 53127 harita tohumu ve 771205 besin ağı tohumu kullanıldı. Boğazlar'a özel arazi üretimi bağımsız `[53127, 100000, 1]` dizisini kullanıyor.

- Ufuk kolunda eski harita korundu. Boğazlar kolunda Saklı Koy, Sedef Boğazı, Çatal Fiyort, Yitik Adalar, Mavi Çukur, Kelp Bahçesi, Ayna Terasları, Yarık Vadisi, İnci Lagünü, Kükürt Bacaları, Kum Dilleri ve Dış Resif oluşturuldu.
- Deniz tabanı 2,8–30 derinlik birimi arasında. Sığ eşikler derinden geçen rotaları daraltıyor. Yüzeye yaklaşan canlılar eşiklerden geçebiliyor. Yatay kenarlar birbirine bağlı, bitkiler geçirgen. Harita, habitat sınırları ve akıntı yolları sabit. Önceki gün ışığı, mevsim ve besin döngüleri sürüyor.
- 503 canlının ve 3 yumurtanın kimliği, nesli, kalıtsal özellikleri, sinir ağı ve enerjisi korundu. Yatay konumlar aynı. Yeni tabanda canlıların, yumurtaların ve leşlerin su sütunundaki göreli derinliği korundu. İlk ortalama derinlik böylece 9,42'den 6,74'e geçti. Bu ilk fark bir davranış sonucu sayılmaz.
- İki kolda da başlangıçta 2.807 bitki vardı. Yeni haritada bitkiler aynı yatay koordinatlarda zemine ve ışığa göre konumlandırıldı. Fitoplankton, yosun ve dip bitkisi sayıları Ufuk'ta 1.184 / 1.018 / 605 iken Boğazlar'da 1.301 / 458 / 1.048 oldu. Kaynakların yenilenme olasılıkları da bölgeye göre değişti. Sonuçlar topografya ve besin dağılımındaki değişiklikleri birlikte yansıtıyor.

### 102.400. adımda karşılaştırma

| Ölçüm | Boğazlar Denizi | Ufuk Denizi |
|---|---:|---:|
| Canlı / yumurta | 506 / 0 | 504 / 2 |
| Doğum / ölüm | 548 / 545 | 548 / 547 |
| Bitki | 2.586 | 2.653 |
| En yüksek nesil | 161 | 162 |
| Ortalama derinlik | 5,95 | 9,11 |
| Başarılı av | 384 | 378 |
| Takip, başarı / deneme | 172 / 1.760 | 189 / 1.722 |
| Pusu, başarı / deneme | 210 / 958 | 186 / 738 |
| Ortak av, başarı / deneme | 2 / 7 | 3 / 8 |
| Canlı avdan enerji payı | %1,91 | %1,93 |
| Ekotipler arası eşleşme | 190 / 340 | 195 / 315 |
| Ekotip içi eşleşme | 301 / 342 | 295 / 335 |
| Gözlenen / beklenen yalıtım | %36,51 / %32,43 | %29,70 / %27,71 |

Doğumlar, ölümler, avlar ve öğünler ilk ortak satırdan sonra sayıldı. Eşleşme sayıları son 2.000 adımı kapsıyor. 100 adımda bir alınan 24 yeni örneğin hepsi iki kolda da `diverged` durumundaydı. Gözlenen yalıtımın en yüksek değeri Boğazlar'da %36,63, Ufuk'ta %30,95 oldu. Gözlenen ve beklenen yalıtım için %85 eşiği, ekolojik kümelenme, temas ve yavru koşulları ile 1.200 adımlık süre değişmedi. 36.400'deki tarihsel olay bu deneye eklenmedi.

### Türler, ekotipler ve vücut biçimleri

Yalıtım testi yetişkinlerde uygulanır. Ayrılma doğrulanana kadar A ve B aynı popülasyonun ekotipleri olarak listelenir. A grubunda ekolojik değer 0,5'in altında, B grubunda en az 0,5'tir. Gruplar bütün yaşları kapsar. `split` ölçülünce ilgili ekotipler Tür A ve Tür B olarak adlandırılır. Bunlar modelin sınayabildiği iki gruptur. Gövde biçimi farklı bir kalıtsal özelliktir.

| Grup | Başlangıç | Boğazlar sonu | Ufuk sonu | Boğazlar doğum / ölüm | Boğazlar av / av kaybı |
|---|---:|---:|---:|---:|---:|
| Ekotip A | 246 | 267 | 267 | 296 / 275 | 208 / 198 |
| Ekotip B | 257 | 239 | 237 | 252 / 270 | 176 / 186 |
| Ok yüzgeçli | 273 | 270 | 281 | 290 / 293 | 214 / 196 |
| Vatoz | 41 | 47 | 38 | 54 / 48 | 25 / 35 |
| Şerit | 97 | 96 | 111 | 108 / 109 | 76 / 80 |
| Balon | 92 | 93 | 74 | 96 / 95 | 70 / 73 |

Ekotiplerle gövde biçimleri aynı canlıların farklı sınıflandırmalarıdır. Bir hedefi iki grup avladıysa iki grup da kendi satırında o ava katılmış sayılır. Toplam av sayısı her hedefi bir kere sayar. Av kaybı avlanarak ölen bireyleri gösterir.

### İzleme ve kayıt

Lagün girişindeki **Türler ve haritalar** iki dünyanın 100 adımlık örneklerini karşılaştırır. **Deney geçmişi** içinde bu iki koşuda ve onların yeni kayıtlarında her adımda ekotip ya da biçim seçilebilir. Canlı masaüstü oturumlarında **Besin ağı → Türler** gruptan birey seçmeye yarar. **Başlangıç ayarları** menüsündeki Boğazlar ve kontrol seçenekleri 100.000 veya 102.400'den bağımsız kayıt açar.

İki deney günlüğünde başlangıç dahil 2.401'er satır ve dört kontrol noktası bulunuyor. Her iki koşu `ufuk.freeze_run --until 102400` ile bağımsız olarak yeniden oynatıldı. Tüm adımlar ve kontrol noktaları eşleşti. Arşiv kopyalarının veritabanı bütünlüğü ve yerel kayıtlarla satır eşitliği sınandı. Yeni deneylerin 7. sürüm kaydı sayısal dizi elemanlarının NumPy türlerini saklar. Önceki kayıtların okuma yolu korundu. Sonuçlar `python -X utf8 -m ufuk.survey` ile yeniden üretilebilir.

## İki denizde türleşme takibi

18 Aralık 2026 · [Etkileşimli karşılaştırma](raporlar/Turler-150000.html) · [Grup tablosu](history/turler_150000.csv) · [Ölçümler ve kayıt zinciri](history/straits_150000.json) · [İlk dönem](raporlar/Turler.html)

**102.400–150.000 arasında iki denizde de yeni türleşme doğrulanmadı.** A ve B, her dünyada aynı popülasyonun iki ekotipi olarak kaldı. Test yalnızca bu iki ekolojik grubu sınar. İki deniz birbirinden bağımsız çalıştığı için farklı denizlerden gelen bireylerin birbirleriyle üreyip üreyemeyeceği ölçülmedi.

![İki dünya için ekotip nüfusu, gövde biçimi payları ve üreme yalıtımı](history/Iki-Deniz-150000.png)

### Yalıtım ve eşleşme

Her dünyada 476 yeni ölçüm alındı. Başlangıçtaki eski türleşme sayacı her ikisinde de 1'di ve 1 kaldı. Boğazlar'da 68, Ufuk'ta 64 ölçümde ekolojik ayrışma görüldü. Kalan ölçümlerde durum tek popülasyondu. Temas ve yavru koşulları her ölçümde sağlandı. İki ayrı ekolojik küme koşulu, gözlenen yalıtım ve beklenen yalıtım eşikleri hiçbir ölçümde sağlanmadı. Doğrulama için tüm koşulların 1.200 adım kesintisiz sürmesi gerekiyor.

| Ölçüm | Boğazlar Denizi | Ufuk Denizi |
|---|---:|---:|
| Gözlenen yalıtım, başlangıç → son | %36,51 → %15,34 | %29,70 → %19,96 |
| Gözlenen en yüksek yalıtım ve adımı | %37,39 · 103.600 | %35,19 · 116.300 |
| Beklenen en yüksek yalıtım ve adımı | %33,58 · 102.800 | %27,68 · 102.900 |
| Beklenen son yalıtım | %15,55 | %22,99 |
| A içi kabul / deneme | 3.979 / 4.269 | 4.632 / 5.086 |
| B içi kabul / deneme | 5.405 / 6.031 | 3.619 / 3.954 |
| A ile B arası kabul / deneme | 7.877 / 11.246 | 6.641 / 9.665 |
| Grup içi kabul oranı | %91,11 | %91,27 |
| Gruplar arası kabul oranı | %70,04 | %68,71 |

Eşleşme sayıları 102.400'den sonra gerçekleşen bütün denemeleri birer kez içerir. Yalıtım 100 adımda bir ölçülür. Gözlenen yalıtımda son 2.000 adımdaki gruplar arası kabul oranı, grup içi kabul oranına bölünür ve sonuç 1'den çıkarılır. İlk 2.000 adımda önceki dönemin karşılaşmaları da bu pencereye girer. Beklenen yalıtım akraba olmayan yetişkin çiftlerinin eş tercihinden hesaplanır. İki ölçümün de en az %85 olması gerekir. Son pencerede A ile B arasında sırasıyla 308 / 392 ve 220 / 304 kabul vardı.

### Gruplar ve beslenme

Nüfus bütün yaşları kapsar, yumurtalar ayrıca sayılır. Ekotipler ve gövde biçimleri aynı nüfusu farklı özelliklere göre böler. Her satırdaki av sayısı o grubun katıldığı farklı avları, av kaybı ise o gruptan avlanan bireyleri gösterir. Ortak bir av iki grubun da satırına girebilir. Toplamda her hedef bir kez sayılır.

| Grup | Boğazlar baş → son | Ufuk baş → son | Boğazlar av / kayıp | Ufuk av / kayıp |
|---|---:|---:|---:|---:|
| Tümü | 506 → 222 | 504 → 250 | 2.555 / 2.555 | 2.054 / 2.054 |
| Ekotip A | 267 → 108 | 267 → 140 | 1.324 / 1.331 | 1.065 / 1.029 |
| Ekotip B | 239 → 114 | 237 → 110 | 1.247 / 1.224 | 995 / 1.025 |
| Ok yüzgeçli | 270 → 0 | 281 → 0 | 1.301 / 1.138 | 1.145 / 990 |
| Vatoz | 47 → 54 | 38 → 94 | 157 / 254 | 259 / 286 |
| Şerit | 96 → 23 | 111 → 4 | 762 / 733 | 408 / 464 |
| Balon | 93 → 145 | 74 → 152 | 349 / 430 | 246 / 314 |

125.000. adımda Boğazlar'da 337 canlının 205'i şerit, Ufuk'ta 402 canlının 230'u vatoz biçimindeydi. Son sayımda balon biçimi iki denizde de çoğunluğa ulaştı (%65,32 ve %60,80). Ok yüzgeçliler ilk kez 128.500 ve 143.765'te sıfıra indi. Daha sonra yeniden görüldüler. Son gözlemleri 149.832 ve 149.423'teydi. Son sayımda yoklukları kalıcı yok oluşu göstermiyor.

| Ölçüm | Boğazlar Denizi | Ufuk Denizi |
|---|---:|---:|
| En düşük canlı sayısı ve adımı | 171 · 109.195 | 185 · 113.988 |
| Son 5.000 adımda ortalama canlı sayısı¹ | 304,28 | 343,52 |
| Yumurta, başlangıç → son | 0 → 3 | 2 → 8 |
| Bitki, başlangıç → son | 2.586 → 363 | 2.653 → 481 |
| En düşük bitki sayısı ve ilk adımı | 0 · 138.989 | 4 · 135.410 |
| En ileri nesil, başlangıç → son | 161 → 222 | 162 → 215 |
| Son canlıların ortanca nesli | 216 | 211 |
| Yumurtadan çıkış / ölüm | 12.452 / 12.736 | 13.570 / 13.824 |
| Takip / pusu / ortak av | 1.492 / 1.038 / 25 | 1.293 / 751 / 10 |
| Besin enerjisinde canlı avın payı | %1,23 | %0,92 |

¹ 145.100–150.000 arasında 100 adım aralıklı 50 sayımın ortalaması. Nüfus dalgalandığı için 150.000. adımdaki sayım tek başına dönemin ortalamasını temsil etmiyor. Her haritada yalnız bir koşu var. Harita etkisini rastlantısal değişimden ayırmak için tekrarlar gerekir.

### Kaynak ve doğrulama

Ortak başlangıç `V-Web-98000-100000.sqlite`. Yeni koşular `history/runs/V-Straits-100000-102400.sqlite` ve `history/runs/V-Reference-100000-102400.sqlite` sonundan başladı. 102.400'de iki popülasyon zaten farklıydı. Boğazlar sabit `straits-v1`, kontrol sabit `ufuk` coğrafyasını korudu. İkisinde de V kolu, 300 × 180 × 30 dünya, 506 canlı ve yumurta toplam sınırı, 3.752 bitki sınırı, 53.127 dünya tohumu, 771.205 besin ağı tohumu, 0,8 kontrast ve 6 iletim turlu bölgesel sinir ağı kullanıldı. Besin ağı 77.000'de etkinleşmişti. Rastgele sayı üreteçleri sıfırlanmadı.

- Simülasyon sürümü `fc1e4de`, koruma etiketi `donum/sabit-cografya-102400`. Yeni gözlemler `0e9fb8d` içinde. Dünya başına 47.600 yeni adımın ilk 2.600'ü bir dosyada, kalanı 3.000'er adımlık 15 dosyada. Her dosya `ufuk.experiment --journal` ile önceki dosyanın bitişinden sürdürüldü.
- Toplam 32 dosya `ufuk.freeze_run --until` ile bağımsız yeniden oynatıldı. Kayıtlar, kontrol noktaları ve önceki kaydın bitiş özeti doğrulandı. İki son durum tekrar açılıp paketlendi ve SHA-256 eşleşti. Yeni serilerin her birinde başlangıç dahil 47.601 benzersiz adım var. Birleşimlerde tekrarlanan ilk satır atlanır.
- [Boğazlar günlüğü](raporlar/Gecmis.html#run=V-Straits-102400-150000&at=150000) ve [Ufuk günlüğü](raporlar/Gecmis.html#run=V-Reference-102400-150000&at=150000) her adımı gösterir. **Lagün → Türler ve haritalar** iki denizi 100 adım aralıkla karşılaştırır. **İlk dönem** önceki raporu açar.
- Rapor, CSV ve JSON için `python -X utf8 -m ufuk.paired`, grafik için Matplotlib ile `python -X utf8 -m ufuk.paired_plot`, çevrimdışı günlük için `python -X utf8 -m ufuk.timeline` çalıştırılır.

## Avcılık deneyi

18 Aralık 2026 · [Etkileşimli rapor](raporlar/Avcilik-155000.html) · [Grup tablosu](history/avcilik_155000.csv) · [Ölçümler](history/avcilik_155000.json) · [150.000. adımdaki iki dünya](raporlar/Turler-150000.html)

### Başlangıç ve yöntem

Her deniz kendi 150.000. adımından iki kez devam etti. Boğazlar için `history/runs/V-Straits-147000-150000.sqlite` içindeki 222 canlı, 3 yumurta ve 363 bitki kullanıldı. Ufuk için `history/runs/V-Reference-147000-150000.sqlite` içindeki 250 canlı, 8 yumurta ve 481 bitki kullanıldı. İki denizin coğrafyası sabit kaldı. Karşılaştırma her denizin kendi başlangıcına göre yapıldı.

Önceki kurallar `7efd585` (etiket `donum/iki-deniz-150000`), altı değişikliğin birlikte çalıştığı sürüm `bca47d5`. Her kolda V dünyası, altı iletim turlu bölgesel sinir ağı, 300 × 180 × 30 hacim, 506 canlı ve yumurta toplam sınırı, 3.752 üretici sınırı, 0,8 kontrast ve 53.127 dünya tohumu korundu. Besin ağı 77.000'de 771.205 tohumu ile kurulmuştu. Mevcut rastgele diziler yeniden başlatılmadı. Yeni katman için ayrı 155.027 tohumu kullanıldı. Kalıtsal yeni özelliklerin başlangıç değerleri ve küçük canlıların başlangıç enerjisi deney müdahalesine dahildir.

1. **Zooplankton ve küçük yüzücüler** – Zooplankton fitoplanktonla beslenir. Küçük yüzücüler üreticileri ve zooplanktonu tüketebilir. Ana popülasyon her ikisini ayrı hedef olarak algılayabilir.
2. **Av seçimi** – Eski koldaki 0,53 alt sınırı ve boyut oranına dayalı eleme yeni kolda kaldırıldı. İstek, göreli boyut, hedefin uyanıklığı, iş birliği ve olasılıklı seçim birlikte kullanılır. Yetişkinlik, görüş mesafesi, yakın akrabalık ve yakalama kontrolleri korunur.
3. **Sindirim** – İlk dokunun dağılımı mevcut diş, et sindirimi ve et tercihi özelliklerinden hesaplandı. Yeni yavrular iki ebeveynden birinin dağılımını alır. Mutasyon bu değeri değiştirebilir. Hayvansal besin verimi ile bitkisel besin verimi arasında ödünleşim vardır.
4. **Besin depoları** – Protein, yağ ve mineral yeterliliği başlangıçta %65'tir. Besin bileşimi depoları etkiler. Eksiklik hedef seçimini ve enerji maliyetini değiştirir. Her ebeveyn yumurtaya kendi deposunun %12'sini aktarır. Depolar doğrudan enerji üretmez.
5. **Gövde boyutu** – Yeni yavruların erişkin boyut aralığı 0,65–1,55'ten 0,48–2,15'e, mutasyonun standart sapması 0,075'ten 0,145'e çıktı. Başlangıç bireyleri ve kayıttaki yumurtaların boyutları korundu.
6. **Leşçiller ve ayrıştırıcılar** – Hareketli küçük leşçiller leşlere yönelir. İki dip grubu da yerel organik atık tüketebilir ve mineral açığa çıkarabilir. Önceki 240 hücreli mikrobiyal ayrışma ayrıca çalışır.

Yeni kola yalnız başlangıçta 160 zooplankton, 48 küçük yüzücü, 32 küçük leşçil ve 56 hareketli ayrıştırıcı eklendi. Her birine 18 enerji birimi verildi. Bu 296 küçük canlı, 506 ana canlı ve yumurta sınırından ayrı sayıldı. Grup sınırları sırasıyla 360, 120, 72 ve 112. Bu bireyler basit hareket, algılama ve enerji kurallarıyla yaşar. Bölünmede enerji iki birey arasında paylaşılır. Yüzme ve algılama özellikleri kalıtsaldır ve mutasyona uğrayabilir. Ana popülasyonun eşeyli üreme ve sinir ağı modeli bu dört ek gruba uygulanmaz. Soyu tükenen gruplar tekrar eklenmez.

### Ölçümleri okuma

Ana av, ana popülasyondan yakalanan tek bir hedeftir. İki veya üç bireyin aynı hedefi yakalaması bir ortak av sayılır. Bu ölçüm planlı iş birliğini kanıtlamaz. Küçük av, ana popülasyonun dört yeni gruptan yakaladığı bireylerdir. Yumurta, leş ve küçük yüzücülerin yediği zooplankton ayrıca sayılır. Başlangıç satırındaki eski öğünler ve sayımlar yeni olay olarak alınmaz.

Bir avcı en az bir ana ava katılmıştır. Ardışık avcı kuşağında, ebeveynin yumurtanın bırakıldığı ana kadar, yavrunun ise çıkışından sonra başarılı bir ana ava katılması gerekir. Geçici avcı diyeti yakın geçmişteki enerjinin en az %60'ının ana avdan gelmesidir. Ömürlük oran ayrı hesaplanır. Yalnız yumurta, çıkış ve ölüm kayıtları deney içinde bulunan avcıların tüm kazanımları kullanılır. Kısa ömürlü bir birey tek avla bu orana ulaşabilir. Bu nedenle birden çok avı olanlar ayrıca gösterilir.

### Sonuçlar

![Başarılı avların 100 adımlık dönemlerde değişimi](history/Avcilik-155000.png)

| 150.000–155.000 | Boğazlar önceki | Boğazlar yeni | Ufuk önceki | Ufuk yeni |
|---|---:|---:|---:|---:|
| Ana popülasyon sonu | 326 | 220 | 402 | 222 |
| Yumurta | 18 | 15 | 12 | 13 |
| En ileri nesil | 226 | 230 | 221 | 227 |
| Ana av / deneme | 0 / 0 | 421 / 3.626 | 12 / 133 | 261 / 3.002 |
| 100.000 canlı-adım başına ana av | 0 | 35,32 | 0,71 | 20,46 |
| Takip / pusu / ortak av | 0 / 0 / 0 | 33 / 386 / 2 | 12 / 0 / 0 | 78 / 180 / 3 |
| Avcı / tekrar avlanan | 0 / 0 | 332 / 73 | 5 / 3 | 222 / 35 |
| Ana avdan enerji | %0 | %0,722 | %0,047 | %0,594 |
| Küçük avdan enerji | — | %1,040 | — | %0,801 |
| Yeni türleşme | 0 | 0 | 0 | 0 |

Denemeler, vurma mesafesine gelmiş avcıların saldırılarını sayar. Her adımın başındaki ana nüfuslar toplanarak canlı-adım hesaplandı. Sonuçlar bir anlık avcı sayısı ile dönem boyunca en az bir av yakalamış farklı bireylerin sayısını ayırır. Önceki ve yeni dünyalarda nüfus dalgalandı. Son sayım dönem ortalamasını temsil etmez.

| Yeni ağda ana avlar | 150–151 bin | 151–152 bin | 152–153 bin | 153–154 bin | 154–155 bin |
|---|---:|---:|---:|---:|---:|
| Boğazlar | 77 | 93 | 98 | 49 | 104 |
| Ufuk | 53 | 50 | 64 | 43 | 51 |

İki denizde de son 1.000 adım boyunca küçük canlı kalmamışken ana popülasyondaki avlanma sürdü. Boğazlar'da [150.603](raporlar/Gecmis.html#run=V-Web2-Straits-150000-155000&at=150603) ve [150.648](raporlar/Gecmis.html#run=V-Web2-Straits-150000-155000&at=150648) adımlarındaki ortak avların ikisine de 37664 numaralı canlı farklı eşlikçilerle katıldı. Ufuk'taki [154.528. adımda](raporlar/Gecmis.html#run=V-Web2-Reference-150000-155000&at=154528) 37438 ve 37058 numaralı bireyler aynı hedefi yakaladı.

### Yeni kuşaklar ve uzmanlaşma

Boğazlar'da deney sırasında oluşup çıkan 1.703 yavrunun 281'i ana ava katıldı, 58'i tekrar avlandı. Ufuk'ta 2.003 yavrunun 181'i ava katıldı ve 25'i tekrar avlandı. İki denizde de art arda dört avcı kuşağı kaydedildi. Avcı ebeveyni gözlenen avcı sayısı sırasıyla 104 ve 67. Bu kayıtlar davranışın birkaç kuşakta görüldüğünü gösterir. Kalıtsal bir avcı soyunun seçildiğini göstermek için daha fazla kanıt gerekir.

Boğazlar'da ömrü tam gözlenen 255 avcının hiçbiri enerjisinin %60'ını ana avdan almadı. Ufuk'ta 149 avcının 6'sı bu orana ulaştı, altısının da yalnız bir başarılı avı vardı. Deney sonunda iki denizde de geçici avcı diyeti taşıyan birey kalmadı. Ana ava katılma yaygınlaştı, sürekli avcılıkla beslenen ayrı bir grup görülmedi.

Yeni kolda 150.000'den 155.000'e ortalama diş özelliği Boğazlar'da 0,053'ten 0,040'a ve Ufuk'ta 0,153'ten 0,088'e indi. Pusuyu etkileyen sabır iki denizde de yükseldi (0,451 → 0,527 ve 0,363 → 0,442). Hayvansal besin sindirimine ayrılan doku ortalaması 0,073 → 0,040 ve 0,155 → 0,114 oldu. Başlangıçtaki en büyük kalıtsal erişkin boyutu 1,55'ti. Son nüfuslardaki en büyük değerler 1,99 ve 1,79 oldu. Sonuçlar gözlenen nüfus ortalamalarıdır. Tek bir özelliğin avlanmadaki artışa neden olduğu sonucuna varılamaz.

### Küçük canlıların akıbeti

Dört grup da başlangıçtan sonra yeni bireyler üretti. Ana popülasyon Boğazlar'da 1.913, Ufuk'ta 1.085 küçük canlı yedi. Küçük yüzücüler ayrıca sırasıyla 363 ve 303 zooplankton tüketti. Yaş sınırı veya enerjinin tükenmesiyle 298 ve 102 küçük canlı öldü. Her iki denizde küçük canlıların sayısı sıfıra indi. Başlangıçtaki bireyler ve doğumlar, kayıplarla birebir eşleşti. Mikrobiyal kütle hareketli gruplardan bağımsız kaldı.

| Grup | Boğazlar doğum | Boğazlar ilk sıfır | Ufuk doğum | Ufuk ilk sıfır |
|---|---:|---:|---:|---:|
| Zooplankton | 1.442 | 153.332 | 791 | 151.982 |
| Küçük yüzücü | 785 | 153.517 | 382 | 152.345 |
| Küçük leşçil | 1 | 151.051 | 4 | 150.389 |
| Hareketli ayrıştırıcı | 50 | 151.977 | 17 | 151.447 |

Dolayısıyla küçük canlılar iki haritada da kalıcı bir besin kaynağı oluşturamadı. Özellikle küçük leşçillerde çok az doğum oldu. Yaş ve enerji kaybıyla avlanma ayrı kaydedildi. Bu gözlemler tek başına av baskısının, avların üreme hızının veya kaynak kıtlığının etkisini birbirinden ayıramaz. Aynı anda altı değişiklik uygulandı ve her denizde birer tekrar var.

### Yeniden üretim ve izleme

Dört kol da `python -X utf8 -m ufuk.experiment --journal <başlangıç> --at 150000 --steps 5000 --name <yeni-ad>` ile kaydedildi. Yeni kolların ilk açılışında ayrıca `--web2` kullanıldı. Sürüm 8, hareketli küçük canlıları, depoları ve rastgele sayı dizisini saklar. Önceki dosyalar kendi kurallarıyla açılır. Her kol `python -X utf8 -m ufuk.freeze_run <yeni-ad> --until 155000` ile bağımsız olarak tekrarlandı. Başlangıç dahil 5.001 satır ve altı tam kayıt noktası vardır. Her adım karşılaştırıldı. Dört kolda toplam 20.000 yeni adım var.

- [Boğazlar kontrolü](raporlar/Gecmis.html#run=V-Web1-Straits-150000-155000&at=155000) · [Boğazlar yeni ağ](raporlar/Gecmis.html#run=V-Web2-Straits-150000-155000&at=155000)
- [Ufuk kontrolü](raporlar/Gecmis.html#run=V-Web1-Reference-150000-155000&at=155000) · [Ufuk yeni ağ](raporlar/Gecmis.html#run=V-Web2-Reference-150000-155000&at=155000)
- Raporu ve tabloları yeniden oluşturmak için `python -X utf8 -m ufuk.hunting` çalıştırılır. `python -X utf8 -m ufuk.check_hunting` etkileşimleri sınar ve grafik görüntüsünü üretir. `python -X utf8 -m ufuk.timeline` çevrimdışı günlüğü yeniler.
- Lagün'de **Başlangıç ayarları → Yeni besin ağı** ile 150.000 veya 155.000 seçilebilir. İlk kaydı açınca dört küçük grup yeniden deney başlangıcından gelir. Son kayıt açılınca tükenmiş gruplar eklenmez. **Besin ağı → Kaynaklar** küçük canlıları ve besin depolarını gösterir. Büyük canlı panelindeki ana av sayaçları 77.000'den, küçük av sayaçları 150.000'den itibaren birikir. Karşılaştırmada yalnız 150.000 sonrası olaylar vardır.

## Sığınaklar ve küçük canlıların devamlılığı

19 Aralık 2026 · [İki denizi karşılaştır](raporlar/Siginaklar.html) · [Sayım ve kayıplar](history/siginaklar_kucuk.csv) · [Avcılık ve ekotipler](history/siginaklar_av.csv) · [Veri](history/siginaklar.json)

### Kayıtların kökeni

- Korunan sürüm `6806bb6`, etiket `donum/avcilik-155000`. [İlk küçük canlı deneyinde](raporlar/Avcilik-155000.html) iki denizdeki dört grup da 155.000'den önce tükenmişti. Bu deney o son durumdan başlatılmadı.
- Boğazlar için `V-Straits-147000-150000` (222 ana canlı, 3 yumurta, 363 üretici), Ufuk için `V-Reference-147000-150000` (250 ana canlı, 8 yumurta, 481 üretici) kullanıldı. Her denizin kendi haritası korundu. V kolu, altı iletim turu, bölgesel sinir ağı, 300 × 180 × 30 hacim, 0,8 kontrast, ana canlı + yumurta sınırı 506, üretici sınırı 3.752. Dünya tohumu 53.127, besin ağı tohumu 771.205 ve küçük canlı tohumu 155.027.
- Bütün kollar 150.000'de 160 zooplankton, 48 küçük yüzücü, 32 leşçil, 56 ayrıştırıcı aldı. Birey başına 18 enerji, grup sınırları 360 / 120 / 72 / 112. Aynı denizin koşullarında ilk tam kayıtlar biçim numarası ve kural etiketi çıkarıldığında eşleşir. Genomlar, yumurtalar, besin stokları, konumlar ve rastgele sayı üreteçlerinin durumları dahildir. Sonraki adımlarda kararlar ve rastgele çekimler ayrılabilir. Tükenen gruba canlı ekleyen bir kural yoktur.
- Önceki ağ karşılaştırması doğrulanmış `V-Web2-*-150000-155000` dosyalarını yeniden kullanır. `V-Web3S1`, `S2`, `S3` ara koşulları 151.000'e kadar bağımsız koşuldu. `V-Web3` dört değişikliği birlikte kullanır. Sürüm 9, kuralları kaydeder. Sürümler 7 ve 8 önceki davranışlarını korur.

### Sırayla eklenen kurallar

1. Olgunlaşma yaşı ve bölünme için gereken enerji zooplanktonda 9 / 22, küçük yüzücüde 18 / 27, leşçilde 14 / 22 ve ayrıştırıcıda 12 / 21 oldu. Ebeveyn ve yavru mevcut enerjiyi yarı yarıya paylaşır.
2. Beş hücre genişliğindeki çevrenin yükseklik farkı ve mevcut habitat türü sabit bir örtü haritası belirler. Örtü etkisi tabandan uzaklaştıkça azalır ve 3,5 birimde biter. Hedefi olmayan küçük canlılar yakın örtüye yönelebilir. Örtü yakalanma olasılığını düşürür. Bitkiler ve sığınaklar geçilebilir.
3. Ana canlıların küçük avı görebileceği mesafe, avın boyutu ve hareketi, ışık, derinlik, avcının karanlığa uyumu ve örtü ile sınırlanır. Küçük yüzücülerin zooplankton algısı da mesafe ve örtüye bağlıdır.
4. Küçük canlılarda temel enerji gideri gruba göre değişir. Yüzme ve algı maliyetleri korunup düşürüldü. Hedef bulamayan, enerjisi 16'nın altındaki zooplankton yerel mikrop stokundan süzerek beslenebilir. Alınan miktarın %64'ü enerji, %36'sı atık olur. Önceki ağda yalnız altı besinin yakın geçmişteki ağırlığı azalıyordu. Bu aşamada dört küçük avın da ağırlığı her adımda 0,995 ile çarpılır. Ömür boyu enerji hesabı kayıtlı öğünleri toplar.

### Kısa koşular

| 151.000. adım | Boğazlar küçük canlı | Ufuk küçük canlı | Boğazlar ana av | Ufuk ana av |
|---|---:|---:|---:|---:|
| Önceki ağ | 47 | 8 | 77 | 53 |
| Üreme | 44 | 3 | 62 | 46 |
| Üreme ve sığınak | 113 | 15 | 71 | 47 |
| Öncekiler ve algılama | 334 | 423 | 66 | 41 |
| Dördü birlikte | 620 | 664 | 61 | 44 |

Bu tabloda av sayısı ilk 1.000 adımın toplamıdır. Küçük canlı sayısı dönem sonundaki dört grubun toplamıdır. Üremeyi tek başına değiştirmek tükenmeyi engellemedi. Sığınakların da eklendiği koşulda iki denizde leşçiller tükendi. Algılamanın eklendiği kısa koşulda dört grup da kaldı. Bu sıralı karşılaştırma tek başına nedensel etki büyüklüğü veya uzun dönem kalıcılık kanıtı vermez.

### Eşit süreli avcılık karşılaştırması

Aynı denizde önceki ağ ile dört değişiklik birlikte çalışan sürümün 150.000–155.000 arası karşılaştırıldı. Ana av sayısı ortak hedefi bir kez sayar. Küçük av sayısı yalnız ana nüfusun yakaladığı küçük bireyleri kapsar. Küçük yüzücülerin yediği zooplanktonlar ayrı tutulur. Oran hesabında her adımın başındaki ana canlı sayıları toplandı.

| İlk 5.000 adım | Boğazlar önceki | Boğazlar yeni | Ufuk önceki | Ufuk yeni |
|---|---:|---:|---:|---:|
| Dört grubun birlikte yaşadığı adım | 1.050 | 5.000 | 388 | 5.000 |
| Ana nüfus ortalaması | 238,37 | 211,13 | 255,10 | 224,08 |
| Ana av | 421 | 350 | 261 | 214 |
| 100.000 canlı-adımda ana av | 35,32 | 33,15 | 20,46 | 19,10 |
| Takip / pusu / ortak hedef | 33 / 386 / 2 | 33 / 315 / 2 | 78 / 180 / 3 | 71 / 143 / 0 |
| Küçük av | 1.913 | 2.948 | 1.085 | 2.981 |
| Ana avdan enerji | %0,722 | %0,709 | %0,594 | %0,562 |
| Küçük avdan enerji | %1,040 | %2,455 | %0,801 | %3,253 |
| Küçük av yakalamış farklı birey | 738 | 980 | 378 | 824 |
| Küçük av uzmanı / ömrü tam gözlenen avcı | 68 / 588 | 25 / 746 | 49 / 223 | 29 / 625 |

Ömrün tamamını gözlemek için yumurtanın bırakılması, çıkış ve ölüm aynı dönemde kayıtlı olmalıdır. Uzman sayılan birey aynı sınıftan birden çok hedef yakalamış ve ömrü boyunca kazandığı enerjinin en az %60'ını o sınıftan almıştır. Hayatta kalan bireyler bu ölçüme dahil edilmedi. Küçük avları daha çok birey tüketirken uzman sayılanların oranı azaldı. Yeni kolda 155.000'de iki denizde de ana av uzmanı ölçütünü karşılayan birey görülmedi.

Ufuk'ta önceki sürümün dört grubu da kaybettiği 152.345. adımda yeni koşuda 573 küçük canlı vardı. Boğazlar'da 153.517. adımda aynı karşılaştırma 0 ve 458 oldu. 155.000'de iki denizde 120'şer küçük yüzücü, her birinde başlangıçtaki 48 kurucu soyun üçü kalmıştı. Boğazlar'da en geniş soy 99, Ufuk'ta 67 bireyle temsil edildi. Kurucu soy, tek ebeveynli bölünmelerin 150.000'e geri izlenmesiyle belirlenir. Aynı soydaki bireylerin özellikleri mutasyonlarla farklılaşabilir.

### 160.000. adım ve avcı soyları

Yeni kollar 155.000'deki son kayıtlarından aynı kurallarla 5.000 adım daha sürdürüldü. Eski kolda 155.000 sonrası için gözlem yok. Aşağıdaki tablo iki yeni dünyanın toplam 10.000'er adımını kapsar.

| Ölçüm | Boğazlar | Ufuk |
|---|---:|---:|
| Son ana nüfus / yumurta / en ileri nesil | 318 / 22 / 245 | 299 / 12 / 236 |
| Ana av / deneme | 731 / 6.764 | 451 / 5.680 |
| Takip / pusu / ortak hedef | 69 / 658 / 4 | 114 / 336 / 1 |
| Küçük av / yüzücülerin yediği zooplankton | 5.985 / 2.793 | 5.899 / 2.375 |
| Ana avdan enerji / küçük avdan enerji | %0,702 / %2,360 | %0,549 / %3,058 |
| Ana ava katılan / tekrar avlanan | 563 / 124 | 384 / 59 |
| Ana av uzmanı / tam ömür | 0 / 477 | 0 / 310 |
| Küçük av uzmanı / tam ömür | 48 / 1.742 | 60 / 1.415 |
| Art arda ana av / küçük av yakalayan kuşak | 7 / 13 | 4 / 13 |
| Yeni üreme yalıtımı olayı | 0 | 0 |

Boğazlar'da 100.000 canlı-adıma düşen ana av ilk ve ikinci yarıda 33,15 ve 32,99 oldu. Ufuk'ta 19,10 ve 19,37 oldu. Ufuk'ta pusu payı 143 / 214'ten 193 / 237'ye çıktı. İki haritada da bu dönemde ana avı temel besin haline getiren kalıcı bir soy gösterilemedi. Ardışık kuşak sayısı, ebeveynin yumurta bırakılmadan önce ve yavrunun çıkıştan sonra ilgili ava katıldığını gösterir. Bu davranışın genetik aktarımına yönelik bir sınama yapılmadı. Boğazlar son ölçümde `single`, Ufuk `diverged` durumunda. Hiçbirinde yeni `split` kaydı yok.

Ortak hedefler Boğazlar'da [151.818](raporlar/Gecmis.html#run=V-Web3-Straits-150000-155000&at=151818), [154.077](raporlar/Gecmis.html#run=V-Web3-Straits-150000-155000&at=154077), [155.322](raporlar/Gecmis.html#run=V-Web3-Straits-155000-160000&at=155322), [156.469](raporlar/Gecmis.html#run=V-Web3-Straits-155000-160000&at=156469) ve Ufuk'ta [159.790](raporlar/Gecmis.html#run=V-Web3-Reference-155000-160000&at=159790) adımlarında kaydedildi. Ortak hedef planlı iş birliğini kanıtlamaz.

| Küçük grup | İki denizde de son sayı | Boğazlar en düşük | Ufuk en düşük | Boğazlar kalan kurucu soy | Ufuk kalan kurucu soy |
|---|---:|---:|---:|---:|---:|
| Zooplankton | 359 | 142 | 159 | 4 / 160 | 5 / 160 |
| Küçük yüzücü | 120 | 45 | 45 | 1 / 48 | 2 / 48 |
| Küçük leşçil | 72 | 31 | 31 | 7 / 32 | 5 / 32 |
| Hareketli ayrıştırıcı | 112 | 55 | 56 | 7 / 56 | 9 / 56 |

Küçük yüzücülerin ortalama yüzme özelliği başlangıçta 0,537 iken sonda 0,901 ve 0,924 oldu. Boğazlar'da 120 bireyin tamamı kurucu -167'den, Ufuk'ta 85 birey -168 ve 35 birey -185'ten geldi. Algı, hem çevreyi fark etmeyi hem yaş sınırını etkiler. Soy sayıları tek başına genetik çeşitliliğin tümünü yansıtmaz.

Küçük leşçiller ve ayrıştırıcılar iki denizde adımların %92,4–98,4'ünde grup sınırındaydı. Bu kadar sık sınıra ulaşılması, kalıcılığın kendiliğinden oluşmuş bir dengeyi gösterdiği sonucunu zayıflatır. Her coğrafyada bir başlangıç ve her koşulda tek deneme kullanıldı. Etkiyi diğer tohumlara genellemek için bağımsız tekrar gerekir.

### Kayıt ve doğrulama

- Başlangıç komutu `python -X utf8 -m ufuk.experiment --journal history/runs/V-{deniz}-147000-150000.sqlite --at 150000 --web3 {aşama} --steps {adım} --name {kayıt}`. Deniz `Straits` veya `Reference`. İlk üç aşama için 1.000, dördüncü için 5.000 adım. İlk ve dördüncü aşama `45139b6`, ikinci ve üçüncü aşama `9d62b79` ile kaydedildi. Simülasyon kuralları aynı kodda aşama numarasıyla seçildi.
- `V-Web3-{deniz}-150000-155000` kaydından `--at 155000 --steps 5000` ile `V-Web3-{deniz}-155000-160000` başlatıldı. Kayıt kodu `f7a5890`. İkinci başlangıçta tekrar `--web3` uygulanmadı. İlk sonucun ve devam kaydının başlangıcının SHA-256 özetleri eşleşti. Birleşimde sınır adımı yalnız bir kez sayıldı.
- On yeni dosya, altı kısa deney ve dört uzun bölüm toplam 26.000 yeni adım içeriyor. Tümü `python -X utf8 -m ufuk.freeze_run {kayıt} --until {son}` ile bağımsız olarak yeniden oynatıldı. Her adım ve her tam kontrol noktası karşılaştırıldı. 160.000 kayıtları tekrar açılıp aynı SHA-256 özetiyle paketlendi.
- `python -X utf8 -m ufuk.survival --end 160000` raporu ve CSV dosyalarını üretir. `python -X utf8 -m ufuk.check_survival` sayım eşitliklerini, dönemleri, soyları ve etkileşimleri doğrular, grafikleri kaydeder. CSV dosyalarındaki dönemler örtüşebilir. Toplam ve alt dönemler birlikte toplanmamalıdır. Haritalar 1.000 adım aralıklı tam kayıtlardan, grafikler 100 adımlık örneklerden, en düşük ve en yüksek nüfuslar ise bütün adımlardan gelir.
- [Boğazlar son kayıt](raporlar/Gecmis.html#run=V-Web3-Straits-155000-160000&at=160000) · [Ufuk son kayıt](raporlar/Gecmis.html#run=V-Web3-Reference-155000-160000&at=160000) · [Grafik](history/Siginaklar.png) · [Soy haritaları](history/Soylar.png)

## Av ve savunma

19 Aralık 2026 · [Etkileşimli karşılaştırma](raporlar/Av-Savunma.html) · [Grafik](history/Av-Savunma.png) · [Ham ölçüm özeti](history/av_savunma.json) · [Av kayıtları](history/av_savunma.csv) · [Ekotipler ve gövde biçimleri](history/av_gruplari.csv) · [Küçük canlılar](history/av_soylari.csv) · [Soy ve özellik değişimi](history/av_secim.csv)

### Başlangıç ve deney düzeni

- Önceki sürüm `b2bace4`, etiket `donum/siginaklar-160000`. Yeni dal `codex/av-ve-savunma`. Önceki 2B ve 3B kayıtlar korundu.
- Her denizin kendi [Boğazlar](history/runs/V-Web3-Straits-155000-160000.sqlite) veya [Ufuk](history/runs/V-Web3-Reference-155000-160000.sqlite) kaydından 160.000. adım alındı. Boğazlar’da 318 ana canlı, 22 yumurta, 501 üretici, Ufuk’ta 299 ana canlı, 12 yumurta, 368 üretici vardı. İki denizde de 359 zooplankton, 120 küçük yüzücü, 72 küçük leşçil ve 112 ayrıştırıcı vardı. Başlangıçların içeriği, yeni kural alanları ve seçilen rastgelelik akışları dışında bütün değerleriyle doğrulandı. Tükenen gruplar yenilenmedi.
- Kol V, aynı sabit 300 × 180 × 30 coğrafyalar, 0,8 kontrast, bölgesel sinir ağı, 6 iletim turu, 3.752 üretici sınırı. Dünya tohumu 53127, besin ağı 771205, küçük canlılar 155027. Kayıt akışında üreteçlerin o andaki durumları aynen sürdürüldü. İki ek tekrarda yalnızca besin ağı ve küçük canlı akışları `160019` ve `160073` ile, sırasıyla `/web` ve `/micro` son ekleriyle yeniden başlatıldı. Karar sayıları değiştikçe rastgele sayıların tüketim sırası da değişebilir. Tekrarlar aynı kuruculara koşulludur.
- `control` eski 506 ana canlı ve yumurta sınırını ve küçük grupların 360 / 120 / 72 / 112 kotalarını korudu. `room` kolunda ana sınır 1.024 ve küçükler için ortak sınır 3.072 oldu. Her bölünme yaş ve enerji koşullarına bağlı kaldı. Ana sınır doğrudan dolmasa bile üreme için gereken enerji `118 + 145 × (dolu yer / sınır)²` ile değişiyor. İki sınır birlikte değiştiğinden etkilerini ayıramıyoruz. Ortak sınıra ulaşma sayacı küçüklerin bölünmesinden sonra ve ana avcılar beslenmeden önce ölçülür.
- `race` kolu aynı geniş sınırlar üzerine savunma ekledi. Mevcut küçük canlılara kimliklerinden türetilen aynı ilk değişkenlik verildi. Kamuflaj, ani kaçış ve sürü desteği başlangıçta 0,15–0,85 arasında dağıtıldı. Her bölünmede her özellik %14 olasılıkla mutasyona uğrayabilir. Değişim standart sapması 0,11 olan normal dağılımdan gelir ve değer 0–1 aralığında tutulur. Özellikler enerji maliyeti taşır. Görülme mesafesinde sığınak ve koku, kaçışta sabır ve takip, sürü korumasında takım yeteneği etkilidir. Aynı adımda birden çok saldırı planı tek kaçış tepkisi doğurur. Ana hedeflerde aynı gövde biçimindeki komşular saldırı olasılığını düşürebilir. Bu kurallar bir paket olarak sınandı.

### 160.000–162.000 için bulgular

Her satır üç akışın sütun bazında ortancasını gösterir. Ana av ana canlıların birbirini avlamasıdır. Küçük av ana canlıların dört küçük gruptan yaptığı yakalamadır. Sıklık, başarılı av sayısının her adım başındaki ana canlı sayılarının toplamına bölünüp 100.000 ile çarpılmasıdır. Bu ölçü farklı nüfus büyüklüklerini hesaba katar. Avın çevrede ne kadar bol olduğunu sabitlemez.

| Deniz | Koşul | Son ana nüfus | Son küçük nüfus | Ana av sıklığı | Küçük av sıklığı | Küçük avın enerji payı | Küçük av uzmanı |
|---|---|---:|---:|---:|---:|---:|---:|
| Boğazlar | Eski sınırlar | 101 | 652 | 31,90 | 287 | %2,58 | 14 |
| Boğazlar | Geniş sınırlar | 36 | 2.750 | 25,98 | 1.181 | %10,69 | 52 |
| Boğazlar | Geniş + savunma | 12 | 2.685 | 25,66 | 874 | %8,52 | 28 |
| Ufuk | Eski sınırlar | 97 | 664 | 20,93 | 296 | %4,27 | 19 |
| Ufuk | Geniş sınırlar | 36 | 2.298 | 20,03 | 899 | %9,73 | 51 |
| Ufuk | Geniş + savunma | 29 | 2.270 | 19,44 | 567 | %5,75 | 23 |

**Avcılık.** Aynı akıştaki altı karşılaştırmanın altısında küçük av sıklığı geniş sınırlarla yükseldi. Savunma eklenince altısında da düştü ve eski düzeyin üzerinde kaldı. Geniş sınır kullanan 12 koşunun tamamında son 1.000 adımın küçük av sıklığı ilk 1.000 adımı geçti. Yalnız sınırlar genişlediğinde iki dönemin ortancaları Boğazlar’da 714 → 2.310, Ufuk’ta 600 → 1.479 oldu. Bu artış tek başına kalıtsal bir avcılık stratejisi kanıtlamaz. Küçük avlar çoğaldı ve ana nüfus azaldı.

Uzman sayımı, yumurtası bu dönemde bırakılmış, yumurtadan çıkmış, ömrü tamamlanmış ve aynı sınıftan en az iki avla enerjisinin en az %60’ını edinmiş bireylerle sınırlı. Ana canlı avında bu ölçütü karşılayan birey çıkmadı. Pusu her koşuda takipten daha fazla ana av sağladı. Kontrollerde üç, geniş sınırlarda iki, savunmalı koşulda sıfır ortak av gözlendi. İki avcının hedefi paylaşması tek başına planlı iş birliği kanıtı sağlamaz. Örnekler [Boğazlar 160.190, #43530 ve #43572](raporlar/Gecmis.html#run=V-Eco-room-Straits-160073-160000-162000&at=160190) ve [Ufuk 160.181, #40048 ve #39436](raporlar/Gecmis.html#run=V-Eco-room-Reference-160073-160000-162000&at=160181).

**Besin ağı.** Altı kontrolde de dört küçük grup sürdü. Geniş sınır kullanan 12 koşunun tamamında zooplankton 160.876–161.348 arasında tükendi. Diğer üç grup son adıma ulaştı. Bu 12 ayrı koşudaki toplam 14.347 zooplankton kaybının 12.437’si küçük yüzücülerden (%86,7), 1.483’ü ana avcılardan, 348’i yaş ve 79’u açlıktan geldi. Ortak sınıra 12 koşunun yedisinde ulaşıldı. Bu nedenle bütün kayıpları ortak sınıra bağlayamayız. Ana canlı ve yumurta toplamı en fazla kontrollerde 406, geniş sınırlarda 390 oldu. Ana nüfus hiçbir koşuda tavana dayanmadı.

**Savunma ve soylar.** Altı savunmalı koşuda 62.442 tehdit, 31.604 kaçış hamlesi ve sürü etkisiyle boşa çıkan 1.076 yakalama kaydedildi. Bir hamle sağ kalmayı garanti etmez. Küçük yüzücülerin kamuflaj ortalaması Boğazlar’da 0,500’den 0,524–0,553 aralığına, Ufuk’ta 0,503’ten 0,522–0,559 aralığına yükseldi. Ufuk’ta ani kaçış ortalaması farklı akışlarda hem azaldı hem arttı. Sonuçlar altı kısa devamla sınırlı.

Boğazlar’da küçük yüzücülerin 120’si de 150.000’deki #−167 kurucusuna, Ufuk’ta 35’i #−185 ve 85’i #−168 kurucularına bağlıydı. Bu eski kurucu sayıları değişmedi. 160.000’deki bireyleri ayrı izleyince savunmalı tekrarlarda her üç akışta da temsil edilen sekiz Boğazlar ve beş Ufuk soyu bulundu. Her denizde baskın soy akıştan akışa değişti. Özellik tablosunda 160.000 ortalaması, aynı bireylerin son soy büyüklükleriyle ağırlıklandırılmış ortalaması ve son canlı ortalaması karşılaştırılır. İlk fark soyların pay değişimini, ikinci fark soy içi değişimi ölçer. Bu ayrım seçilimi rastlantıdan kesin olarak ayırmaz.

**Türleşme.** 18 koşuda 360 yeni ölçümün tamamında temas yeterliydi. En yüksek gözlenen yalıtım Boğazlar’da %29,30 ve Ufuk’ta %37,66 oldu. En yüksek beklenen yalıtım tüm koşul ve denizlerde %40,90 oldu. Her iki ölçü için %85, ayrışmış iki yeterli grup, temas ve soy devamı koşulları aynı anda hiçbir örnekte sağlanmadı. 1.200 adımlık doğrulama süreci başlamadı. Önceki kayıtta yer alan olaylar çıkarıldıktan sonra yeni türleşme sayısı sıfırdı. Ekotipler tür olarak etiketlenmedi. Bölünerek çoğalan küçük canlılarda eşleşme yalıtımı tanımlı değil. En ileri ana nesil Boğazlar’da 245’ten 245–249, Ufuk’ta 236’dan 239–241 aralığına geldi. 2.000 adım, uzun vadede türleşme olmayacağı sonucunu vermiyor.

### Yeniden üretme ve okuma

1. `python -X utf8 -m ufuk.experiment --journal history/runs/V-Web3-{deniz}-155000-160000.sqlite --at 160000 --steps 2000 --ecology {kol} --future {akış} --name {yeni_ad}` komutunda deniz `Straits` veya `Reference`, kol `control`, `room` veya `race`, akış `0`, `160019` veya `160073`. Sıfır kayıt akışını sürdürür. Eski kodla alınan ilk kontrol çiftinde `--ecology` ve `--future` kullanılmadı. Yeni kayıt için benzersiz ad gerekir.
2. Arşiv adları `V-Eco-{kol}-{deniz}-{akış}-160000-162000`. Her kayıt `python -X utf8 -m ufuk.freeze_run {ad} --until 162000` ile bağımsız olarak yeniden oynatıldı. Tüm adım satırları ve 160.000, 161.000, 162.000 kontrol noktaları karşılaştırıldı. 18 koşuda 36.000 yeni adım var. Ortak başlangıç satırları başlangıç nüfusuna dahildir, av ve doğum sayaçlarına ikinci kez girmez.
3. `python -X utf8 -m ufuk.contest_report` arşivlerden JSON, CSV ve HTML üretir. `python -X utf8 -m ufuk.check_contest` nüfus dengesini, alt dönemleri, soy katkılarını ve etkileşimli raporu denetler. CSV dosyalarındaki toplam ve iki alt dönem üst üste eklenmemelidir. Ekotip ve gövde sınıfları aynı ana nüfusun iki ayrı dağılımıdır. Karışık ortak avda her katılımcı grubun sayısı artar, toplamda tek hedef sayılır.
4. [Geçmiş](raporlar/Gecmis.html) her adımdaki sayı ve olayları gösterir. Çevrimdışı HTML yalnızca görünümde kullanılan verileri taşır. Tam olaylar, genler ve ham konumlar [SQLite arşivlerinde](history/runs/) saklıdır. Arşiv kodu ve başlangıç özeti her koşunun günlüğünde ve JSON’da yer alır. Yeni kontrol noktası şeması 10, önceki kayıtların okuyucuları korunur.

### Yedi akışla tekrar

21 Aralık 2026 · [Eşleştirilmiş karşılaştırmalar](history/av_savunma_tekrar.csv) · [Koşu başına ölçümler](history/av_savunma_tekrar.json) · [Çözümleme kodu](ufuk/contest_replicates.py)

Yukarıdaki bulgular her denizde üç akışa dayanıyordu. Aynı deneyi dört yeni akışla genişlettik. Her hücrede artık yedi koşu var. Toplam 42 koşu, 84.000 adım. 48.000 adım bu çalışmada yeni kaydedildi.

- **Başlangıç ve kollar değişmedi.** Her deniz kendi `V-Web3-{deniz}-155000-160000` kaydının 160.000. adımından başladı. Kollar `control`, `room` ve `race`, adım aralığı 160.000–162.000. Komut yukarıdaki birinci maddeyle aynı. Yalnızca akış `160101`, `160137`, `160159` veya `160187` oldu. Akış yalnızca besin ağı ve küçük canlı üreteçlerini yeniden başlatır. Ana dünya üreteci kayıttaki durumundan sürer. Bu nedenle yedi akış aynı kuruculara koşulludur. Sonuçlar bu iki başlangıcın rastlantısal yayılımını ölçer, başka başlangıçlara genellenemez.
- **Kod sürümleri.** Yeni koşuların 12'si `68a89fb`, 12'si `2ac32d1` sürümüyle açıldı. İkisi arasındaki tek fark çözümleme modülüdür. Simülasyon kodu aynı. Arşivdeki 18 koşu daha eski sürümlerle alınmıştı. Güncel kodun bu kayıtları tekrar ettiğini doğrulamak için her koldan bir arşiv koşusunu (`control-Straits-160073`, `room-Reference-160019`, `race-Straits-160019`) 160.000'den 160.999'a yeniden oynattık. 999 adımın her birinin imzası arşivle eşleşti.
- **Ölçütler değişmedi.** `ufuk.contest_replicates`, `ufuk.contest_report` içindeki okuma ve ölçüm işlevlerini aynen kullanır. Arşivdeki koşular için hesaplanan değerler [av_savunma.json](history/av_savunma.json) ile eşleşti. Kollar arasındaki farklar aynı deniz ve aynı akış içinde alındı. p değerleri tam Wilcoxon işaretli sıra testinden, iki yönlü. Yedi eşleşmede en küçük olası p 0,0156, on dörtte 0,0001.

Her satır yedi akışın ortancası.

| Deniz | Koşul | Son ana nüfus | Son küçük nüfus | Ana av sıklığı | Küçük av sıklığı | Küçük avın enerji payı | Küçük av uzmanı |
|---|---|---:|---:|---:|---:|---:|---:|
| Boğazlar | Eski sınırlar | 101 | 652 | 33,38 | 287 | %2,71 | 13 |
| Boğazlar | Geniş sınırlar | 31 | 2.835 | 27,66 | 1.198 | %11,05 | 53 |
| Boğazlar | Geniş + savunma | 14 | 2.666 | 25,66 | 868 | %8,52 | 31 |
| Ufuk | Eski sınırlar | 99 | 664 | 21,30 | 282 | %3,88 | 17 |
| Ufuk | Geniş sınırlar | 40 | 2.273 | 20,03 | 830 | %8,65 | 48 |
| Ufuk | Geniş + savunma | 18 | 2.343 | 18,24 | 542 | %5,80 | 24 |

Eşleştirilmiş farklar. Yön sütunu artan ve azalan akış sayısıdır.

| Ölçü | Değişim | Boğazlar, 7 akış | Ufuk, 7 akış | İkisi, 14 akış |
|---|---|---|---|---|
| Küçük av sıklığı | Eski → geniş | 7 artış · +911 · p 0,016 | 7 artış · +550 · p 0,016 | 14 / 0 · p 0,0001 |
| Küçük av sıklığı | Geniş → savunma | 7 azalış · −332 · p 0,016 | 7 azalış · −262 · p 0,016 | 0 / 14 · p 0,0001 |
| Küçük av sıklığı | Eski → savunma | 7 artış · +581 · p 0,016 | 7 artış · +270 · p 0,016 | 14 / 0 · p 0,0001 |
| Ana av sıklığı | Eski → geniş | 1 / 6 · −3,7 · p 0,031 | 1 / 6 · −1,3 · p 0,16 | 2 / 12 · p 0,003 |
| Son ana nüfus | Geniş → savunma | 7 azalış · −19 · p 0,016 | 1 / 6 · −25 · p 0,047 | 1 / 13 · p 0,001 |
| Son küçük nüfus | Geniş → savunma | 1 / 6 · −150 · p 0,047 | 6 / 1 · +193 · p 0,16 | 7 / 7 · p 0,86 |

**Doğrulanan bulgular.** Küçük av sıklığının geniş sınırlarla artması, savunma eklenince düşmesi ve eski düzeyin üzerinde kalması 14 eşleşmenin 14'ünde tekrarlandı. Küçük avın enerji payı aynı yönde ve yine 14'te 14 değişti. Geniş sınır kullanan 28 koşunun tamamında zooplankton 160.876–161.348 arasında tükendi. 14 kontrolün hiçbirinde tükenmedi.

**Yeni ve daha zayıf bulgular.** Savunma, geniş sınırlara göre son ana nüfusu 14 eşleşmenin 13'ünde düşürdü. Ana canlıların birbirini avlama sıklığı geniş sınırlarla 12'sinde azaldı. Ufuk'ta bu fark tek başına anlamlı değil. Savunmanın son küçük nüfusa etkisi tutarsız. Boğazlar'da azaltma, Ufuk'ta artırma eğiliminde, toplamda 7'ye 7.

**Kamuflaj.** Savunmalı 14 koşunun 13'ünde küçük yüzücülerin kamuflaj ortalaması yükseldi. Ortanca artış 0,054. Artışı iki parçaya ayırınca 160.000'deki soyların pay değişimi bileşeninin ortancası 0,049, soy içi değişim bileşeninin ortancası 0,013 çıktı. Ortancalar toplanmaz, ama ağırlığın soy paylarında olduğu açık. Değişim mutasyonu simetrik ve [0, 1] ile sınırlı. Ortalaması 0,5 civarındaki bir değerde bu sınır belirgin bir artışa yol açmaz.

Akışlar arasındaki tutarlılık tek başına seçilim kanıtı değil. Bunu görmek için küçük yüzücülerin beş özelliğinin hepsine aynı ölçüyü uyguladık. Her hücrede yön sütunu artan ve azalan koşu sayısı, sayı ortanca değişimdir.

| Özellik | Boğazlar, 7 | Ufuk, 7 | İkisi, 14 |
|---|---|---|---|
| Kamuflaj | 6 / 1 · +0,039 | 7 / 0 · +0,079 | 13 / 1 · p 0,0006 |
| Yüzme | 7 / 0 · +0,041 | 5 / 2 · +0,012 | 12 / 2 · p 0,002 |
| Kaçış | 6 / 1 · +0,039 | 5 / 2 · +0,018 | 11 / 3 · p 0,068 |
| Sürü desteği | 0 / 7 · −0,027 | 1 / 6 · −0,025 | 1 / 13 · p 0,007 |
| Algı | 0 / 7 · −0,011 | 7 / 0 · +0,014 | 7 / 7 · p 0,86 |

Algı her denizde yedi akışın yedisinde aynı yöne gitti. Ama iki denizde zıt yönlere. Yedi akış aynı 160.000 bireyleriyle başladığından aynı soyların öne geçmesi beklenir. Bu soyların bütün özellikleri birlikte taşınır. Bu yüzden bir denizdeki yedi akışın aynı yöne gitmesi, o özelliğin yararlı olduğunu göstermez.

Kamuflaj, yüzme ve kaçış iki denizde de çoğunlukla arttı, sürü desteği iki denizde de çoğunlukla azaldı. Üç savunma özelliğinin hepsi enerji maliyeti taşıdığı için bu desen yalnızca maliyetle açıklanamaz. Desen seçilimle uyumlu olabilir. Yine de her deniz tek bir kurucu topluluğu sayılır. İki bağımsız başlangıç, yön için ancak iki tekrar sağlar. Nedeni ayırmak için [kamuflajı etkisiz bırakan bir kontrol deneyi](#kamuflajın-kontrol-deneyi) yapıldı.

**Yeniden üretme.** Yeni 24 kayıt `python -X utf8 -m ufuk.freeze_run {ad} --until 162000` ile bağımsız olarak yeniden oynatıldı ve [history/runs](history/runs/) içine alındı. Adlar `V-Eco-{kol}-{deniz}-{akış}-160000-162000`. Tablolar `python -X utf8 -m ufuk.contest_replicates` ile yeniden üretilir. Etkileşimli rapor ve `ufuk.contest_report` yalnızca ilk üç akışı gösterir.

### Kamuflajın kontrol deneyi

21 Aralık 2026 · [Eşleştirilmiş sonuçlar](history/kamuflaj_kontrol.csv) · [Koşu başına ölçümler](history/kamuflaj_kontrol.json) · [Çözümleme kodu](ufuk/camouflage_control.py) · [Etki sayfası](raporlar/Etkiler.html)

Yukarıdaki yedi akışta kamuflaj 14 koşunun 13'ünde yükselmişti. Bütün akışlarda aynı bireyler aynı kamuflaj değerleriyle başladığı için bunun nedeni ayırt edilemiyordu. Bu deney iki açıklamayı ayırır.

- **Karıştırma.** 160.000'deki küçük canlıların kamuflaj değerleri aynı grubun bireyleri arasında rastgele yeniden dağıtıldı. Ortalamalar ve diğer bütün özellikler aynı kaldı. Böylece kamuflajın belirli soylarla bağı her çekilişte değişti.
- **İki kol.** `active` kolunda kamuflaj görülme mesafesini azaltır ve enerji harcatır. `neutral` kolunda ikisini de yapmaz, yalnızca kalıtılır ve mutasyona uğrar. İki kol aynı dağıtımı ve aynı rastgelelik akışlarını kullanır. Başlangıçların kol etiketi dışında aynı olduğu doğrulandı.
- **Düzen.** Başlangıç `V-Web3-{deniz}-155000-160000` kaydının 160.000. adımı, `race` kuralları, adım aralığı 160.000–162.000. Çekilişler `161003`, `161017`, `161039`, `161051`, `161077`, `161093`, `161111`. İki denizde toplam 28 koşu, 56.000 yeni adım. Hepsi `b82e4fe` sürümüyle açıldı ve `ufuk.freeze_run` ile yeniden oynatılarak doğrulandı.
- **Ana ölçü** koşulardan önce seçildi: küçük yüzücülerin kamuflaj ortalamasındaki değişim, aynı deniz ve çekilişte `active` − `neutral`.

| Ölçü, 14 çift | Etkisiz kamuflaj | Etkili kamuflaj | Artan / azalan çift | p |
|---|---:|---:|---:|---:|
| Küçük yüzücüde kamuflaj değişimi (ana ölçü) | −0,003 | +0,002 | 9 / 5 | 0,50 |
| Küçük av sıklığı | 922 | 701 | 0 / 14 | 0,0001 |
| Ortalama küçük yüzücü sayısı | 1.092 | 1.210 | 13 / 1 | 0,0002 |
| Ortalama ana nüfus | 135 | 123 | 1 / 13 | 0,003 |

**Kamuflaj işe yarıyor, ama seçildiğine dair kanıt yok.** Kamuflaj etkili olduğunda küçük canlılar 14 çiftin 14'ünde daha az avlandı. Buna karşın değeri karıştırılmış bir başlangıçtan sonra yükselmedi. Etkili kolda 8 koşuda arttı, 6 koşuda azaldı. Yedi akıştaki 13'e 1'lik artış bu yüzden büyük olasılıkla kamuflajın kendi yararından değil, zaten öne geçen soyların o değeri taşımasından geliyordu.

**Sınırlar.** Çiftler arasındaki fark −0,087 ile +0,179 arasında değişti. Bu yayılım, küçük bir seçilim etkisini gizleyebilir. 2.000 adım kısa bir süre. Daha uzun koşular farklı sonuç verebilir. Kamuflajın etkisi yalnızca ana canlıların görmesiyle ilgilidir. `race` kurallarında küçük yüzücüler zooplanktonu avlarken kamuflaj hesaba katılmaz. Ayrıştırıcı ve küçük leşçildeki farklar ikincil ölçülerdir ve çiftler arasında anlamlı değildir (p 0,058 ve 0,12).

**Yeniden üretme.** `python -X utf8 -m ufuk.experiment --journal history/runs/V-Web3-{deniz}-155000-160000.sqlite --at 160000 --steps 2000 --ecology race --camouflage {active|neutral} --future {çekiliş} --name {yeni_ad}`. Tablolar `python -X utf8 -m ufuk.camouflage_control`, etki sayfası `python -X utf8 -m ufuk.effects` ile üretilir.

### Tepe avcı ve denge kurallarının çıkarma deneyi

22 Aralık 2026 · [Etki sayfası](raporlar/Etkiler.html) · [Önceden yazılan plan](belgeler/FIKIRLER.md) · [Tepe avcı kodu](ufuk/apex.py)

Önceki denge deneyi dört kuralı sırayla ekledi. Bu yüzden bir kuralın etkisi, kendisinden önce eklenenlerden ayrılamıyordu. Bu deney her kuralı tam modelden tek başına çıkarır. Aynı deneyde beşinci kural olarak tepe avcı da denendi.

- **Düzen.** Başlangıç `V-Web3-{deniz}-155000-160000` kaydının 160.000. adımı, adım aralığı 160.000–162.000. Akışlar `162011`, `162029`, `162043`, `162061`, `162079`, `162097`, `162113`. Her akışta ve denizde altı kol: tam denge, tam denge ve tepe avcı, dört kuraldan biri çıkarılmış dört kol. Toplam 84 koşu, 168.000 yeni adım. Hepsi `1106568` sürümüyle açıldı ve `ufuk.freeze_run` ile yeniden oynatılarak doğrulandı.
- **Tepe avcı.** 12 bireyle başlar ve yalnızca küçük yüzücüleri avlar. Kamuflaj ve örtü onu da etkiler. Bölünerek çoğalır, kendi rastgelelik akışını kullanır. Kod kapalıyken eski denge kayıtları adım adım aynı sonucu verir. İlk 1.000 adımlık denemede tutunamadı. Görüş mesafesi ve temel harcama, asıl koşulardan önce ve ayrı bir akışla ayarlandı.
- **Ana ölçüler** koşulardan önce [FIKIRLER.md](belgeler/FIKIRLER.md) içine yazıldı.

| Kol, 14 çift | Ana ölçü | Kural yokken | Kural varken | Artan / azalan çift | p | Tahmin |
|---|---|---:|---:|---:|---:|---|
| Tepe avcı | Küçük yüzücü sayısı | 138 | 123 | 0 / 14 | 0,0001 | Doğrulandı |
| Yavru alanları | Zooplankton sayısı | 86 | 413 | 14 / 0 | 0,0001 | Doğrulandı |
| Besin değiştirme | Besin çeşitliliği | 3,56 | 3,54 | 10 / 4 | 0,30 | Desteklenmedi |
| Sürü ve ava katılma | Küçük av sıklığı | 203 | 193 | 3 / 11 | 0,009 | Doğrulandı |
| Üreme alanı | Gözlenen yalıtım, % | 28,7 | 28,2 | 7 / 7 | 0,71 | Desteklenmedi |

**Yavru alanları dengenin taşıyıcısı.** Bu kural çıkarılınca 14 koşunun 14'ünde zooplankton tükenmeye yaklaştı ve bir küçük grup yok oldu. Küçük yüzücü sayısı 138'den 1.046'ya çıktı. Ana canlı 227'den 150'ye, üretici 331'den 130'a düştü. Diğer üç kuralın etkisi bunun yanında küçük kaldı.

**Sürü küçük avı biraz korur.** Kural varken ana canlılar küçük canlıları daha az avladı ve canlı avdan daha az enerji aldı (14 çiftin 12'sinde). Zooplankton ve küçük yüzücü sayısı biraz düştü, 14 çiftin 13'ünde.

**Besin değiştirme ve üreme alanının 2.000 adımda ölçülebilir etkisi yok.** İki kural da çalışıyor, koşular tam modelden ayrışıyor. Yine de 12 ölçünün hiçbirinde p < 0,05 olmadı. Önceki birikimli deneyde görülen farklar 2 çiftten geliyordu, bu deneyde tekrarlanmadı.

**Tepe avcı tutundu ve küçük yüzücüleri azalttı.** 14 koşunun hepsinde 12 bireyden 23–45 bireye çıktı. Sayısı 2.000. adımda hâlâ artıyordu, yani denge sayısına ulaşmadı. Küçük yüzücü 14 çiftin 14'ünde azaldı (ortanca −%11). Ana canlıların küçük av sıklığı ve canlı avdan aldığı enerji de düştü. Tepe avcı onlarla aynı ava ortaklık ediyor. Besin çeşitliliği biraz azaldı (13 / 1). Ana canlı, üretici ve zooplanktonda anlamlı fark yok.

**Sınırlar.** 2.000 adım kısa bir süre, tepe avcı nüfusu dengelenmedi. Beş kolun beş ana ölçüsü birlikte sınandı. Bonferroni sınırı 0,01 alınırsa üç doğrulanan sonuç yine geçer. Tepe avcı sayısı yalnızca kendi kolunda ölçüldüğü için etki sayfasında sütunu yoktur. Önceki birikimli denge kayıtları değişmedi.

**Yeniden üretme.** `python -X utf8 -m ufuk.experiment --journal history/runs/V-Web3-{deniz}-155000-160000.sqlite --at 160000 --steps 2000 --balance 4 [--apex | --without {kural}] --future {akış} --name {yeni_ad}`. Etki sayfası `python -X utf8 -m ufuk.effects` ile üretilir.

### Yavru alanlarının üç parçası

25 Aralık 2026 · [Ön kayıt](belgeler/FIKIRLER.md#2-dengeyi-üç-parçaya-ayırma) · [Ölçümler](history/denge_parcalari.json) · [Kod](ufuk/nursery_parts.py)

Önceki deney yavru alanları kuralının dengeyi taşıdığını gösterdi, ama kural üç parçayı birlikte açıyordu. Bu deney parçaları tek tek çıkarır.

- **Parçalar.** Kota, dört küçük grupta kalabalıkta bölünmeyi zorlaştırır. Erken bölünme, zooplanktonun daha genç ve az enerjiyle bölünmesidir. Sığınak, zooplanktonun küçük yüzücülerden saklanması ve kaçmasıdır.
- **Düzen.** Başlangıç `V-Web3-{deniz}-155000-160000` kaydının 160.000. adımı, adım aralığı 160.000–162.000. Akışlar `162011`, `162029`, `162043`, `162061`, `162079`, `162097`, `162113`. Üç yeni kol, iki deniz, 42 koşu, 84.000 yeni adım, hepsi `7c29b52` sürümüyle. Besin, başlangıç nüfusu ve nüfus sınırı kollarda aynıdır. Tam kural ve hiçbiri kolları önceki deneyin kayıtlarıdır.
- **Doğrulama.** 42 koşu yeniden oynatılarak arşivlendi. `162011` akışının altı koşusu Python ile, 36'sı Rust çekirdeğiyle doğrulandı.

| Çıkarılan parça, 14 çift | Zooplankton oranı | %98,3 aralığı | Artan / azalan çift | p | Sonda tükenen |
|---|---:|---:|---:|---:|---:|
| Kota | 0,310 | 0,269–0,355 | 0 / 14 | 0,0001 | 14 / 14 |
| Erken bölünme | 0,986 | 0,964–0,999 | 2 / 12 | 0,0085 | 0 / 14 |
| Sığınak | 0,995 | 0,979–1,010 | 5 / 9 | 0,36 | 0 / 14 |
| Üçü birden, önceden biliniyordu | 0,219 | 0,181–0,262 | 0 / 14 | sınama dışı | 14 / 14 |

Oran, 160.001–162.000 ortalamasının aynı deniz ve akıştaki tam kurala oranıdır. Sınama sınırı 0,0167.

**Dengeyi kota taşıyor.** Kota kalkınca zooplankton 14 koşunun 14'ünde 162.000. adıma kadar tükendi. Erken bölünme ve sığınak açık olduğu hâlde bunu önleyemedi. Önceden yazılan tahmin zooplanktonun artmasıydı, tersi çıktı.

**Olası yol küçük yüzücüler.** Kotasız kolda son 1.000 adımda küçük yüzücü yaklaşık 10 katına çıktı (ortanca 140'tan 1.443'e). Ana canlı oranı 0,40, üretici oranı 0,28 oldu. Kota dört gruba birden uygulandığı için hangi grubun kotasının belirleyici olduğu bu deneyde ayrılamıyor.

**Erken bölünmenin etkisi çok küçük.** Çıkarılınca zooplankton yaklaşık %1,4 azaldı. Fark sınamayı geçti, ama dengeyi etkileyecek büyüklükte değil. **Sığınakta fark bulunmadı.** Bu, etkisinin sıfır olduğunu göstermez. İkisi de yalnız kota açıkken ölçüldü.

**Sınırlar.** 14 çift iki başlangıç durumundan gelir. Kotasız 8 koşu 3.072 canlılık ortak sınıra dayandı, yani bu kol tamamen sınırsız değildi. Adım sayısı 2.000 ile sınırlı.

**Yeniden üretme.** `python -X utf8 -m ufuk.nursery_parts --check`, `--run -j 4`, `--archive -j 4`, `--report`.

### Beyin laboratuvarı

25 Aralık 2026 · [Ön kayıt](belgeler/FIKIRLER.md#1-beyin-laboratuvarı) · [Ölçümler](history/beyin_laboratuvari.json) · [Kod](ufuk/brain_lab.py)

Soru: bir canlı, anlamı yaşamı içinde değişen bir ipucunu öğrenebilir mi? `V-Bal4-{deniz}-198000-200000` kayıtlarının 200.000. adımındaki 172 Boğazlar ve 124 Ufuk canlısının kopyaları sınandı. Dünya ilerletilmedi. Beş kol, canlı başına 10 ipucu dizisi, 14,8 milyon karar, sürüm `7c29b52`.

| Öğrenme açık − kapalı | Boğazlar | Ufuk |
|---|---:|---:|
| Mevcut düzen | 0,0000 | 0,0000 |
| Denemeli düzen, ana karşılaştırma | 0,0000 | 0,0000 |
| Hızlı düzen, katsayı 0,25 | 0,0000 | −0,0001 |

**Geçme koşulu sağlanmadı.** Fark iki denizde de en az 0,05 olmalıydı. Doğru dönüş oranı bütün kollarda 0,50 dolayında kaldı. Aynı görevde basit bir öğrenici 0,988 alıyor, yani görev öğrenilebilir. Hızlı düzen de geçmediği için ön kayda göre dünya koşusu açılmaz, önce ağların yapısı incelenir.

**Sonradan yapılan inceleme.** Ön kayıtta yoktu. [Betik](history/analiz_beyin_yollari.py) hızlı düzende bir dizinin ilk 200 kararına bakar.

| 296 canlıdan | Sayı |
|---|---:|
| Dönüşe giden, öğrenebilen bağı olan | 296 |
| Bu bağlara sol ışından yolu olan | 122 |
| Bu bağlara sağ ışından yolu olan | 5 |
| İki ışından da yolu olan | 0 |
| Bu bağları besleyen bir hücresi görevde ateşleyen | 2 |
| Herhangi bir ağırlığı 0,01'den çok değişen | 293 |

Ağırlıklar değişiyor, ama değişim dönüşe ulaşmıyor. Dönüşü besleyen hücreler bu görevde susuyor. Yalnız iki uç ışın yandığı için bu tablo, hücrelerin dünyada da sustuğunu göstermez.

**Yeniden üretme.** `python -X utf8 -m ufuk.brain_lab --run -j 4`. Var olan sonucun üzerine yazmaz.

### Beyinde yol

26 Aralık 2026 · [Ön kayıt](belgeler/FIKIRLER.md#beyinde-yol) · [Ölçümler](history/beyin_yolu.json) · [Kod](ufuk/brain_path.py)

Önceki laboratuvarda dönüşü besleyen hücreler susuyordu. Aynı 296 canlının kopyalarına, ışınlardan dönüşe giden dört ara hücre eklendi. Görev ve ölçü değişmedi. Sürüm `6b1b8e1`.

| Doğru dönüş farkı, öğrenme açık − kapalı | Boğazlar, 172 canlı | Ufuk, 124 canlı |
|---|---:|---:|
| Yol, bugünkü öğrenme hızı (0,025) | +0,011 | +0,016 |
| Yol, 10 kat hızlı öğrenme (0,25), ana karşılaştırma | +0,184 | +0,262 |
| Eski bağlar kapalı, bugünkü hız | +0,011 | +0,016 |
| Eski bağlar kapalı, 10 kat hızlı | +0,185 | +0,292 |

**Yol eklenince canlılar öğrendi.** Ana düzende 296 canlının 286'sı 0,05 eşiğini geçti. Doğru dönüş oranı Boğazlar'da 0,68, Ufuk'ta 0,76 oldu. Ön kayda göre eksik olan yapıydı.

**Bugünkü öğrenme hızı yetmiyor.** Aynı yolla fark 0,02'nin altında kaldı ve eşiği geçen canlı olmadı.

**Sınır.** Yol elle eklendi, 0,25 katsayısına da bugünkü genlerle ulaşılamaz. Evrimin bunları kurabildiği gösterilmedi.

### Kota nasıl ve kimi sınırlıyor?

26 Aralık 2026 · [Ön kayıt](belgeler/FIKIRLER.md#kota-nasıl-ve-kimi-sınırlamalı) · [Ölçümler](history/seri_kota.json) · [Kod](ufuk/series.py)

Bu bölümdeki kota, süzücü, parazit ve zehir deneylerinin ortak düzeni: başlangıç `V-Web3-{deniz}-155000-160000` kaydının 160.000. adımı, adım aralığı 160.000–162.000, yedi eski akış, iki deniz, kol başına 14 koşu. Besin, başlangıç nüfusu ve nüfus sınırı kollarda aynıdır. Karşılaştırma `V-Abl-full` kayıtlarıyladır. Kota koşuları `6b1b8e1` sürümüyle yapıldı. Her kolun `162011` akışı Python ile, kalanı Rust ile yeniden oynatılarak doğrulandı.

| Kol, 14 çift | Zooplankton oranı | %99 aralığı | Sonda tükenen | Küçük yüzücü | Ana canlı |
|---|---:|---:|---:|---:|---:|
| Yumuşak kota, üs 4 | 1,08 | 1,05–1,11 | 0 / 14 | 1,04 | 1,01 |
| Yumuşak kota, üs 2 | 1,18 | 1,11–1,22 | 0 / 14 | 1,12 | 1,01 |
| Yalnız küçük yüzücüde | 2,67 | 2,50–2,83 | 0 / 14 | 1,00 | 0,82 |
| Küçük yüzücü dışında | 0,20 | 0,17–0,25 | 14 / 14 | 7,95 | 0,61 |
| Kota yerine tepe avcı | 0,33 | 0,26–0,42 | 13 / 14 | 7,68 | 0,64 |

Beş farkın da p değeri 0,0001, sınama sınırı 0,01.

- **Keskin sınır gerekli değil.** En yumuşak eğri de hiçbir koşuda grup yitirmedi. Zooplankton daha çok dalgalandı: standart sapma / ortalama, üs 2'de ortanca 0,24, eski kotada 0,14.
- **Belirleyici olan küçük yüzücünün kotası.** O kalkınca zooplankton her koşuda tükendi, yalnız o kalınca hiçbirinde tükenmedi.
- **Tek başına küçük yüzücü kotası temiz bir çözüm değil.** O kolun 14 koşusu da 3.072 canlılık ortak sınıra dayandı. Ayrıştırıcı 4,4 katına çıktı, ana canlı azaldı.
- **Tepe avcı kotanın yerini tutmadı.** 12 bireyle başladı, sonda 12–19 birey vardı. Daha kalabalık bir başlangıç denenmedi.

### Yumuşak kota uzun sürede ve başka başlangıçlarda

26 Aralık 2026 · [Uzun koşunun ön kaydı](belgeler/FIKIRLER.md#yumuşak-kotayla-uzun-koşu), [ölçümleri](history/uzun_kota.json), [kodu](ufuk/long_run.py) · [Başka başlangıçların ön kaydı](belgeler/FIKIRLER.md#kota-başka-başlangıçlarda), [ölçümleri](history/baska_baslangiclar.json), [kodu](ufuk/other_starts.py)

**Uzun koşu.** `V-Kota-soft2` ve `V-Abl-full` kayıtları 162.000'den 168.000'e sürdürüldü. Akışlar `162011`, `162029`, `162043`, 6 çift, 12 koşu, 72.000 yeni adım, sürüm `c3e91ea`.

- **Taşıdı.** 160.000'den başlayarak 8.000 adımda hiçbir grup yitirilmedi, ortak sınıra dayanılmadı.
- **Ama bedeli var.** 165.001–168.000 arasında ana canlı 6 çiftin 6'sında azaldı, ortanca oran 0,80. Üretici oranı 0,63, zooplankton 1,14, küçük yüzücü 1,32. Bu azalma ilk 2.000 adımda görülmemişti. Altı çift az olduğu için sınama yapılmadı, nedeni ölçülmedi.

**Başka başlangıçlar.** `V-Bal4` kayıtlarının 168.000, 176.000, 184.000, 192.000 ve 200.000. adımları, iki deniz, 2.000 adım, 30 koşu, sürüm `066b9e0`.

| Kol, 10 çift | Zooplankton oranı | %97,5 aralığı | p | Sonda tükenen |
|---|---:|---:|---:|---:|
| Yumuşak kota, üs 2 | 1,21 | 1,15–1,31 | 0,002 | 0 / 10 |
| Kota küçük yüzücü dışında | 0,12 | 0,09–0,16 | 0,002 | 10 / 10 |

Kota bulguları 160.000. adıma özgü değil, 10 başlangıcın 10'unda aynı yönde çıktı. Bir denizin beş başlangıcı aynı uzun koşunun devamıdır, bu yüzden bütünüyle bağımsız sayılmaz.

### Zehirli bitki ve tat öğrenme

26 Aralık 2026 · [Ön kayıt](belgeler/FIKIRLER.md#zehirli-bitki-ve-tat-öğrenme) · [Ölçümler](history/seri_zehir.json) · [Kod](ufuk/toxin.py)

Üç bitki türünden biri zehirlidir ve taşıyıcı 400 adımda bir değişir. Öğrenen kolda hastalanan canlı o türden bir süre kaçınır. 28 koşu, ortak düzen, sürüm `c3e91ea`.

| Karşılaştırma, 14 çift | Ana canlı oranı | %97,5 aralığı | Artan / azalan | p | Boğazlar | Ufuk |
|---|---:|---:|---:|---:|---:|---:|
| Zehir / zehirsiz | 0,81 | 0,66–0,97 | 3 / 11 | 0,011 | 0,64 | 0,99 |
| Öğrenen / öğrenmeyen, ikisi de zehirli | 1,32 | 1,05–1,63 | 12 / 2 | 0,003 | 1,70 | 1,02 |

- **Zehir ana canlıları azalttı, öğrenme bunu telafi etti.** Zehirli öğünlerin ortanca payı 0,29'dan 0,18'e indi. Hiçbir grup yitirilmedi.
- **Etkinin çoğu Boğazlar'da.** Son iki sütun deniz başına yedi çiftin ortancasıdır. Ufuk'ta iki fark da çok küçük, nedeni ölçülmedi.
- **Bitkiler birikti.** Zehirli kolda üretici sayısı yaklaşık 6 katına çıktı. Öğrenen kolda bunun yaklaşık üçte ikisi kadardı.
- **Bu, beynin öğrenmesi değildir.** Tat öğrenme sinir ağından ayrı, elle yazılmış bir bellektir. Evrimleşmedi.

### Zehri beyinle öğrenmek

26 Aralık 2026 · [Ön kayıt](belgeler/FIKIRLER.md#zehri-beyinle-öğrenmek) · [Ölçümler](history/seri_beyin.json) · [Kod](ufuk/palate.py)

Her ana canlının beyninin yanına, laboratuvardaki hücreler ve öğrenme kuralıyla çalışan küçük bir devre eklendi. Devre "bu bitkiyi yer miyim?" kararını verir. Hangi türün zehirli olduğu canlıya söylenmez, canlı öğünün net enerjisini kendi beklentisiyle kıyaslar. 42 yeni koşu, ortak düzen, sürüm `abff347`. Her kolun `162011` akışı Python ile, kalanı Rust ile doğrulandı.

| Karşılaştırma, 14 çift | Ana canlı oranı | %98,3 aralığı | Artan / azalan | p | Boğazlar | Ufuk |
|---|---:|---:|---:|---:|---:|---:|
| Öğrenen / öğrenmeyen devre, ana karşılaştırma | 1,24 | 1,06–1,46 | 12 / 2 | 0,002 | 1,46 | 1,09 |
| Bugünkü hızla öğrenen / öğrenmeyen devre | 1,03 | 0,92–1,15 | 10 / 4 | 0,58 | 1,05 | 1,08 |
| Öğrenmeyen devre / yalnız zehir | 1,05 | 0,98–1,15 | 11 / 3 | 0,058 | 1,05 | 1,04 |

Sınama sınırı 0,0167. Son iki sütun deniz başına yedi çiftin ortancasıdır.

| Kol | Ortanca ana canlı | Zehirli öğün payı |
|---|---:|---:|
| Yalnız zehir | 191 | 0,289 |
| Öğrenmeyen devre | 198 | 0,298 |
| Bugünkü hızla öğrenen devre | 198 | 0,272 |
| Öğrenen devre | 249 | 0,220 |
| Elle yazılmış tat belleği | 235 | 0,182 |

- **Laboratuvardaki öğrenme dünyada da işe yaradı.** Zehirli öğün payı 14 çiftin 14'ünde düştü, ana canlı 12'sinde arttı. Hiçbir grup yitirilmedi.
- **Bugünkü öğrenme hızının nüfusa etkisi bulunmadı.** Zehirli öğün payı 14 çiftin 11'inde düştü, ama az. Bu, etkinin sıfır olduğunu göstermez.
- **Elle yazılmış bellek zehirden daha iyi kaçındı.** 14 çiftin 14'ünde zehirli öğün payı daha düşüktü. Buna karşın ana canlı sayısında öğrenen devre geride değildi: ortanca oran 1,06, 14 çiftin 9'unda fazla. Bu iki karşılaştırma için sınama yapılmadı.
- **Nüfus etkisi yine Boğazlar'da daha büyük.** Kaçınma ise iki denizde de benzer: öğrenen devrede zehirli öğün payı ikisinde de 0,22. Nüfus farkının nedeni ölçülmedi.
- **Sınırlar.** Devre elle eklendi, genlerde yoktur, yavruya geçmez ve enerji harcamaz. Hızlı düzenin katsayısı (0,25) bugünkü genlerin üst sınırının 10 katıdır. Sonuç, evrimin bunu kurabildiğini göstermez.

### Büyük süzücü ve parazit

26 Aralık 2026 · [Süzücünün ön kaydı](belgeler/FIKIRLER.md#büyük-süzücü), [ölçümleri](history/seri_suzucu.json), [kodu](ufuk/filterer.py) · [Parazitin ölçümleri](history/seri_parazit.json), [kodu](ufuk/parasite.py)

Ortak düzen, her birinde 14 koşu. Süzücü `6b1b8e1` sürümüyle, parazitin 10 koşusu 22 Aralık'ta `5010a7e`, kalan 4'ü `6b1b8e1` ile yapıldı.

- **Büyük süzücü tutundu.** 10 bireyden sonda 34–92 bireye çıktı. Zooplanktonu yaklaşık %17 azalttı (oran 0,83, aralık 0,79–0,86, 14 çiftin 14'ünde azalma, p 0,0001). Zooplankton daha çok dalgalandı, hiçbir grup yitirilmedi.
- **Parazitin ana canlı sayısına etkisi bulunmadı.** Azalma bekleniyordu. Oran 1,00, aralık 0,98–1,02, p 0,76. Taşıyıcı sayısı koşunun içinde 38–110'a kadar çıktı, sonda 4–23'e indi. Fark bulunmaması etkinin sıfır olduğunu göstermez.

**Yeniden üretme.** `python -X utf8 -m ufuk.series {kota|parazit|suzucu|zehir|beyin}`, `ufuk.long_run` ve `ufuk.other_starts`. Her biri önce `--run -j 5`, sonra `--archive -j 5`, sonra `--report` ister.

## Gözlem defteri

[3B ortak av](history/Ortak-av-161626.png) · [Oynatıcı ve av istatistikleri](history/Gozlem-161626.png) · [Bireyin sinir ağı](history/Noron-162000.png)

- **Lagün → Gözlem arşivi → Haritada izle** seçilen adımın ana canlılarını 2B veya isteğe bağlı 3B gösterir. Denge arşivinde birbirine bağlı 2.000 adımlık parçalar arasında kaydırabilir, geri gidebilir, tek tek adım atabilir ve oynatabilirsin. Oynatma kaydı okur, simülasyon motorunu çalıştırmaz. Harici ve arşiv görünümünde konumlar kayıttan gelir. Gövde temsilidir. Ardışık karelerde bakış yönü hareketten tahmin edilir.
- **Gözlem → Olaylar → Ortak av** ile bir zaman bağlantısı seç. Arşiv haritasında **Avı izle** yakalamadan önceki 24 adıma döner. Sarı avcıları, turuncu hedefi işaretler. Avlanan birey yakalama adımının sonundaki canlılar arasında bulunmaz. Örneğin Boğazlar'da 161.626. adımda #44872 ve #44198 birlikte #44208'i avladı. Aynı adımda #44629 pusu kurarak #43700'ü yakaladı. İki av arasında hedef menüsünden geçebilirsin.
- **Canlı izle → Gözlem** paneli açıkken yalnızca istenen kaydın verileri okunur. 100, 500 veya 2.000 adım seçebilirsin. Panel geçerli kayıt parçasının başlangıcında kesilir. Gerçek aralık üstte yazar. **Sabitle** veri panelini tutar, **Sona dön** yeniden izlemeye bağlanır. Canlı simülasyon etkilenmez.
- **Canlılar** adım konumlarını, kuşakları ve kayıt penceresindeki öğünleri listeler. Bireyin tam özellikleri, yumurtalar, küçük canlılar ve nöronlar seçilen adıma eşit veya daha eski en yakın tam kayıtla sınırlıdır. Denge koşularında tam kayıt aralığı 1.000 adımdır. Yalnızca o kayıtta bulunan bireylerin ağları açılır. **Kayıt** sekmesinde koşu, kaynak, ölçüm penceresi ve indirilebilir JSON bulunur.

## Denge deneyi

Önceki sürüm `6609ff9` üzerinde `donum/av-savunma-162000` etiketiyle korundu. Yeni kol `codex/denge-200000`. 2B ve 3B başlangıçlar, eski besin ağları ve önceki sınırlar seçilebilir. Denge kuralları yalnızca yeni kolda etkinleşir. Tam kayıt biçimi 11, önceki biçimler aynı okuyucu ile açılır.

### Başlangıç ve aşamalar

Her harita kendi `history/runs/V-Web3-{deniz}-155000-160000.sqlite` dosyasındaki 160.000. adımı kullanır. Boğazlar (`Straits`) 318 ana canlı, 22 yumurta ve 501 üreticiyle, Ufuk (`Reference`) 299 ana canlı, 12 yumurta ve 368 üreticiyle başlar. İkisinde de 359 zooplankton, 120 küçük yüzücü, 72 küçük leşçil ve 112 ayrıştırıcı vardır. Bireyler, duyu ve bellek durumları, kaynaklar, tohum akışları ve statik coğrafya kendi denizindeki başlangıçla eşleştirilir. Eski av ve savunma kolundaki başlangıç savunma özellikleri aynı kimliklerden yeniden elde edilir.

Harita 300 × 180 × 30 birimdir. Ana canlı ve yumurta toplamı en çok 1.024, küçük canlılar birlikte en çok 3.072, üreticiler en çok 3.752 olabilir. Dünya, besin ağı ve küçük canlı tohumları sırasıyla 53.127, 771.205 ve 155.027. Bölgesel SNN altı iletim turu kullanır. Aynı örneklem büyüklüğünü karşılaştırmak için eski `V-Eco-race-{deniz}-0-160000-162000` kaydı kullanılır. Yeniden tohumlama veya sonradan canlı ekleme yapılmaz.

1. **Yavru alanları** (`8d2575e`). Zooplankton 6 yaş adımı ve 19 enerjiyle bölünebilir. Birikmiş enerji iki yavruya pay edilir. Sığınak, kamuflaj ve kaçış küçük yüzücülere karşı da işler. Dört küçük grupta yerleşme olasılığı yoğunlukla azalır. 255, 82, 52 ve 82 değerleri yerleşme eğrisinin ölçekleridir. Ortak sınıra kadar bu değerler aşılabilir.
2. **Besin değiştirme** (`2cb0885`). Aç bir avcı son besin alımında önemli yer tutan avı plana alamazsa erişebildiği başka bir besine yönelebilir. Arama ve gerçekten yenilen farklı öğün ayrı kaydedilir.
3. **Sürü ve av** (`942b7c1`). Zooplankton ve küçük yüzücüler komşularına göre yönlerini ve aralıklarını ayarlar, dönüş enerji harcatır. Yakındaki bir yetişkin gördüğü hedefin takibine katılabilir. Davet, takibe katılma ve aynı avı paylaşma ayrı olaylardır.
4. **Üreme alanı** (`c0d5feb`). Üremeye hazır birey doğduğu habitata benzer alanlara yönelebilir. Sırtlar ve habitat farkları karşılaşmayı sınırlayabilir. Bu engeller eş reddi sayılmaz. Ayrışma ölçütleri ve eş uyumu değişmedi. Gruplar eş seçiminde etiket olarak kullanılmaz.

İlk üç aşama birikimli kurallarla yeniden 160.000'den 161.000'e kadar denenir. Dördüncü aşama 162.000'e kadar izlenir. Uzatma koşulları (`c48ac77`) ana nüfusun hiçbir adımda 25'in altına düşmemesi, sonda en az 60 olması, dört küçük grubun kalması ve her birinde ikinci 1.000 adımda doğum görülmesidir. Boğazlar'da en düşük ve son ana nüfus 76 ve 90, Ufuk'ta 102 ve 103 oldu. İkinci yarıdaki küçük canlı doğumları sırasıyla 701 / 278 / 104 / 166 ve 699 / 235 / 91 / 160. İki deniz de uzatma koşullarını sağladı. Bu kısa deneme uzun dönemli dengede kalacaklarını garanti etmez.

### 160.000–200.000 sonuçları

[Karşılaştırmayı aç](raporlar/Denge-200000.html) · [Özet](history/denge_200000_ozet.csv) · [Ekotipler ve biçimler](history/denge_200000_gruplar.csv) · [Küçük gruplar](history/denge_200000_kucuk.csv) · [Yalıtım](history/denge_200000_yalitim.csv) · [Ayrıntılı veri](history/denge_200000.json)

**İki denizde de yeni türleşme doğrulanmadı.** Her birinde 400 ölçümün 400'ünde yeterli temas ve iki grupta da devam eden soy vardı. Yetişkinler hiçbir ölçümde ayrı küme koşullarını sağlayamadı. Beklenen ve gözlenen yalıtım da %85'e ulaşmadı. İki başlangıç kaydında da önceki tarihlerden bir yalıtım olayı vardı. Yeni olay sayısına bu kayıt eklenmedi.

| 40.000 adım boyunca | Boğazlar | Ufuk |
|---|---:|---:|
| En ileri nesil, başlangıç → son | 245 → 333 | 236 → 334 |
| Ana canlı, en az / ortalama / en çok | 67 / 207,14 / 474 | 62 / 193,90 / 413 |
| Son canlı / yumurta / üretici | 172 / 1 / 115 | 124 / 2 / 167 |
| En yüksek canlı ve yumurta toplamı | 486 | 426 |
| Çıkan yavru / ölen ana canlı | 11.572 / 11.718 | 12.158 / 12.333 |
| Geçici ayrışma görülen ölçüm | 80 / 400 | 39 / 400 |
| A × B kabul / deneme | 10.060 / 16.707 | 7.946 / 11.066 |
| Gözlenen yalıtım, son ölçüm | %40,35 | %29,93 |
| Gözlenen en yüksek yalıtım | %45,35 · 199.300 | %36,05 · 160.200 |
| Takip / pusu / ortak av | 267 / 1.957 / 15 | 181 / 1.723 / 3 |
| Toplam ana av / küçük av | 2.239 / 11.561 | 1.907 / 11.293 |
| 100 bin canlı-adım başına ana / küçük av | 27,02 / 139,53 | 24,59 / 145,60 |
| Çağrı / takibe katılım | 7.161 / 3.622 | 1.499 / 510 |
| Alternatif besin planı / farklı bir öğün | 52.524 / 4.078 | 55.892 / 5.643 |

**Yalıtım.** Her 100 adımda bir ölçüm yapıldı. Test, en az altışar yetişkinli iki küme, en az 0,35 ortalama farkı ve 0,08 çekirdek farkı, en az %85 beklenen ve gözlenen yalıtım, yeterli temas ve iki grupta da en az iki kuşak soy devamı arıyor. Bunlar 1.200 adım birlikte sürmeli. Temas için son 2.000 adımda en az 20 gruplar arası deneme, 12 farklı çapraz çift ve her grubun içinde en az sekiz kabul gerekiyor. Gözlenen yalıtım, çapraz kabul oranının grup içi kabul oranına göre ne kadar düştüğüdür. İlk 19 ölçümde önceki deneyden temaslar da bulunur. Yalnızca yeni temasların yer aldığı 162.000 ve sonraki pencerelerde Ufuk'un zirvesi 164.500'de %34,09 oldu. Boğazlar'ın zirvesi aynı kaldı.

**Ana gruplar.** A ve B, ekolojik özellik temelinde izlenen iki ekotiptir. Gövde biçimi aynı nüfusun başka bir sınıflamasıdır. Ortak avda birden fazla ekotip yer alıyorsa av her katılan grupta sayılır. Toplam avda aynı hedef bir kez sayılır.

| Deniz ve ekotip | İlk → son | Doğum | Ölüm | Ana av | Av kaybı | Küçük av |
|---|---:|---:|---:|---:|---:|---:|
| Boğazlar A | 187 → 102 | 6.574 | 6.659 | 1.196 | 1.245 | 6.631 |
| Boğazlar B | 131 → 70 | 4.998 | 5.059 | 1.050 | 994 | 4.930 |
| Ufuk A | 95 → 56 | 5.493 | 5.532 | 855 | 836 | 5.847 |
| Ufuk B | 204 → 68 | 6.665 | 6.801 | 1.053 | 1.071 | 5.446 |

Boğazlar'da ok yüzgeçli / vatoz / şerit / balon dağılımı 3 / 104 / 37 / 174'ten 0 / 165 / 7 / 0'a, Ufuk'ta 6 / 220 / 13 / 60'tan 2 / 101 / 7 / 14'e değişti. Son sayımda vatoz biçimi iki denizde de baskındı. Biçimlerin yaygınlaşması tek başına türleşme kanıtı sağlamıyor.

**Avcılık.** Pusu ana avların Boğazlar'da %87,4'ünü, Ufuk'ta %90,4'ünü oluşturdu. Ardışık 10.000 adımlık dönemlerde ortak avlar Boğazlar'da 6, 6, 3, 0 ve Ufuk'ta 1, 0, 1, 1 oldu. Ortak yakalamalar yaygınlaşmadı. Ana avlardan gelen enerjinin toplam alınan enerjiye oranı %0,59 ve %0,63 idi. Deney sırasında yumurta, çıkış ve ölüm kayıtlarının tamamı görülen ana avcılardan hiçbiri hem birden fazla defa ana avdan beslenip hem enerjisinin en az %60'ını oradan sağlamadı. Küçük av için aynı ölçütü 54 ve 80 birey sağladı. Bu, birey düzeyinde bir beslenme örüntüsü. Kalıcı bir avcı türü sonucuna varmak için yeterli değil.

**Küçük canlılar.** Eski geniş sınır ve savunma koşusunda zooplankton Boğazlar'da 160.876'da, Ufuk'ta 161.001'de tükendi. 162.000'de eski ana nüfuslar 12 ve 29 iken yeni kolda 90 ve 103'tü. Denge koşusunda her adımda dört küçük grup da vardı. Ana ve küçük nüfusların ortak üst sınırlarına ulaşılmadı. Nüfuslar belirgin biçimde dalgalandı. Her haritada yalnızca bir rastgele akış kullanıldığı ve denizlerin başlangıç bireyleri farklı olduğu için denizler arasındaki farkı yalnızca harita veya tek bir kurala bağlayamayız.

| Küçük grup | Boğazlar alt / son | Ufuk alt / son | 160.000'den kalan soylar, Boğazlar / Ufuk |
|---|---:|---:|---:|
| Zooplankton | 226 / 418 | 304 / 431 | 3 / 2 |
| Küçük yüzücü | 113 / 142 | 114 / 145 | 1 / 3 |
| Küçük leşçil | 72 / 97 | 72 / 98 | 2 / 3 |
| Ayrıştırıcı | 115 / 166 | 114 / 162 | 4 / 5 |

Küçük canlılar bölünerek ürer. Kalan soy sayısı 160.000. adımdaki bireylerden kaçının kendisinin veya torunlarının 200.000'de bulunduğunu gösterir. Örneğin Boğazlar'daki 142 küçük yüzücünün tümü tek başlangıç bireyine kadar izlenebiliyor.

### Kayıtları yeniden inceleme

Her denizde 20 ana kayıt parçası, iki deniz için toplam 80.000 yeni ana adım ve ilk üç aşamanın altı denemesinde 6.000 ek adım var. Dördüncü aşamanın ön denemesi ana serinin ilk parçasıdır. Her parça bağımsız şekilde baştan hesaplandı, adımlar ve tam kayıtlar doğrulandı. Birleşimlerde bir önceki son durumun özeti yeni parçanın ilk tam kaydıyla eşleşir. Ortak adım yalnızca bir kez sayılır.

- Aşamalar `V-Bal{1,2,3}-{deniz}-160000-161000`, ana koşular `V-Bal4-{deniz}-{başlangıç}-{bitiş}` adıyla `history/runs` altında. Başlangıç dosyaları ile 200.000 son durumunun SHA-256 özetleri ve her parçanın kod sürümü JSON içindedir.
- Yeni bir kısa tekrarı ayrı adla oluşturmak için örnek komut `python -X utf8 -m ufuk.experiment --journal history/runs/V-Web3-Straits-155000-160000.sqlite --at 160000 --balance 4 --steps 2000 --name Tekrar-Bogazlar`. Denge kuralı devam parçalarında dosyadan alınır. Ana diziyi doğrulamak için `python -X utf8 -m ufuk.marathon Straits` ve `python -X utf8 -m ufuk.marathon Reference` kullanıldı.
- `python -X utf8 -m ufuk.balance_report` başlangıçları, temas kayıtlarını, demografiyi, besin akışını ve soyları denetler. 199.003. adımı ara kayıttan ve 200.000. adımı tam kayıttan geri yükler. Ardından HTML, JSON ve dört CSV üretir. `python -X utf8 -m ufuk.check_balance_report` ekran ve dönem toplamlarını sınar.
- `python -X utf8 -m ufuk.check_scope`, `python -X utf8 -m ufuk.check_scope --live` ve `python -X utf8 -m ufuk.check_playback` arşivde, geçici canlı oturumda ve harita oynatıcısında çalışır. Masaüstündeki **Denge · 200.000** raporunda deniz veya av bağlantısı haritayı açar. Çevrimdışı dosyada aynı bağlantı adım günlüğüne gider.

## Kurucu deneyleri

20 Aralık 2026. Eski sürüm `donum/denge-200000`, deney başlangıç kodu `28ca89a`. [Denge 4 Boğazlar](history/runs/V-Bal4-Straits-198000-200000.sqlite) kaydının 200.000. adımından iki ayrı başlangıç oluşturuldu. Her iki kolda yeni saat ve nesil sıfırdan başlar. Yerleşim tohumu 260211. [Yöntem, koşullar ve fizik kontrolleri](belgeler/FIZIK-VE-CEKIM.md).

**Yeni genler.** 20 yetişkin, 5 doğum, 25 ölüm ve 2 başarılı büyük av. En yüksek yeni nesil 1. Ana soy 2.955. adımda tükendi. Son canlı 5 numaraydı. 2.954. adımda 2.999 yaşında ve 273,99 enerjiliydi. [0–2.000](history/runs/V-Wild-Straits-fresh-20-near-260211-0-2000.sqlite) ve [2.000–2.955](history/runs/V-Wild-Straits-fresh-20-near-260211-2000-4000.sqlite) bağımsız olarak tekrar edildi. İkinci dosyanın adındaki 4.000 planlanan bölüm sonudur. [Kuşbakışı film](Filmler/Yeni-genler.mp4) başlangıç dahil 2.956 kare içerir.

[3B çekim](raporlar/Belgesel.html) ve [MP4](Filmler/Bogazlar.mp4) gerçek günlüklerden seçildi. İlk pusuda 4 numara 18. adımda 2 numarayı avladı. 49. adımda 7 numara 19 numarayı yaraladı. 200.000 soyunda 66908 numaralı yavru 69. adımda çıktı. 290. adımda 66359 numara 66911 numarayı avladı. Bu son iki sahne için açık kaydın kopyası 0–310 arasında bağımsız olarak doğrulandı.

**Devralınan soy.** 0–50.000 arasında 25 bölümün her biri bağımsız simülasyonla adım adım karşılaştırıldı. Başlangıçta 20 vatoz vardı. İlk kolda her biçimden 5 kurucu bulunduğu için farkı yalnızca öğrenmeye bağlayamayız. [İlk kayıt](history/runs/V-Wild-Straits-evolved-20-near-260211-0-2000.sqlite) · [Son kayıt](history/runs/V-Wild-Straits-evolved-20-near-260211-48000-50000.sqlite) · [Tüm film](Filmler/Devralinan-soy.mp4).

| Adım | Yeni genler, canlı | Devralınan, canlı | Devralınan, yumurta | Devralınan, bitki | En ileri yeni nesil | Toplam büyük av |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 20 | 20 | 0 | 115 | 0 | 0 |
| 100 | 8 | 23 | 2 | 1.349 | 1 | 0 |
| 600 | 3 | 89 | 3 | 3.752 | 4 | 3 |
| 1.000 | 3 | 289 | 21 | 3.736 | 8 | 35 |
| 2.000 | 2 | 250 | 2 | 9 | 11 | 522 |
| 2.955 | 0 | 113 | 0 | 47 | 12 | 595 |
| 10.000 | — | 163 | 9 | 583 | 32 | 1.583 |
| 20.000 | — | 92 | 3 | 1.632 | 67 | 3.908 |
| 30.000 | — | 69 | 0 | 93 | 111 | 7.002 |
| 40.000 | — | 127 | 6 | 83 | 148 | 10.375 |
| 50.000 | — | 82 | 2 | 330 | 187 | 13.302 |

İlk kol 2.955. adımda sonlandı. Çizgi veri olmayan dönemi gösterir. Son beş sütun devralınan kola aittir. Nesil değeri o ana kadar yumurtadan çıkan en ileri kuşağı gösterir. 50.000. adımda yaşayan en ileri kuşak 186’dır.

* **Nüfus ve kaynaklar.** İlk zirve 1.443. adımda 758 canlı. Canlı ve yumurta toplamı en fazla 792 oldu. 1.024 sınırına ulaşılmadı. Bitki sayısı 10 adımda sıfırdı. 2.955. adımdan sonraki en küçük topluluk 28.335. adımda 47 canlıydı. Toplam 21.344 doğum ve 21.282 ölüm kaydedildi. Son sayımda 9 ok, 50 vatoz, 20 şerit ve 3 balon vardı.
* **Avlanma.** 12.988 pusu, 281 takip ve 33 ortak av başarıya ulaştı. Ortak avlar iki katılımcılıydı. Bunları birer kez sayınca toplam 13.302 büyük av çıkar. İlk ortak av 1.305. adımda görüldü. 49.005. adımda 100436 numaralı vatoz ve 101415 numaralı şerit aynı avdan sırasıyla 28,52 ve 26,81 birim kazandı. Aynı hedefe yapılan saldırı ile besin paylaşımı doğrulanabiliyor. Planlı koordinasyon ölçülmedi.
* **Ayrışma.** Her yüz adımda yapılan 500 ölçümün 65’inde durum `diverged`, 435’inde `single` idi. Üreme yalıtımı, ayrışma ve temas ölçütlerinin birlikte 1.200 adım sürdüğü bir dönem görülmedi. Son gözlenen yalıtım göstergesi 0,198. Tek tohumlu bu deneyde türleşme doğrulanmadı.

[Çekim rehberi](belgeler/FIZIK-VE-CEKIM.md) anlatımın hangi sahnede hangi olaya dayandığını gösterir. Günlükler tam veri kaynağıdır. Filmlerdeki ara kareler ölçüm sayılmaz.

## Derine • Boğazlar belgeseli

[19 sahneyi aç](raporlar/Derine.html) · [Önemli anlar, 7 dk 53 sn](Filmler/Derine.mp4) · [Uzun çekim, 36 dk 42 sn](Filmler/Derine-uzun.mp4) · [Sahne çizelgesi](belgeler/FIZIK-VE-CEKIM.md)

Açılış, [ata kaydının](history/runs/V-Bal4-Straits-198000-200000.sqlite) son 61 adımını gösterir. 199.000. adımdan yeniden hesaplanan 1.000 adımın tamamı arşivdeki doğrulama özetleriyle eşleşti. 66359 numaralı vatozu 329. nesilde, ardından devralınan deneyin 290. adımında tekrar izliyoruz. Yeni genler kolu 2.955. adımda tükeniyor. Devralınan soy 50.000. adıma ulaşıyor.

Haritadan olay konumuna inen 3B kamera arşivdeki hareketleri izler. 10.953. adımda bırakılan 74494 numaralı yumurtayı 10.958. adımda 73484 yedi. 43.001. adımda 97946 numarayı avlayan 95835, 43.004. adımda 97730 numaranın avı oldu. Bu sahnede çevredeki sürü yarı saydamdır. Bulgular önceki kayıtların incelemesinden gelir. Yeni bir deney yapılmadı. [İlk belgesel](raporlar/Belgesel.html) ve sabit kamera filmleri korunuyor.

## İki yüz bin adım • Bir dakika

[Sesli filmi izle](Filmler/Iki-yuz-bin-adim.mp4) · [Türkçe altyazı](Filmler/Iki-yuz-bin-adim.srt) · [Anlatıcı kaydı](Filmler/Iki-yuz-bin-adim-anlatici.flac) · [Uzun çekimler](raporlar/Derine.html)

Bu film Sırtlar Denizi’nden başlayıp Boğazlar Denizi’nin 200.000. adımına ulaşan deney kolunu izliyor. Sonraki 20 kuruculu deneyler bu döneme dahil edilmedi. Arşivdeki seçili anlar hızlandırıldı. Özellikle ilk 54.000 adımın tamamı tek tek kaydedilmedi. Zaman atlamalarında arşiv örnekleri gösterilir. Birbirini izleyen adımların 3B görüntüleri arasında yumuşak geçiş vardır. Dünya boyutu, gövde modeli, sinir ağı, besin kuralları ve arazi deney boyunca farklı sürümlerde değişti. Sonuçlar yalnızca doğal seçilime bağlanamaz.

| Film | Adımlar | Kaynak ve olay |
|---|---|---|
| 00:00 | 0–18.000 | Takımada ve Nişler. 116 kurucu ve üçüncü boyuta geçen 465 canlı. |
| 00:05 | 18.000–36.400 | Okyanus, Sırtlar Denizi niş kolu. Yüzeyde ve dipte farklı beslenme. |
| 00:15 | 36.400–45.000 | Gözlenen üreme yalıtımı %88,8'den 38.100'de %84,6'ya indi. %85 ölçütü tek başına yeterli değil. 45.000'de yaklaşık %50,2. |
| 00:21 | 45.000–69.000 | Dallar A, Ufuk A ve V. 12475 numaralı vatoz. |
| 00:25 | 77.618 | 14145 ve 14316 aynı balon balığını avladı. İki besin aktarımı doğrulandı. |
| 00:31 | 78.000–151.000 | Besin ağı, 100.000'de Boğazlar haritası, ardından V-Web3. |
| 00:36 | 151.007–151.390 | 38794 numaralı vatozun üç yeni yakın çekimi. |
| 00:46 | 160.000–200.000 | V-Bal4 Boğazlar. Nüfus grafiği ve son sayım. |

[151.000 kontrol noktası](history/runs/V-Web3-Straits-150000-155000.sqlite) üzerinden 390 adım yeniden hesaplandı. Her adımın doğrulama özeti eşleşti. 219. nesilden 38794, 151.007'de çıktı. 151.132'de 37559 numaralı balon balığını takip ederek yakaladı. 151.365'teki yumurtanın ebeveynleri 38794 ve 38817 idi. 151.381'de 220. nesilden 38942 çıktı.

Nüfus grafiğinde her on adımın örneği ve tam dönüm noktaları var. 178.232'de 474, 181.157'de 67 ve 181.672'de 356 ana canlı kaydedildi. 200.000'de 172 canlı ve bir yumurta vardı. O ana kadar ulaşılmış en ileri nesil 333'tü.

Seslendirme yerel Sherpa ONNX ve [Piper Türkçe Fahrettin](https://huggingface.co/csukuangfj/vits-piper-tr_TR-fahrettin-medium) modeliyle üretildi. Eşlik ve su sesleri sayısal olarak sentezlendi. Anlatım FLAC olarak saklanıyor. Filmi yeniden hazırlamak için sırasıyla `python -m ufuk.minute --collect`, `python -m ufuk.minute` ve `python -m ufuk.minute_audio` çalıştırılabilir. Son komut kayıtlı anlatımı kullanır. Metni değiştirmek için model klasörünü `history/.work/minute/vits-piper-tr_TR-fahrettin-medium` altına yerleştirip son komuta `--synthesize` eklemek gerekir.
