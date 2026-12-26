# Lagün · Boğazlar’da iki başlangıç

[3B belgeseli aç](../raporlar/Belgesel.html) · [Yakın çekimleri izle](../Filmler/Bogazlar.mp4) · [Yeni genler, tüm adımlar](../Filmler/Yeni-genler.mp4) · [Devralınan soy, tüm adımlar](../Filmler/Devralinan-soy.mp4) · [Deney geçmişi](../raporlar/Gecmis.html)

## Derine

[Bölüm seçici](../raporlar/Derine.html) · [Uzun çekim](../Filmler/Derine-uzun.mp4) · [Önemli anlar](../Filmler/Derine.mp4)

**Filmlerin yeri.** `Derine-uzun.mp4`, `Derine.mp4` ve `Devralinan-soy.mp4` 24 Aralık 2026’da Dell’e taşındı. Lagün’den (`Lagun-Masaustu.cmd`) açıldıklarında Dell’den oynarlar. Bu sayfadaki doğrudan bağlantıları çalışmaz. [Ayrıntılar](../Filmler/VERI_NEREDE.md).

Uzun çekimde harita 30 adım/saniye hızında ilerler. İşaretli konuma yaklaşırken kamera eğilir ve olayın öncesi, temas anı ve sonrası yavaşlatılır. Çıkışta kamera aynı haritanın olay sonundaki görüntüsüne yükselir. Ardından ilk yeni adım gelir. 19 yakın çekimin her biri 21–28 saniye sürer. İki filmi de 1080p ve 30 kare/saniye olarak hazırladık. Bölüm seçicide bir yakın çekimi izlerken kurguyu değiştirirsen o sahnedeki süren korunur. Genel plandan önemli anlara geçersen sıradaki sahne açılır.

İlk bölümde 199.940–200.000 arasındaki 61 adımı izliyoruz. Bu bölüm için 199.000 kontrol kaydından 1.000 adımı yeniden hesaplayıp her birini eski günlüğün özetiyle karşılaştırdık. Oksijen, yorgunluk ve yara bilgisi o dönemde ölçülmedi. Ardından iki ayrı kol başlıyor. Yeni genler 0–2.955, devralınan soy 0–50.000 arasında izlenebiliyor. Yeni sayaçlar eski dünyanın devamına eklenmez.

| Uzun çekim | Önemli anlar | Adım | Sahne |
|---|---|---:|---|
| 00:00 | 00:00 | 200.000 | 66359 numaralı vatozun eski dünyası |
| 00:26 | 00:26 | 18 | Yeni genler kolunda ilk pusu |
| 00:50 | 00:50 | 49 | Takip edenin yaralanması |
| 02:46 | 01:11 | 2.955 | Yeni genler kolunun son yüzücüsü |
| 03:12 | 01:35 | 69 | İkinci kolda ilk yavru |
| 03:40 | 01:59 | 290 | 66359 yeni deneyde |
| 04:36 | 02:23 | 1.305 | İlk ortak av |
| 05:57 | 02:51 | 2.955 | Aynı adımda 113 canlı |
| 08:17 | 03:15 | 6.510 | Balon balığının takibi |
| 11:07 | 03:39 | 10.958 | Beş adım önce bırakılmış bir yumurta yeniyor |
| 13:55 | 04:07 | 15.230 | Yaralı şeridin kaçışı |
| 16:26 | 04:31 | 19.101 | Küçük av |
| 19:14 | 04:55 | 23.500 | Deniz çayırından beslenme |
| 22:17 | 05:19 | 28.335 | 47 canlıya kadar düşen nüfus |
| 25:14 | 05:43 | 33.004 | Yüzeye yakın bir yumurta |
| 28:42 | 06:07 | 38.557 | 138. nesilden bir yavru |
| 31:31 | 06:31 | 43.004 | Bir şerit avlandıktan üç adım sonra av oluyor |
| 35:17 | 06:59 | 49.005 | İki farklı gövde biçimi ortak avda |
| 36:15 | 07:27 | 50.000 | Son sayım |

