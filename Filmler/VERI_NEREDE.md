# Büyük filmler: nerede?

Üç büyük film 24 Aralık 2026'da Dell'e taşındı. Bu klasörde eksik olmaları hata değil.

| Film | Boyut | Dell'deki yeri |
|---|---:|---|
| Derine-uzun.mp4 | 1,67 GB | `~/veri/simu/Filmler/` |
| Devralinan-soy.mp4 | 1,05 GB | `~/veri/simu/Filmler/` |
| Derine.mp4 | 0,28 GB | `~/veri/simu/Filmler/` |

- **İzlemek için:** Lagün'ü `Lagun-Masaustu.cmd` ile aç, filmi oradan seç. Lagün filmi Dell'den akıtır (`ufuk/remote_film.py`), bu bilgisayara indirmez. Dell açık olmalı.
- **Doğrudan açılan sayfalar:** `Derine.html` dosyasına çift tıklanırsa ya da belgelerdeki `Filmler/...` bağlantıları kullanılırsa bu üç film açılmaz. Diğer filmler ve bölümler burada, git içinde duruyor.
- **`dell.json`** filmlerin boyutunu ve SHA-256 değerini tutar. Lagün uzak filmleri bu listeden bilir, silme.
- **Yerel dosya isteyen komutlar:** `ufuk.montage` ve `ufuk.check_derine`. Önce filmi geri getir (PowerShell, `Simu` klasöründe):

  `scp dell:veri/simu/Filmler/Derine-uzun.mp4 Filmler/`

  Yerel kopya varsa Lagün onu kullanır.
- `Devralinan-soy.mp4`, `python -X utf8 -m ufuk.overhead evolved` ile `Bolumler` klasöründen de yeniden birleştirilebilir.
