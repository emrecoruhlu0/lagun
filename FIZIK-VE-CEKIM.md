# Lagün · Boğazlar’da iki başlangıç

[3B belgeseli aç](Belgesel.html) · [Yakın çekimleri izle](Filmler/Bogazlar.mp4) · [Yeni genler, tüm adımlar](Filmler/Yeni-genler.mp4) · [Deney geçmişi](Gecmis.html)

## Deney düzeni

Başlangıç denizi [Denge 4 Boğazlar](history/runs/V-Bal4-Straits-198000-200000.sqlite) kaydının 200.000. adımı. Önceki sürüm `donum/denge-200000` etiketinde. Yeni fizik yalnızca 12. kayıt biçiminde etkin. Eski 2B ve 3B deneyler kendi kurallarıyla açılır.

İki kol da aynı 20 konumda 45 adımlık, 165 enerjili yetişkinlerle başlar. Sıralı yerleşim merkezden dışarı doğru açılır. Simülasyon başladıktan sonra merkezcil kuvvet uygulanmaz. Üreme eşeylidir. Yeni soy eklenmez.

* **Yeni genler** kolunda dışarıdan gen, öğrenilmiş bağlantı veya hafıza alınmaz. Her kurucunun sekiz gizli nöronu ve ayrı rastgele bağlantıları vardır.
* **Devralınan soy** kolunda 200.000. adımdan seçilen yetişkinlerin genleri, akrabalıkları ve öğrenmiş sinir devreleri korunur. Yaş, enerji, mide, besin geçmişi, vücut hareketi, yumurtalar ve üreme bekleme süreleri iki kolda eşitlenir. Deney saati ve nesil sayacı yeniden sıfırdan başlar. Kurucuların asıl nesilleri günlükte `founders.original_generations` alanında kalır.

Her iki başlangıçta 115 bitki, 823 küçük canlı, aynı mineral dağılımı, leşler ve besin ağı bulunur. Harita tohumu 53127, eşleştirme tohumu 260211, gelecek için genel rastgele sayı tohumu 260212. Besin ve küçük canlı akışları kaynak kaydın aynı durumundan kopyalandı. Ana canlı ve yumurta sınırı 1.024, hareketli küçük canlı sınırı 3.072, bitki sınırı 3.752. SNN modu `regions`, karar başına 6 iletim turu.

Bu karşılaştırma geçmişten gelen genetik ve öğrenilmiş özelliklerin toplam etkisini inceler. Bunların ayrı ayrı etkisini ya da bütün yeni popülasyonların kaderini tek tohumdan çıkarmak mümkün değil. Aynı gövde biçimi, tür kanıtı sayılmaz.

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
