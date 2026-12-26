# NeuroEcosystem deney laboratuvarı

Sinir ağıyla karar veren, üreyen ve mutasyon geçiren yapay canlıların 2B labirentten 3B denize uzanan evrim deneyi. Aşağıdaki görüntülerin hepsi simülasyon kayıtlarından alındı.

![Turuncu iki avcı aynı balona yaklaşıyor, 77.618. adım](medya/av-ani.gif)

*Ortak av, 77.618. adım. İki avcı aynı hedefi paylaşıyor. Konumlar kayıttan gelir, ara kareler hareketi yumuşatır.*

## Simülasyondan görüntüler

| | |
|---|---|
| ![Üstten Boğazlar Denizi](history/Bogazlar-100545.png) | ![Dağınık adalar ve kanyonlarla Ufuk Denizi](medya/Ufuk-3D.png) |
| Boğazlar Denizi, 100.545. adım | Ufuk Denizi, 69.000. adım, dört gövde biçimi |
| ![Turkuaz vatozun peşindeki turuncu vatoz](medya/iki-bicim-tek-av.gif) | ![Vatoz ve o anki sinir ağı](medya/karar-ani.gif) |
| İki biçim, tek av. 200.000 soyunun 173. nesli | Aynı vatozun hareketi ve karar anındaki sinir ağı |
| ![329. nesilden vatoz](medya/soyun-esigi.jpg) | ![Kalabalık sürüde ortak av](medya/ortak-av.jpg) |
| 329. nesilden bir vatoz, 199.978. adım | 581 canlılık kalabalıkta ilk ortak av |
| ![Avcıyken av olan şerit](medya/avciyken-av.jpg) | ![Yumurtadan çıkmayı bekleyen yavru](medya/yumurta.jpg) |
| Avcıyken av olmak, 155. nesil | Çıkmasına 7 adım kalan yumurta, içinde 138. nesil |
| ![Sığ sularda takip](medya/darbogaz.jpg) | ![Mercanlar üzerinde kaçış](medya/acik-deniz.jpg) |
| Darboğaz, 758 canlıdan 49'a | Açık deniz, 186. nesil |

### Nereden nereye

| | |
|---|---|
| ![Labirentte av ve avcılar](medya/evrim-42.png) | ![Lagün 2B](medya/Lagoon-preview.png) |
| 1. Duvarlı 2B laboratuvar | 2. Lagün, sürekli ekoloji |
| ![Boğaz, iki koy](medya/Bogaz-turlesme.png) | ![Takımada haritası](medya/Takimada.png) |
| 3. Boğaz, eşeyli üreme ve modelde türleşme | 4. Takımada, sualtı arazisi ve nişler |
| ![3B Sırtlar Denizi](medya/Okyanus-3D.png) | ![Gözlem defteri](history/Gozlem-161626.png) |
| 5. Derinlik ekseni, 3B okyanus | 6. Ufuk, besin ağı ve gözlem defteri |

Filmler: [Boğazlar](Filmler/Bogazlar.mp4) · [İki yüz bin adım](Filmler/Iki-yuz-bin-adim.mp4) · [Av anları](medya/Av-Anlari.mp4) · [19 dalış](Filmler/Dalislar)

