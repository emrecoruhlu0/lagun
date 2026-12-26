# Nişler · Takımada’da 18.000 adım

[Yan yana izle](../raporlar/Nisler.html) · [Canlı deney](../baslat/Lagun-Nisler.cmd) · [Araştırma ve doğa örnekleri](DOGADAN-NISLER.md) · [726 ölçüm](../veri/Nisler.csv)

**Beslenme stratejileri farklılaştı. Üç haritadaki altı koşunun hiçbirinde kalıcı üreme yalıtımı doğrulanmadı.** İnci Atolü ve Sırtlar Denizi’nde iki besinli kolda yalıtım daha yüksekti. Çatal Delta’da tersini gördük. Ortak başlangıç başına yalnızca bir koşu çifti var. Bu sonuçlar hangi haritada türleşmenin daha olası olduğunu kesinleştirmiyor.

## Deneyleri incele

**Nisler.html** dosyasını güncel bir tarayıcıda aç. İki koşu son karede açılıyor. Oynat düğmesi 6.000. adımdan başlatır. Harita değiştirirken aynı adım korunur. Alttaki grafikten nüfus, en ileri nesil, uyum farkı veya yalıtım seçilebilir. Grafiğe tıklayınca iki görüntü birlikte o zamana atlar. Her kare 100 adım arayla kaydedildi. Aradaki hareketler çizilmiyor.

**Lagun-Nisler.cmd** ile canlı laboratuvar açılır. Python ve NumPy gerekli. Python 3.13 ve NumPy 2.2.6 ile denendi. Sunucu yalnızca bu bilgisayarda çalışır. Kapatmak için komut penceresinde Ctrl+C kullan.

1. Deney menüsünde **Hazır deneyden devam et** listesinden harita, koşul ve adım seç. 6.000. ve 18.000. adımlar için toplam 12 kayıt var. Aç düğmesiyle dünyayı canlı olarak yükle.
2. İki besinli dünyada **Strateji** sekmesine geç. Bir özelliğe tıklayarak canlıları o özelliğin değerine göre renklendir. Besin işleme grafiğinde her nokta en az 10 bitkisel öğün tüketmiş bir yetişkini temsil ediyor.
3. Bir bireye tıkla. Soy ağacında **Beslenme ve habitat** bölümünü aç. İstersen genomu indir veya aynı genomla yeni kurucular oluştur. Yeni kurucuların konuma bağlı gelişim ipucu yeni haritadan gelir.
4. Yeni bir koşuda **Besin ve yaşam alanı tercihleri** kutusunu işaretle. Kurucu özelliklerinde dört değeri 0 ile 1 arasında düzenleyebilirsin. Eş seçimine gelişim etkisini katmak için **Gelişim ortamına göre** seçeneği var.
5. Hazır bir deneyden kaldığın yerden ilerlemek için ana ekranda oynat veya **Hedefe ilerle** düğmesini kullan. Deney menüsündeki **Yeni deney başlat** ve başa sarma düğmesi kuruculara döner. Kendi kaydın `reef/saves/niches/bookmark.json.gz` dosyasına yazılır. Hazır kayıtların üzerine yazılmaz.

![Sırtlar Denizi’nin 18.000. adımında gözlenen beslenme dağılımı](../medya/Nisler-canli.png)

## Aynı geçmişten iki farklı gelecek

Her haritada daha önce kaydedilmiş 73 numaralı başlangıcı 116 kurucuyla yeniden çalıştırdım. 6.000. adımdaki genel ve bölgesel ölçümleri önceki kayıtla karşılaştırdım. Harita tohumu 17. 6.000. adımda canlıların ve yumurtaların durumunu, aile geçmişini, besinleri ve rastgele sayı üreteçlerini kopyaladım. Ardından iki kolda 12.000’er adım hesapladım. Üç ortak geçmiş ve altı devam koşusu toplam 90.000 simülasyon adımı ediyor.

- **Kontrol** tek tip bitkisel besinle eski kuralları sürdürdü.
- **İki besin** kolunda besin tipleri, işleme verimi, habitat takibi, seçicilik ve gelişim ipucunun harekete etkisi birlikte devreye girdi. Farkı bu mekanizmalardan birine tek başına bağlayamayız.

