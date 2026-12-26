# Lagün · Okyanusta evrim

[3B kayıt](../raporlar/Okyanus-3D.html) · [Kısa video](../medya/Okyanus-3D.mp4) · [Canlı deney](../baslat/Lagun-3D.cmd) · [Ölçümler](../veri/Okyanus-3D.csv) · [Grup ortalamaları](../veri/Okyanus-gruplar.csv) · [2D kayıt](../raporlar/Nisler.html) · [2D laboratuvar](../baslat/Lagun-Nisler.cmd)

**Sırtlar Denizi’nde yüzeye yakın plankton tüketenlerle dipte yosun yiyenler ayrıştı.** 36.400. adımda modelin bütün türleşme ölçütleri ilk kez 1.200 adım boyunca sağlandı. 38.100. adımda gözlenen üreme yalıtımı eşik altına indi. Eşleşme azalmış olsa da iki grup arasında gen akışı sürdü.

![36.400. adımda turuncu ve mavi gruplar](../medya/Okyanus-turlesme.png)

## Deneyi izle

**Okyanus-3D.html** yerel bir dosya olarak açılır. WebGL 2 ve DecompressionStream destekleyen bir tarayıcı yeterli. Haritayı döndürmek için sürükle, yakınlaşmak için tekerleği kullan. Shift ile sürükleyerek kamerayı kaydır. Sağdaki küp simgesi ilk açıya döner. Bir canlı seçip **Takip et** ile yüzmesini, ebeveynlerini, yaşını ve kalıtsal özelliklerini izle.

- Sırtlar Denizi ve Niş deneyi seçiliyken **Türleşme · 36.400** düğmesine bas. **Gruplar** açılır. Turuncu bireylerin ekolojik uyum değeri 0,5'in altında, mavilerin en az 0,5. Bu renkler bütün yaşları içerir. Sınıflandırma her karede kaydedilen üç ondalıklı değeri kullanır. Araştırma tablolarında tam değer kullanıldı.
- **Gruplar** kapalıyken renkler derinliği gösterir. Yüzeyde turuncu tonları, dipte mavi ve mor tonları görülür. **Besin** yeşil tanecikleri ve organik kalıntıları gösterir. Yumurtalar beyazdır. Mercan ve deniz çayırı dekorları geçişe açıktır.
- Kayıt, aktarımın ilk 80 adımını ve tamamlanan koşuların son 100 adımını tek tek içerir. Uzatma noktaları ile Sırtlar Denizi’ndeki 36.300–36.500 aralığında da kesintisiz kareler vardır. Geri kalan bölümde 100 adımda bir örnek gösterilir. Bu aralıklarda izler kesilir. Ara konumlar yalnızca art arda gelen tek adımlar arasında yumuşatılır.
- Zaman çubuğunu sürükle veya grafiğe tıkla. Boşluk oynatır ve duraklatır. Sol ve sağ oklar bir kayıt karesi ilerler veya geri gider. Aynı adımda **Kontrol** koluna geçebilirsin. Kısa koşular kendi son adımlarında durur.
- **Okyanus-3D.mp4** 18.000, 29.900 ve 36.320'de başlayan üç kesintisiz bölümü birleştirir. Her bölümde kamera aynı hareketi yapar. Balık biçimleri ve kuyruk salınımı görsel temsildir. Bireyler, konumlar, yönler ve büyüklükler simülasyondan gelir.

## Sırtlar Denizi’nde hangi özellikler ayrıştı?

36.400. adımda 503 canlı vardı. Gruplar, eski 2D deneyindeki ekolojik uyum eşiğine göre ayrıldı. Başlangıçta bütün canlılara aynı yeni kalıtsal değerler verilmişti. Derinlik stratejileri gözlem sırasında ortaya çıktı.

| Gözlem | Turuncu grup | Mavi grup |
|---|---:|---:|
| Bütün canlılar | 272 | 231 |
| Yetişkinler | 268 | 228 |
| Ortalama derinlik | 4,00 | 12,93 |
| Yüzdürme | 0,772 | 0,036 |
| Dalış gücü | 0,471 | 0,760 |
| Loş ışıkta görüş | 0,757 | 0,913 |
| Plankton öğünü | 10.994 | 1.742 |
| Tabana bağlı yosun öğünü | 672 | 8.369 |

Öğünler o anda yaşayan bireylerin yaşam boyu birikmiş bitkisel öğünleridir. İlk grupta plankton payı %94,2, ikincide taban yosunu payı %82,8. Aynı gün evresinde karşılaştırmak için 36.000. adıma bakıldığında grupların ortalama derinlik farkı niş kolunda 9,37, kontrol kolunda 0,20 birimdi.

Son 2.000 adımda gruplar arası 115 denemenin 10'u, grup içi 516 denemenin 402'si yumurtayla sonuçlandı. Gözlenen yalıtım, 1 − (10/115) / (402/516) hesabıyla %88,84 oldu. Beklenen yalıtım, akraba olmayan bütün yetişkinlerin aynı alanda karşılaşabildiği varsayımıyla hesaplandı ve %89,59 çıktı.