> **GitHub kopyası hakkında.** Bütün commitler, dallar ve etiketler burada. `history/runs` içindeki ham koşu kayıtları (20 GB'tan fazla) ve `Gecmis.html` dosyasının eski büyük sürümleri boyutları nedeniyle yok. Bu kayıtları okuyan başlangıçlar, kayıt izleme ve canlı geçmiş bu kopyada açılmaz. Ayıklama commit numaralarını değiştirdi, belgelerde yazan numaralar yerel depoya aittir. HTML raporlarını izlemek için depoyu indirip dosyaları tarayıcıda aç. [Ayrıntı](belgeler/DEPOLAMA.md#github-kopyası)

## Klasörler

| Klasör | İçerik |
|---|---|
| [`ufuk/`](ufuk) | Güncel 3B model, deneyler, masaüstü uygulaması |
| [`dallar/`](dallar), [`pelagic/`](pelagic), [`reef/`](reef) | Önceki 3B ve denizaltı sürümleri |
| [`cekirdek/`](cekirdek) | İlk 2B modeller, ortak sinir ağı ve bunların testleri |
| [`baslat/`](baslat) | Çift tıklanan başlatıcılar. Ana giriş kökteki [Lagun-Masaustu.cmd](Lagun-Masaustu.cmd) |
| [`raporlar/`](raporlar) | Tarayıcıda açılan HTML raporlar ve `Gecmis-veri` |
| [`medya/`](medya), [`Filmler/`](Filmler) | Görseller, kısa videolar ve filmler |
| [`veri/`](veri) | 2B dönemin tabloları, senaryoları ve kayıtları |
| [`history/`](history) | Doğrulanmış koşu arşivi ve ölçümler |
| [`belgeler/`](belgeler) | Kılavuzlar, kod haritası, fikirler |
| [`paketler/`](paketler) | Eski sürümlerin zip paketleri |
| [`eski/`](eski) | Artık kullanılmayan notlar ve çalışma dosyaları |

## Laboratuvar ve deneyler

**[Lagün masaüstü](Lagun-Masaustu.cmd)** · [Kurulum ve kullanım](GECMIS.md#lagün-masaüstü) · [Deney geçmişi](baslat/Lagun-Gecmis.cmd) · [Kodun haritası](belgeler/MIMARI.md) · [Eklediklerimizin etkisi](raporlar/Etkiler.html) · [Eklenebilecekler](belgeler/FIKIRLER.md) · **[Projenin durumu](DURUM.md)**

**[Tepe avcı ve kural çıkarma · 162.000](raporlar/Etkiler.html)** · [Yöntem ve sonuçlar](GECMIS.md#tepe-avcı-ve-denge-kurallarının-çıkarma-deneyi)

Dört denge kuralı tam modelden tek tek çıkarıldı, ayrıca tepe avcı eklendi. Her kol iki denizde yedi akışla, 14 çiftle ölçüldü. Yavru alanları çıkarılınca zooplankton çöktü ve bir küçük grup yok oldu. Sürü küçük avı biraz azalttı. Besin değiştirme ile üreme alanının 2.000 adımda etkisi görülmedi. Tepe avcı 14 koşunun hepsinde tutundu ve küçük yüzücüleri azalttı.

Masaüstündeki **Lagün** simgesini aç. **Hızlı başlat** yeni bir yerel kayıt açar. **Canlı izle** çalışan dünyaya bağlanır. Kayıtlı bir tercihin yoksa **Besin ağı** dünyası 77.600. adımdan başlar ve 500 adım ilerler. Düğmelerin altındaki ayar satırından dünyayı, adım sayısını ve hızı değiştirebilirsin.

**[İki denizde türleşme · 200.000](raporlar/Denge-200000.html)** · [Yöntem ve bulgular](GECMIS.md#denge-deneyi) · [Yalıtım](history/denge_200000_yalitim.csv) · [Ekotipler](history/denge_200000_gruplar.csv) · [Küçük canlılar](history/denge_200000_kucuk.csv)

Her iki denizde de dört küçük grup tüm 40.000 adım boyunca hayatta kaldı. Yeni üreme yalıtımı doğrulanmadı. Lagün girişindeki **Denge · 200.000** bağlantısı karşılaştırmayı açar. **Başlangıç ayarları** ile iki denizden birinin 160.000, 162.000, 170.000, 180.000, 190.000 veya 200.000 kaydından ayrı bir koşu başlatabilirsin.

**Gözlem arşivi** içinde deniz ve adım seçip **Haritada izle** düğmesine bas. Oynatıcı 2B açılır. **3B** seçildiğinde deniz tabanı yüklenir. Örneğin Boğazlar'ın 161.626. adımında **Avı izle**, iki avcıyla hedefin son 24 adımını gösterir. Arşivi izlerken yeni bir deney başlamaz.

**Gözlem** panelinde **Seyir**, **Avlar**, **Kaynaklar**, **Üreme**, **Gruplar**, **Canlılar**, **Olaylar** ve **Kayıt** sekmeleri var. **Sabitle** paneldeki zamanı tutar. **Canlılar → Tam kayıt ve nöronlar** en son tam kayıttan bir bireyin sinir ağını, özelliklerini ve genlerini açar. **Kayıt** sekmesinden seçili pencereyi indirebilirsin.

**[Av ve savunma · 162.000](raporlar/Av-Savunma.html)** · [Yöntem ve sonuçlar](GECMIS.md#av-ve-savunma) · [Koşu tablosu](history/av_savunma.csv) · [Ekotipler ve biçimler](history/av_gruplari.csv) · [Soylar](history/av_soylari.csv) · [Özellik değişimi](history/av_secim.csv)

Aynı deney her denizde yedi rastgelelik akışıyla tekrarlandı. Küçük av sıklığı geniş sınırlarla 14 eşleşmenin 14'ünde arttı, savunma eklenince 14'ünde azaldı. Kamuflaj 14 savunmalı koşunun 13'ünde yükseldi, ancak soylar akışlar arasında ortak olduğu için bu tek başına seçilim kanıtı sayılmıyor. [Tekrar ve istatistikler](GECMIS.md#yedi-akışla-tekrar)

**Lagün → Başlangıç ayarları** altında iki deniz için **Sığınaklar · 160.000** eski sınırları korur. **Geniş sınırlar** ve **Av ve savunma** dünyalarını 160.000’den yeniden başlatabilir veya kayıt akışının 162.000’deki canlılarıyla ilerletebilirsin. **Besin ağı → Kaynaklar** ortak kullanım ve kaçış sayaçlarını gösterir. Raporda deniz, akış ve dönemi seç. Grafiği tıklayarak tek adımı, **Günlük** bağlantısından da o koşunun bütün adımlarını inceleyebilirsin.

**[Sığınaklar · 160.000](raporlar/Siginaklar.html)** · [Küçük canlılar](history/siginaklar_kucuk.csv) · [Kurucu soylar](history/siginaklar_soy.csv) · [Avlar ve ekotipler](history/siginaklar_av.csv) · [Yöntem ve kayıtlar](GECMIS.md#sığınaklar-ve-küçük-canlıların-devamlılığı)

**Lagün → Başlangıç ayarları → Boğazlar · Sığınaklar** veya **Ufuk · Sığınaklar** içinden 150.000, 155.000 ve 160.000 seçilebilir. İlk kayıt dört grubun eklendiği anı açar. Diğer kayıtlar hayatta kalanları, soylarını ve değişen özelliklerini korur. **Besin ağı → Kaynaklar** bölümünde doğum, açlık, yaş sınırı ve sığınak sayaçlarını görebilirsin. Harici canlı izleme küçük canlı sayılarını kayıttan okur, konum haritası ana canlıları gösterir. **Deney geçmişi** menüsündeki ölçüm listesinden küçük grupları tek tek seçebilirsin.

**[Avcılık deneyi · 155.000](raporlar/Avcilik-155000.html)** · [Grup verileri](history/avcilik_155000.csv) · [Yöntem ve kayıtlar](GECMIS.md#avcılık-deneyi)

**Lagün → Başlangıç ayarları** içinden her iki deniz için **Yeni besin ağı** seçilebilir. 150.000'den başlatmak yeni kuralların eklendiği ana döner. 155.000'den başlatmak son canlıların durumunu, küçük canlı kayıplarını ve besin döngüsünü korur. **İlk besin ağı** seçeneği 150.000'deki özgün dünyayı açar. **Besin ağı → Kaynaklar** sekmesinde küçük canlıların sayısı ve ortalama besin depoları yer alır.

**[Türler ve haritalar · 150.000](raporlar/Turler-150000.html)** · [İki denizin grafikleri](history/Iki-Deniz-150000.png) · [Grup verileri](history/turler_150000.csv) · [İlk dönem](raporlar/Turler.html) · [3B görüntü](history/Bogazlar-100545.png)

İki deniz 100.000. adımda aynı kayıttan ayrıldı. Her biri kendi 102.400. adımından 150.000'e ilerledi. [Deney sonuçlarında](GECMIS.md#iki-denizde-türleşme-takibi) A ve B arasındaki üreme yalıtımını ve dört gövde biçiminin değişimini inceleyebilirsin.

**Türler** veya **Gövde biçimleri** tablosunda bir satır seç. Harita, beslenme ve nüfus grafiği seçtiğin gruba geçer. **Adım günlüğü** her adımı gösterir. Lagün'deki **Başlangıç ayarları** menüsünden iki denizin de 100.000, 102.400 ve 150.000. adım kayıtlarını açabilirsin. Her yeni koşu kendi günlüğünü açar.

**[3B av anları](raporlar/Av-Anlari.html)** · [26 saniyelik video](medya/Av-Anlari.mp4) · [Kayıt ve doğrulama](GECMIS.md#gece-koşusundan-dört-av)

Harici koşular **Canlı izle** ile 2B açılır. **3B** düğmesiyle deniz tabanını ve canlıların kayıtlı konumlarını görebilirsin. Girişteki **3B av anları** ile dört doğrulanmış olayı ayrı bir sekmede inceleyebilirsin. Bir sahne seçip **Temas anı** ile görüntüyü dondur. Sürükleyerek açıyı, tekerlekle uzaklığı değiştir.

**[Kim kimi yedi?](raporlar/Besin-Agi.html)** · [İlk 600 adımda avlar ve kalıtım](GECMIS.md#besin-ağı-deneyi) · [Öğün günlüğü](raporlar/Gecmis.html#run=V-Web-77000-77600)

Besin ağı panelindeki bir diyete tıklayarak örnek bir bireyi takip et. **Kaynaklar** ile üç üretici grubunu ve ayrışmayı, **2B** ile yerel mineral yoğunluğunu izle. **Besin ağı · İlk adım** yeni özelliklerin 77.000. adımda eklendiği dünyayı, **Beyin bölgeleri** önceki kuralları açar.

**80.000. adım · Üç uzun SNN deneyi ve sekiz yeni mekanizma** · [Etkileşimli karşılaştırma](raporlar/Devre-80000.html) · [Yöntem](GECMIS.md#snn-dünyalarında-nesiller) · [Adım günlüğü](raporlar/Gecmis.html)

[Lagün Ufuk](baslat/Lagun-Ufuk.cmd) içinde **Sinirsel hafıza → 8 · Beyin bölgeleri** seçip **Yeni kol aç** ile başla. İlerletip **Sinir ağı** ekranında bir ara nöron seç. Aşamalar birikimli. Eski SNN dünyaları ve `donum/atesleme-75500` sürümü korundu.

**75.500. adım · Ateşleyen ara nöronlar ve bireysel öğrenme** · [Bir kararın altı turu](raporlar/Atim-75500.html) · [Yöntem ve sonuçlar](GECMIS.md#ateşleme-ve-öğrenme)

[Lagün Ufuk](baslat/Lagun-Ufuk.cmd) içinde **Sinirsel hafıza** menüsünden bir SNN seçeneğiyle yeni kol aç. Birkaç adım ilerletip bir canlıya tıkla. **Sinir ağı** panelinde her turdaki ateşlemeleri ve bir hücrenin özelliklerini inceleyebilirsin. Önceki sürüm Git’te `donum/evrim-75000` etiketinde duruyor.

**75.000. adım · Nesiller ve sinirsel hafıza** · [Üç uzun koşuyu ve sekiz deneyi karşılaştır](raporlar/Evrim-75000.html) · [Yöntem ve sonuçlar](GECMIS.md#sinirsel-hafıza-ve-kalıtım) · [Canlı laboratuvar](baslat/Lagun-Ufuk.cmd)

6 ve 12 turlu dünyalar 127. nesle ulaştı. Son nüfusları aynı kaldığı halde yenilenme hızları ile gövde dağılımları farklılaştı.

**Beyin deneyi · 3, 6 ve 12 iletim turu** · [Canlı seçip kararlarını karşılaştır](raporlar/Beyin-Deneyi.html) · [Yöntem ve sonuçlar](GECMIS.md#iletim-turu-deneyi) · [Deney geçmişi](raporlar/Gecmis.html)

2.013 canlının kaydedilmiş girdileriyle üç tur ayarını sınadık. V kolunun 69.000. adımındaki 504 canlıdan başlayan üç dünyayı 1.000’er adım izledik.

**Ufuk · Adım adım deney geçmişi** · [Çevrimdışı izle](raporlar/Gecmis.html) · [Canlı geçmişi aç](baslat/Lagun-Gecmis.cmd) · [3B laboratuvar](baslat/Lagun-Ufuk.cmd) · [Kapasite, nöron ölçümleri ve kayıt rehberi](GECMIS.md)

A, F2, G ve V kollarında doğrulanarak yeniden hesaplanan 39.000 adımı ve dört nüfus deneyindeki 4.000 yeni adımı inceleyebilirsin. Canlı geçmişte bir adım seçip o noktadan ayrı bir deney başlatabilirsin.

**Nişler · Üç denizde 18.000 adım** · [Yan yana izle](raporlar/Nisler.html) · [Canlı deney](baslat/Lagun-Nisler.cmd) · [Sonuçlar](belgeler/NISLER.md) · [Doğa araştırması](belgeler/DOGADAN-NISLER.md) · [Veriler](veri/Nisler.csv)

**Takımada · Açık denizde evrim** · [Dokuz koşu](medya/Takimada-deneyler.png) · [Üç haritanın videosu](medya/Takimada.mp4) · [Etkileşimli kayıt](raporlar/Takimada.html) · [Canlı deney](baslat/Lagun-Takimada.cmd) · [Veriler](veri/Takimada.csv) · [Kılavuz](belgeler/TAKIMADA.md)

**Boğaz · Eşeyli üreme ve türleşme** · [Kısa karşılaştırma](medya/Bogaz-Gecit.mp4) · [Kayıt](raporlar/Bogaz-Gecit.html) · [Canlı deney](baslat/Lagun-Gecit.cmd) · [Sonuçlar](raporlar/Bogaz-sonuclar.html) · [Kılavuz](belgeler/BOGAZ.md)

**Serbest beslenme** · [İlk avı izle](raporlar/Serbest.html) · [Deneyi çalıştır](baslat/Lagun-Serbest.cmd) · [Kurallar ve sonuçlar](belgeler/SERBEST.md)

**Lagün** · [Kullanım ve sonuçlar](belgeler/LAGUN.md) · [Tek dosyalık kayıt](raporlar/Lagun.html) · [Canlı deneyi başlat](baslat/Lagun.cmd)

Yeni sürümde sürü davranışı, yumurtalar, yağ rezervleri ve leşle beslenme bulunur. Aşağıdaki eski deneyler kendi kurallarını korur.

Windows üzerinde Python 3.13 ile denendi. Komutları Simu klasöründe çalıştır. Paketler ve sürümleri [requirements.txt](requirements.txt) içinde. CUDA, ses ve bellek ölçümü için ek paketler [requirements-extra.txt](requirements-extra.txt) içinde.

```powershell
python -m pip install -r requirements.txt
python -m playwright install chromium
```

`python run_tests.py` hızlı testleri yaklaşık yarım dakikada çalıştırır. `--all` bütün testleri, `--slow` yalnızca uzun dünyaları geri yükleyen testleri seçer. `-j 4` dört dosyayı aynı anda çalıştırır. `-j` verildiğinde yavaş dosyalar test sınıflarına bölünür. Bütün takım dört süreçle yaklaşık 9 dakika sürer. Davranışı etkileyen bir değişiklikten sonra `--all` kullan.

```powershell
python run_tests.py -j 4
python run_tests.py --all -j 4
```

```powershell
python cekirdek/lab.py veri/base.json --steps 10000 --seeds 42 --watch
python cekirdek/lab.py veri/base.json veri/far.json --steps 2000 --seeds 41 42 43 44 45 --workers 4 --out deney.csv
python run_tests.py test_lab
```

Tek deneyde terminalde V görüntüyü açar ve kapatır, Q bitirir. Pencereyi kapatmak hesaplamayı durdurmaz. Grafikte canlıya tıklayarak beynini incele. Kaydırıcı bir çizim arasındaki adım sayısını ayarlar. Görüntüsüz başlamak için --watch seçeneğini çıkar. Çoklu deneyler görüntüsüzdür. CSV için yeni dosya adı kullan. Eski main.py ayrı bir çalışma yoludur.

## Kurucu canlı tasarlama

base.json dosyasını farklı adla kopyala. Her beslenme rolü için tek kurucu şablonu var. prey avı, predator avcıyı tanımlar. count adet kurucu rastgele konum ve yönde doğar. plants ilk bitki sayısı, plant_cap bitki sınırı, cap her rolün ayrı nüfus sınırıdır.

| Alan | Anlam | Aralık |
|---|---|---|
| max_speed | Normal azami hız | 0.05–3 |
| sight | Görüş menzili | 0.5–25 |
| fov | Görüş açısı, derece | 5–360 |
| rays | Soldan sağa ışın sayısı | 2–32 tam sayı |
| max_age | Ömür, adım | başlangıçta 1–1000000 |
| mutation_rate | Özellik mutasyonu olasılığı ve beyin mutasyonu ölçeği | 0.01–0.5 |
| energy | Kurucunun başlangıç enerjisi | 1–300 |

İlk altı özellik ile sinir ağı yapısı ve ağırlıkları yavrularda değişebilir. Enerji bir durum değişkenidir. Yavrular ebeveynden aktarılan doğum enerjisiyle başlar. Beslenme rolü, maliyetler, üreme eşikleri, ses ve koku kuralları sabittir. Nesli tükenen gruplar yeniden yaratılmaz.

brain alanı [kaynak, hedef, ağırlık] üçlülerinden oluşur. Alan yoksa rastgele beyin, boş liste varsa bağlantısız beyin kurulur. r0 ilk ışındır. Beş ışında sonuncu r4 olur. Besin pozitif, tehdit ve duvar negatif sinyal verir. İç girdiler speed, energy, smell ve hearing. Çıkışlar turn, move, jump, scent ve sound. Ara düğüm adı h_ ile başlar. Örneğin ["r0","turn",-1] soldaki besine yönelmeyi ve soldaki tehlikeden uzaklaşmayı destekler. Ağ her adımda sıfırlanır ve üç tur sinyal yayar. Çok uzun bağlantı zincirleri etkisiz kalabilir.

## Bulgular ve sınırlar

comparison.csv içinde üç eşleştirilmiş tohumla 300 adımlık koşular bulunur. far.json yalnızca kurucu av menzilini 6 yerine 12 yapar. Sırasıyla 42, 43, 44 tohumlarında kalan av sayıları 25/3, 42/12 ve 86/53 oldu. Bunlar kısa pilot sonuçlarıdır. Görüşün neden etkili olduğunu tek başına açıklamazlar. Aynı tohum başlangıçları eşleştirir. Farklı doğum ve ölüm olayları sonraki rastgele seçimleri ayrıştırır.

CSV son canlıların özellik ortalamalarını, hayattaki en ileri kuşağı ve ilk tükenme adımını verir. Boş tükenme alanı o süre içinde tükenme gözlenmediğini belirtir. steps_per_second çizim süresini de içerir. İki grubun da yok olması koşuyu erken bitirir.

CPU deneylerinde 5 birimlik hücreler yakın hedefleri sınırlar. Duvar görüşü hücre başına daire yaklaşımı kullanır. Tohum 42 ile 150 adımda tam tarama 76, yerel tarama 126 adım/sn verdi. Bu tek bilgisayardaki tek ölçümdür. Eski CUDA yolu farklı algı ve hareket kuralları nedeniyle karşılaştırmalarda kullanılmıyor.

## Tasarım kaynakları

- [The Bibites](https://www.thebibites.com/) genler, enerji ve yapay sinir ağları arasındaki ilişkiyi gösteriyor. Yerel 13 şablonda genes, nodes ve synapses alanları ayrı. Basic bibite 47 düğüm ve 3 bağlantı, Easy herbivore 49 düğüm ve 15 bağlantı içeriyor. Resmî açık kaynak lisansını doğrulayamadım. Bu projede özgün şablonlar kullanıldı.
- [ALIEN](https://github.com/chrxh/alien) canlı önizlemeli genom editörü ve GPU üzerinde parçacık simülasyonu sunuyor. İleride GPU için önce aynı kurallarla küçük dünyalarda doğruluk testi kurulmalı.
- [Biosim4](https://github.com/davidrmiller/biosim4/blob/main/src/params.h) deney parametrelerini ayırıyor. Bizde senaryo ve tohum ayrı seçiliyor.

Sonraki öncelik dünya, soy ağacı, bireysel beyin ve rastgele sayı üreticilerinin durumunu birlikte kaydetmek. Böylece ilginç bir soyu aynı andan iki farklı ortamda tekrar başlatabiliriz.

## Duvarsız alan ve 500 turluk seçilim

Yeni arena, open-base.json kurucularına 0,30 başlangıç görsel hafızası ekler. Hafıza katsayısı geçmiş sinyale verilen ağırlıktır. Örneğin 0,6 önceki izden %60, yeni sinyalden %40 alır. Yavrular katsayıyı mutasyonla devralır, ebeveynin anılarını taşımaz. Alanın karşılıklı kenarları birleşir. Her açı diliminde en yakın ilgili hedef kullanılır. Avcılar avları, avlar bitki ve avcıları görür. Önceki ışın modelinden farklı olduğu için eski sonuçlarla doğrudan kıyaslanmamalıdır.

Her turda üç adet 60 adımlık karşılaşma yapılır. Güncel iki grup karşılaşır ve her grup ayrıca geçmişteki rakiplere karşı sınanır. 25 tur aralıkla rakip arşivi büyür. Karşılaşma içinde üreme kapalıdır. Avlarda yaşam süresi, sağ kalma ve enerji, avcılarda yakalama sayısı, yaşam süresi ve enerji puanlanır. Her grubun en iyisi korunur, diğer yerler üst sıralardaki bireylerin mutasyonlu yavrularına ayrılır. Bu nedenle tur sayısı biyolojik soy derinliği değildir.

Simu klasöründe kayıtlı ekipleri canlı izlemek için

```powershell
python cekirdek/arena_free.py --watch --round 500 --seed 42 --steps 2000
```

Serbest deneyde iki rolden biri tükenince kayıt sonlanır. Kuşak sayacı serbest bırakıldıkları anda sıfırlanır. Ara ekipler için 0 ile 500 arasında 50'nin katlarını kullan. Aşağıdaki komutlar ilgili eski deney çıktılarını yeniler. Yalnızca bu projede yerel üretilmiş, güvenilir pickle kayıtlarını yükle.

```powershell
python cekirdek/arena.py
python cekirdek/arena_eval.py
python cekirdek/arena_report.py
python cekirdek/open_video.py --arena
python cekirdek/arena_free.py
python run_tests.py test_arena test_lab
```

arena-test.csv içinde base başlangıç, both son iki ekip, prey yalnızca gelişmiş avlar, pred yalnızca gelişmiş avcılar anlamına gelir. no_memory iki tarafın, no_prey_memory avların, no_pred_memory avcıların hafızasını sınama sırasında kapatır. round30 eski gen30.pkl kaydının yeni algı modelinde yeniden sınanmasıdır. Eğitim tohumları 5000–6499, sınama tohumları 42–61. Bunlar aynı eğitim çalışmasının farklı başlangıç düzenleridir.

## Mevsim döngüsü

500. tur kaydından yeni bir açık alan başlatmak için Simu klasöründe çalıştır.

```powershell
python cekirdek/ecosystem.py --watch --seed 62 --steps 3000
```

Av ve avcılar için sırasıyla 0,32 ve 0,45 seyir katsayısı tanımlandı. Dönüş refleksi en güçlü görüş sinyalini kullanır. İki katsayı da yavrularda mutasyona uğrayabilir. Beyin bağlantıları korunur. Avcı en yakın avı 1,05 birim mesafede yakalar. Av başına 22 enerji kazanır ve 32 adım sindirim süresi vardır. Yavrular 45 adımda olgunlaşır. Bitki yayılımı ve tohum bankasından filizlenme 400 adımlık mevsimlere bağlıdır. Her rol için üst sınır 100 bireydir. Yeni hayvan eklenmez. Bir tür tükenince deney durur.

Dört koşuyu yeniden üretmek için python cekirdek/ecosystem.py --steps 3000 çalıştır. Bu işlem eco-results.csv ve ilk tohumun kayıtlarını günceller. eco-62-lineage.csv her doğumun ebeveynini, eco-62-history.csv her 10 adımda ölçümleri içerir. python cekirdek/eco_video.py 62 numaralı koşunun 3000 adımından mevsimler.mp4 üretir. Grafik ve sayaçlar 10 adımda, hareketler 4 adımda bir örneklenir.
