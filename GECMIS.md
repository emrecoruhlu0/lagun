# Lagün · Deneyleri izleme ve tekrarlama

[Çevrimdışı geçmiş](Gecmis.html) · [Canlı geçmiş](Lagun-Gecmis.cmd) · [3B laboratuvar](Lagun-Ufuk.cmd) · [Önceki Ufuk sonuçları](UFUK.md)

## İlk bakış

1. `Gecmis.html` dosyasını güncel bir tarayıcıda aç. Kurulum gerektirmeyen bu kopyada 8 seri ve toplam 43.000 adım var. 39.000 adım arşivden yeniden hesaplandı. 4.000 adım yeni deneylerde kaydedildi. Başlangıç gözlemleri adım sayısına dahil değil.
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

Canlı 3B izleyicide **Sinir ağı** ekranındaki sarı halkalar, bir duyudan çıkışa üç tur içinde ulaşan sıfırdan farklı bağlantı yollarındaki ara nöronları gösterir. Grafikteki bütün bağlantılar görünür. Simülasyonun karar kuralı değişmedi.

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

Yeniden hesaplanan her 3.000 adımlık bölümde başlangıç dahil 31 eski gözlemle karşılaştırma yapıldı. Her bölümün sonundaki tam dosya, özgün sıkıştırılmış kayda bayt bayt eşit çıktı. Aradaki her adımın özgün ölçümü mevcut değildi. Yeni dört deneyin her adımında günlük değerleri, konumlar ve imzalar yeniden oynatılan dünyayla karşılaştırıldı. Son tam dosyalar eşleşti.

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

## Sonraki kararlılık deneyi

İlk olarak 506 ve 1.024 sınırlarını farklı başlangıçlarla daha uzun süre izlemek, üst sınır ile üreme eşiğinin etkisini ayrı koşularda ayırmak gerekiyor. Besin dipleri, toparlanma süresi, ölüm oranı ve gruplar arası üreme birlikte izlenecek. Sinir ağı için ikinci karşılaştırma aynı girdilerde daha fazla iletim turunun sonuçları olacak. Bu iki konu ölçülmeden mevcut davranış kuralları değiştirilmedi.
