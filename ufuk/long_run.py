"""Yumuşak kota daha uzun sürede de topluluğu taşıyor mu?

Arşivdeki 160.000–162.000 koşularını 168.000'e kadar sürdürür. Yeni rastlantı
akışı verilmez, 162.000'deki farklar başlangıca taşınır. Ön kayıt FIKIRLER.md
içindedir: "26 Aralık deneyleri", yumuşak kotayla uzun koşu.

    python -X utf8 -m ufuk.long_run --run -j 5
    python -X utf8 -m ufuk.long_run --archive -j 5
    python -X utf8 -m ufuk.long_run --report
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
from contextlib import closing
import json
import os
from statistics import fmean, median, pstdev

from . import nursery_parts as parts, series
from .experiment import continue_run
from .journal import ARCHIVES, BASE, metadata, readonly, restore, revision
from .nursery_parts import SEAS, SMALL, STREAMS

START, LATE, END = 162000, 165000, 168000
FUTURES = STREAMS[:3]
ARMS = {'full': 'Eski kota', 'soft2': 'Yumuşak kota, üs 2'}
OUT = BASE / 'history' / 'uzun_kota.json'


def parent(arm, sea, stream):
    return series.run_name('kota', arm, sea, stream)


def run_name(arm, sea, stream):
    return f'V-Uzun-{arm}-{sea}-{stream}-{START}-{END}'


def runs():
    return [(arm, sea, stream) for stream in FUTURES for sea in SEAS for arm in ARMS]


def simulate(job, source):
    if parts.versions(True) != source:
        raise ValueError('Code changed during the series')
    r = restore(ARCHIVES / (parent(*job) + '.sqlite'), START)
    continue_run(r, END - START, name=run_name(*job), parent=parent(*job), fast=True)
    return run_name(*job)


def run(jobs):
    if parts.modified():
        raise SystemExit('Önce kodu commitle.')
    if not parts.proven(True):
        raise SystemExit('Bu kodla uyumluluk sınaması yapılmadı. Önce ufuk.nursery_parts --check çalıştır.')
    states = {job: parts.state(run_name(*job)) for job in runs()}
    if 'broken' in states.values():
        raise SystemExit('Yarım veya açık kayıtlar var.')
    source = parts.versions(True)
    parts.parallel([(simulate, job, source) for job, s in states.items() if s is None], jobs)


def archive(jobs):
    # One long run per arm is verified by Python, without the kernel.
    slow = {(arm, 'Straits', FUTURES[0]) for arm in ARMS}
    parts.parallel([(parts.store, run_name(*job), job not in slow) for job in runs()
                    if parts.state(run_name(*job)) == 'complete'], jobs)


def measure(job):
    arm, sea, stream = job
    with closing(readonly(ARCHIVES / (run_name(*job) + '.sqlite'))) as db:
        info = metadata(db)
        if (info['start'], info['end'], info['status'], info['parent'], info['future'], info['balance']['rules']) != (
                START, END, 'complete', parent(*job), stream, series.rules('kota', arm)):
            raise ValueError('Wrong treatment ' + run_name(*job))
        rows, blocked = [], []
        for t, pop, plants, events in db.execute('select t,pop,plants,events from steps order by t'):
            small = json.loads(events)['web']['small']
            rows.append((pop, plants, *small['pop']))
            blocked.append(small['counts'].get('blocked', 0))
        if t != END or len(rows) != END - START + 1:
            raise ValueError('Missing steps ' + run_name(*job))
    columns = dict(zip(series.GROUPS, zip(*rows[LATE - START + 1:])))
    return dict(arm=arm, sea=sea, stream=stream, name=run_name(*job), code=info['code'],
                mean={k: fmean(v) for k, v in columns.items()}, lowest={k: min(v) for k, v in columns.items()},
                swing={k: pstdev(v) / fmean(v) if any(v) else None for k, v in columns.items()},
                gone=[k for k, n in zip(('main', *SMALL), (rows[-1][0], *rows[-1][2:])) if n == 0],
                blocked=blocked[-1] - blocked[0])


def analyse(rows):
    table = {(r['arm'], r['sea'], r['stream']): r for r in rows}
    pairs = [(table['soft2', s, v], table['full', s, v]) for s in SEAS for v in FUTURES]
    result = {part: {k: [a[part][k] / b[part][k] if a[part][k] is not None and b[part][k] else None for a, b in pairs]
                     for k in series.GROUPS} for part in ('mean', 'swing')}
    lost = {arm: sum(bool(r['gone']) for r in rows if r['arm'] == arm) for arm in ARMS}
    held = not lost['soft2'] and not any(r['blocked'] for r in rows if r['arm'] == 'soft2')
    text = ('Yumuşak kota 8.000 adımda da topluluğu taşıdı.' if held
            else 'Yumuşak kota uzun koşuda topluluğu bütünüyle taşımadı.')
    if lost['full']:
        text += f" Eski kotayla da {lost['full']} koşuda grup yitirildi."
    return dict(code=revision(), start=START, late=LATE, end=END, ratios=result, lost=lost, held=held,
                conclusion=text, runs=rows)


def report(jobs):
    if any(parts.state(run_name(*job)) != 'archived' for job in runs()):
        raise SystemExit('Bütün koşular arşivde değil. Yarım sonuca bakılmaz.')
    if OUT.exists():
        raise SystemExit(f'{OUT.name} zaten var. Üzerine yazılmaz.')
    with ProcessPoolExecutor(jobs) as pool:
        result = analyse(list(pool.map(measure, runs())))
    temporary = OUT.with_suffix('.tmp')
    temporary.write_text(json.dumps(result, ensure_ascii=False, allow_nan=False, indent=1) + '\n', encoding='utf8')
    os.replace(temporary, OUT)
    for part, title in (('mean', 'ortalama'), ('swing', 'dalgalanma')):
        print(title, {k: (round(median(v), 3), f'+{sum(x > 1 for x in v)}') for k, v in result['ratios'][part].items() if None not in v})
    print('grup yitiren', result['lost'])
    print(result['conclusion'])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    group = parser.add_mutually_exclusive_group(required=True)
    for name, action in (('run', run), ('archive', archive), ('report', report)):
        group.add_argument('--' + name, dest='action', action='store_const', const=action)
    parser.add_argument('-j', '--jobs', type=int, default=4)
    args = parser.parse_args(argv)
    os.environ.setdefault('OMP_NUM_THREADS', '1')
    if args.action is not report:
        from .native import build
        build()
    args.action(args.jobs)


if __name__ == '__main__':
    main()
