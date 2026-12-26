"""Assemble the research notes, paired runs and live viewer. No personal saves."""
import csv
import hashlib
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import zipfile
from .long_sea import END, FORK, OUT, checkpoint
from .playback import ROOT
from .ocean import MAPS

from duzen import yer

BASE=ROOT.parent
FILES="""NISLER.md DOGADAN-NISLER.md Lagun-Nisler.cmd Nisler.html Nisler.csv Nisler.png Nisler-canli.png
duzen.py config.py agents.py brain.py world.py habitat.py arena.py arena_eval.py arena_free.py arena-500.pkl
open-base.json ecosystem.py lagoon.py lagoon_genome.py tide.py""".split()
MODULES="""__init__ model ocean inheritance isolation genome checkpoint playback viewer trials branches
atlas_trials niches long_sea niche_report check_niches niche_package""".split()


def build():
    files={yer(f) for f in FILES}
    files.update(ROOT/(mod+'.py') for mod in MODULES)
    for pat in ('static/*.js','static/*.html','static/*.css','tests/*.py'):
        files.update(ROOT.glob(pat))
    for key in MAPS:
        files.add(ROOT/'experiments'/'takimada'/(key+'.json'))
        for arm in ('control','niche'):
            for step in (FORK,END):
                files.add(checkpoint(key,arm,step))
            files.add(OUT/f'{key}-{arm}.json')
            files.add(OUT/f'{key}-{arm}.frames.gz')
    dest=BASE/'paketler/Lagun-Nisler.zip'
    tmp=dest.with_suffix('.partial')
    hashes={}
    with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for f in sorted(files):
            assert f.is_file() and not f.is_symlink()
            key=f.relative_to(BASE).as_posix()
            content=f.read_bytes()
            hashes[key]=hashlib.sha256(content).hexdigest()
            z.writestr('Nisler/'+key,content)
        z.writestr('Nisler/SHA256.txt',''.join(v+'  '+k+'\n' for k,v in hashes.items()))
    with zipfile.ZipFile(tmp) as z,TemporaryDirectory() as folder:
        assert z.testzip() is None
        z.extractall(folder)
        root=Path(folder)/'Nisler'
        for key,digest in hashes.items():
            assert hashlib.sha256((root/key).read_bytes()).hexdigest()==digest
        with (root/'veri/Nisler.csv').open(encoding='utf-8-sig',newline='') as fp:
            assert len(list(csv.DictReader(fp,delimiter=';')))==6*((END-FORK)//100+1)
        for job in (['-m','reef.niche_report'],['-m','reef.check_niches'],
                    ['-m','unittest','discover','-s','reef/tests']):
            subprocess.run([sys.executable,'-X','utf8',*job],cwd=root,check=True)
        for item in ('raporlar/Nisler.html','veri/Nisler.csv'):
            assert (BASE/item).read_bytes()==(root/item).read_bytes()
    tmp.replace(dest)
    print(len(files),'files tested,',dest.stat().st_size,'bytes')


if __name__=='__main__':
    build()
