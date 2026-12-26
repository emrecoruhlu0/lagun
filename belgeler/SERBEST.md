# Lagün · Serbest beslenme

**Serbest.html** tek başına açılır. Tohum 87'nin 3.000 adımını ve üç farklı kuralla çalıştırılan 12.000 adımlık deneylerin karşılaştırmasını içerir. **Serbest.mp4** aynı kaydın 33 saniyelik kısa gösterimidir. **Lagun-Serbest.cmd** Python ve NumPy ile bilgisayarında yeni bir deney başlatır. Klasik iki gruplu sürüm için Lagun.cmd ve LAGUN.md dosyalarını kullan.

## İlk avı izle

Serbest.html içindeki İlk avı izle düğmesi 1.377. adıma gider. Beyaz halka 53 numaralı bireyi, kesikli sarı halka 22 numaralı bireyi gösterir. Av 1.391. adımda yakalanır. 53 numaralı birey o ana kadar üç bitki yemiştir. Avdan enerji alınca rengi turkuazdan sarıya döner. Av anları menüsü kayıttaki 22 yakalamaya ayrı ayrı gider. 12.000 adımı karşılaştır düğmesi ise uzun deneylerin ölçümlerini açar.

## Kurallar

- Aynı genomla, farklı konum ve yönlerde 29 birey başlar. İlk genom Lagün'ün 500. turundaki ilk avın beynini kullanır. Soy numaraları ayrı kurucuları izler. Bir soy bir tür anlamına gelmez. Eski hareket ve yumurta kodundaki prey dizisi yeni modda her bireyi taşır. Ayrı bir avcı grubu yoktur.
- Başlangıç et eğilimi %30. %42 eşiği, en az 45 adım yaş, 170 altı enerji, en fazla 12 birim mide yükü ve 32 adımlık bekleme kuralı uygulanır. Birey kendi doğrudan yavrusunu hedeflemez. Hedefin beden boyutu × (0,5 + et eğilimi) değerini %4'ten fazla aşması gereken taraf avlanandır. Yakalama için iki canlı yakın olmalıdır. Yönelim ve temas bu kurallara dayanır. Sıfırdan avlanma öğrenildiği sonucu çıkarılamaz.
- Her birey için aynı yaşam, görme, üreme ve sindirim kuralları geçerlidir. Bir birey hem avlanıp hem başka bir bireye yem olabilir. Eski modeldeki avcıya özel yaşam maliyeti ve kuluçka süresi yoktur. Nüfus tavanı yumurtalar dahil toplam 180.
- Renk son 200 adımda mideye giren enerjiyi gösterir. Av ve leş payı %25 altındaysa turkuaz, %25 dahil %75 altındaysa sarı, %75 ve üzerindeyse mercan rengi görünür. Henüz beslenmemiş veya son 200 adımda enerji almamış bireyler gri görünür. Bu sınıflar kalıcı değildir. Öğün sayaçları ise bireyin tüm yaşamını kapsar.
- Canlı deneyde Deney menüsünden canlı avını, leşle beslenmeyi ve sürü davranışını değiştirebilirsin. Beslenme genini sabitleme seçeneği yeni dünya kurarken uygulanır. Diğer özellikler mutasyon geçirmeye devam eder. Genom içe aktarıldığında ilk özellikler dosyadan alınır ve tüm kuruculara uygulanır. Klasik Lagün genomları da serbest modda kullanılabilir. Serbest modun organism genomlarını yalnız bu modda aç.
- Anı kaydet ve Geri yükle açık sunucu oturumuna özeldir. Aynı durumdan bir ayarı değiştirip yeniden başlatabilirsin. Farklı kararlar sonrası rastgele olay sırası ayrışabilir. Yerel sunucuyu kapatmak için konsolda Ctrl+C kullan.

## 12.000 adımlık karşılaştırma

Her satır aynı başlangıç tohumu ile üç koşuyu karşılaştırır. Tabloda yalnız hayattaki canlılar sayıldı. Nüfus ve yumurtalar tamamen tükenince koşu erken sonlandı. Tam modelde ilk av 1.357 ile 8.986. adım arasında görüldü. İlk 3.000 adımda sadece 86 ve 87 numaralı koşularda avlanma başladı.

| Tohum | İlk av | Av sayısı | Tam model son nüfus | Et eğilimi sabit | Canlı avı kapalı |
|---|---:|---:|---:|---:|---:|
| 82 | 3720 | 936 | 26 | 56 | 91 |
| 83 | 4598 | 128 | 0 | 90 | 98 |
| 84 | 6166 | 338 | 11 | 100 | 52 |
| 85 | 8986 | 353 | 24 | 111 | 133 |
| 86 | 1357 | 327 | 0 | 80 | 109 |
| 87 | 1391 | 599 | 21 | 113 | 111 |

Tam modelde 83 numaralı nüfus 8.858, 86 numaralı nüfus 9.213 adımda tükendi. Her iki kontrol grubunda da altı nüfusun tamamı sürdü. Et eğilimi sabit grupta %30 ile başlayan canlıların %42 eşiğine erişmesi kurallar gereği mümkün değildir. Canlı avı kapalı grupta et eğilimi mutasyona açıktır, leş tüketimi devam eder. Bu deneyde %42 eşiği değiştirilmedi. Altı tohumdan genel ekolojik sonuçlar çıkarılamaz.

## Tekrar çalıştırma

Aynı adlı çıktılar yenilenir. Yeni bir çıktı için --out veya --export ile farklı isim seç.

```powershell
python cekirdek/lagoon_view.py --tide --seed 87
python cekirdek/lagoon_view.py --tide --export Serbest.html
python cekirdek/tide_trials.py --steps 3000 --out tide-results
python cekirdek/tide_trials.py --steps 12000 --out tide-long
python cekirdek/tide_trials.py --steps 12000 --no-hunts --out tide-no-hunts
python run_tests.py test_tide test_lagoon
```

tide-long.csv tam model ve beslenme geni sabit karşılaştırmasını taşır. mutable=1 değişken, mutable=0 sabit anlamına gelir. tide-no-hunts.csv ikinci kontroldür. -history.csv dosyaları her 100 adımda nüfus ölçümlerini içerir. -events.csv her avın tam adımını, iki bireyin numaralarını ve yakalayan bireyin kuşağını, et eğilimini ve soyunu içerir. Kontrol koşularında av olmadığı için ayrı bir olay listesi yoktur. late_hunts planlanan sürenin son dörtte birindeki av sayısıdır. Nüfus tavanına ulaşma sayacı cap_steps hiçbir koşuda artmadı.

Canlı uygulama için Python 3.13 ve NumPy 2.2.6 ile test edildi. Kayıt için güncel Chrome veya Edge kullanılabilir. Tarayıcı testleri ayrıca Playwright ve Chromium, video üretimi FFmpeg gerektirir. Projedeki yerel 500. tur kaydı dışarıdan alınmış pickle dosyalarıyla değiştirilmemelidir.
