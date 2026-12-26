"""Ship the ocean experiment without bookmarks, browser caches or unrelated recordings."""
import csv
import hashlib
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import zipfile
from .playback import ROOT
from .ocean import MAPS
from .atlas_trials import results

from duzen import yer

BASE = ROOT.parent
FILES = """TAKIMADA.md Lagun-Takimada.cmd Takimada.html Takimada.mp4 Takimada.csv Takimada.png
Takimada-haritalar.png Takimada-atalar.png Takimada-yogunluk.png Takimada-deneyler.png duzen.py config.py agents.py brain.py world.py habitat.py arena.py arena_eval.py
arena_free.py arena-500.pkl open-base.json ecosystem.py lagoon.py lagoon_genome.py tide.py""".split()
MODULES = """__init__ model ocean inheritance isolation genome checkpoint playback viewer trials
branches atlas_replay atlas_trials atlas_film check_atlas atlas_package long_sea niches""".split()


def build():
    files = {yer(f) for f in FILES}
    files.update(ROOT / (mod+'.py') for mod in MODULES)
    for pat in ('static/*.js','static/*.html','static/*.css','tests/*.py'):
        files.update(ROOT.glob(pat))
    for name in ('atlas','takimada'):
        files.update(ROOT/'experiments'/name/(k+'.json') for k in MAPS)
    for seed in [74,75]:
        files.update(ROOT/'experiments'/'takimada'/f'{key}-{seed}.json' for key in MAPS)
    target=BASE/'paketler/Lagun-Takimada.zip'
    temp=target.with_suffix('.partial')
    hashes={}
    with zipfile.ZipFile(temp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as out:
        for path in sorted(files):
            assert path.is_file() and not path.is_symlink()
            relative=path.relative_to(BASE).as_posix()
            content=path.read_bytes()
            hashes[relative]=hashlib.sha256(content).hexdigest()
            out.writestr('Takimada/'+relative,content)
        out.writestr('Takimada/SHA256.txt',''.join(v+'  '+k+'\n' for k,v in hashes.items()))
    with zipfile.ZipFile(temp) as archive, TemporaryDirectory() as folder:
        assert archive.testzip() is None
        archive.extractall(folder)
        root=Path(folder)/'Takimada'
        for k,v in hashes.items():
            assert hashlib.sha256((root/k).read_bytes()).hexdigest()==v
        with (root/'Takimada.csv').open(encoding='utf-8-sig',newline='') as inp:
            rows=list(csv.DictReader(inp,delimiter=';'))
            assert len(rows)==sum(len(r['steps'])+1 for r in results())*6
            for key,expected in zip(MAPS,[149,375,165]):
                assert sum(int(r['Canlı']) for r in rows if r['Adım']=='6000' and r['Başlangıç tohumu']=='73'
                           and r['Harita']==MAPS[key])==expected
        for job in [['-m','reef.check_atlas'],['-m','unittest','discover','-s','reef/tests']]:
            subprocess.run([sys.executable,'-X','utf8',*job],check=True,cwd=root)
    temp.replace(target)
    print(len(files),'files verified',target.stat().st_size,'bytes')


if __name__=='__main__':
    build()
