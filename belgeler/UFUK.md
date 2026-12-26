# Lagün · Ufuk Denizi

[3B kaydı aç](../raporlar/Ufuk-3D.html) · [Hareket ve sinir ağı videosu](../medya/Ufuk-Beyin.mp4) · [394 ölçümü indir](../veri/Ufuk-3D.csv) · [Harita](../medya/Ufuk-3D.png)

## Bir canlıyı izle

1. `Ufuk-3D.html` dosyasını WebGL 2 ve gzip açabilen bir tarayıcıda aç. Veriler dosyanın içinde. İlk açılışta V kolunun 69.000. adımı görünür.
2. Sağ üstteki dört gövdeden birini seç. Aynı düğmeye tekrar basınca başka bir bireye geçersin. Haritada canlıya tıklayarak da seçebilirsin. F2’de bitkiler öne geçiyorsa Savunma katmanını kapat.
3. **Nöronlar** düğmesini aç. Bir düğüm seçtiğinde bağlantıları belirginleşir. Panelde gelen ve giden bağ sayısı ile mutlak ağırlığı en yüksek dört giriş görünür. Girişi olmayan düğümlerde çıkışlar listelenir. Yeşil ve turuncu çizgiler pozitif ve negatif ağırlıkları gösterir. Düğümün doluluk oranı etkinliğin büyüklüğüne bağlıdır. Koyu düğümler o turda çok düşük ya da sıfır değer alır.
4. **1, 2, 3** aynı karar içindeki üç iletim turudur. Görüş belleğinden geçen duyular sabit kalır, diğer düğümler her turda bir önceki turun ağırlıklı toplamına tanh uygular. Sağdaki değerler ham sinir ağı çıktılarıdır. Eylem eşikleri, metabolizma ve hareket kuralları ayrıca uygulanır. Düğümlerin yerleşimi okunabilirlik için düzenlendi.
5. V kolunda **Kararları oynat** aynı bireyin kayıtlı kararlarını sırayla gösterir. Son kareden başlatınca ilk kayıtlı kararına sarar. **Canlıya git** onu izlemeye döner. [Vatoz #12475](../medya/Ufuk-Noron.png) örneğinde 11 giriş, 140 ara nöron, 5 çıkış ve 212 bağlantı var. [Videoda](../medya/Ufuk-Beyin.mp4) 68.930–69.000 arasında ardışık 71 durum gösteriliyor. Hareketin ara kareleri yumuşatıldı, sinir ağı her gerçek adımda güncelleniyor.
6. Haritayı sürükleyerek döndür, sağ tuşla kaydır, tekerlekle yakınlaş. Bölge isimleri konuma götürür. **Son 70 adım** kesintisiz bölümü oynatır. Uzun kayıtlarda zaman çizelgesi genelde 100 adım aralıklıdır. **Yalıtım zirvesi** yeterli temas olan ölçümlerdeki en yüksek gözlenen değere gider. Türleşme varsa ilk doğrulamayı gösterir.

V kolu, arşivde görüntülenen her karede o anda yaşayanların gerçek bağlantılarını içerir. Başlangıçta ve yeni çıkan yavrularda ilk karar gerçekleşene kadar yalnızca ağ yapısı bulunur. A, F2 ve G arşivinde nöronlar 66.000. adım sonundaki bireylerle sınırlıdır. Karar girişleri aynı kaydın bir kopyasındaki 66.001. adımdan alındı. Eski karelerde eksik sinyaller üretilmez. Canlı modda her güncellemenin son adımına ait girişler alınır.

## Deneyin sonucu

| Kol | Adım | En ileri hayvan nesli | Doğum / ölüm | Son nüfus | İlk alanın dışında | Yeterli temasla en yüksek yalıtım |
|---|---|---|---|---|---|---|
| A · Referans | 54.000–66.000 | 101 → 117 | 2.006 / 2.004 | 505 | 438 | %63,8 · 65.200 |
| F2 · Bitki evrimi | 54.000–66.000 | 105 → 121 | 2.336 / 2.334 | 503 | 154 | %77,4 · 56.600 |
| G · Sosyal öğrenme | 54.000–66.000 | 99 → 114 | 1.967 / 1.970 | 501 | 400 | %75,1 · 55.200 |
| V · Gövde biçimleri | 66.000–69.000 | 117 → 119 | 492 / 493 | 504 | 373 | %52,6 · 66.300 |

**Yeni türleşme doğrulanmadı.** F2’de 59.000. adımda beklenen yalıtım %86,2 ve gözlenen %85,8 oldu. 17 çapraz denemeden ikisi kabul edildi. En az 20 deneme şartı sağlanmadı. 64.100’deki %100 tek bir reddi temsil ediyor. 66.000’de küçük grupta iki yetişkin kaldı ve son 2.000 adımda çapraz deneme yoktu. O anda yalıtım hesaplanamıyor. F2’de bitki nesli 33’ten 43’e ilerledi. 3.741 bitki ve 279.573 tohum kaldı. G’de 177.551 sinyale karşılık 118.872 yaklaşma veya uzaklaşma kararı sayıldı.

[Ölçütler](../reef/isolation.py) 100 adımda bir kontrol ediliyor. Ekolojik uyumun 0,5 eşiğiyle ayrılan her iki grupta en az altı yetişkin, ortalamalar arasında en az 0,35 ve çekirdekler arasında en az 0,08 fark aranıyor. Tercihlerden hesaplanan ve gözlenen yalıtımlar en az %85 olmalı. Gözlenen değer, 1 eksi çapraz kabul oranının grup içi kabul oranına bölümü. Son 2.000 adımda temas, en az 20 çapraz deneme, 12 ayrı çapraz çift, her iki tarafta sekizer başarılı grup içi eşleşme ve iki kuşaklık temas sonrası soy gerekiyor. Bütün koşullar kesintisiz 1.200 adım sürmeli. Bu koşul önceki ortak geçmişteki bir olayı tekrar saymaz. İlk ölçümler 54.000 öncesindeki karşılaşmaları da içerir.

### V kolundaki hayvanlar

A’nın son durumundaki 505 canlı ve bir yumurtaya sabit tohumlu rastgele bir sıralamayla dört biçim atandı. İlk biçimler tasarımla eklendi. Üreme bu sınıflara göre kısıtlanmadı. Yavrular iki ebeveynden birinin biçimini eşit olasılıkla alıyor ve %2,5 olasılıkla başka bir biçime geçiyor. 18 gövde mutasyonu kaydedildi.

| Biçim | Yaşayan bireyler | Hız çarpanı | Besin kazancı, yosun / plankton | Son ortalama derinlik |
|---|---|---|---|---|
| Ok yüzgeçli | 127 → 125 | 1,21 | 0,86 / 1,19 | 9,3 |
| Vatoz | 126 → 134 | 0,88 | 1,32 / 0,80 | 11,2 |
| Şerit | 126 → 151 | 1,04 | 1,07 / 0,96 | 9,5 |
| Balon | 126 → 94 | 0,76 | 0,94 / 1,06 | 10,3 |

Her biçimin sabit ve hıza bağlı enerji gideri farklı. Şerit biçimi tabanın üç birim yakınında daha az enerji harcıyor. [Model kodu](../ufuk/fauna.py) bu seçimleri içeriyor. Gövde biçimleri birbirleriyle çiftleşebiliyor. Tek koşu ve iki nesillik artış, şeridin kalıcı bir avantajı olduğunu göstermeye yetmez.

### Coğrafya ve deney sınırları

Deniz 150 × 90 × 30’dan 300 × 180 × 30’a çıktı. Yatay alan dört katına ulaştı, azami derinlik 30 kaldı. Duvar yok. Karşı kenarlar birleşir. Bitkiler geçilebilir. Sekiz bölge, 13 baca konumu ve değişken akıntılar aynı yükseklik alanı üzerinde tanımlandı. 15 × 15 birimlik 240 bloğun hiçbirinde yükseklik dokusu birebir tekrarlanmıyor. [Arazi üretimi](../ufuk/geography.py) için tohum 53127.

Her kol kendi 54.000 kaydından devam etti. Canlıların yatay konumlarına 76 ve 46 eklendi. Derinlikler yeni tabana göre oransal taşındı. Bitkiler yeniden konumlandırıldı ve F2’de 35.927 tohum korundu. İlk alan dışında sayısı bu eski dikdörtgenin dışındaki mevcut canlıları gösterir. CSV’deki bölge sayıları merkeze 22 birim yakındaki bireylerdir.

Bitki sınırı 938’den 3.752’ye yükseltildi. Hayvan ve yumurta toplamı 506 ile sınırlı kaldı. A, F2 ve G sırasıyla 10.168, 9.877 ve 10.199 adımda sınıra ulaştı. Bu nedenle nüfus farklarını tek başına uyum başarısı saymamak gerekir. Kolların önceki evrim geçmişleri farklı. Tekrarlar ve eşlenmiş bir küçük harita kontrolü olmadan coğrafyanın nedensel etkisi çıkarılamaz.


## Canlı deney ve performans

Windows’ta `Lagun-Ufuk.cmd` yerel deney sunucusunu açar. Bir kol seç, istediğin kaydı seçip **Yükle** düğmesine bas. **+100 adım** ilerletir. **Kaydet** komutu `ufuk/saves` altında ayrı dosya oluşturur. Kol değiştirince oturumdaki son durum bellekte saklanır. Kapatmadan önce kalıcı kayıt al. Eski 2B ve 3B dosyaları ile 54.000. adım arşivleri korunuyor. Paylaşılan beş kaynak dosyanın önceki halleri [yedekte](../ufuk/onceki-kaynaklar.zip).

Hesaplama varsayılan olarak işlemcide. `Lagun-Ufuk-CUDA.cmd` yalnızca F2’de deneysel GPU görüş taramasını açar. Python, NumPy ve SciPy canlı deney için gerekli. CUDA seçeneği ayrıca uyumlu NVIDIA sürücüsü, PyTorch ve Triton gerektirir. Test ortamı Python 3.13, NumPy 2.2.6, SciPy 1.16.3, PyTorch 2.7.1+cu118 ve Triton 3.3.1. İlk CUDA çalıştırmasında derleme gecikmesi olabilir. Paylaşılan deneyler CPU ile yürütüldü.

| RTX 4060 Laptop üzerinde ölçüm | CPU | CUDA ile | Yorum |
|---|---|---|---|
| A · 505 sinir ağı, yalnızca ileri hesap | 8,44 ms | 0,62 ms | Hazır bağlantılarla 65 tekrarın ortancası. Toplu NumPy 3,62 ms |
| A · Sinir ağları GPU’da, tüm adım | 167,86 ms | 189,35 ms | 54.040’tan başlayan ikişer 40 adım. Yeniden kurulum ve aktarım dahil |
| A · Görüş taraması, tüm adım | 58,00 ms | 68,20 ms | 57.002’den başlayan ikişer 45 adım |
| F2 · Görüş taraması, tüm adım | 95,14 ms | 72,98 ms | Aynı kısa testte süre yaklaşık %23 azaldı |
| G · Görüş taraması, tüm adım | 59,00 ms | 69,25 ms | Aynı aralıkta CPU daha hızlı |
| F2 · Görüş taraması, tüm adım | 44,65 ms | 75,09 ms | 66.002’den başlayan ikişer 50 adım |

Her satırı kendi içinde karşılaştır. İş yükü, saat hızları ve arka planda çalışan koşular değişti. GPU sinir ağı prototipinde 40 adım sonunda kimlikler aynı kaldı. Konum ve enerji değerlerinde en büyük mutlak fark yaklaşık 1,4 × 10⁻¹¹ oldu. Görüş yönteminde GPU her ışına en yakın adayları seçiyor, hassas sınırlar ve son mesafeler CPU’da değerlendiriliyor. Bu kısa görüş testlerinde tam durum dosyaları bayt düzeyinde aynı çıktı. Uzun vadeli eşdeğerlik garantisi yok.

**3B çizim ayrı ölçüldü.** Chrome ve RTX 4060 üzerinde 1.096 × 743 pikselde aynı 503 canlı ve 926 bitkiyle eski haritanın GPU çizim süresi 0,231 ms, geniş haritanın 0,565 ms oldu. Üçgen sayısı 228.659’dan 281.462’ye yükseldi. 57.000’de dolu haritada 0,621 ms ölçüldü. Isınmadan sonra 36 örneğin her birinde 20 çizim yapıldı. GPU saat hızları değişti. Bu sayılar tarayıcı arayüzü, JavaScript ve simülasyon dahil FPS değerine dönüştürülemez. İzleyici kapalı CPU koşularında çizim yapılmaz.

[Sinir ağı deneyi](../ufuk/compute.json) · [Adım profili](../ufuk/timing.json) · [Görüş karşılaştırması](../ufuk/vision.json) · [Son durum karşılaştırması](../ufuk/endpoint-speed.json) · [WebGL süreleri](../ufuk/graphics.json)

## Yeniden üretim

`Simu` veya açılmış paket klasöründe çalıştır. İlk üç komut arşivleri yeniden oluşturur, mevcut deney çıktılarını korumak için ayrı bir kopya kullan.

```powershell
python -X utf8 -m ufuk.trials
python -X utf8 -m ufuk.fauna
python -X utf8 -m ufuk.neural
python -X utf8 -m ufuk.viewer --build
python -X utf8 -m ufuk.report
python -X utf8 -m unittest ufuk.test_wide
python -X utf8 -m ufuk.check_ui
python -X utf8 -m ufuk.check_ui --live
```

Tam proje dizininde `python -X utf8 -m unittest discover -v` ile [104 test geçti](../ufuk/verification.log). Tarayıcı kontrolleri Playwright ve Chrome, `python -m ufuk.film` ayrıca FFmpeg kullanır. GPU ölçümleri `python -m ufuk.compute`, `python -m ufuk.vision`, `python -m ufuk.vision --endpoint` ve `python -m ufuk.graphics` ile tekrarlanabilir. Arşiv kullanıcının oturum kayıtlarını içermez.