### Ölçüm kuralı

Her 100 adımda önceki 2D deneyin aynı ölçütleri uygulanır. Her grupta en az 6 yetişkin, iki grubun ekolojik uyum ortalamaları arasında en az 0,35 ve iç sınırları arasında en az 0,08 fark aranır. Beklenen ve gözlenen yalıtım ayrı ayrı en az %85 olmalıdır. Son 2.000 adımda en az 20 çapraz deneme, 12 farklı çapraz çift, her grupta en az 8 başarılı grup içi eşleşme ve iki grupta da en az iki temas sonrası nesil gerekir. Tümü 1.200 adım kesintisiz sürerse model türleşme kaydeder. Bir koşul bozulunca süre sıfırlanır, ilk olay saklanır.

Grupları belirleyen eşik, izleme aracının bir parçasıdır. Eş seçimi, iki bireyin uyum farkı ve kalıtsal eş tercih genişliğine bağlı sürekli bir olasılıktır. Aynı 2D sınıflandırmasını korumak, yalnızca dikey dağılıma göre oluşabilecek başka kümelerin gözden kaçabileceği anlamına gelir.

## Koşular

| Harita ve kol | Son adım | Canlı | Yumurta | En ileri nesil | 3B doğum | 3B ölüm |
|---|---:|---:|---:|---:|---:|---:|
| İnci Atolü · Niş | 30.000 | 505 | 1 | 46 | 2.742 | 2.623 |
| İnci Atolü · Kontrol | 30.000 | 407 | 4 | 44 | 2.964 | 2.926 |
| Çatal Delta · Niş | 23.784 | 0 | 0 | 42 | 515 | 964 |
| Çatal Delta · Kontrol | 30.000 | 430 | 3 | 53 | 2.475 | 2.390 |
| Çatal Delta · Niş, ek yerleşim 1 | 30.000 | 498 | 8 | 52 | 2.359 | 2.310 |
| Çatal Delta · Niş, ek yerleşim 2 | 30.000 | 505 | 1 | 54 | 2.456 | 2.400 |
| Sırtlar Denizi · Kontrol | 45.000 | 403 | 0 | 66 | 5.350 | 5.298 |
| Sırtlar Denizi · Niş | 45.000 | 501 | 5 | 91 | 5.175 | 5.139 |

Sırtlar Denizi'nde üreme yalıtımı 35.200'den itibaren diğer koşullarla birlikte eşikleri geçti. 36.400 ile 38.000 arasındaki 17 örnekte model türleşme durumu kaydetti. 38.100'de bu dönem sona erdi. 45.000. adımda 309 turuncu ve 192 mavi bireyin ortalama derinlikleri sırasıyla 5,62 ve 14,92 oldu. Gözlenen yalıtım %50,16'ya, beklenen yalıtım %77,73'e geriledi. Ekolojik ayrışma devam etti. Kalıcı, birbirinden tamamen bağımsız iki soy oluştuğu sonucuna varamayız. Kontrolde aynı adımda gözlenen yalıtım %33,89'du.

Her ana koşu kendi 18.000. adım kaydından başladı. Niş ve kontrol kolları 6.000. adımdan beri ayrı geçmişlere sahip. İkisinde de su hacmi ve fizik aynı. Niş kolunda besin tipine göre verim ve habitat tercihleri de kalıtsal. Kontrol kolunda bitki türleri aynı enerji kuralını kullanıyor. İki kol arasındaki fark tek başına 3B'ye geçişin nedensel etkisini ölçmez. Sırtlar Denizi, aday sinyalinden dolayı iki kolda da daha uzun izlendi. En ileri nesil, o ana kadar yumurtadan çıkmış en yüksek nesil numarasıdır.

Çatal Delta'nın ilk niş koşusunda canlı ve yumurta kalmadı. Sadece ilk derinlik yerleşimini değiştiren iki ek koşuda popülasyon 30.000'e ulaştı. Bu üç koşu yok oluş olasılığı için güvenilir bir tahmin vermiyor. Hiçbir koşuda dışarıdan canlı eklenmedi. Nüfus sınırı yumurtalar dahil 506 olduğundan bu sayıya yakın dengeyi kendiliğinden oluşmuş bir taşıma kapasitesi olarak yorumlamamak gerekir.
## Aktarım ve yeni fizik

Altı kayıttaki 2.365 canlı ile 16 yumurtanın konumları, hızları, yaşları, enerjileri, hafızaları, sinir ağları, genleri, akrabalıkları, açılma zamanları ve soy arşivleri korundu. İki rastgele sayı üretecinin durumu da aktarıldı. 2D hareket izleri üçüncü boyutta gözlem olmadığı için yeniden başlatıldı. 2D dosyaları salt okunur girdi olarak kullanılır.

