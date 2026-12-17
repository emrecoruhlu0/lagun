# Ek deney · Dar geçit

İlk seri sürerken bazı popülasyonların karışmadan önce söndüğü, bazılarında ise başlangıçta görülen yalıtımın sonradan zayıfladığı gözlendi. Bu nedenle iki ilave karşılaştırma yapılıyor. İkisinin de sonuçları ana deneyden ayrı raporlanacak.

## Kurucu enerjisi

120–131 tohumlarında 120, 145 ve 180 birim başlangıç enerjisi karşılaştırılır. Diğer başlangıç koşulları aynıdır. Sonuç, herhangi bir karışma gerçekleşmeden önce 9.999. adımda her iki koyda en az bir canlı kalıp kalmadığıdır. Aynı yaşta başlayan kurucular aynı ömür sınırına sahiptir. Bu başlangıç düzeni ilk birkaç nesli özellikle zorlayabilir.

Ana seride 9.999. adımın tam kaydı bulunmadığı için 120 birimlik başlangıç da tekrar çalıştırılır. Üç enerji düzeyinde 10.000. adımda otomatik karışma başlar. Bu yüzden dosyadaki son karenin bir öncesi kullanılır. Daha erken tamamen sönen koşul kayıp sayılır.

    python -X utf8 -m reef.trials enerji --contact 10000 --steps 10000 --workers 1 --seeds (120..131) --variants linked early reserve

## Geçişin kapsamı ve eş seçimi

Deney tasarımı ana serinin ilk sonuçları görüldükten sonra belirlendi. Başlangıçta daha çok koyun hayatta kalmasını sınamak için kuruculara 145 enerji verilir. 120–131 arasındaki aynı 12 tohum yeniden kullanılır. Her deneyin geçmişi 35.999. adımda dört kopyaya ayrılır. Bütün kollarda batı hedefi 0,10 ve doğu hedefi 0,90 olarak kalır.

| Kol | Her 180 adımda karışmaya katılım | Eş seçimi |
| --- | --- | --- |
| gradient | Herkes | Uyum özelliği |
| full_any | Herkes | Rastgele |
| channel | Her canlı için %10 olasılık | Uyum özelliği |
| channel_any | Her canlı için %10 olasılık | Rastgele |

Karışmaya katılanlar iki koya yeniden dağıtılır. Dengeli iki koyda tam karışmada canlıların yaklaşık yarısı, dar geçitte yaklaşık %5'i koy değiştirir. Yumurtalar taşınmaz. Bir bireyin yeni koyunda hayatta kalması ya da üreyebilmesi garanti edilmez. Gerçekte taşınan birey sayısı ayrıca sayılır. Aynı birey birden fazla kez taşınabilir.

Ölçütler ana deneyle aynıdır. Son gözlem 54.000. adımdadır. Birincil karşılaştırma son ölçümde beş türleşme koşulunu 1.200 adım koruyan koşu sayısıdır. İkinci karşılaştırma, gözlem boyunca eşiği en az bir defa geçen koşular ve temas sonunda gruplar arası özellik farkıdır. 48.000. adım ayrıca raporlanabilir. Tam karışma ile dar geçidin etkisi bu ek deneyin kendi içinde karşılaştırılır. Ana deneyle farkta hem başlangıç enerjisi hem de ölçüm süresi değişir.

    python -X utf8 -m reef.branches gecit --arms gradient full_any channel channel_any --energy 145 --steps 54000 --workers 4

Bu tasarım, gruplar coğrafi olarak ayrı kaldığı için kaçırılan eşleşmeleri üreme yalıtımı saymaz. Çok az temas varsa, gerçek eşleşme kanıtı yetersiz kalabilir.

## Çevre ve avcılık kontrolleri

İlk ayrışmaların ardından iki ayrı kontrol eklenir. Ana deneyin 120–131 tohumları kullanılır. Ana deneydeki gibi kurucular 120 enerji alır, temasta hedefler eşitlenir, eş seçimi uyum değerine bağlıdır ve son gözlem 48.000. adımdır.

- uniform kolunda iki koyun hedefi ilk adımdan itibaren 0,50 olur. Bu koşul çevreler arası farkı kaldırır.
- wild kolunda başlangıçtan itibaren aktif avlanmaya izin verilir. Avlanma yeteneği, açlık ve büyüklük kuralları Serbest modundan gelir. Avlanma zorunlu değildir. Hiçbir canlı avcı olarak atanmaz.

Ana deneyin uyuma göre seçim koluyla birlikte, iki koyun temas öncesindeki canlılığı, temas öncesi ortalama çevre özelliği farkı, toplam av, türleşme eşiğini aşan koşu sayısı ve son durum ölçülür. Başlangıç tohumu sabit tutulsa da çevre ya da avcılık ilk adımdan itibaren değiştiği için bu karşılaştırmada temas öncesi soylar ortak değildir. Her ana kol kendi içinde 12 kez tekrarlanır.

    python -X utf8 -m reef.trials kontrol --variants uniform wild --seeds (120..131) --workers 4

## Uzun dönem takibi

Dar geçitte uyuma göre eş seçimiyle 54.000. adımda 9 başlangıç eşiği karşıladı. Bu sonuç görüldükten sonra 120–131 arasındaki başlangıçların tamamı için aynı koşul 100.000. adıma uzatıldı. Başlangıçta eşiğe ulaşmayan üç koşul da dahildir.

Her tekrar ilk adımdan hesaplanır. 35.999. adımdaki sağlama değeri ve 54.000. adıma kadar tüm ölçümler önceki dar geçit deneyine karşı doğrulanır. Aynı geçmişi yeniden çalıştırmak örneklem sayısını büyütmez. Rapor 54.000 ve 100.000. adımlardaki doğrulamayı, ayrıca aradaki 460 gözlemden kaçında doğrulamanın sürdüğünü verir. Son gözlemde doğrulama bulunması bütün aralıkta kesintisiz sürdüğünü göstermez.

    python -X utf8 -m reef.branches uzun --arms channel --energy 145 --steps 100000 --workers 4

## Av sonrası bekleme

Aktif avın açık olduğu kontrol koşullarında çok sayıda soy tükendiği için, avdan sonra yeniden avlanabilmek için gereken süreyi tek başına değiştirerek ek bir deneme yapıyoruz. Ana serideki 120–131 tohumları ve 120 birim kurucu enerjisi korunur. Av sonrası bekleme 32 ve 180 adım için karşılaştırılır. Yeni koşul 20.000. adımda durur. Gözlem ilk karışmadan öncedir. Karşılaştırılan ölçüler iki koyun da canlı kaldığı koşu sayısı, tamamen sönen koşu sayısı, toplam av ve canlı sayısı medyanıdır. Bu deneme uzun vadeli türleşme sonucuna dahil edilmez.

    python -X utf8 -m reef.trials av --variants recovery --contact 36000 --steps 20000 --seeds (120..131) --workers 1

Her iki koşulun **20.000. adımı** karşılaştırılır. Bu adımdan önce tamamen sönen koşullar sıfır canlıyla hesaba katılır.
