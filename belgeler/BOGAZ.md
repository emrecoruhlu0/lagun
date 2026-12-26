# Boğaz · İki koyda evrim

[29 saniyede karşılaştır](../medya/Bogaz-Gecit.mp4) · [Dar geçit kaydı](../raporlar/Bogaz-Gecit.html) · [Sonuçları incele](../raporlar/Bogaz-sonuclar.html) · [96 koşunun tablosu](../veri/Bogaz-sonuclar.csv)

**Dar geçit ve benzer eş tercihi birlikteyken 54.000. adımda 9/12, 100.000. adımda 11/12 başlangıç türleşme ölçütlerini karşılıyordu.** İlk ölçümden son ölçüme kadar kesintisiz doğrulanan tek başlangıç 125’ti. Tam karışma kontrolünde 54.000. adımda doğrulama kalmadı. Tam karışma kolu için 100.000 adımlık takip yapılmadı.

Bu dijital modelde eş tercihini çevreye uyum sağlayan özelliğe bağladık. Özellikler ve tercih toleransı kalıtsal, değişebilir değerler. Tercih kuralının kendisi deney ayarıdır. Doğadaki türler için bir eşik veya tahmin çıkarmıyoruz.

![120 numaralı başlangıçta dar geçidin iki farklı eş seçimi kuralı](../medya/Bogaz-karsilastirma.png)

## Nereden başlanır?

- **Kaydı izle.** [Dar geçit](../raporlar/Bogaz-Gecit.html) veya [tam karışma](../raporlar/Bogaz.html) dosyasını güncel bir tarayıcıda aç. Kurulum ve internet gerekmez. Boşluk tuşu kaydı oynatır ve duraklatır. Kayıt temasın hemen öncesinde açılır.
- **Bir aileyi takip et.** Bir canlıya veya yumurtaya tıkla. Soy ağacında iki ebeveyne, oradan da eski kuşaklara geç. Kesik çizgiler aynı koyda görülebilen ebeveynleri gösterir. “Olaylar” menüsünden ilk yumurtayı, teması ve varsa ilk türleşme doğrulamasını bul.
- **Renkleri değiştir.** Üstteki “Uyum özelliği” düğmesi uyum değeri, beklenen soy payı ve bağımsız sinyal arasında geçiş yapar. “Kurucu soyları” çubuğu bir canlının ataları içinde hangi koyların yer aldığını sayar. Çok küçük bir katkı bile soy ağacında iz bırakır.
- **Aynı geçmişi karşılaştır.** Alt menüden dört koşul arasında geçiş yap. Her kolda 35.999. adımın sonuna kadar canlılar, yumurtalar ve geçmiş aynıdır. “Dört kolu karşılaştır” son ölçümleri gösterir.
- **Kendi deneyini çalıştır.** Windows’ta [Lagun-Gecit.cmd](../baslat/Lagun-Gecit.cmd) veya [Lagun-Bogaz.cmd](../baslat/Lagun-Bogaz.cmd) ile yerel uygulamayı başlat. Python ve NumPy gerekir. Bu sürüm Python 3.13 ve NumPy 2.2.6 ile denendi. Yerel sunucu yalnızca bu bilgisayardan erişilir. Kapatmak için komut penceresinde Ctrl+C kullan.

## Canlı deney

[Lagun-Gecit.cmd](../baslat/Lagun-Gecit.cmd) 120 numaralı başlangıcı 35.999. adımda açar. **Deney → 100.000. adımı aç** seçeneğiyle aynı başlangıcın 98. nesle ulaşmış 169 canlısına geçebilir, genomlarını inceleyebilir ve bu noktadan devam edebilirsin. Bu seçenek hem Boğaz hem de Geçit başlatıcısında aynı dünyayı açar.

“Hedefe ilerle” düğmesi bir sonraki yumurtada, nesil rekorunda, planlanan ilk temasta veya türleşme doğrulandığında otomatik durabilir. Elle duraklatana ya da belirlenen adım sınırına gelene kadar hesaplar. “Koyları karıştır” planlanan temas zamanını öne alır.

“Deney” bölümünde tohumu, kurucu enerjisini, bitki bolluğunu, çevre hedeflerini, eş seçimini, geçişi ve aktif avlanmayı değiştirebilirsin. Kurucu özelliklerini açarak beden, et eğilimi, depolama, hız, görüş, hafıza, mutasyon olasılığı, ömür, sürü eğilimi ve iki ayrı altılı kalıtım dizisini düzenleyebilirsin.

Yaşayan bireyi veya yumurtayı seçip **Bu genomla başlat** dersen sinir ağı ve kalıtsal değerleri yeni kuruculara taşınır. İki koyda toplam 58 kopya yeni bir soy kaydıyla başlar. “Genomu indir” ve “Genom aç” JSON kullanır. Lagün ve Serbest dosyalarında yeni sinyal alanları bulunmazsa nötr başlangıç değerleri alınır.

