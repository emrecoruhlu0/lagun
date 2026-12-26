# Lagün

## Denemek için

- **Lagun.html** tarayıcıda doğrudan açılan bağımsız bir kayıttır. 62 numaralı başlangıcın 3.000 adımını içerir. İlk açılış için güncel bir Chrome veya Edge yeterli. Grafiğe tıkla, bir canlı seç ve Takip et düğmesine bas.
- **Lagun.cmd** Windows'ta Python ve NumPy ile yeni bir deney başlatır. Sunucu yalnızca bu bilgisayarı dinler. Açılan konsol penceresini kapatınca deney durur. Tarayıcı açılmazsa konsoldaki yerel adresi aç.
- **Lagun.mp4** 35 saniyelik hızlandırılmış örnektir. İlk 200 adımda saniyede 20 adım, sonrasında saniyede 120 adım gösterir. İlk bölümde 1 numaralı avcıya yakınlaşır.

Bu bilgisayarda test edilen ortam Python 3.13 ve NumPy 2.2.6. Canlı deney için ek bir bulut hizmeti veya GPU gerekmez. Başka bir bilgisayarda önce arşivi tamamen çıkar. Python kuruluyken NumPy eksikse terminalde `python -m pip install numpy` çalıştır.

## İlk deney önerisi

1. Lagun.cmd dosyasını aç. Süreyi hızlandırmak için oynat hızını artır. Bir canlıya tıklamak zamanı durdurur ve görüş alanını gösterir. Kaydırma tekeri ile yakınlaş, sürükleyerek gezin. Haritanın karşılıklı kenarları birbirine bağlıdır.
2. Anı kaydet düğmesi o anki dünyayı, yumurtaları, beyinleri ve iki rastgele sayı üreticisinin durumunu saklar. Kayıt tek yuvalıdır, yalnızca açık sunucu oturumunda yaşar. Kaydettiğin anı yeni bir kayıtla değiştirebilirsin.
3. Deney menüsünde sürüyü kapatıp Bu dünyaya uygula düğmesine bas. Bir süre ilerle ve avcı sayısını not et. Geri yükle ile aynı ana dön, aynı adım sayısını sürü açıkken izle. Olaylar ayrıştıkça sonraki rastgele seçimler de ayrışır.
4. Bir birey seç. Soy kur o bireyin genomunu kendi grubunun bütün kurucularına kopyalar. Aynı tohumla yeni dünya başlatır. Karşı grup 500. tur başlangıç kaydından gelir. Enerji, yaş ve görsel bellek izleri aktarılmaz. Başlangıçtaki birey sayıları 24 av ve 5 avcıdır.
5. Genomu indir ile bir canlıyı JSON olarak sakla. Başka bir oturumda Deney → Yeni dünya → Kayıtlı genom kullan ile geri al. Bir defada bir grubun genomu yüklenebilir. Dosya, bütün deneyin kaydı değildir.
6. Kamera düğmesi su alanını PNG olarak indirir. Boşluk oynatır ve duraklatır. Sağ ok tek kare ilerletir. Kayıt iki adımda bir örneklenir, görüntü araları konum ve yön açısından yumuşatılır. Canlı modda tek kare tek adımdır. Normal hız saniyede 16 adımı hedefler.

## Neler evrimleşiyor?

Av ve avcı rolleri korunur. The Bibites'in yerel şablonlarındaki sürü, beslenme ve rezerv fikirlerinden esinlenen bu model kendi kurallarıyla çalışır. Bibites dosyalarını kullanmaz.

