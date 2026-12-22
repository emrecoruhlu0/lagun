# Eklenebilecekler listesi

[Eklediklerimizin etkisi](Etkiler.html) · [Deney geçmişi](GECMIS.md) · [Kodun haritası](MIMARI.md)

Yeni fikirler buraya yazılır. Bir fikir eklendiğinde **Eklenenler** tablosuna taşınır ve etkisi [Etkiler.html](Etkiler.html) sayfasına girer.

## Son deney

### Tepe avcı ve denge kurallarının çıkarma deneyi

22 Aralık 2026. Kod `1106568`. Sonuçlar [GECMIS.md](GECMIS.md) ve [Etkiler.html](Etkiler.html) içinde.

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

## Sıradaki üç deney, ön kayıt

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

Yavru alanları dengeyi taşıyor. Besin değiştirme ve üreme alanının 2.000 adımda etkisi görülmedi. Sıradaki adım tepe avcıyla daha uzun bir koşu, en az 10.000 adım: nüfusu dengeleniyor mu? Ardından aşağıdaki adaylar.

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
| Tepe avcı | 160.000 | 14 |
| Dört kuralın tek tek çıkarılması | 160.000 | her biri 14 |

## Bir fikri eklerken

1. Kural açılıp kapanabilir olsun. Kapalıyken eski koşular birebir tekrar etsin.
2. Kısa bir deneme yap: 2 deniz, 1 akış, 1.000 adım. Bir grup hemen yok oluyorsa kuralı düzelt.
3. Asıl deneyde her denizde en az 7 akış kullan. Her akışta eklentisiz ve eklentili koşu aynı kayıttan başlasın.
4. Bakılacak ana ölçüyü koşulardan **önce** buraya yaz.
5. Koşuları `python -m ufuk.freeze_run` ile arşivle. `ufuk/effects.py` içindeki `ADDITIONS` listesine bir satır ekle ve `python -X utf8 -m ufuk.effects` çalıştır.
6. Fikri **Eklenenler** tablosuna taşı, sonucu GECMIS.md içine yaz.