Tek yerel kayıt alanı `reef/saves/bookmark.json.gz` dosyasıdır. “Bu anı kaydet” önceki yer iminin üzerine yazar. Canlılar, yumurtalar, geçmiş, soy ağacı ve rastgele sayı üreteçlerinin durumu saklanır. Kullanıcı kayıtları dağıtım paketine eklenmez. Yeni deney veya başka bir temas kolu açmadan önce saklamak istediğin dünyayı kaydet.

## Üreme nasıl çalışıyor?

1. İki koy aynı genomu taşıyan 29’ar canlıyla başlar. Koylar duvarsızdır, kenardan çıkan karşı taraftan döner. Bitkiler hareketi engellemez.
2. İki farklı yetişkinin yakın, yeterli enerjiye sahip ve bekleme süresini tamamlamış olması gerekir. Sabit dişi ve erkek rolleri yoktur. Ebeveyn–yavru, tam kardeş ve yarım kardeş çiftleri elenir. Daha uzak akrabalıklar engellenmez.
3. Başarılı eşleşmede her ebeveyn 40 enerji verir. Yumurta 16 adım sonra açılır. Yavru 80 enerjiyle başlar. Kuluçka ebeveynler ölse de sürer. Hiçbir koşuda soyları kurtarmak için dışarıdan canlı eklenmez.
4. 13 beden ve davranış özelliğinden her ebeveyn en az birine kaynak olur. Sinir ağı yapısı ilk ebeveynden, eşleşen bağlantıların ağırlıkları iki ebeveynden gelebilir. Yavrunun uyum özelliği ve bağımsız sinyali altışar kalıtsal bileşenin ortalamasıdır. Ardından mutasyonlar farklılık yaratabilir.
5. Uyum değerinin çevre hedefinden uzaklaşması enerji giderini artırır. Tercihli koşulda ebeveynlerin görünür değerleri arasındaki fark büyüdükçe kabul olasılığı düşer. Rastgele kontrolde uygun bir çift kabul edilir.

## Türleşmeyi nasıl ölçtük?

0,50 sınırının iki tarafındaki yetişkinler gözlem amacıyla gruplara ayrılır. Eşleşme hesabında bu sınır, soy etiketi veya koy adı kullanılmaz. Kesin doğrulama için beş ölçüt birlikte 1.200 adım sürmelidir. Örnekleme her 100 adımda yapılır.

- Her grupta en az 6 yetişkin, ortalamalar arasında en az 0,35 fark ve dağılımların iç bölümleri arasında en az 0,08 boşluk.
- Akrabalık filtresinden geçen tüm olası çiftlerde en az %85 beklenen yalıtım.
- Temas sonrası son 2.000 adımda en az 20 çapraz karşılaşma, 12 farklı çapraz çift ve her grupta en az 8 başarılı iç eşleşme.
- Gerçek karşılaşmalarda en az %85 yalıtım. Grup dışı kabul oranını grup içi kabul oranına bölüp birden çıkarıyoruz. Karşılaşma yoksa oranı boş bırakıyoruz.
- Her iki grupta da soy ağacının iki kolu üzerinden en az iki tam temas sonrası kuşağa erişen bir yetişkin.

Bir ölçüt kaybolduğunda güncel doğrulama düşer. Bunun nedeni soy karışması, bir grubun küçülmesi veya yeterli karşılaşma olmaması olabilir. Rastgele eşleşmede kabul olasılığı 1 olduğu için bu yalıtım ölçütünü geçememesi beklenir.

## Bulgular

Aynı tohumun dört kolu eşleniktir. Her seride 12 bağımsız başlangıç vardır. Başlangıç tohumları 120–131’dir. Kolların toplam sayısı 96’dır. Erken sönen koşular görünür ve paydada kalır.

### İlk seri · 120 enerji, 48.000 adım

| Temas sonrası koşul | En az bir defa doğrulandı | Son ölçümde doğrulandı |
| --- | ---: | ---: |
| Ortak çevre, uyuma göre eş seçimi | 7/12 | 0/12 |
| Ortak çevre, rastgele eşleşme | 0/12 | 0/12 |
| Ortak çevre, bağımsız sinyal | 0/12 | 0/12 |
| Farklı çevreler, uyuma göre eş seçimi | 8/12 | 0/12 |

İki başlangıçta temas öncesinde iki koy da söndü. İki başlangıçta yalnızca bir koy yaşamaya devam etti. Her 180 adımda tam karışma uygulandı. [122 numaralı başlangıcın videosunda](../medya/Bogaz.mp4) ilk yumurta 462. adımda oluşuyor. İlk doğrulama 39.000’de geliyor. 39.400’de küçük grupta yeterli iç eşleşme kalmıyor. Sonunda yalnız doğu soyundan gelen bireyler yaşıyor.

