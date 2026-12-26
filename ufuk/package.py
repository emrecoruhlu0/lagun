"""Build a self-contained release from a fixed allowlist. Never include user sessions."""
import hashlib
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
from dallar.package import TOP, REEF, SEA
from .world import ROOT,OUT,ARMS,source,path,views,START,END
from .fauna import FINISH

from duzen import yer

BASE=ROOT.parent
ASSETS="""Lagun-Gecmis.cmd UFUK.md Lagun-Ufuk.cmd Lagun-Ufuk-CUDA.cmd Ufuk-3D.html Ufuk-3D.csv Ufuk-3D.png
Ufuk-Vatoz.png Ufuk-F2.png Ufuk-Noron.png Ufuk-Beyin.png Ufuk-Beyin.mp4 Dallar-3D.html"""
LOCAL="""timeline.html index.html style.css view.js scene.js shelf.js neuro.js verification.log
onceki-kaynaklar.zip originals.json timing.json vision.json compute.json graphics.json endpoint-speed.json"""


def build(output=ROOT/'experiments'):
    files={yer(f) for f in (TOP.split('DALLAR.md')[0]+ASSETS).split()}
    files.update(BASE/'reef'/(mod+'.py') for mod in REEF.split())
    files.update(BASE/'pelagic'/s for s in SEA.split())
    files.update(BASE/'dallar'/(name+'.py') for name in ('__init__','engine','flora','social','report','package'))
    files.update(ROOT.glob('*.py'))
    files.update(ROOT/f for f in LOCAL.split())
    for arm in ARMS:
        files.update((source(arm),OUT/(arm+'.brain.gz')))
        files.update(path(arm,t) for t in range(START,END+1,3000))
    files.update((path('V',END),path('V',FINISH)))
    for arm in (*ARMS,'V'):
        files.update((OUT/(arm+'.json'),views(arm)))
    from datetime import datetime
    dest=output/('Lagun-Ufuk-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.zip')
    dest.parent.mkdir(parents=True,exist_ok=True)
    temp=dest.with_suffix('.partial')
    checks={}
    with ZipFile(temp,'w',compression=ZIP_DEFLATED,compresslevel=2) as z:
        for f in sorted(files):
            assert f.is_file() and not f.is_symlink(),f
            key=f.relative_to(BASE).as_posix()
            data=f.read_bytes()
            checks[key]=hashlib.sha256(data).hexdigest()
            z.writestr('Lagun-Ufuk/'+key,data,compress_type=ZIP_STORED if f.suffix in ('.gz','.zip','.mp4','.png') else ZIP_DEFLATED)
        z.writestr('Lagun-Ufuk/SHA256.txt',''.join(d+'  '+k+'\n' for k,d in checks.items()))
    with TemporaryDirectory() as tmp,ZipFile(temp) as z:
        z.extractall(tmp)
        work=Path(tmp)/'Lagun-Ufuk'
        for rel,digest in checks.items():
            assert hashlib.sha256((work/rel).read_bytes()).hexdigest()==digest
        subprocess.run([sys.executable,'-X','utf8','-c',"""
from ufuk.viewer import Lab,page
lab=Lab()
assert 'WebGL' in page('local')
r=lab.command(dict(op='open',arm='V',source=69000))
reply=lab.command(dict(op='step',arm='V',rev=r['rev'],n=1))
assert reply['frames'][0]['m']['t']==69001 and reply['frames'][0]['inputs']
assert lab.command(dict(op='open',arm='A',source='start'))['frames'][0]['m']['t']==54000
"""],cwd=work,check=True)
    temp.replace(dest)
    print(dest.name,len(files),'files verified',dest.stat().st_size,'bytes')


if __name__=='__main__':
    build()