İki kolda da eş seçimi kalıtsal uyum değerine bağlı, avcılık kapalı, karşılaşma yarıçapı 10 birim. Başlangıçtaki yavrular ve soy geçmişi korundu. Gelişime bağlı alternatif eş seçimi bu altı uzun koşuda kullanılmadı. Dört yeni özellik rastgele seçim ve mutasyon sırasında ek çekilişler yaptığı için aynı başlangıçtan sonra iki koldaki rastgele olaylar eşzamanlı kalmıyor.

## Sonuçlar

| Harita ve koşul | Canlı | En ileri nesil | Doğum | Uyum farkı | Beklenen yalıtım | Gözlenen yalıtım |
|---|---:|---:|---:|---:|---:|---:|
| İnci Atolü · kontrol | 369 | 29 | 3.478 | 0,127 | %29,8 | %28,8 |
| İnci Atolü · iki besin | 386 | 27 | 3.776 | 0,177 | %40,3 | %47,1 |
| Çatal Delta · kontrol | 345 | 29 | 3.453 | 0,130 | %29,3 | %32,5 |
| Çatal Delta · iki besin | 449 | 30 | 3.933 | 0,144 | %31,7 | %20,7 |
| Sırtlar Denizi · kontrol | 351 | 33 | 3.318 | 0,139 | %33,6 | %30,2 |
| Sırtlar Denizi · iki besin | 465 | 32 | 3.507 | 0,150 | %38,6 | %47,3 |

Doğum sayıları ilk 6.000 adımlık ortak geçmişi içerir. En ileri nesil, o ana kadar yumurtadan çıkan yavrular arasındaki en büyük soy derinliğidir. Yavru nesli iki ebeveynden ileri olanın nesline bir eklenerek hesaplanır. 6.000. adımda bu değerler İnci Atolü için 10, Çatal Delta için 14, Sırtlar Denizi için 17 idi.

**Sınır etkisi.** Canlı ve yumurta toplamı 506’ya ulaştığında yeni eşleşmeler geçici olarak duruyor. İki besinli kolda bu sınır Çatal Delta’da 80, Sırtlar Denizi’nde 792 adım boyunca devreye girdi. Diğer dört koşuda sınır devreye girmedi. Özellikle Sırtlar Denizi’nin nüfus ve doğum sayılarını karşılaştırırken bu sınır dikkate alınmalı.

## Beslenmede ne değişti?

Plankton veya yosun öğünlerinin en az %75’i tek tipse o besin baskın sayılır. En az 45 adımlık ve iki kaynaktan toplam en az 10 öğünü kaydedilmiş yetişkinler sayıldı. Et ve leş bu ölçüme katılmadı. Bunlar son karede yaşayan bireylerin, iki kaynak devreye girdiğinden beri biriken kendi tüketim kayıtlarıdır.

| İki besinli koşu | Plankton ağırlıklı | Karışık | Yosun ağırlıklı | Kayıtlı / yetişkin | İşleme değeri ile yosun payı arasındaki r |
|---|---:|---:|---:|---:|---:|
| İnci Atolü | 37 | 221 | 45 | 303 / 380 | 0,509 |
| Çatal Delta | 51 | 291 | 28 | 370 / 440 | 0,424 |
| Sırtlar Denizi | 20 | 330 | 39 | 389 / 461 | 0,240 |

1.062 değerlendirilebilir yetişkinin 842’si karışık beslendi. 108’inde plankton, 112’sinde yosun baskındı. Kalıtsal değerle tüketilen yosun payı arasındaki Pearson korelasyonu her üç koşuda da pozitifti. Beslenme avantajı zaten kurallarda tanımlı. Yaş, akrabalık ve kaynakların nerede bulunduğu da sonuçları etkileyebilir.

| Yetişkin ortalamaları | Besin işleme | Habitat takibi | Gelişim etkisi | Seçicilik |
|---|---:|---:|---:|---:|
| 6.000. adımda tüm koşular | 0,500 | 0,400 | 0,250 | 0,400 |
| İnci Atolü | 0,665 | 0,293 | 0,247 | 0,390 |
| Çatal Delta | 0,494 | 0,311 | 0,279 | 0,382 |
| Sırtlar Denizi | 0,516 | 0,312 | 0,318 | 0,431 |

Besin işleme değerinin yetişkinler arasındaki standart sapması başlangıçta sıfırdı. Son ölçümde sırasıyla 0,238, 0,209 ve 0,131 oldu. Değişkenlik artışı birden fazla kalıcı tür oluştuğunu göstermez.

## Türleşme kararını nasıl kontrol ettim?