- Vücut boyutu erişim, azami hız ve enerji giderini etkiler. Yavru yetişkin boyutunun %62'siyle doğar. 45 adımda olgunlaşır.
- Midedeki besin zamanla enerjiye dönüşür. 125 üzerindeki enerjinin bir kısmı %90 verimle yağ rezervine aktarılır. Enerji 65'in altına düşünce rezerv devreye girer.
- Et eğilimi bitkiden ve leşten alınan enerjiyi değiştirir. 0,8 üzerindeki canlılar bitki yemez. 0,1 üzerindeki canlılar yeterince açken leş yiyebilir. Yalnızca avcı rolünde, et eğilimi en az 0,45 olan canlılar avlanabilir. Leş enerjisi kurbandan aktarılan av enerjisi düşüldükten sonra hesaplanır. Leşler 90 adım içinde çözünür.
- Sürü eğilimi aynı roldeki yakın komşulara yönelme, hizalanma ve çok yaklaşınca uzaklaşmayı dengeler. Komşuluk en fazla 5 birim.
- Boyut, et ve sürü eğilimleri, yağ kapasitesi, görme, hareket, ömür, mutasyon oranı ve beyin kalıtsaldır. Sabit çevre kuralları arasında mevsim, sindirim aralığı ve kuluçka vardır.
- Avlar 75, avcılar 105 enerji yatırır. Yumurtalar sırasıyla 14 ve 22 adım sonra açılır. Ebeveyn ölse bile yumurta gelişir. Yumurtalar saldırıya açık değildir. Sayımlar çıkan yavrulara dayanır.
- Artan nüfus üreme için gereken enerjiyi yükseltir. Rol başına yumurtalar dahil üst sınır 180, bitki sınırı 250. Dışarıdan hayvan eklenmez. Filizlenme koşulları göstergesi mevsimi gösterir. Besin bolluğu, büyüme miktarına uygulanan ayrı bir çarpandır.

## Deney sonuçları

62 numaralı kayıtta 3.000. adımda 37 av, 15 avcı, 199 bitki ve bir yumurta vardı. 326 av, 17 avcı yumurtadan çıktı. 305 başarılı avlanma ve 256 leşten beslenme kaydedildi. En ileri kuşak avlarda 8, avcılarda 4 oldu. Yüksek kuşak sayısı tek başına başarı ölçütü değildir.

Ayar denemelerinde kullanılan 62–65 dışında altı başlangıç seçildi. Tabloda 3.000 adım sonunda her iki grubunda da en az bir canlı bulunan koşular sayılıyor. İki grup ve tüm yumurtalar tükenirse koşu erken biter.

| Başlangıç | Tam model | Sürü kapalı | Leş kapalı |
|---|---:|---:|---:|
| 72 | 72 / 4 | 58 / 6 | 104 / 5 |
| 73 | 81 / 0 | 0 / 0 | 80 / 3 |
| 74 | 89 / 5 | 50 / 0 | 77 / 3 |
| 75 | 36 / 9 | 136 / 0 | 117 / 0 |
| 76 | 13 / 5 | 18 / 4 | 75 / 4 |
| 77 | 18 / 8 | 63 / 10 | 93 / 2 |
| İki grubun birlikte kaldığı koşu | 5/6 | 3/6 | 5/6 |

Hücrelerde av / avcı sayısı bulunur. 73 numaralı sürüsüz koşuda 2.445. adımda tüm hayvanlar tükendi. Testlerde 180 sınırına ulaşılmadı. Tam modelde son 750 adımda 6 koşunun 4'ünde yeni avcı çıktı. Bir başlangıç düzeninde iyi çalışan özellik diğerinde aynı sonucu vermeyebilir. Bu kısa karşılaştırma nedensel bir genelleme veya kalıcı denge kanıtı değildir.

## Yeniden üretme

Komutları proje klasöründe çalıştır. Aynı adla kayıt veya rapor üretmek önceki çıktının üzerine yazar.

```powershell
python cekirdek/lagoon_view.py --seed 62
python cekirdek/lagoon_view.py --seed 62 --steps 3000 --interval 2 --export yeni-kayit.html
python cekirdek/lagoon_trials.py --steps 3000 --seeds 72 73 74 75 76 77 --workers 5 --out yeni-sonuc
python run_tests.py test_lagoon
```

lagoon-results.csv koşu sonuçlarını, lagoon-results-history.csv her 100 adımda alınan ölçümleri içerir. late_ alanları son dörtte birlik bölümdeki olayları gösterir. İlerleme hızı yalnızca oynatmayı etkiler. Birden çok dünya için ayrı süreçler kullanılır. Yerel 500. tur verisi arena-500.pkl güvenilir proje kaydıdır. Dışarıdan gelen pickle dosyalarını onun yerine koyma. Genom paylaşımı için doğrulanan JSON biçimini kullan.

Geliştirme sırasında check_lagoon_ui.py ile iki arayüz, record_lagoon.py ile video üretimi sınanabilir. Bunlar için Playwright ve Chromium, video için ayrıca FFmpeg gerekir.
