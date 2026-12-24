"""Bu bilgisayarda tutulmayan filmleri Dell'den parça parça okur.

`Filmler/dell.json` her uzak filmin boyutunu ve SHA-256 değerini tutar. Lagün
oynatıcının istediği aralığı SSH üzerinden akıtır, film diske yazılmaz.
"""
from functools import lru_cache
import json
from pathlib import Path
import shutil
import subprocess
import sys

from .journal import BASE

FOLDER = 'veri/simu/Filmler'
BLOCK = 256*1024
WINDOWS_SSH = Path(r'C:\Windows\System32\OpenSSH\ssh.exe')
OPTIONS = ['-o', 'BatchMode=yes', '-o', 'ConnectTimeout=4']
HOME = ['-o', 'ProxyJump=none', '-o', 'HostKeyAlias=10.13.13.2']
# Ev ağında kablolu ve kablosuz adres, dışarıda VDS üzerinden `ssh dell`.
ROUTES = [['-o', 'HostName=192.168.1.14', *HOME], ['-o', 'HostName=192.168.1.15', *HOME], []]


@lru_cache
def catalog():
    path = BASE/'Filmler'/'dell.json'
    return json.loads(path.read_text('utf8')) if path.is_file() else {}


def available(name):
    """The film can be played, from this disk or from Dell."""
    return (BASE/'Filmler'/name).is_file() or name in catalog()


def command(name, low, count, route):
    if name not in catalog():
        raise ValueError(name)
    ssh = str(WINDOWS_SSH) if WINDOWS_SSH.is_file() else shutil.which('ssh') or 'ssh'
    return [ssh, *OPTIONS, *route, 'dell', f'tail -c +{int(low)+1} {FOLDER}/{name} | head -c {int(count)}']


def start(name, low, count):
    """Return the running transfer and its first block, or None if Dell is unreachable."""
    for route in list(ROUTES):
        proc = subprocess.Popen(command(name, low, count, route), stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0)
        block = proc.stdout.read1(BLOCK)
        if block:
            # Sonraki istekler çalışan yoldan başlar.
            ROUTES.sort(key=lambda r: r is not route)
            return proc, block
        stop(proc)
    return None


def stop(proc):
    proc.kill()
    proc.stdout.close()
    proc.wait()