Eşleşme davranışının kalıtsal uyum değerine göre değiştiği modelde 0,5 sınırı gözlem gruplarını tanımlar. Çiftleşme hesabında keskin sınır bulunmaz. Her 100 adımda aşağıdaki beş koşul ölçülür. Birlikte en az 1.200 adım korunmaları gerekir.

1. İki grupta en az altışar yetişkin, ortalama farkı en az 0,35 ve grupların iç yüzdelik sınırları arasındaki boşluk en az 0,08.
2. Akrabalık filtresinden geçen yetişkinler aynı alanda karşılaşsaydı beklenen yalıtım en az %85.
3. Son 2.000 adımda en az 20 çapraz girişim, 12 farklı çapraz çift ve her grubun kendi içinde en az sekiz kabul.
4. Gerçek karşılaşmalarda gözlenen yalıtım en az %85. Grup dışı kabul oranının grup içi kabul oranına bölümü birden çıkarılır.
5. Her uyum grubunda, aynı denizdeki iki ebeveynli soy derinliği en az iki olan bir yetişkin.

En yüksek uyum farkı 0,177’de kaldı. Gözlenen yalıtım hiçbir ölçümde %47,4’ü aşmadı. Kontrol ile iki besinli koşunun son 2.000 adımındaki gruplar arası kabuller sırasıyla İnci Atolü’nde 202/321 ve 178/385, Çatal Delta’da 165/270 ve 220/362, Sırtlar Denizi’nde 161/283 ve 188/457 oldu. İlk 2.000 adımlık karşılaştırma penceresi kısmen ortak geçmişi içerir.

**Başka bir eksenle kontrol.** 18.000. adımdaki son 2.000 adımı bu kez arşivdeki besin işleme değerinin 0,5 eşiğiyle yeniden grupladım. Gözlenen yalıtım İnci Atolü’nde −%8,6, Çatal Delta’da −%13,3, Sırtlar Denizi’nde %7,7 oldu. Negatif sonuç gruplar arası kabul oranının grup içinden yüksek olduğunu belirtir. Bu sonradan yapılan hesapta besin işleme bakımından farklı bireylerin güçlü biçimde birbirinden kaçındığı görülmedi. İkili sınıflandırma daha karmaşık ayrışmaları kaçırabilir.

## Modelin uygulaması

Dört yeni kalıtsal özellik 0–1 aralığında. Her biri ebeveynlerden birinden bağımsız seçilir ve yavrunun mutasyon olasılığıyla değişebilir. Besin veriminde işleme değerinin ağırlığı %68, kalıtsal uyum değerinin ağırlığı %32. İkisinin ağırlıklı ortalamasına u dersek yosun için s = 2u − 1, plankton için bunun ters işareti kullanılır. Besinden kazanılan enerji çarpanı 1 + 0,92s + 0,22s². Bu seçimin uçlarda iki kaynak için ortalama getiriyi de değiştirebileceği hesaba katılmalı.

Her besin maddesi konumuna ve habitatına bağlı sabit bir kimlik alır. Dipteki çukur, açık deniz, yosun ormanı, resif, kum ve sıcak su bölgelerinde yosun için kullanılan eşikler sırasıyla 0,08, 0,16, 0,54, 0,89, 0,80 ve 0,43. Plankton burada soyut bir besin tanesidir. İki besin de aynı yenilenme ve tükenme mekanizmasını paylaşır.

[Doğadaki örnekler ve özgün çalışmalar](DOGADAN-NISLER.md) besin rekabeti, gelişim etkisi ve habitat tercihinin hangi basitleştirmelerle modele girdiğini açıklar.

## Yeniden üretme

Aşağıdaki komutlar proje klasöründe çalışır. Uzun koşuları tekrar başlatmak aynı adları taşıyan deney çıktılarını günceller. Yalnızca kayıtları incelemek için bu komutlar gerekmez. Arayüz testleri Playwright ve Chromium kullanır.

```powershell
python -X utf8 -m reef.long_sea --arm control
python -X utf8 -m reef.long_sea --arm niche
python -X utf8 -m reef.niche_report
python -X utf8 -m reef.check_niches
python -X utf8 -m unittest discover -s reef/tests
```

Aynı dünyadan daha uzun bir deney çalıştırmak için `python -X utf8 -m reef.long_sea --arm niche --resume 18000 --end 24000` kullanılabilir. Ayrı bir rastgele eşleşme kolu için `--arm random`, gelişim ortamı için `--arm nursery` seçilir. Standart karşılaştırma 18.000. adıma kadar kontrol ve iki besin kolunu gösterir.