Süreler sahnenin başına doğru tam saniyeye yuvarlandı. 43.004. adımdaki sahnede öndeki sürü yarı saydam çizildi. Kamera açısı, renk, saydamlık ve hareketi yumuşatan ara kareler görsel tercihlerdir. Canlıların kararları ve konumları değişmedi. Avı paylaşmak planlı iş birliğini tek başına göstermez.

### Seslendirme fikri

İki film de sessizdir. İleride Türkçe anlatıcı haritadayken bağlamı kurabilir. Dalışta yalnızca izleyicinin dikkatini yönlendiren bir cümle yeterli olur. Teması sessiz bırakıp gerçekleşen olayı sonrasında söylemek sürprizi korur. Tahminleri, kayıtla bilinen sonuçlardan ayırırız. Aynı anlatım iki kurguda da sahnenin başlangıcına göre zamanlanabilir.

43.004. adım için örnek metin

> Turuncu şeridi izleyin. Kalabalığın içinde az önce bir av yakaladı.
>
> Aradan yalnızca üç adım geçti. Bu kez av olan kendisi.

### Filmleri yeniden oluşturma

Mevcut 19 bölüm `Filmler/Dalislar` altında saklanır. Önce iki sabit kamera filmi bu bilgisayarda hazır olmalıdır, `Devralinan-soy.mp4` Dell’den geri getirilir. Aşağıdaki ilk komut, orijinal çekimlerle arşivdeki 19 dalışı birleştirir. Geçici dosyalar `history/.work/dive` altındadır.

```powershell
python -X utf8 -m ufuk.montage
python -X utf8 -m ufuk.check_derine
```

Kamera görüntülerini tekrar üretmek için `python -X utf8 -m ufuk.dive` çalıştırılabilir. `--preview` yalnızca kontrol karelerini çıkarır. `python -X utf8 -m ufuk.montage --archive` yeni çekimleri arşivler ve farklı bir sahne aynı adla mevcutsa durur. İlk yeniden hesaplamada `ufuk.prologue` eski kaydı doğrular.

## İlk belgeselin çekim rehberi

[Belgeselde](../raporlar/Belgesel.html) adım numarası ve canlı kartı görüntünün üstündedir. Her sahne sekiz saniye sürer. Videodaki süreler dakika ve saniye olarak verilmiştir.

| Başlangıç | Adım | Görüntü |
|---|---:|---|
| 00:00 | 0 | Yeni genli kurucuların bırakılması |
| 00:08 | 18 | 4 numaranın pususu |
| 00:16 | 49 | 19 numaranın yaralanması |
| 00:24 | 2.955 | Son yüzücünün kaybolması |
| 00:32 | 69 | Devralınan soyda 66908 numaralı yavrunun çıkışı |
| 00:40 | 290 | 66359 numaralı vatozun avı |
| 00:48 | 1.305 | İki vatozun ortak avı |
| 00:56 | 2.955 | Diğer kolda 113 canlının kaldığı an |
| 01:04 | 28.335 | İlk kol tükendikten sonraki en düşük nüfus |
| 01:12 | 49.005 | Bir vatoz ve bir şerit aynı avı paylaşıyor |
| 01:20 | 50.000 | Son güncel toplulukta 186. nesilden bir vatoz |

Genel çekimler sessizdir. Yeni genler filmi 2.956 kare, devralınan soy filmi 50.001 kare içerir. Uzun filmin [25 ayrı bölümü](../Filmler/Bolumler) Git’te saklanır. Birleşik kopya tek dosyada izlemek için Dell’de bulunur. Yeni bir çalışma kopyasında `python -m ufuk.overhead evolved` ile simülasyon çalıştırmadan, görüntüyü yeniden kodlamadan aynı dosya oluşturulabilir. Bu bilgisayarda bölüm birleştirmesi öncesinde ve sonrasında SHA-256 aynı çıktı.

## Süre ve dosya boyutları

İki günlük 20 Aralık 2026 tarihinde Türkiye saatiyle 11.18’de açıldı. Yeni genli kol 2 dakika 21 saniyede sonlandı. 50.000. adıma ulaşan günlük 16.43’te kapandı. 5 saat 25 dakikalık duvar saati süresine bölüm geçişlerindeki doğrulama beklemeleri dahildir.

