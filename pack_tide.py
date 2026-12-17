from pathlib import Path
import csv,zipfile
p=Path('README.md')
s=p.read_text(encoding='utf8')
if 'SERBEST.md' not in s:
    s=s.replace('# NeuroEcosystem deney laboratuvarı','# NeuroEcosystem deney laboratuvarı\n\n**Serbest beslenme** · [İlk avı izle](Serbest.html) · [Deneyi çalıştır](Lagun-Serbest.cmd) · [Kurallar ve sonuçlar](SERBEST.md)')
    p.write_text(s,encoding='utf8')
files="""SERBEST.md LAGUN.md Lagun-Serbest.cmd Lagun.cmd Serbest.html Serbest.mp4 Tide-hunt.png Tide-compare.png Lagun.html Lagun.mp4 Lagoon-preview.png tide.py tide_trials.py test_tide.py check_tide_ui.py record_tide.py lagoon.py lagoon_view.py lagoon_ui.html lagoon_genome.py lagoon_trials.py lagoon-results.csv lagoon-results-history.csv arena-500.pkl arena.py arena_free.py arena_eval.py ecosystem.py open-base.json habitat.py world.py agents.py brain.py config.py render.py test_lagoon.py check_lagoon_ui.py record_lagoon.py""".split()
files += [p.name for p in Path('.').glob('tide-*.csv')]
with zipfile.ZipFile('Lagun-Serbest.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
    for file in files:z.write(file,'Lagun/'+file)
with zipfile.ZipFile('Lagun-Serbest.zip') as z:
    assert not z.testzip()
    print(len(z.namelist()),'verified',Path('Lagun-Serbest.zip').stat().st_size)