### Ek seri · 145 enerji, 54.000 adım

İki koyun hedefleri 0,10 ve 0,90 olarak korundu. Tam karışmada herkes, dar geçitte her canlı %10 olasılıkla yeniden dağıtıma katılır. Seçilenlerin yaklaşık yarısı koy değiştirir. Yumurtalar yerinde kalır.

| Koşul | En az bir defa doğrulandı | Son ölçümde doğrulandı | Son özellik farkının medyanı |
| --- | ---: | ---: | ---: |
| Tam karışma, uyuma göre | 9/12 | 0/12 | 0,158 |
| Tam karışma, rastgele | 0/12 | 0/12 | 0,164 |
| Dar geçit, uyuma göre | 9/12 | 9/12 | 0,622 |
| Dar geçit, rastgele | 0/12 | 0/12 | 0,559 |

Dokuz başlangıçta temas öncesi iki koyda da canlı vardı. Üçünde bir koy boşalmıştı. İki dolu koyla temasa giren dokuz başlangıcın tamamı dar geçitte uyuma göre eş seçimiyle son ölçümde eşiği karşılıyordu. Bu koşulda 54.000. adımda ulaşılan en ileri nesillerin medyanı 61’di.

120 numaralı örnekte son 2.000 adımda tercihli kolda gruplar arası 60 karşılaşmanın hiçbiri kabul edilmedi. Rastgele kolda 20 karşılaşmanın tamamı kabul edildi. Birinci kolda yaşayan 178 canlının soylarında iki koydan birden ata bulunmazken ikinci kolda 173 canlının 137’sinde iki köken de vardı.

### Uzun takip · 100.000 adım

[12 başlangıcın ölçümlerini indir](../veri/Bogaz-uzun.csv) · [Zaman şeritlerini incele](../raporlar/Bogaz-sonuclar.html)

Dar geçit ve uyuma göre seçim kolundaki 12 başlangıcın tamamını 100.000. adıma kadar izledik. 54.000. adıma kadar tüm kayıtlar ilk serinin ilgili koluyla aynıydı. Bu takipte toplam 105.742 yavru çıktı. En ileri nesil 116, ulaşılan en ileri nesillerin medyanı 106,5 oldu.

| Soru | Sonuç |
| --- | ---: |
| 100.000 adım içinde en az bir kez doğrulanan | 12/12 |
| 54.000. adımda doğrulanan | 9/12 |
| 100.000. adımda doğrulanan | 11/12 |
| 54.100–100.000 arasında 460 ölçümün tamamında doğrulanan | 1/12 |
| Son ölçümde iki grubun özellik farkının medyanı | 0,675 |

Toplam 5.520 takip gözleminin 4.732’sinde doğrulama vardı. 427’sinde tüm koşullar sağlanıyordu fakat gereken süre henüz dolmamıştı. 303’ünde farklı çift veya karşılaşma sayısı azdı. 40’ında grup büyüklüğü veya ayrışma koşulu, 18’inde başka ölçütler eksikti. Bu zaman noktaları birbiriyle bağlantılıdır ve 5.520 bağımsız deney olarak sayılamaz.

124 numaralı başlangıç son ölçümde doğrulanmayan tek örnekti. Son 2.000 adımda gruplar arasında 20 karşılaşma yaşandı, hiçbiri eşleşmeyle sonuçlanmadı. Yine de bunlar sadece 10 farklı çifte aitti. Gerekli 12 ayrı çifte ulaşılmadığı için doğrulama verilmedi.

**Tek kurucu grubundan ayrışma.** 124, 128 ve 130 numaralı başlangıçlarda temas öncesinde birer koy boşalmıştı. Kalan grubun torunları geçit açılınca iki koya da yerleşti. İlk türleşme doğrulaması sırasıyla 57.000, 54.500 ve 59.300. adımlarda geldi. Örneğin 130’da 35.999. adımda batıda 119 canlı, doğuda sıfır canlı vardı. İlk dağıtımda doğuya üç canlı geçti. 100.000. adımda nüfus batıda 75 ve doğuda 74’tü. İki grubun bütün yetişkinleri batı kurucularının soyundandı.

![Tohum 130’da aynı kökenden gelen iki koyun zaman içinde ayrışması](../medya/Bogaz-yeniden.png)

