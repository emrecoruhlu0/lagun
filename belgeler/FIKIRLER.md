# Eklenebilecekler listesi

[Eklediklerimizin etkisi](../raporlar/Etkiler.html) · [Deney geçmişi](../GECMIS.md) · [Kodun haritası](MIMARI.md)

Yeni fikirler buraya yazılır. Bir fikir eklendiğinde **Eklenenler** tablosuna taşınır ve etkisi [Etkiler.html](../raporlar/Etkiler.html) sayfasına girer.

## Son deney

### Tepe avcı ve denge kurallarının çıkarma deneyi

22 Aralık 2026. Kod `1106568`. Sonuçlar [GECMIS.md](../GECMIS.md) ve [Etkiler.html](../raporlar/Etkiler.html) içinde.

- **Başlangıç:** Her denizin `V-Web3-{deniz}-155000-160000` kaydındaki 160.000. adım. Adım aralığı 160.000–162.000.
- **Akışlar:** `162011`, `162029`, `162043`, `162061`, `162079`, `162097`, `162113`. Her akışta altı kol aynı başlangıçtan çıkar.
- **Kollar:** Tam denge (dört kural). Tam denge ve tepe avcı. Dört kuraldan yalnız biri çıkarılmış dört kol. Bir kuralın etkisi, tam denge ile o kural çıkarılmış kol arasındaki farktır.
- **Tepe avcı:** 12 birey, yalnız küçük yüzücüleri avlar. Kamuflaj ve örtü onu da etkiler. Kendi rastgelelik akışı var. İlk 1.000 adımlık denemede sayısı 12'den 7'ye düştü. Görüş mesafesi `3 + 6 × algı` yerine `6 + 8 × algı`, temel harcama 0,11 yerine 0,07 yapıldı. İkinci denemede 1.000 adımda 25 ve 16 oldu. Bu ayar sonuçlardan önce, ayrı akışla yapıldı.

**Ana ölçüler, koşulardan önce seçildi:**

| Kol | Ana ölçü | Beklenen yön | Sonuç |
|---|---|---|---|
| Tepe avcı | Ortalama küçük yüzücü sayısı | Azalır | Doğrulandı, 14 çiftin 14'ünde |
| Yavru alanları çıkarılınca | Ortalama zooplankton sayısı | Azalır, tükenebilir | Doğrulandı, 14 çiftin 14'ünde |
| Besin değiştirme çıkarılınca | Besin çeşitliliği | Azalır | Desteklenmedi |
| Sürü çıkarılınca | Küçük av sıklığı | Artar | Doğrulandı, 14 çiftin 11'inde |
| Üreme alanı çıkarılınca | Gözlenen yalıtım | Azalır | Desteklenmedi |

Diğer bütün ölçüler ikincildir. Beklenen yönler tahmindir.

## Kuramsal inceleme ve yeni sıra

23 Aralık 2026. Yeni koşu açılmadan, arşiv ve kod okunarak yapıldı. Arşiv sonuçları keşif amaçlıdır. Yarım kalan parazit kayıtlarına bakılmadı.

- **Denge.** Küçük grupların düzeyini büyük ölçüde yerleşme formülü `1/(1+(N/ölçek)^10)` belirliyor. Dalgalanma daha çok besin ve avlanmayla ilişkili. `nurseries` kuralı üç parçayı birlikte açtığı için hangisinin zooplanktonu koruduğu bilinmiyor. Kural çıkarılınca zooplankton 162.000. adımda 14 koşunun 14'ünde sıfırdı.
- **Türleşme.** Eş seçimi yalnız `eco` özelliğine bakıyor. Bugünkü besin kuralları bu özellikte uçları ödüllendirmiyor.
- **Avcılık.** Tam uzman avcı kazanabilir, yarı uzman kaybediyor. Bu bir tahmindir.
- **Öğrenme.** Canlının yönünü neredeyse tümüyle `agents.py` içindeki sabit yönelme refleksi belirliyor. Ağın payı çok küçük.

**Yeni sıra:** beyin laboratuvarı, dengeyi ayırma, türleşme için besin ödünleşimi, avcılıkta leş ve uzman avcı. Son ikisi için önce küçük bir deneme ve daha seyrek arşivleme gerekir.

## Yeni iki deney, ön kayıt

23 Aralık 2026, kod ve koşulardan **önce** yazıldı. Her deneyin tek ana ölçüsü vardır, diğerleri ikincildir. Beklenen yönler tahmindir.

### 1. Beyin laboratuvarı

