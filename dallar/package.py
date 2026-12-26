"""Package only A/F/G outputs and their runtime and source checkpoint. No user saves."""
import hashlib
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED
from .engine import ROOT,OUT,ARMS,SOURCE,START,END,save_path,video_path

from duzen import yer

BASE=ROOT.parent
TOP="""duzen.py config.py agents.py brain.py world.py habitat.py arena.py arena_eval.py arena_free.py
arena-500.pkl open-base.json ecosystem.py lagoon.py lagoon_genome.py tide.py
DALLAR.md Lagun-AFG.cmd Dallar-3D.html Dallar-3D.csv Dallar-G.png Dallar-F.png Dallar-yakin.png"""
REEF="""__init__ model ocean inheritance isolation genome checkpoint playback viewer trials branches
atlas_trials niches long_sea"""
SEA="""__init__.py volume.py branch.py experiment.py viewer.py scene.js
vendor/three.js vendor/THREE-LICENSE.txt"""


def build():
    files={yer(s) for s in TOP.split()}
    files.update(BASE/'reef'/(mod+'.py') for mod in REEF.split())
    files.update(BASE/'pelagic'/s for s in SEA.split())
    files.add(BASE/'reef/static/shelf.js')
    files.add(SOURCE)
    for pat in ('*.py','index.html','style.css','view.js'):
        files.update(ROOT.glob(pat))
    for arm in ARMS:
        files.update((OUT/(arm+'.json'),video_path(arm)))
        files.update(save_path(arm,t) for t in range(START,END+1,3000) if save_path(arm,t).exists())
    files.add(save_path('F',47624))
    dest=BASE/'paketler/Lagun-AFG.zip'
    temp=dest.with_suffix('.partial')
    checks={}
    with ZipFile(temp,'w',compression=ZIP_DEFLATED,compresslevel=3) as z:
        for f in sorted(files):
            assert f.is_file() and not f.is_symlink()
            key=f.relative_to(BASE).as_posix()
            data=f.read_bytes()
            checks[key]=hashlib.sha256(data).hexdigest()
            z.writestr('Lagun-AFG/'+key,data)
        z.writestr('Lagun-AFG/SHA256.txt',''.join(d+'  '+k+'\n' for k,d in checks.items()))
    with TemporaryDirectory() as tmp,ZipFile(temp) as z:
        z.extractall(tmp)
        work=Path(tmp)/'Lagun-AFG'
        for rel,digest in checks.items():
            assert hashlib.sha256((work/rel).read_bytes()).hexdigest()==digest
        subprocess.run([sys.executable,'-X','utf8','-c',"""
from dallar.viewer import Lab,page
lab=Lab()
assert 'WebGL' in page('local')
r=lab.command(dict(op='open',arm='G',source=54000))
reply=lab.command(dict(op='step',arm='G',rev=r['rev'],n=1))
assert reply['frames'][0]['m']['t']==54001
"""],cwd=work,check=True)
    temp.replace(dest)
    print(dest.name,len(files),'files verified',dest.stat().st_size,'bytes')


if __name__=='__main__':
    build()