| Görüntü | Süre | Kare | Boyut |
|---|---:|---:|---:|
| Yeni genler | 1 dk 38,5 sn | 2.956 | 35,2 MB |
| 200.000 soyundan | 27 dk 46,7 sn | 50.001 | 1.053,6 MB |
| 3B belgesel | 1 dk 28 sn | 2.640 | 51,6 MB |

Boyutlar ondalık birimlerle ölçüldü. Üç MP4 toplam 1,14 GB, doğrulanmış ham günlükler 1,68 GB. İki günlük dizini, yerel birleştirilmiş video, tek tek bölümler, Git nesneleri ve üretilen görünümler birlikte yaklaşık 8,3 GB tutuyor. Bu değer, tüm diskteki boş alan değişiminden bağımsız bir dosya hesabıdır.

## Deney düzeni

Başlangıç denizi [Denge 4 Boğazlar](../history/runs/V-Bal4-Straits-198000-200000.sqlite) kaydının 200.000. adımı. Önceki sürüm `donum/denge-200000` etiketinde. Yeni fizik yalnızca 12. kayıt biçiminde etkin. Eski 2B ve 3B deneyler kendi kurallarıyla açılır.

İki kol da aynı 20 konumda 45 adımlık, 165 enerjili yetişkinlerle başlar. Sıralı yerleşim merkezden dışarı doğru açılır. Simülasyon başladıktan sonra merkezcil kuvvet uygulanmaz. Üreme eşeylidir. Yeni soy eklenmez.

* **Yeni genler** kolunda dışarıdan gen, öğrenilmiş bağlantı veya hafıza alınmaz. Her kurucunun sekiz gizli nöronu ve ayrı rastgele bağlantıları vardır.
* **Devralınan soy** kolunda 200.000. adımdan seçilen yetişkinlerin genleri, akrabalıkları ve öğrenmiş sinir devreleri korunur. Yaş, enerji, mide, besin geçmişi, vücut hareketi, yumurtalar ve üreme bekleme süreleri iki kolda eşitlenir. Deney saati ve nesil sayacı yeniden sıfırdan başlar. Kurucuların asıl nesilleri günlükte `founders.original_generations` alanında kalır.

Her iki başlangıçta 115 bitki, 823 küçük canlı, aynı mineral dağılımı, leşler ve besin ağı bulunur. Harita tohumu 53127, eşleştirme tohumu 260211, gelecek için genel rastgele sayı tohumu 260212. Besin ve küçük canlı akışları kaynak kaydın aynı durumundan kopyalandı. Ana canlı ve yumurta sınırı 1.024, hareketli küçük canlı sınırı 3.072, bitki sınırı 3.752. SNN modu `regions`, karar başına 6 iletim turu.

Yeni genli kurucular arasında her gövde biçiminden beşer tane vardı. Seçilen 20 yetişkinin tamamı vatoz biçimindeydi. Bu karşılaştırma kökenle birlikte değişen genetik, beden ve öğrenilmiş özelliklerin toplam etkisini inceler. Bunların ayrı ayrı etkisini ya da bütün yeni popülasyonların kaderini tek tohumdan çıkarmak mümkün değil. Aynı gövde biçimi, tür kanıtı sayılmaz.

## Fizik ve duyular

* Her görüş çizgisi arazi üçgenlerinin sınırlarında kontrol edilir. Yatay görüş alanı, derinlik, ışık, alacakaranlık duyarlılığı ve iki uçtaki organik yük görüşü etkiler. Bitkilerden geçilebilir. Yatayda haritanın karşı kenarına geçilir.
* Hareket komutları gövde boyutuna bağlı atalet ve su direnciyle hıza çevrilir. Yakın gövdeler yumuşak biçimde ayrılır. İki büyük canlının av teması, hareket boyunca aynı anda birbirlerine en çok yaklaştıkları noktada sınanır.
* Yüksek çaba oksijeni azaltıp yorgunluğu yükseltebilir. Düşük oksijen ve yorgunluk hızı sınırlar. Yakın saldırıda sağ kalan av yaralanabilir. Yara enerji harcatır ve koku bırakır. Sakin hareket iyileşmeyi hızlandırır.
* Ses ve koku sonraki adımda tüm dinleyicilere birlikte ulaşır. Koku akıntıyla taşınır. Yaralanma sinirsel geri bildirime girer. Mevcut motor çıkışları yönelme ve dalışı da etkiler. Hedef seçimi ve bazı refleksler kurallı kalır.
* Gün, akıntı ve üretim sırasıyla 601, 239 ve 443 adımlık dönemler izler. Coğrafya sabittir. Bunlar yapay dünyanın boyutsuz model değerleridir.