> **Sonuç, 25 Aralık 2026:** Geçmedi, hızlı düzen de geçmedi. Dünya koşusu açılmaz, önce ağların yapısı incelenir. [Ayrıntılar](../GECMIS.md#beyin-laboratuvarı). Aşağıdaki ön kayıt değiştirilmedi.

**Soru:** Bir canlı, anlamı yaşamı içinde değişen bir ipucunu öğrenebilir mi? Öğrenemiyorsa engel sabit refleks ve denemesiz ağ mı?

- **Canlılar:** `V-Bal4-{deniz}-198000-200000` kayıtlarının 200.000. adımındaki 172 Boğazlar ve 124 Ufuk canlısının bellekteki kopyaları. Dünya ilerletilmez, kayıtlar değişmez.
- **Görev:** Her kararda sol veya sağ ışında bir ipucu yanar. A anlamında besin ipucunun olduğu yanda, B anlamında karşı yandadır. Anlam 200 kararda bir değişir. Beş bölüm vardır: A, B, A, B, A. Doğru yöne dönüş +1, yanlış yöne −1 ödül verir. Dönüş yoksa ödül 0'dır ve sonuç yarım doğru sayılır.
- **Kollar, 2 × 2:**

| | Öğrenme açık | Öğrenme kapalı |
|---|---|---|
| **Mevcut düzen** | Bugünkü canlı | Aynı canlı, öğrenme kazancı 0 |
| **Denemeli düzen** | Refleks kapalı, dönüşte rastgele deneme, ödülden beklenti çıkarılır | Aynısı, öğrenme kazancı 0 |

- **Eşleştirme:** Dört kolda aynı canlı, aynı genler, aynı ipucu dizisi ve aynı rastgele denemeler kullanılır. Kapalı kol `regions` kipinde kalır, çünkü kip değiştirmek başka devre özelliklerini de kaldırır.
- **Sabit ayarlar:** Denemenin standart sapması 0,3. Beklenti, ödülün 0,05 hızlı yürüyen ortalaması. Deneme, öğrenme izi hesaplanmadan önce eklenir. Canlı başına 10 ipucu dizisi.
- **Ana ölçü:** 2–5. bölümlerin son 50 kararında doğru dönüş oranı, açık − kapalı. Bu dört bölümde iki anlam eşit sayıda olduğu için yalnız ipucuna yönelen bir canlı 0,50 alır.
- **Beklenen yön:** Mevcut düzende fark yok. Denemeli düzende öğrenme açıkken oran daha yüksek.
- **Geçme koşulu:** Denemeli düzende fark iki denizde de en az 0,05 ve %95 aralığının altı sıfırın üstünde. Aralık, aynı ebeveynden gelen canlılar birlikte örneklenerek hesaplanır.
- **Görev sınaması:** Önce bilinen basit bir öğrenici aynı görevde en az 0,70 almalı. Alamazsa görev düzeltilir ve deney başlamaz.
- **Karar:** Koşul sağlanırsa refleksin gücünü evrime bırakan bir dünya kuralı tasarlanır. Sağlanmazsa öğrenme için dünya koşusu açılmaz, önce öğrenme kuralı değiştirilir.
- **Sınırlar:** Doğrudan duyu–motor bağları öğrenmeye kapalıdır, bu tek başına başarısızlık nedeni olabilir. 1.000 karar, ortanca ömürden uzundur. Sonuç bu iki topluluk için geçerlidir ve dünyada yarar sağladığını göstermez.

**Kod durumu, 23 Aralık 2026.** [ufuk/brain_lab.py](../ufuk/brain_lab.py) yazıldı, asıl deney çalıştırılmadı. Yukarıdaki ön kayıt değişmedi.

- Görev sınaması geçti: basit öğrenici 0,988 aldı.
- **Koşudan önceki uyarı.** Bu görev için elle kurulmuş küçük bir ağ da denendi, gerçek canlıların karşılaştırmasına bakılmadı. Bugünkü öğrenme katsayısının üst sınırında (0,025) ağ öğrenemedi, oran 0,51. Katsayı 0,25 olunca 0,70, 1,0 olunca 0,74 oldu. Altı ipucu dizisi, ayrı tohum. Bu yüzden denemeli düzende de fark çıkmaması bekleniyor.
- Hız: tek süreçte karar başına yaklaşık 1 ms, kayıt yükleme dahil. Dört kollu ilk tasarım 11,84 milyon karar, tek işlemci süresi yaklaşık 3,3 saat.
- Komutlar: `python -X utf8 -m ufuk.brain_lab --check`, `--pilot` ve `--run -j 4`. `--run` commitlenmemiş kodla başlamaz, var olan sonucun üzerine yazmaz.

**Ön kayda ek, 25 Aralık 2026.** Asıl deney çalıştırılmadan önce yazıldı. Yukarıdaki dört kol, ana ölçü ve geçme koşulu aynen geçerlidir.

- **Neden:** İdeal ağ bugünkü katsayı sınırında öğrenemedi. Yalnız ilk iki düzenle olumsuz bir sonuç, yavaş kural ile yetersiz ağ yapısını ayıramaz.
- **Üçüncü düzen, hızlı:** Denemeli düzenin aynısı, öğrenmeye açık bütün bağlarda katsayı 0,25. Kalıtsal üst sınırın 10 katıdır. Değer, yukarıdaki ideal ağ denemesine bakılarak seçildi. Gerçek canlılarda denenmedi, sonuca göre değiştirilmeyecek. Doğrudan duyu–motor bağları kapalı, ağırlık değişimi en çok ±0,60 kalır.
- **Kapalı kol ortak:** Öğrenme kapalıyken katsayının etkisi yoktur. Hızlı düzen, denemeli düzenin kapalı koluyla karşılaştırılır. Böylece toplam beş kol olur.
- **Beklenen yön:** Öğrenme açıkken oran daha yüksek. İdeal ağdan küçük bir fark bekleniyor, çünkü canlıların ağları bu göreve göre kurulmadı.
- **Rolü:** Tanı içindir ve ikincildir. Aynı eşikle okunur (iki denizde fark en az 0,05, aralığın altı sıfırın üstünde), ama deneyi tek başına geçiremez.

| Denemeli | Hızlı | Okuma |
|---|---|---|
| Geçer | Fark etmez | Refleks gücünü evrime bırakan kural tasarlanır |
| Geçmez | Geçer | Öğrenme katsayısı sınırlayıcı. Dünya koşusu açılmaz, önce öğrenme kuralı değiştirilir |
| Geçmez | Geçmez | Katsayıyı bu düzeye artırmak yetmiyor. Dünya koşusu açılmaz, önce ağların yapısı incelenir |

- **Sınır:** Bu katsayı bugünkü genlerle ulaşılamaz. Hızlı düzenin geçmesi, canlıların bugün öğrendiğini göstermez.
- **Süre:** 14,8 milyon karar. Önceki 1 ms tahmini kayıt yüklemeyi de içeriyordu. Yeniden ölçüm: Python ile 0,35 ms, Rust çekirdeğiyle 0,04 ms. İki yol aynı sonucu verir. Dört süreçte yaklaşık 5 dakika.

### 2. Dengeyi üç parçaya ayırma

> **Sonuç, 25 Aralık 2026:** Yalnız kotasız kol çöktü, 14 / 14. Kotasız kol için yazılan tahmin yanlış çıktı. [Ayrıntılar](../GECMIS.md#yavru-alanlarının-üç-parçası). Aşağıdaki ön kayıt değiştirilmedi.

**Soru:** `nurseries` kuralının hangi parçası zooplanktonu koruyor?

- **Parçalar:** **K** kota, dört küçük grupta kalabalıkta bölünmeyi zorlaştıran formül. **E** zooplanktonun 6 yaş ve 19 enerjiyle erken bölünmesi. **S** zooplanktonun küçük yüzücülerden saklanması ve kaçması.
- **Düzen:** `V-Web3-{deniz}-155000-160000` kaydının 160.000. adımı, 160.000–162.000. Akışlar `162011`, `162029`, `162043`, `162061`, `162079`, `162097`, `162113`. İki deniz, kol başına 14 koşu. Diğer üç denge kuralı her kolda açık.

| Kol | Açık parçalar | Kayıt | Zooplankton için beklenen yön |
|---|---|---|---|
| Tam | K, E, S | Var, `V-Abl-full` | Karşılaştırma |
| Kotasız | E, S | Yeni, 14 koşu | Artar, en belirsiz tahmin |
| Erken bölünmesiz | K, S | Yeni, 14 koşu | Az düşer veya değişmez |
| Sığınaksız | K, E | Yeni, 14 koşu | Az düşer |
| Hiçbiri | — | Var, `V-Abl-no-nurseries` | Azaldığı biliniyor |

- **Ana ölçü:** 160.001–162.000 ortalama zooplankton sayısının, aynı deniz ve akıştaki tam kola oranının logaritması.
- **Sınama:** Üç yeni kolun her biri tam kolla Wilcoxon işaretli sıra testiyle karşılaştırılır. Üç sınama için sınır 0,05 / 3 = 0,0167.
- **Tekrar sayısı:** Çift farklarının standart sapması 0,05 olursa 14 çift yaklaşık %5'lik farkı %82 güçle yakalar. Sapma daha büyükse güç düşer. Anlamlı fark çıkmaması "etkisi yok" demek değildir, aralık da yazılır.
- **İkincil ölçüler:** 161.001–162.000 ortalaması, zooplanktonun tükendiği koşu sayısı, küçük yüzücü, ana canlı ve üretici sayısı. Kota kalkınca bekleyen canlılar ilk adımlarda birlikte bölünebilir, bu yüzden ikinci yarı ayrıca yazılır.
- **Karar:** Yalnız kotasız kolda çöküş olursa dengeyi kota taşıyor demektir. Sonraki adım, kotayı ölçeği ayarlanmış daha yumuşak bir eğriyle değiştirmektir. Kotasız kol ayakta kalırsa kotanın kaldırılması uzun koşuda sınanır.
- **Koşulardan önce uyumluluk:** Üç parça açıkken `V-Abl-full`, üçü kapalıyken `V-Abl-no-nurseries` kayıtlarının birkaçı adım adım aynı çıkmalı. Kapalı parça rastgele sayı çekmemeli. Eski kayıtlar aynı okuyucuyla açılmalı. Bu sağlanmadan koşu başlamaz.
- **Sınırlar:** 14 çift iki başlangıç durumundan gelir. Erken bölünme ile sığınağın kotasız ortamdaki ayrı etkileri bu düzende ölçülmez.
- **Maliyet:** 42 koşu, 84.000 adım, arşivde yaklaşık 1,5 GB. Git kopyasıyla yaklaşık 3 GB.

**Kod ve ön kayda ek, 25 Aralık 2026.** Hiçbir yeni koşu başlamadan yazıldı. Yukarıdaki düzen, ana ölçü ve sınama değişmedi. Kod: [ufuk/nursery_parts.py](../ufuk/nursery_parts.py).

- **Çöküş tanımı.** Ön kayıtta eksikti. Koşuların en az yarısında zooplankton 162.000. adımda sıfırsa o kol çökmüş sayılır.
- **Birden çok kol çökerse:** Kotasız kol başka bir kolla birlikte çökerse dengeyi tek başına kotaya bağlamayız.
- **Aralık:** Hodges–Lehmann merkezi ve işaretli sıra testinin tersinden gelen %98,3 aralığı. Üç sınamanın 0,0167 sınırıyla aynı kararı verir.
- **Ortak sınır:** Kota kalkınca 3.072 canlılık küçük canlı sınırı devreye girebilir. Sınıra dayanan koşu sayısı yazılır, çünkü o zaman kol tamamen sınırsız değildir.
- **Uyumluluk:** Sağlandı. `162011` akışında `V-Abl-full` ve `V-Abl-no-nurseries`, iki denizde baştan sona yeniden oynatıldı. Dört kaydın 2.000 adımının hepsi ve son durumları aynı çıktı. Kapalı parçaların rastgele sayı çekmediği testte doğrulanıyor.
- **Kurallar:** Tam kural eskisi gibi `nurseries` adıyla kaydedilir. Yeni kollar kalan parçaları `quota`, `early_split`, `refuge` adlarıyla yazar. Kayıt biçimi değişmedi.
- **Hızlı yol, 25 Aralık.** Koşular Rust çekirdeğiyle ve 50 adımda bir disk yazmasıyla yapılır. Kurallar ve sonuçlar aynıdır. `--check` dört eski kaydı hem Python hem Rust ile baştan sona karşılaştırır. Arşivlerken `162011` akışının altı koşusu Python ile, kalanı Rust ile yeniden oynatılır. `--python` bu yolu kapatır.
- **Sıra:** `--check`, `--run -j 4`, `--archive -j 4`, `--report`. `--run` commitlenmemiş veya bu sınamadan geçmemiş kodla başlamaz, biten koşuları atlar. `--report` 42 koşunun hepsi arşivde değilse sonuç göstermez.

## 26 Aralık deneyleri, ön kayıt

26 Aralık 2026 gecesi, koşulardan **önce** yazıldı. Beklenen yönler tahmindir. Ortak düzen: `V-Web3-{deniz}-155000-160000` kaydının 160.000. adımı, 160.000–162.000, yedi eski akış, iki deniz, kol başına 14 koşu. Karşılaştırma `V-Abl-full` kayıtlarıyla. Araç: [ufuk/series.py](../ufuk/series.py). Çöküş tanımı ve aralık yöntemi dengeyi üç parçaya ayırma deneyiyle aynıdır.

### Kota nasıl ve kimi sınırlamalı?

> **Sonuç, 26 Aralık 2026:** Beş tahmin de doğru çıktı. Yumuşak eğriler taşıdı, belirleyici olan küçük yüzücünün kotası. [Ayrıntılar](../GECMIS.md#kota-nasıl-ve-kimi-sınırlıyor). Aşağıdaki ön kayıt değiştirilmedi.

Bugünkü kota `1/(1+(N/ölçek)^10)` bölünmeyi sınırda neredeyse aniden kesiyor ve dört küçük gruba birden uygulanıyor. Erken bölünme ve sığınak her kolda açık.

| Kol | Kota | Zooplankton için beklenen |
|---|---|---|
| Üs 4 | Dört grupta, daha yumuşak | Çökmez |
| Üs 2 | Dört grupta, çok yumuşak | Çökmez, daha çok dalgalanır. En belirsiz tahmin |
| Yalnız küçük yüzücü | Eski eğri, yalnız küçük yüzücüde | Çökmez |
| Küçük yüzücü dışında | Eski eğri, öteki üç grupta | Çöker |
| Tepe avcı | Kota yok, 12 tepe avcı var | Çöker, avcı yeterince hızlı çoğalamaz |

- **Ölçek ayarı:** Yumuşak eğriler, 14 tam koşunun ortalama sayılarında (412,5, 137,8, 94,3, 157,0) eski eğriyle aynı bölünme olasılığını verir. Yalnız eğim değişir.
- **Ana ölçü:** Ortalama zooplanktonun tam kola oranının logaritması. Beş sınama, sınır 0,01. Karar çöküşe göre verilir.
- **İkincil:** Bütün grupların ortalaması, son 1.000 adımdaki dalgalanma (standart sapma / ortalama), tükenen gruplar, ortak sınıra dayanan koşular.
- **Karar:** Yumuşak bir eğri, hiçbir koşuda grup yitirmez, ortak sınıra dayanmaz ve çökmezse topluluğu taşıyor sayılır. Yalnız "küçük yüzücü dışında" kolu çökerse zooplanktonu küçük yüzücünün kotası koruyor demektir.

### Büyük süzücü

> **Sonuç, 26 Aralık 2026:** Zooplankton yaklaşık %17 azaldı, süzücü tutundu. [Ayrıntılar](../GECMIS.md#büyük-süzücü-ve-parazit). Aşağıdaki ön kayıt değiştirilmedi.

Yeni canlı ([ufuk/filterer.py](../ufuk/filterer.py)): yavaş ve büyük, yüzerken fitoplankton ile zooplanktonu birlikte süzer, tek av seçemez. 10 bireyle başlar.

- **Ana ölçü:** Ortalama zooplankton, tam kola göre. Tek sınama, sınır 0,05. Beklenen: azalır.
- **İkincil:** Üretici, ana canlı ve küçük yüzücü sayısı, dalgalanma, süzücünün sayısı.
- **Ayar:** Ayrı akışla (`162999`) iki denizde denendi. İlk değerlerle 1.000 adımda 10'dan 40'a çıkıp 40'lık yazılım tavanına dayandı. Tavan 200 yapıldı, başka değer değişmedi. İkinci denemede sayı 100 dolayında kendi kendine durdu. Zooplankton iki denemede de dalgalandı. Denemeler arşivlenmedi, sonuçlara katılmaz.

### Beyinde yol

> **Sonuç, 26 Aralık 2026:** Ana düzen iki denizde de geçti, bugünkü öğrenme hızı geçmedi. [Ayrıntılar](../GECMIS.md#beyinde-yol). Aşağıdaki ön kayıt değiştirilmedi.

Beyin laboratuvarında dönüşü besleyen hücreler susuyordu. [ufuk/brain_path.py](../ufuk/brain_path.py) aynı 296 canlının kopyalarına ışınlardan dönüşe giden dört ara hücre ekler. Bağların başlangıç değerleri birbirini götürür, yönü ancak öğrenme verebilir. Görev, ipuçları, denemeler ve ölçü aynıdır.

- **Düzenler, 2 × 2:** Dönüşe giren eski bağlar açık veya kapalı. Öğrenme katsayısı bugünkü üst sınır (0,025) veya 0,25. Her biri kendi öğrenmesiz koluyla karşılaştırılır.
- **Ana karşılaştırma:** Eski bağlar açık, katsayı 0,25. Geçme koşulu eskisi gibi: fark iki denizde de en az 0,05 ve aralığın altı sıfırın üstünde. Beklenen: geçer. Elle kurulmuş ağ bu katsayıda 0,70 almıştı.
- **Okuma:** Ana düzen geçerse eksik olan yapıdır. Yalnız eski bağlar kapalıyken geçerse eski bağlar da engeldir. İkisi de geçmezse öğrenme kuralı yeniden ele alınır. 0,025 geçmezse bugünkü katsayı sınırı da engeldir.
- **Sınır:** Yol elle eklenir. Sonuç, evrimin bu yolu kurabildiğini göstermez.

### Zehirli bitki ve tat öğrenme

> **Sonuç, 26 Aralık 2026:** İki tahmin de doğru çıktı, etkinin çoğu Boğazlar'dan geldi. [Ayrıntılar](../GECMIS.md#zehirli-bitki-ve-tat-öğrenme). Aşağıdaki ön kayıt değiştirilmedi.

Gecenin ilk deneylerinden sonra, bu deneyin koşularından **önce** yazıldı.

**Neden:** Beyinde yol deneyi canlıların bir ipucunu öğrenebildiğini gösterdi. Dünyada ise ışınlar yalnız bitkiyi gösterir ve bitki hep iyidir, yani öğrenecek bir şey yoktur. Bu kural anlamı değişen bir ipucu ekler ([ufuk/toxin.py](../ufuk/toxin.py)).

- **Zehir:** Üç bitki türünden biri zehirlidir, taşıyıcı 400 adımda bir değişir. Zehirli öğün, kazandırdığı enerjinin 1,6 katını harcatır. Yalnız ana canlıları etkiler.
- **Tat öğrenme:** Hastalanan canlı o türü bir süre görmezden gelir ve yemez. Bir hastalık 61 adımlık kaçınma bırakır, tekrarı uzatır. Bilgi bir ömre aittir. Bu, sinir ağından ayrı basit bir bellektir. Beyindeki öğrenmenin dünyada işe yaradığını göstermez.
- **Kollar:** Zehir, zehir ve tat öğrenme. Kol başına 14 koşu, aynı ortak düzen.
- **Ana ölçü:** Ortalama ana canlı sayısı. Zehir tam kolla, öğrenme aynı zehirli kolla karşılaştırılır. İki sınama, sınır 0,025.
- **Beklenen:** Zehir azaltır, öğrenme zehirli dünyada artırır.
- **İkincil:** Zehirli öğünlerin payı, üretici ve küçük canlı sayıları.
- **Ayar:** Ayrı akışla (`162999`) iki denizde denendi, ilk değerler değiştirilmedi. O denemede öğrenen kolda zehirli öğün payı daha düşüktü. Denemeler sonuçlara katılmaz.

### Yumuşak kotayla uzun koşu

> **Sonuç, 26 Aralık 2026:** Taşıdı, ama ana canlı 6 çiftin 6'sında azaldı. [Ayrıntılar](../GECMIS.md#yumuşak-kota-uzun-sürede-ve-başka-başlangıçlarda). Aşağıdaki ön kayıt değiştirilmedi.

Üs 2 kolunun 2.000 adımda topluluğu taşıdığı görüldükten sonra, uzun koşudan **önce** yazıldı.

- **Düzen:** `V-Kota-soft2` ve `V-Abl-full` kayıtlarının 162.000. adımı, 162.000–168.000. Akışlar `162011`, `162029`, `162043`, iki deniz, 6 çift, 12 koşu. Yeni rastlantı akışı verilmez.
- **Ana soru:** Yumuşak kolda bir grup yitiriliyor veya ortak sınıra dayanılıyor mu? İkisi de hiçbir koşuda olmazsa eğri 8.000 adımda da taşıyor sayılır. Beklenen: taşır.
- **İkincil:** 165.001–168.000 ortalamaları ve dalgalanma, eski kotaya oranla. Altı çift az olduğu için sınama yapılmaz.

### Kota başka başlangıçlarda

> **Sonuç, 26 Aralık 2026:** İki tahmin de 10 çiftin 10'unda doğru çıktı. [Ayrıntılar](../GECMIS.md#yumuşak-kota-uzun-sürede-ve-başka-başlangıçlarda). Aşağıdaki ön kayıt değiştirilmedi.

Kota ve uzun koşu sonuçları görüldükten sonra, bu deneyin koşularından **önce** yazıldı ([ufuk/other_starts.py](../ufuk/other_starts.py)).

**Neden:** Kota bulgularının hepsi 160.000. adımdaki aynı iki dünyadan geliyor. Akış değişse de başlangıç aynı.

- **Düzen:** `V-Bal4` kayıtlarının 168.000, 176.000, 184.000, 192.000 ve 200.000. adımları, iki deniz, 2.000 adım. Akışlar 22 Aralık'taki ön kayıttan: `163003`, `163019`, `163027`, `163061`, `163063`.
- **Kollar:** Eski kota, yumuşak kota (üs 2), kota küçük yüzücü dışında. 30 koşu, üç kol da aynı akışı alır.
- **Ana ölçü:** Ortalama zooplankton, eski kotaya oranla. 10 çift, iki sınama, sınır 0,025.
- **Beklenen:** Yumuşak kolda hiçbir grup yitirilmez ve sınıra dayanılmaz. Küçük yüzücünün kotası kalkınca zooplankton tükenir.
- **Sınırlama:** Bir denizin beş başlangıcı aynı uzun koşunun devamıdır, bütünüyle bağımsız değildir.

### Parazit

> **Sonuç, 26 Aralık 2026:** Azalma bekleniyordu, ana canlı sayısında fark bulunmadı. [Ayrıntılar](../GECMIS.md#büyük-süzücü-ve-parazit). Aşağıdaki ön kayıt değiştirilmedi.

Aşağıdaki 22 Aralık ön kaydı geçerlidir. Eksik dört koşu tamamlanıp sonuç okunur.

### Zehri beyinle öğrenmek

> **Sonuç, 26 Aralık 2026:** Öğrenen devre ana canlıyı artırdı ve zehirli öğün payını düşürdü. Bugünkü hızda nüfusa etki bulunmadı. [Ayrıntılar](../GECMIS.md#zehri-beyinle-öğrenmek). Aşağıdaki ön kayıt değiştirilmedi.

26 Aralık 2026 sabahı, bu deneyin koşularından **önce** yazıldı ([ufuk/palate.py](../ufuk/palate.py)).

**Soru:** Laboratuvarda işe yarayan öğrenme, dünyada zehirden kaçınmayı sağlayabilir mi?

- **Neden dönüşe değil yeme kararına bağlı?** Dünyada canlıyı bitkiye götüren, beyinden güçlü doğuştan bir refleks var. Erişilen bitki de kendiliğinden yeniyor. Dönüşü değiştiren bir devre zehirli öğünü önleyemezdi.
- **Devre:** Her ana canlıda, beyninin yanında 6 ara hücre. Laboratuvardaki hücreler, bağ değerleri ve öğrenme kuralı aynen kullanılır. Her bitki türü iki hücreyi besler. Biri yeme kararını artırır, öteki azaltır. Başta birbirlerini götürürler, canlı doğuştan iştahla hemen her şeyi yer.
- **Öğrenme:** Öğünün tadı 20 adım sürer. Bu sürede devre, öğünün net enerjisinin canlının kendi beklentisinden farkını duyar. Hangi türün zehirli olduğu canlıya söylenmez. Reddedilen türe yönelmez ve onu yemez, elle yazılmış tat belleğinin gücü de aynıdır.
- **Kollar:** Öğrenmeyen devre (katsayı 0), öğrenen devre (0,25, laboratuvardaki hızlı düzen), bugünkü hızla öğrenen devre (0,025). Kol başına 14 koşu, 42 yeni koşu, aynı ortak düzen. `V-Zehir-yalniz` ve `V-Zehir-tat` kayıtları arşivden okunur.
- **Ana karşılaştırma:** Ortalama ana canlı sayısı, öğrenen devre ile öğrenmeyen devre. Yanında bugünkü hız ile öğrenmeyen devre ve öğrenmeyen devre ile yalnız zehir. Üç sınama, sınır 0,0167.
- **Beklenen:** Öğrenen devre artırır. Bugünkü hız daha az artırır, en belirsiz tahmin. Öğrenmeyen devre yalnız zehirden belirgin ayrılmaz.
- **İkincil:** Zehirli öğünlerin payı, elle yazılmış tat belleğine oran (sınama yok), üretici ve küçük canlı sayıları, deniz başına sonuç.
- **Okuma:** Öğrenen devre artırır ve zehirli öğün payını düşürürse laboratuvardaki öğrenme dünyada da işe yarıyor demektir. Pay düşer ama nüfus değişmezse canlılar öğrenmiş, bu nüfusa yansımamıştır.
- **Ayar:** İştah önce 0,50 yazıldı. Devrenin cevabı en çok 0,40 olduğu için tek canlılık denemede 0,25'e, deneme payı 0,30'dan 0,15'e indirildi. Sonra ayrı akışla (`162999`) iki denizde denendi, başka değer değişmedi. O denemede iki öğrenen kol da zehirli türden kaçındı. 162.000. adımdaki ana canlı sayısı ise tek çiftte denizler arasında ters yönde çıktı: hızlı öğrenen ve öğrenmeyen, Boğazlar'da 444 ve 228, Ufuk'ta 72 ve 520. Ayar buna göre değiştirilmedi. Denemeler sonuçlara katılmaz.
- **Sınırlar:** Devre elle eklenir, genlerde yoktur ve yavruya geçmez. Hücrelerinin enerji bedeli yok. Sonuç, evrimin böyle bir devre kurabildiğini göstermez.

## Sıradaki üç deney, ön kayıt

> **23 Aralık 2026 durumu.** Aşağıdaki ön kayıt değiştirilmedi. Parazitin 14 koşusundan 10'u tamam. "Farklı başlangıçlarla yavru alanları" yerine yukarıdaki parçalara ayırma deneyi önerildi. Tepe avcıyla uzun koşu ondan sonraya bırakıldı. İkisi de başlamadı.

22 Aralık 2026, koşulardan **önce** yazıldı. Diğer bütün ölçüler ikincildir.

| Deney | Başlangıç ve düzen | Ana ölçü | Beklenen yön |
|---|---|---|---|
| Tepe avcıyla uzun koşu | `V-Abl-{full,apex}` kayıtlarının 162.000. adımı. Akışlar `162011`, `162029`, `162043`, `162061`. İki deniz, 8 çift, 162.000–172.000 | 167.001–172.000 ortalama küçük yüzücü sayısı | Tepe avcı varken az |
| Farklı başlangıçlarla yavru alanları | `V-Bal4` kayıtlarının 168.000, 176.000, 184.000, 192.000 ve 200.000. adımı. İki deniz, 10 çift, her biri 2.000 adım. İki kol da `--rearrange` ile aynı yeni akışı alır | Ortalama zooplankton sayısı | Yavru alanları olmadan az |
| Parazit | `V-Web3` kaydının 160.000. adımı. Yedi eski akış, iki deniz, 14 çift, 160.000–162.000. Karşılaştırma `V-Abl-full` kayıtlarıyla | Ortalama ana canlı sayısı | Parazit varken az |

- **Tepe avcı dengelendi mi?** Bir koşuda 169.001–172.000 ortalaması, 166.001–169.000 ortalamasından en çok %15 farklıysa o koşu dengelenmiş sayılır. Kaç koşuda böyle olduğu yazılır.
- **Uzun koşu yeni bir rastlantı akışı almaz.** 160.000–162.000 arasındaki farklar başlangıca taşınır. Bu yüzden sonuç 12.000 adımlık etkinin son bölümüdür.
- **Farklı başlangıçlar tam bağımsız değildir.** Her denizde beş başlangıç aynı geçmişin 8.000 adım arayla alınmış hâlleridir.
- **Yeni akışlar:** 168.000 için `163003`, 176.000 için `163019`, 184.000 için `163027`, 192.000 için `163061`, 200.000 için `163063`. İki denizde aynı.
- **Parazit ayarı** sabitlendi. Ayrı bir akışla (`162999`) iki denizde 1.000 adımlık denemede parazit 12 konakla başladı, 11 ve 15 konakla bitti. İlk değerler değiştirilmedi. Tek çiftlik bu denemede 161.000. adımdaki ana canlı sayısı Boğazlar'da 198 yerine 173, Ufuk'ta 200 yerine 152 oldu. Deneme arşivlenmedi, sonuçlara katılmaz.

## Sırada

[26 Aralık deneyleri](#26-aralık-deneyleri-ön-kayıt) bitti. Sonuçlarından çıkan adımlar, hiçbirinin ön kaydı henüz yazılmadı:

1. **Öğrenmeyi evrime açmak.** Devre dünyada işe yaradı, ama elle eklendi ve öğrenme hızı elle seçildi. Hız kalıtsal yapılır, bugünkü değerden başlar ve üst sınırı yükseltilir. Zehirli dünyada kendiliğinden artıp artmadığına bakılır. Karşılaştırma zehirsiz dünyadır. Seçilimi görmek için uzun koşu gerekir.
2. **Yumuşak kotanın bedeli.** Ana canlı uzun koşuda neden azaldı? Daha çok akışla ve sınamayla ölçülür.
3. **Tat öğrenmenin genelliği.** Etki Ufuk'ta çok küçüktü. Başka başlangıçlarda ve taşıyıcının başka değişme hızlarında sınanır.

## Adaylar

Sıra önem sırasıdır, değiştirilebilir.

| Fikir | Ne katar | Neye bakarız | Zorluk |
|---|---|---|---|
| İkinci bir zooplankton türü | Aynı besin için rekabet, zincirde yedek bir halka | İki türün birlikte kalması, zooplanktonun tükenmesi | Orta |
| Hastalık | Yakın temasla yayılan ölüm, sürü olmanın bedeli | Sürü desteği özelliğinin yönü, nüfus çöküşleri | Orta |
| Temizlikçi canlı | Paraziti yiyerek konakla ortak yaşar | Parazitli birey oranı | Zor. Parazitin etkisi bulunmadığı için önce parazit güçlenmeli |
| Küçük gruplara sinir ağı | Küçük canlılar da davranış geliştirebilir | Kaçış başarısı, adım başına süre | Zor, koşuyu yavaşlatır |

## Eklenenler

Etki sütunu yalnızca eşleştirilmiş koşulardan gelir. Çift sayısı azsa sonuç bir ipucudur, kanıt değildir.

| Eklenti | Başladığı adım | Eşleşen çift |
|---|---:|---:|
| İlk besin ağı | 77.000 | 1 |
| Dört küçük grup ve yeni av kuralları | 150.000 | 2 |
| Bölünme, sığınak ve sınırlı algı | 150.000 | 2 |
| Geniş nüfus sınırları | 160.000 | 14 |
| Savunma: kamuflaj, kaçış, sürü | 160.000 | 14 |
| Yavru alanları | 160.000 | 2 |
| Besin değiştirme | 160.000 | 2 |
| Sürü ve ava katılma | 160.000 | 2 |
| Üreme alanı | 160.000 | 2 |
| Yalnız kamuflaj | 160.000 | 14 |
| Tepe avcı | 160.000 | 14 |
| Dört kuralın tek tek çıkarılması | 160.000 | her biri 14 |
| Parazit | 160.000 | 14 |
| Büyük süzücü | 160.000 | 14 |
| Yumuşak kota | 160.000 | 14, ayrıca 10 başka başlangıç |
| Zehirli bitki | 160.000 | 14 |
| Tat öğrenme, zehirli dünyada | 160.000 | 14 |
| Öğrenen devre, zehirli dünyada | 160.000 | 14 |

## Bir fikri eklerken

1. Kural açılıp kapanabilir olsun. Kapalıyken eski koşular birebir tekrar etsin.
2. Kısa bir deneme yap: 2 deniz, 1 akış, 1.000 adım. Bir grup hemen yok oluyorsa kuralı düzelt.
3. Asıl deneyde her denizde en az 7 akış kullan. Her akışta eklentisiz ve eklentili koşu aynı kayıttan başlasın.
4. Bakılacak ana ölçüyü koşulardan **önce** buraya yaz.
5. Koşuları `python -m ufuk.freeze_run` ile arşivle. `ufuk/effects.py` içindeki `ADDITIONS` listesine bir satır ekle ve `python -X utf8 -m ufuk.effects` çalıştır.
6. Fikri **Eklenenler** tablosuna taşı, sonucu GECMIS.md içine yaz.
