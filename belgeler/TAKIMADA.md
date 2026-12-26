# Takımada · Açık denizde evrim

[26 saniyelik tur](../medya/Takimada.mp4) · [Etkileşimli kayıt](../raporlar/Takimada.html) · [Canlı deney](../baslat/Lagun-Takimada.cmd) · [Habitat verileri](../veri/Takimada.csv)

![Üç farklı deniz tabanı, son nüfuslar ve ortak ölçekteki nüfus eğrileri](../medya/Takimada-haritalar.png)

## Haritayı keşfet

**Takimada.html** tek başına güncel bir tarayıcıda çalışır. İnternet gerekmez. Boşluk tuşuyla oynatıp duraklat. İlk üç harita arasında sol üstteki menüden geçiş yaptığında adım korunur. Dördüncü seçenek **İnci Atolü · Toparlanma**, 75 numaralı koşuyu 1.900. adımda açar. Bu kayıtta 1.780–2.020 arası da adım adım izlenebilir. Zaman çizgisini sürükle veya Olaylar menüsünden bir doğuma git. İlk 120 adım, 2.980–3.100 arası ve son 120 adım tek tek kaydedildi. Diğer aralıklarda her 20 adımda bir kare var.

- Tekerlek veya + ve − ile yakınlaştır. Sürükleyerek gezin. Büyütme oranına tıklayarak bütüne dön.
- Akıntılar ile suyun akış yönünü gör. Besin ile yenebilir bitkileri ve kalıntıları göster. Deniz tabanındaki büyük yosun dalları ve mercanlar habitatı işaretler.
- Bir canlıyı veya yumurtayı seçerek ebeveynlerini ve özelliklerini incele. Renk düğmesi uyum değerini, kurucu kökenini veya eşleşme sinyalini gösterir. Batı ve doğu, kurucuların ilk konumlarına göre tanımlanır.
- Coğrafya sekmesinde bir satır seçerek o yaşam alanını haritada vurgula. Çubuklar nüfustaki payı gösterir. Birim alana düşen canlı sayısı en yüksek habitat ayrıca belirtilir.
- Canlı ve bitki sayıları o anı, doğumlar o bölgede şimdiye kadar açılmış yumurtaları gösterir. Her habitat değişimi bir geçiş sayılır. Aynı birey birden çok kez sayılabilir.

### Yoğunluk ve izler

**Yoğunluk** her 20 adımda bir alınan son 20 örneği üst üste koyar. Her 3 × 3 birimlik hücrede bulunan canlılar her ölçümde yeniden sayılır. İmleci haritada gezdirerek hücredeki toplam gözlem sayısını görebilirsin. Renk ölçeği her ölçüm penceresinin en yüksek değerine göre güncellenir. Aynı yerde uzun süre kalan bir canlı birden fazla gözlem oluşturabilir. Tek bir canlıyı seçtiğinde sarı noktalar onun örneklenen konumlarını gösterir. Daha büyük noktalar daha yenidir.

![Çatal Delta’da 5.620 ile 6.000. adımlar arasındaki yoğunluk](../medya/Takimada-yogunluk.png)

## Kendi deneyini başlat

Windows’ta dosyaları aynı klasöre çıkar. **Lagun-Takimada.cmd** ile yerel simülasyonu başlat. Python ve NumPy gerekir. Python 3.13 ve NumPy 2.2.6 ile denendi. Sunucu sadece bu bilgisayardan erişilebilir. Komut penceresinde Ctrl+C ile durur.

**Deney** menüsünde coğrafyayı seç. Harita tohumu araziyi, başlangıç tohumu kurucuların yerleşimini ve deneydeki rastlantısal olayları belirler. Kendi genomunu seçebilir veya yaşayan bir bireyin soy ekranından “Bu genomla başlat” diyebilirsin. Yeni deney 116 kurucuyla başlar. Ayarları değiştirmeden önce saklamak istediğin koşuyu kaydet. Takımada kayıt alanı `reef/saves/atlas/bookmark.json.gz` dosyasını kullanır. Yeniden kaydetmek o dosyanın yerini alır.

