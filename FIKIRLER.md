# Eklenebilecekler listesi

[Eklediklerimizin etkisi](Etkiler.html) · [Deney geçmişi](GECMIS.md) · [Kodun haritası](MIMARI.md)

Yeni fikirler buraya yazılır. Bir fikir eklendiğinde **Eklenenler** tablosuna taşınır ve etkisi [Etkiler.html](Etkiler.html) sayfasına girer.

## Sırada

### 1. Tepe avcı

- **Ne:** Küçük yüzücülerle beslenen, sayıca az, ayrı bir avcı grubu.
- **Neden:** Ana canlılar enerjilerinin yalnızca %0,6 kadarını birbirini avlayarak alıyor (160.000–200.000, iki deniz). Zincirin üst basamağı neredeyse boş.
- **Beklenen etki:** Küçük yüzücüler azalır. Onların yediği zooplankton artar. Zooplankton artınca fitoplankton azalabilir. Bu bir tahmin, deneyle sınanacak.
- **Bakılacak ölçüler:** Dört küçük grubun nüfusu, üretici sayısı, ana nüfus, yaşayan grup sayısı.
- **Risk:** Avını tüketip kendisi de yok olabilir. Bu yüzden önce kısa bir deneme yapılır.
- **Karar bekleyen:** Avcı küçük canlılar gibi basit kurallarla mı yaşasın, yoksa ana canlılar gibi sinir ağı mı taşısın? Öneri: önce basit kurallar. Etkisi daha kolay ayırt edilir ve koşu yavaşlamaz.

## Adaylar

Sıra önem sırasıdır, değiştirilebilir.

| Fikir | Ne katar | Neye bakarız | Zorluk |
|---|---|---|---|
| Parazit | Kalabalık grupları sınırlar, konağın enerjisini azaltır | Yoğunluk ile ölüm ilişkisi, ana nüfusun dalgalanması | Orta |
| İkinci bir zooplankton türü | Aynı besin için rekabet, zincirde yedek bir halka | İki türün birlikte kalması, zooplanktonun tükenmesi | Orta |
| Hastalık | Yakın temasla yayılan ölüm, sürü olmanın bedeli | Sürü desteği özelliğinin yönü, nüfus çöküşleri | Orta |
| Büyük süzücü | Fitoplankton ve zooplanktonu toplu tüketir | Üretici sayısı, zooplankton nüfusu | Orta |
| Bitkinin savunması | Yenmesi zor yosun, otlayan ile bitki arasında yarış | Bitkisel besinlerin payı, besin çeşitliliği | Orta |
| Temizlikçi canlı | Paraziti yiyerek konakla ortak yaşar | Parazitli birey oranı | Zor, önce parazit gerekir |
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

## Bir fikri eklerken

1. Kural açılıp kapanabilir olsun. Kapalıyken eski koşular birebir tekrar etsin.
2. Kısa bir deneme yap: 2 deniz, 1 akış, 1.000 adım. Bir grup hemen yok oluyorsa kuralı düzelt.
3. Asıl deneyde her denizde en az 7 akış kullan. Her akışta eklentisiz ve eklentili koşu aynı kayıttan başlasın.
4. Bakılacak ana ölçüyü koşulardan **önce** buraya yaz.
5. Koşuları `python -m ufuk.freeze_run` ile arşivle. `ufuk/effects.py` içindeki `ADDITIONS` listesine bir satır ekle ve `python -X utf8 -m ufuk.effects` çalıştır.
6. Fikri **Eklenenler** tablosuna taşı, sonucu GECMIS.md içine yaz.
