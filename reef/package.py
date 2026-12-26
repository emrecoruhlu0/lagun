"""Self-contained local experiment release. Never include private saves or caches."""
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile
from .playback import ROOT

from duzen import yer

BASE = ROOT.parent
FILES = """BOGAZ.md Lagun-Bogaz.cmd Lagun-Gecit.cmd Bogaz.html Bogaz-Gecit.html
Bogaz.mp4 Bogaz-Gecit.mp4 Bogaz-sonuclar.html Bogaz-sonuclar.csv Bogaz-uzun.csv
Bogaz-karsilastirma.png Bogaz-yeniden.png Bogaz-yumurta.png Bogaz-turlesme.png
duzen.py config.py agents.py brain.py world.py habitat.py arena.py arena_eval.py
arena_free.py arena-500.pkl open-base.json ecosystem.py lagoon.py lagoon_genome.py tide.py
reef/reference.json.gz reef/channel.json.gz reef/mature.json.gz""".split()


def build():
    manifest = {BASE/f if '/' in f else yer(f) for f in FILES}
    for pat in ('*.py','*.md','static/*.js','static/*.html','static/*.css','tests/*.py'):
        manifest.update(ROOT.glob(pat))
    for label,count in [('ana',48),('gecit',48),('enerji',36),('kontrol',24),('uzun',12),('av',12)]:
        rows = list((ROOT/'experiments'/label).glob('*.json'))
        if len(rows)!=count:
            raise ValueError(f'{label}: {len(rows)} files, expected {count}')
        manifest.update(rows)
    path = BASE/'paketler/Lagun-Bogaz.zip'
    temporary = BASE/'paketler/Lagun-Bogaz.partial'
    checksums = []
    with zipfile.ZipFile(temporary, 'w', compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for f in sorted(manifest):
            rel = f.relative_to(BASE).as_posix()
            assert not f.is_symlink()
            payload = f.read_bytes()
            checksums.append(hashlib.sha256(payload).hexdigest()+'  '+rel)
            z.writestr('Bogaz/'+rel, payload)
        z.writestr('Bogaz/SHA256.txt', '\n'.join(checksums)+'\n')
    with zipfile.ZipFile(temporary) as z, tempfile.TemporaryDirectory() as folder:
        assert z.testzip() is None
        z.extractall(folder)
        cwd=Path(folder)/'Bogaz'
        for f in (cwd/'SHA256.txt').read_text(encoding='utf8').splitlines():
            digest,rel=f.split('  ',1)
            assert hashlib.sha256((cwd/rel).read_bytes()).hexdigest()==digest
        verify = """from reef.playback import Session, CHANNEL_REFERENCE
for lab in (Session(),Session(reference=CHANNEL_REFERENCE)):
    assert lab.run.w.step==35999
    lab.command(dict(op='advance',n=1))
    assert lab.run.w.in_contact
    assert lab.run.w.step==36000
state = lab.command(dict(op='mature'))
assert state['frames'][0]['t']==100000
print('Two launchers and the 100k checkpoint verified')"""
        subprocess.run([sys.executable,'-X','utf8','-c',verify],check=True,cwd=cwd)
        for job in ('reef.verify_replay', 'reef.report'):
            subprocess.run([sys.executable,'-X','utf8','-m',job],check=True,cwd=cwd)
        subprocess.run([sys.executable,'-X','utf8','-m','unittest','discover','-s','reef/tests'],check=True,cwd=cwd)
    temporary.replace(path)
    print(len(manifest), 'files verified', path.stat().st_size, 'bytes')


if __name__=='__main__':
    build()