**Hangi özellikler değişti?** Dar geçit koşulunda başlangıçta 0,50 olan çevre özelliği, 100.000. adımda koy ortalamalarının medyanı olarak batıda 0,25 ve doğuda 0,78 oldu. Yetişkinlerin ortalama et eğiliminin medyanı 0,300’den 0,017’ye indi. Bu özellik et tüketim yüzdesi değildir. Eş toleransı 0,135’ten 0,140’a geldi. Ayrışmayı açıklamak için toleransın sürekli daralması gerekmiyordu.

### Başlangıç enerjisi

9.999. adımda iki koyun da canlı kaldığı başlangıç sayısı 120 enerjiyle 8/12, 145 enerjiyle 9/12 ve 180 enerjiyle 9/12 oldu. Bu küçük örneklemde en yüksek başlangıç enerjisinin daha iyi olduğuna dair açık bir sonuç çıkmadı.

### Çevre ve avcılık

Çevre hedefleri baştan aynı olduğunda 12 koşunun 11’inde iki koy da temasa kadar canlı kaldı. Bu koşullarda iki koyun ortalama uyum değerleri arasındaki mutlak farkın medyanı 0,012 oldu. Hedefleri farklı tutunca iki koyun canlı kaldığı 8 koşuda medyan 0,575 oldu. Karşılaştırma yalnızca her iki koyun dolu olduğu başlangıçları kapsar.

Aktif av açıkken 12 koşunun hiçbirinde iki koy birden temas öncesine kadar canlı kalmadı. 10 başlangıçta toplam 8.500 av oldu. 8 koşuda tüm popülasyon söndü. Bunlardan ikisinde hiç av gerçekleşmedi ve av kapalıyken de aynı iki başlangıç söndü. Avlanma bu kayıpların tek açıklaması olamaz. Avcılık ana türleşme deneyinde kapalıdır.

### Av baskısı için ek deneme

Avdan sonra aynı canlının yeniden avlanabilmesi için beklediği süreyi değiştirdik. İlk 20.000 adımda 12 başlangıçtan alınan sonuçlar aşağıdadır. Uzun takip yalnızca avcılığın kapalı olduğu dar geçit koşulunda yapıldı.

| Bekleme | İki koy da canlı | Tamamen söndü | Ortanca canlı sayısı | Toplam av | 1.000 canlı-adım başına av |
| --- | ---: | ---: | ---: | ---: | ---: |
| Av kapalı | 8/12 | 2/12 | 174 | 0 | 0 |
| 32 adım | 2/12 | 4/12 | 7,5 | 8.237 | 0,637 |
| 180 adım | 6/12 | 2/12 | 61 | 8.644 | 0,525 |

Uzun beklemede toplam av sayısı artarken daha çok canlı daha uzun süre yaşadı. Bu nedenle toplam avı yaklaşık toplam canlı-adıma da böldük. Her bir canlının yaşadığı bir adım, bir canlı-adım eder. Toplamı tahmin etmek için iki ardışık ölçümdeki nüfusların ortalamasını aradaki adım sayısıyla çarptık. Bu oran, koşullar arasındaki nüfus farkını hesaba katmak için sonradan eklendi. Deney panelindeki **Av sonrası bekleme** alanından bu süreyi değiştirebilirsin.

## Yeniden çalıştırma ve sınırlar

[Ana ölçüm planı](../reef/PROTOKOL.md) · [Ek deneyler](../reef/EK-DENEY.md) · [Sonuç grafikleri](../raporlar/Bogaz-sonuclar.html) · [Ham ölçümler](../reef/experiments/)

Ölçüm tasarımı için [dijital canlılarda ekolojik ayrışmayı inceleyen çalışma](https://www.journals.uchicago.edu/doi/full/10.1086/674359) fikir verdi. Buradaki eşikler, simülasyon kuralları ve sayısal sonuçlar bu projeye aittir.

Kayıtlar iki seçilmiş başlangıcı gösterir. Seriler arasında kurucu enerjisi ve takip süresi değiştiği için geçiş etkisini aynı serinin kendi eşlenik kolları içinde değerlendir. Grubun kalıcı olduğuna dair yorum, ölçülen zaman aralığıyla sınırlıdır. Sonuçların büyüklüğü çevre maliyetine, eş tercihinin kuralına ve gözlem eşiklerine bağlıdır.

Simu klasöründen aşağıdaki komutları çalıştırabilirsin.

    python -X utf8 -m unittest discover -s reef/tests
    python -X utf8 -m reef.verify_replay
    python -X utf8 -m reef.report
    python -X utf8 -m reef.verify_live

Arayüz testleri Playwright ve Chromium, video üretimi ayrıca FFmpeg kullanır. Simülasyonu çalıştırmak ve HTML kayıtlarını izlemek için bunlara gerek yoktur. Model dünyanın durumunu yerel proje dosyalarından başlatır. Dışarıdan genom aktarımı için yalnızca JSON arayüzünü kullan.