- Alan 150 × 90 × 30 simülasyon birimi. Pozitif derinlik aşağıya doğru artar. Yatay eksenlerde dünyanın karşı kenarına geçilir. Yüzey ve değişken deniz tabanı arasında kalınır. Birimler fiziksel metreye kalibre edilmedi.
- Taban, aynı haritanın yumuşatılmış yükselti alanından 7–30 birim derinlikte oluşturuldu. Aktarımda her bireye ve yumurtaya yüzeyden ve tabandan en az 1 birim uzakta bir başlangıç derinliği verildi. Harita, önceki tohum ve birey kimliğinden türetilen ayrı bir üreteç aynı konumu tekrar üretir. Eski 2D konumları değişmez.
- Yüzdürme, dalış, loş ışıkta görüş, sıcaklık tercihi, günlük dikey göç ve basınç tercihi herkeste 0,5'ten başlar. Yeni yumurtada her değer iki ebeveynin birinden alınır. Çocuğun kendi mutasyon olasılığı ile değişebilir. Ağın eski yatay kararları korunur. Dikey yönelme, algılanan yem ve evrimleşen altı özelliğin etkisini kullanan bir denetleyiciden gelir.
- Gün döngüsü 600 adım. Işık derinlikle azalır. Sıcaklık, basınç ve dikey hareket enerji maliyetini değiştirir. Termal bacalarda yukarı yönlü akış vardır. Bitkiler geçişi engellemez. Askıdaki besin yüzeye, bağlı yosun tabana yakındır. Sürü, besin arama, ses ve eş bulma mesafelerinde derinlik hesaba katılır. Beslenme, bir adımda izlenen doğru parçasına uzaklıkla sınanır. Yeme yarıçapı büyüklüğe göre en çok 1,55 birim, eşleşme yarıçapı 10 birimdir. Altı kaynak deneyde avlanma kapalıydı, bu ayar korundu.
- Hareketli su ve ortam değerleri sadeleştirilmiş bir oyuncak modeldir. Tabanın arkasında kalan hedefler için görüş engeli hesaplanmaz. Besin ve canlıların konumları hacimseldir, gövdeler birbirini fiziksel olarak itmez. Dekoratif bitkiler, yüzey çizgileri ve kesit kenarları çarpışma oluşturmaz.

## Canlı deneye devam et

**Lagun-3D.cmd** dosyasını çalıştır. Python, NumPy ve SciPy gerekir. Python 3.13, NumPy 2.2.6 ve SciPy 1.16.3 ile sınandı. 3B çizim için Three.js r160 ve lisansı pakette. Sunucu yalnızca bu bilgisayarda çalışır. Komut penceresinde Ctrl+C ile durdurabilirsin.

1. Haritayı ve deney kolunu seç. Başlangıç için 18.000, ara kayıtlardan biri veya son kayıt seçilip **Yükle** düğmesine basılabilir. Sırtlar Denizi'nin niş kolunda 36.400 kaydı da var. 36.000'den yapılan tekrarda üç kontrol karesinin bütün bireyleri, yumurtaları, kaynakları ve ölçümleri ilk çalıştırmayla eşleşti. Çatal Delta'da niş kolundaki iki ek yerleşimin son durumları seçilebilir.
2. **Oynat** veya **+100 adım** ile ilerle. Canlı modda hız seçimi, her istekte hesaplanan adım sayısını belirler. 25× seçeneğinde çizimler seyrekleşir. Hesaplanan fizik adımları atlanmaz.
3. Haritayı veya kolu değiştirmeden önce **Kaydet** düğmesine bas. Her kayıt pelagic/saves içinde ayrı bir dosyaya yazılır ve yükleme listesine eklenir. Hazır denemeler korunur. Canlı grafik oturumdaki son 650 kareyi gösterir, yalıtım ölçümleri kayıtla taşınır.

## Yeniden üretim

Komutları Simu klasöründe çalıştır. İlk üç komut, paketle gelen deney çıktılarını aynı konumlara tekrar üretir. Kişisel kayıtlar ayrı dizindedir. Sırtlar Denizi'ndeki ilk eşiği 36.000'den yeniden hesaplayan dördüncü komut 36.300, 36.400 ve 36.500 anlarındaki bireyleri, yumurtaları, kaynakları ve ölçümleri ilk çalıştırmayla karşılaştırır.

```powershell
python -X utf8 -m pelagic.experiment --workers 6
python -X utf8 -m pelagic.replicate
python -X utf8 -m pelagic.ridge
python -X utf8 -m pelagic.highlight
python -X utf8 -m pelagic.report
python -X utf8 -m pelagic.viewer --build
python -X utf8 -m unittest pelagic.test_volume
```

Canlı motor küresel rastgele sayı durumlarını kullandığı için her paralel koşu farklı işlemde çalışır. 2D ve 3B kayıt biçimleri ayrı tutulur. Ölçüm tablosunda her 100. adım ile erken tükenen koşunun son adımı bulunur. Üreme yalıtımı iki grupta da yeterli veri olmadığında boş bırakılır. Gruplar tablosunda kontrol kollarının besin ayrımı alanları boştur. Ek yerleşimler sadece son durum için grup tablosuna girer.
