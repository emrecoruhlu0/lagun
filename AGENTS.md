# Lagün proje çalışma düzeni

- Kullanıcı önce mevcut mekanizmaların kararlı olmasını, ardından planlanan yeni özelliklere geçilmesini istiyor. 2B ve 3B sürümleri, önceki kuralları ve deney başlangıçlarını koru.
- Her anlamlı güncellemeyi test et, neyi değiştirdiğini Türkçe anlatan ayrı bir yerel Git commit’i oluştur. Kod ile üretilen deney verilerini ayrı tut. Kullanıcıya ait ilgisiz değişiklikleri dahil etme. Kullanıcı istemedikçe dışarıya gönderme.
- Yeni bilimsel Ufuk koşularını kayda al. `python -m ufuk.experiment`, `ufuk.trials` ve canlı izleyici adım günlüğü tutar. Deney başında kodu commitle. Başlangıç dosyasını, kolu, parametreleri ve adım aralığını belirt. Karşılaştırmalarda sınır, besin, başlangıç nüfusu ve tohum farklarını açıkla.
- Arşivlenmiş ham kayıtların üzerine yazma. Seçilen tamamlanmış deneyi `python -m ufuk.freeze_run KAYIT_ADI` ile doğrula. Çıktıyı, açıklamasını ve ölçümleri Git’e al. Canlı oturumlar, test kayıtları ve geçici paketler yerel kalır.
- Eski arşivleri, doğrulanarak yeniden hesaplanan aralıkları ve yeni gözlemleri ayır. Ölçülmemiş bir adımı gözlenmiş gibi gösterme. Bir simülasyon adımını bir nesil olarak sayma.
- Davranışı etkileyen güncellemelerde aynı başlangıçtan eski ve yeni sonucu kıyasla. Beklenen değişiklikleri ve uyumluluğu açıkla. Geri yüklemeyi ve ilgili testleri çalıştır. Kayıt şeması değişirse eski okuyucuyu koru.
- Yeni sonuçları `GECMIS.md` içinde özetle. Kalıcı geçmiş değiştiğinde `python -m ufuk.timeline` ile çevrimdışı görünümü güncelle ve `python -m ufuk.check_history` ile kontrol et. Canlı görünüm Git geçmişini açılışta okur.