### Aynı kayıttan 32 adımlık teknik kontrol

İki haritada da 200.000. adımdaki mevcut topluluğun tamamı kullanıldı. Bu kontrol, az kuruculu deneyden ayrıdır. Dört koşunun her biri geçici bir günlükten yeniden üretildi.

| Harita ve kurallar | Son nüfus | Doğum | Büyük av | Ortalama enerji |
|---|---:|---:|---:|---:|
| Ufuk, önceki | 123 | 3 | 1 | 100,03 |
| Ufuk, yeni | 121 | 2 | 1 | 99,54 |
| Boğazlar, önceki | 167 | 4 | 3 | 109,74 |
| Boğazlar, yeni | 171 | 7 | 1 | 107,46 |

Adımın sonunda menzil dışında kalan 7 yakın geçiş ayrıca saptandı. Bu sayı başarılı av sayısı değildir. Yeni kurallar aynı anda etkin olduğu için fark tek bir değişikliğe bağlanamaz.

## Çekim ve doğrulama

Sabit kamera yukarıdan bakar. Yatay konum ve yön kayıtlı hareketten gelir. Deniz tabanının rengi derinliği, gövde rengi biçimi gösterir. Simülasyonun başlangıç karesi de dahildir. 30 kare/saniyede 30 adım izlenir. Genel çekim, küçük canlı ve bitkileri nokta, ana yüzücüleri yönlü simgelerle gösterir.

3B kamera kayıtlı konumları takip eder. Olayın öncesini ve sonrasını göstermek için kare arası hareket yumuşatılır, temas anında görüntü yavaşlar. Bilgi kartı gösterilen tam adımı okur. Turkuaz takip edilen canlı, turuncu karşılaştığı canlıdır. Kayıtlı av sonucuna yalnızca bir besin aktarımıyla eşleştiğinde av denir. Görüntüleyici başlatılmadığında 3B sahne çalışmaz.

Her adım için canlı konumları, kamera verileri, olaylar ve doğrulama özeti yazılır. Başlangıçta, her bin adımda ve bölüm sonunda eksiksiz dünya kaydı alınır. Birincil kayıtla bağımsız tekrar eşleştiğinde bölüm arşive yayımlanır. İki bölümün paylaştığı sınır karesi filmde yalnızca bir kez gösterilir. Son adım dosya adındaki hedef yerine veritabanındaki `end` değerinden okunur.

### Tekrar üretme

Deney kodunun ilk sürümü `28ca89a`. Yeni bir yerel deney için farklı bir tohum seçilebilir. Aynı tohumdaki doğrulanmış bölümler korunur.

```powershell
python -X utf8 -m unittest ufuk.test_wild ufuk.test_founders
python -X utf8 -m ufuk.test_wild
python -X utf8 -m ufuk.founders fresh --n 20 --end 50000
python -X utf8 -m ufuk.founders evolved --n 20 --end 50000
python -X utf8 -m ufuk.overhead fresh
python -X utf8 -m ufuk.overhead evolved
python -X utf8 -m ufuk.documentary
python -X utf8 -m ufuk.check_documentary
```

İlk iki koşu varsayılan Python hesabıyla başlatıldı. Sonraki deneylerde yerel C derleyicisi varsa `--fast-rays` seçeneği kullanılabilir. `python -X utf8 -m ufuk.rays` iki yolun sonuçlarını sınar. Film üretimi Chrome, Playwright, FFmpeg, FFprobe, Pillow, OpenCV ve Windows Segoe UI yazı tipini kullanır.
