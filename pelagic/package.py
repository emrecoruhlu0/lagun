"""Bundle only the simulator, documented experiments and published outputs."""
import hashlib
import subprocess
import sys
import zipfile
from tempfile import TemporaryDirectory
from pathlib import Path
from reef.long_sea import checkpoint
from .branch import ROOT, OUT, ARMS, MAPS, START

from duzen import yer

BASE = ROOT.parent
TOP = """duzen.py config.py agents.py brain.py world.py habitat.py arena.py arena_eval.py arena_free.py
arena-500.pkl open-base.json ecosystem.py lagoon.py lagoon_genome.py tide.py
OKYANUS-3D.md Lagun-3D.cmd Okyanus-3D.html Okyanus-3D.csv Okyanus-gruplar.csv
Okyanus-3D.png Okyanus-yakin.png Okyanus-gruplar.png Okyanus-turlesme.png Okyanus-3D.mp4
Lagun-Nisler.cmd Nisler.html""".split()
MODULES = """__init__ model ocean inheritance isolation genome checkpoint playback viewer trials branches
atlas_trials niches long_sea""".split()


def build():
    files={yer(name) for name in TOP}
    files.update(BASE/'reef'/(mod+'.py') for mod in MODULES)
    files.update((BASE/'reef/static').glob('*.js'))
    files.update((BASE/'reef/static').glob('*.css'))
    files.add(BASE/'reef/static/index.html')
    for pat in ('*.py','*.js','*.css','index.html','vendor/three.js','vendor/THREE-LICENSE.txt'):
        files.update(ROOT.glob(pat))
    for key in MAPS:
        for arm in ARMS:
            name = key+'-'+arm
            files.add(checkpoint(key,arm,START))
            files.add(OUT/(name+'.frames.gz'))
            files.add(OUT/(name+'.json'))
            for item in OUT.glob(name+'-*.ocean.gz'):
                if item.name[len(name)+1:-len('.ocean.gz')].isdecimal():
                    files.add(item)
            # The 2D viewer also offers the pre-niche branches.
            files.add(checkpoint(key,arm,6000))
    for placement in (1,2):
        name = 'delta-niche-repeat'+str(placement)
        files.add(OUT/(name+'.json'))
        files.add(OUT/(name+'-30000.ocean.gz'))
    dest=BASE/'paketler/Lagun-3D.zip'
    temp=dest.with_suffix('.partial')
    hashes={}
    with zipfile.ZipFile(temp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for p in sorted(files):
            assert p.is_file() and not p.is_symlink()
            rel=p.relative_to(BASE).as_posix()
            data=p.read_bytes()
            hashes[rel]=hashlib.sha256(data).hexdigest()
            z.writestr('Lagun/'+rel,data)
        z.writestr('Lagun/SHA256.txt',''.join(v+'  '+k+'\n' for k,v in hashes.items()))
    with TemporaryDirectory() as tmp,zipfile.ZipFile(temp) as z:
        z.extractall(tmp)
        d=Path(tmp)/'Lagun'
        for rel,digest in hashes.items():
            assert hashlib.sha256((d/rel).read_bytes()).hexdigest()==digest
        subprocess.run([sys.executable,'-X','utf8','-c',"""
from pelagic.viewer import Lab, page
lab=Lab()
assert 'WebGL' in page('test')
r=lab.command(dict(action='load',key='ridge',arm='niche',point='36400'))
assert r['frames'][0]['m']['duration']==1200
assert lab.command(dict(action='advance',revision=r['revision'],count=1))['frames'][0]['m']['t']==36401
assert lab.command(dict(action='load',key='ridge',arm='niche',point='end'))['frames'][0]['m']['t']==45000
from reef.playback import Run
from reef.long_sea import checkpoint
two=Run.load(checkpoint('ridge','niche',18000).read_bytes())
two.advance(1)
assert two.w.step==18001 and not hasattr(two.w.animals[0],'z')
"""],cwd=d,check=True)
    temp.replace(dest)
    print(dest.name,len(files),'verified files,',dest.stat().st_size,'bytes')


if __name__=='__main__':
    build()
