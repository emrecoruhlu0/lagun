# Boğaz deneyi · Ölçüm planı

15 Aralık 2026 gecesi, ana seri başlamadan önce kaydedildi. Aşağıdaki sayılar yapay yaşam modeli için tasarım seçimleridir. Doğadaki türler için geçerli eşikler olarak yorumlanamaz.

## Ortak geçmiş

- Ana seri 120–131 arasında 12 ayrı başlangıç tohumu içerir. Deneme ayarlarında kullanılan 73 ve 74 bu seride yoktur. Başarısız, tek koyu boşalan ve tamamen sönen koşular kayıtta kalır.
- Her iki koyda aynı başlangıç genomuna sahip 29 canlı bulunur. Çevre için en iyi değer batıda 0,10 ve doğuda 0,90'dır. Ek enerji maliyeti adım başına 0,65 × (özellik − hedef)² olur. Duvar yoktur. Bitkiler geçişi engellemez.
- İlk 35.999 adımda koylar birbirine kapalıdır. Bir canlı kendi kendisiyle, ebeveyniyle, yavrusuyla veya kardeşiyle eşleşemez. Eşler komşular arasından rastgele seçilir. Mesafe en fazla 10 birimdir. Çiftin kabul olasılığı exp(−fark² / (2 × tolerans₁ × tolerans₂)) olur. İki ebeveyn de 40 enerji verir. Kuluçka 16 adımdır.
- Tercihin çevreye uyum sağlayan özelliğe bağlı olması bir model varsayımıdır. Çevre özelliği ve bağımsız sinyal ayrı ayrı altışar kalıtsal değerin ortalamasıdır. Tolerans 0,135 ile başlar ve mutasyon geçirebilir. Aktif avcılık ana deneyde kapalıdır. Doğal ölüm, leş ve bitki tüketimi açıktır.

## Temas deneyi

Her tohum için aynı canlılar, yumurtalar ve rastgele sayı üreteçleri dört kola kopyalanır. İlk karışma 36.000. adımın başındadır. Canlılar 180 adımda bir iki koya yeniden dağıtılır. Yumurtalar yerinde kalır. Son ölçüm 48.000. adımdadır. Her kolda aynı karışma takvimi vardır. İlk farklı karardan sonra rastgele sayıların kullanım sırası ayrışabilir.

| Kol | Eş seçiminde kullanılan fark | Temas sonrası çevre |
| --- | --- | --- |
| linked | Çevre özelliği | Her iki koyda 0,50 |
| random | Her uygun karşılaşma kabul edilir | Her iki koyda 0,50 |
| independent | Çevreden bağımsız kalıtsal sinyal | Her iki koyda 0,50 |
| gradient | Çevre özelliği | 0,10 ve 0,90 korunur |

## Önceden belirlenmiş tanı

Her 100 adımda yeniden ölçülür. Çevre özelliği 0,50 altı ve üstü (eşitlik üst grupta) yalnızca gözlem içindir. Kimlik, grup, renk ve kurucu koyu eş seçimini belirlemez. İki grubun varlığı, iki tür oluştuğu anlamına gelmez. Modelde türleşme kaydı için beş koşulun 1.200 adım boyunca kesintisiz sürmesi gerekir.

1. Her grupta en az altı yetişkin bulunur. Grup ortalamaları en az 0,35, içte kalan yüzde 80'lik dilimlerin kenarları en az 0,08 ayrıdır.
2. Akraba olmayan tüm olası yetişkin çiftlerinden hesaplanan 1 − gruplar arası ortalama kabul olasılığı / grup içi ortalama kabul olasılığı en az 0,85'tir.
3. Temastan sonra son 2.000 adımda en az 20 gruplar arası karşılaşma, 12 ayrı karşıt grup çifti ve her grupta en az sekiz grup içi başarılı çiftleşme görülmüştür.
4. Aynı pencerede gerçek kabul oranlarından hesaplanan 1 − gruplar arası oran / grup içi oran en az 0,85'tir. Eksik ölçüm olumlu kanıt sayılmaz.
5. Her iki grupta da soy ağacının iki kolunda en az iki tam temas sonrası nesil bulunan en az bir yetişkin yaşamaktadır.

Bir koşul kaybolursa güncel türleşme durumu düşer. İlk doğrulama zamanı saklanır. Sonuçlarda deney sırasında bir kez eşiği aşanlar ve son adımda hâlâ aşanlar ayrı verilir. Kısa süreli düşüş tek başına soyların birleştiğini kanıtlamaz. Tekrarlar arasındaki birim başlangıç tohumudur. Aynı tohumun dört kolu bağımsız tekrar sayılmaz.

## Tekrarlama

Simu klasöründe Python ve NumPy ile çalışır.

    python -X utf8 -m reef.branches ana --workers 4

Aynı klasörde tamamlanmış kayıtlar varsa atlanır. Tekrar hesaplamak için yeni bir klasör adı verilebilir. Her dosyada ortak geçmişin sağlama değeri, ayarlar, örnekler ve başarılı karşılaşmalar bulunur. Tekrarlanabilirlik için aynı Python ve NumPy sürümleri tercih edilmeli.
