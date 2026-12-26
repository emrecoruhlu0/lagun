from pathlib import Path
import csv,zipfile
from duzen import KOK,yer
PAKET=yer('Lagun-Serbest.zip')
p=KOK/'README.md'
s=p.read_text(encoding='utf8')
if 'SERBEST.md' not in s:
    s=s.replace('# NeuroEcosystem deney laboratuvarı','# NeuroEcosystem deney laboratuvarı\n\n**Serbest beslenme** · [İlk avı izle](raporlar/Serbest.html) · [Deneyi çalıştır](baslat/Lagun-Serbest.cmd) · [Kurallar ve sonuçlar](belgeler/SERBEST.md)')
    p.write_text(s,encoding='utf8')
files="""duzen.py SERBEST.md LAGUN.md Lagun-Serbest.cmd Lagun.cmd Serbest.html Serbest.mp4 Tide-hunt.png Tide-compare.png Lagun.html Lagun.mp4 Lagoon-preview.png tide.py tide_trials.py test_tide.py check_tide_ui.py record_tide.py lagoon.py lagoon_view.py lagoon_ui.html lagoon_genome.py lagoon_trials.py lagoon-results.csv lagoon-results-history.csv arena-500.pkl arena.py arena_free.py arena_eval.py ecosystem.py open-base.json habitat.py world.py agents.py brain.py config.py render.py test_lagoon.py check_lagoon_ui.py record_lagoon.py""".split()
files += [p.name for p in (KOK/'veri').glob('tide-*.csv')]
with zipfile.ZipFile(PAKET,'w',compression=zipfile.ZIP_DEFLATED) as z:
    for file in files:z.write(yer(file),'Lagun/'+yer(file).relative_to(KOK).as_posix())
with zipfile.ZipFile(PAKET) as z:
    assert not z.testzip()
    print(len(z.namelist()),'verified',PAKET.stat().st_size)
