"""Bütün test dosyalarını tek komutla bulur ve çalıştırır.

    python run_tests.py            hızlı testler, yaklaşık 2 dakika
    python run_tests.py --slow     yalnızca yavaş testler
    python run_tests.py --all      hepsi
    python run_tests.py -j 4       dört dosyayı aynı anda çalıştırır
    python run_tests.py ufuk.test_spikes reef.tests.test_model

Her test dosyası ayrı bir Python sürecinde koşar. Böylece bir dosyanın global
rastgele sayı durumu veya yüklediği dünya ötekini etkilemez. -j verildiğinde
yavaş dosyalar test sınıflarına bölünür ve sınıflar ayrı süreçlerde koşar.
"""
import argparse
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
ENV = {**os.environ, 'PYTHONPATH': os.pathsep.join(filter(None, [str(ROOT / 'cekirdek'), os.environ.get('PYTHONPATH')]))}

# 21 Aralık 2026 ölçümü: dört paralel süreçte 30 saniyeyi aşan dosyalar.
SLOW = {
    'ufuk.test_station', 'ufuk.test_journal', 'ufuk.test_web3', 'ufuk.test_ecology',
    'dallar.test_branches', 'ufuk.test_straits', 'ufuk.test_wide', 'ufuk.test_foodweb',
    'ufuk.test_hunting', 'ufuk.test_memory', 'ufuk.test_spikes', 'ufuk.test_rounds',
    'ufuk.test_circuits', 'ufuk.test_founders', 'pelagic.test_volume', 'ufuk.test_nursery_parts', 'ufuk.test_native', 'ufuk.test_series',
}


def discover():
    found = [p.stem for p in (ROOT / 'cekirdek').glob('test_*.py')]
    for package in ('ufuk', 'pelagic', 'dallar'):
        found += [f'{package}.{p.stem}' for p in (ROOT / package).glob('test_*.py')]
    found += [f'reef.tests.{p.stem}' for p in (ROOT / 'reef' / 'tests').glob('test_*.py')]
    return sorted(found)


LIST_CLASSES = '''
import sys, unittest
def walk(suite):
    for test in suite:
        yield from walk(test) if isinstance(test, unittest.TestSuite) else [test]
seen = []
for test in walk(unittest.defaultTestLoader.loadTestsFromName(sys.argv[1])):
    name = type(test).__module__ + '.' + type(test).__qualname__
    if name not in seen:
        seen.append(name)
        print(name)
'''


def split(module):
    """Test classes of one module, so a slow module can use several processes."""
    found = subprocess.run([sys.executable, '-c', LIST_CLASSES, module], cwd=ROOT, env=ENV,
                           capture_output=True, text=True)
    names = found.stdout.split()
    if found.returncode or not names or not all(n.startswith(module + '.') for n in names):
        return [module]
    return names


def run(module):
    start = time.perf_counter()
    done = subprocess.run([sys.executable, '-X', 'utf8', '-m', 'unittest', module], cwd=ROOT, env=ENV,
                          capture_output=True, text=True, encoding='utf-8', errors='replace')
    return module, done.returncode, time.perf_counter() - start, done.stdout + done.stderr


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--all', action='store_true', help='hızlı ve yavaş bütün testler')
    group.add_argument('--slow', action='store_true', help='yalnızca yavaş testler')
    parser.add_argument('-j', '--jobs', type=int, default=1, help='aynı anda çalışan dosya sayısı')
    parser.add_argument('-v', '--verbose', action='store_true', help='geçen dosyaların çıktısını da yaz')
    parser.add_argument('modules', nargs='*', help='belirli test modülleri')
    args = parser.parse_args(argv)

    every = discover()
    unknown = SLOW - set(every)
    if unknown:
        parser.error('SLOW listesinde bulunamayan dosya: ' + ', '.join(sorted(unknown)))
    if args.modules:
        chosen = args.modules
    elif args.all:
        chosen = every
    elif args.slow:
        chosen = [m for m in every if m in SLOW]
    else:
        chosen = [m for m in every if m not in SLOW]

    print(f'{len(chosen)} test dosyası, {max(1, args.jobs)} süreç', flush=True)
    start = time.perf_counter()
    failed = []
    with ThreadPoolExecutor(max(1, args.jobs)) as pool:
        if args.jobs > 1:
            # Slow files first, divided into their test classes.
            parts = pool.map(lambda m: split(m) if m in SLOW else [m], chosen)
            chosen = sorted(sum(parts, []), key=lambda m: m not in SLOW and m.rsplit('.', 1)[0] not in SLOW)
        for module, code, seconds, output in pool.map(run, chosen):
            print(f'{"TAMAM" if code == 0 else "HATA ":5} {seconds:7.1f} sn  {module}', flush=True)
            if code or args.verbose:
                print(output.rstrip(), flush=True)
            if code:
                failed.append(module)
    print(f'Toplam {time.perf_counter() - start:.1f} sn. '
          + (f'{len(failed)} dosya başarısız: {", ".join(failed)}' if failed else 'Hepsi geçti.'))
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