Akıntı gücü 0 ile 2 arasında ayarlanır. Sıfırda su canlıları sürüklemez. Habitatlar arası fark sıfırlandığında uyum hedefleri 0,5’te birleşir. Çevre etkisini sıfırlamak uyum farkından kaynaklanan enerji kaybını kaldırır. Bu ayarlar besin dağılımını korur. Hız düğmeleri güncelleme başına adım sayısını değiştirir. Hedefe ilerle ile yumurta, nesil rekoru, türleşme veya adım sayısında durabilirsin.

## Coğrafya ve hareket

Her harita 150 × 90 birim, eski 60 × 60 birimlik tek koyun 3,75 katı alana sahip. Tüm yapılar su altında kalır. Canlılar bitkilerin, resiflerin ve bacaların üzerinden geçer. Kenarları birbirine bağlanan denizde zamanlanmış yer değiştirme yoktur. Yumurtalar 16 adım boyunca yerinde kalır.

- **İnci Atolü** ortadaki lagünü çevreleyen kesintili bir resif halkası içerir.
- **Çatal Delta** kıvrılan kanallarla ayrılan geniş sığlıklara sahiptir.
- **Sırtlar Denizi** çapraz uzanan denizaltı sırtları ve derin oluklar içerir.

Taban eğimi akıntının yönünü belirler. Akıntılar 400 adımlık mevsimle güçlenip zayıflar. Mercan ve yosun alanlarında yavaşlar. Yeni bitkiler ya mevcut bitkilerin yakınında ya da aşağıdaki ağırlıklara göre seçilen bir hücrede oluşur. Yüksek ağırlık yeni tohum gelme olasılığını artırır.

| Habitat | Tohum ağırlığı | Varsayılan uyum hedefi |
|---|---:|---:|
| Derin çukur | 0,48 | 0,148 |
| Açık deniz | 0,94 | 0,332 |
| Yosun ormanı | 2,15 | 0,484 |
| Mercan resifi | 1,44 | 0,676 |
| Kum sığlığı | 0,72 | 0,788 |
| Sıcak su bacası | 0,60 | 0,892 |

Her adımda yüzme ve sürüklenmeden sonra ulaşılan hücreye göre ek enerji gideri hesaplanır. Varsayılan gider, kalıtsal uyum değeri ile yerel hedef arasındaki farkın karesinin 0,65 katıdır. Derinlik ve sıcaklık bu modelde birer çevre göstergesidir. Akıntılar basitleştirilmiş bir vektör alanıyla modellenir.

## Üç haritada dokuz koşu

Etkileşimli kayıtta **Üç haritayı karşılaştır → 9 koşunun sonuçları** seçeneğine tıkla. Her haritayı 73, 74 ve 75 numaralı başlangıçlarla sınadım. Her başlangıçta 116 kurucu üç haritada da aynı konumlardan yola çıktı. Her koşu 6.000 adım sürdü. Harita tohumu 17, akıntı gücü 1 ve kurucu enerjisi 165 olarak sabitti. Eş seçimi uyuma bağlıydı. Aktif avcılık kapalıydı.

![Her haritada üç ayrı başlangıç için nüfus eğrileri ve sonuçlar](../medya/Takimada-deneyler.png)

| Harita | 73. tohum | 74. tohum | 75. tohum | Son nüfusun ortancası | En ileri nesil |
|---|---:|---:|---:|---:|---:|
| İnci Atolü | 149 | 346 | 427 | 346 | 20 |
| Çatal Delta | 375 | 396 | 368 | 375 | 14 |
| Sırtlar Denizi | 165 | 363 | 147 | 165 | 17 |

Toplam 54.000 adımda 7.797 yavru çıktı. Bütün koşularda canlı nüfus kaldı ve hiçbirinde türleşme doğrulanmadı. Yosun ormanlarında 2.812 doğum gözlendi. Bu oran tüm doğumların %36,1’i. Üç farklı başlangıç bir haritanın her zaman daha iyi sonuç vereceğini söylemek için yetersiz.

En belirgin toparlanmayı İnci Atolü’nde 75 numaralı başlangıç gösterdi. 1.900. adımda 20 canlı varken 4.000. adımda 304, 6.000. adımda 427 canlı vardı. Koşu boyunca dışarıdan canlı eklenmedi. Bu kaydı tekrar üretirken her 100 adımdaki ölçümlerle son durumu önceki koşuyla karşılaştırdım. Bu tekrar dokuz koşuya ayrıca eklenmedi.

### Toparlanmayı soy ağacından incele

Üst menüden **İnci Atolü · Toparlanma** kaydını seç. Coğrafya sekmesindeki **20 canlının soyunu incele** düğmesine tıkla. 1.900. adımda 20 canlı ve 1 yumurta vardı. Bu canlıların 13’ü yosun ormanında bulunuyordu. 20 canlıdan 16’sının soy ağacı 6.000. adımda yaşayan en az bir canlıya kadar uzanıyor. Sekizi 427 canlının tamamının ortak atası. Bir numara seçince kayıt 1.900. adıma döner ve harita o canlıya yakınlaşır.

![1.900. adımdaki canlılar ve son nüfusta soylarından gelenlerin sayısı](../medya/Takimada-atalar.png)

Her atanın sayımında bir birey en çok bir kez yer alır. Bir bireyin birden çok ortak atası olabilir. Bu sayılar genetik katkı miktarını ölçmez. Sayıma iki andaki henüz açılmamış yumurtalar dahil edilmedi.

## İlk üç görsel kayıt

Video ve ilk üç görsel kayıt 73 numaralı başlangıcı gösterir. Diğer koşuların sonuçları karşılaştırma ekranında ve CSV dosyasında yer alır.

| Harita | Canlı | Doğum | En ileri nesil | Yosun alanı payı | Yosundaki doğum payı |
|---|---:|---:|---:|---:|---:|
| İnci Atolü | 149 | 609 | 10 | %26,5 | %38,4 |
| Çatal Delta | 375 | 1.097 | 14 | %26,0 | %33,0 |
| Sırtlar Denizi | 165 | 657 | 17 | %25,4 | %32,1 |

Her koşuda en çok yavru yosun ormanlarında çıktı. Bu bölgelerin yüksek tohum ağırlığı deney tasarımının bir parçası. Bu sayımlar tek başına kalıtsal bir habitat tercihi göstermez. Üç koşuda da türleşme ölçütleri sağlanmadı. Sıralama diğer başlangıçlarda değişti.

İlk denemede canlı ve yumurta sınırı 300, bitki sınırı 920 idi. İnci Atolü’nde 2.352. adımda ve Sırtlar Denizi’nde 3.743. adımda nüfus tükendi. Çatal Delta’da 6.000. adımda 299 canlı vardı. Son sürümde alanla orantılı sınırlar 506 ve 938 oldu. Derin çukur, açık su, yosun, mercan, kum ve baca için ilk tohum ağırlıkları sırasıyla 0,23, 0,84, 2,45, 1,44, 0,63 ve 0,43 idi. Birden fazla ayar birlikte değiştiği için sonuç farkını tek bir etkene bağlayamayız. İlk denemenin ölçümleri `reef/experiments/atlas`, son koşuların ölçümleri `reef/experiments/takimada` içinde.

![İnci Atolü’nde 6.000. adım](../medya/Takimada.png)

## Yeniden üretme

Proje klasöründe aşağıdaki komutlar çalışır. Deneyleri yeniden hesaplamak aynı isimli kayıtları günceller. Tarayıcı testi ve video için Playwright ile Chromium, video için ayrıca FFmpeg gerekir.

```powershell
python -X utf8 -m reef.viewer --atlas
python -X utf8 -m unittest discover -s reef/tests
python -X utf8 -m reef.atlas_replay --simulate-only
python -X utf8 -m reef.atlas_trials
python -X utf8 -m reef.atlas_replay --recovery
python -X utf8 -m reef.check_atlas
python -X utf8 -m reef.atlas_film
```

Takimada.csv dokuz koşunun her birinde her 100 adım için altı habitatın nüfusunu, alanını, bitkilerini, yumurtalarını, birikimli doğum ve giriş sayısını, ortalama uyum değerini içerir. Boş uyum alanı o anda bölgede hiç canlı olmadığını gösterir.
