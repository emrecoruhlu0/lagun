"""Kota bulguları başka başlangıçlarda da geçerli mi?

168.000–200.000 arasındaki beş kayıttan, iki denizde. Üç kol da aynı yeni
rastlantı akışını alır. Ön kayıt FIKIRLER.md içindedir: "26 Aralık deneyleri",
başka başlangıçlar.

    python -X utf8 -m ufuk.other_starts --run -j 5
    python -X utf8 -m ufuk.other_starts --archive -j 5
    python -X utf8 -m ufuk.other_starts --report
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
from contextlib import closing
import json
import math
import os
from statistics import median

from scipy.stats import wilcoxon

from . import nursery_parts as parts, series
from .balance import rearrange
from .experiment import continue_run
from .journal import ARCHIVES, BASE, metadata, readonly, restore, revision, sha
from .nursery_parts import SEAS, SMALL

# Starting step: new random stream, fixed in the preregistration of 22 December.
STARTS = {168000: 163003, 176000: 163019, 184000: 163027, 192000: 163061, 200000: 163063}
STEPS, HALF = 2000, 1000
ARMS = {'full': 'Eski kota', 'soft2': 'Yumuşak kota, üs 2', 'rest': 'Kota küçük yüzücü dışında'}
LIMIT = .05 / 2
OUT = BASE / 'history' / 'baska_baslangiclar.json'


def parent(sea, start):
    return f'V-Bal4-{sea}-{start - 2000}-{start}'


def run_name(arm, sea, start):
    return f'V-Bas-{arm}-{sea}-{STARTS[start]}-{start}-{start + STEPS}'


def runs():
    return [(arm, sea, start) for start in STARTS for sea in SEAS for arm in ARMS]


def simulate(job, source):
    if parts.versions(True) != source:
        raise ValueError('Code changed during the series')
    arm, sea, start = job
    r = restore(ARCHIVES / (parent(sea, start) + '.sqlite'), start)
    rearrange(r.w.pools[0], series.rules('kota', arm), STARTS[start])
    continue_run(r, STEPS, name=run_name(*job), parent=parent(sea, start), fast=True)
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
    # The first start of every arm in both seas is verified by Python.
    first = min(STARTS)
    parts.parallel([(parts.store, run_name(*job), job[2] != first) for job in runs()
                    if parts.state(run_name(*job)) == 'complete'], jobs)


def measure(job):
    arm, sea, start = job
    with closing(readonly(ARCHIVES / (run_name(*job) + '.sqlite'))) as db:
        info = metadata(db)
        if (info['start'], info['end'], info['status'], info['parent'], info['future'], info['balance']['rules']) != (
                start, start + STEPS, 'complete', parent(sea, start), STARTS[start], series.rules('kota', arm)):
            raise ValueError('Wrong treatment ' + run_name(*job))
        first = parts.content(db, start)
        first['fork'].pop('balance')
        rows, blocked = [], []
        for t, pop, plants, events in db.execute('select t,pop,plants,events from steps order by t'):
            small = json.loads(events)['web']['small']
            rows.append((pop, plants, small['pop']))
            blocked.append(small['counts'].get('blocked', 0))
        if t != start + STEPS or len(rows) != STEPS + 1:
            raise ValueError('Missing steps ' + run_name(*job))
    return dict(arm=arm, sea=sea, start=start, stream=STARTS[start], name=run_name(*job), code=info['code'],
                origin=sha(json.dumps(first, sort_keys=True).encode()),
                whole=parts.average(rows[1:]), late=parts.average(rows[HALF + 1:]),
                gone=[k for k, n in zip(SMALL, rows[-1][2]) if n == 0], blocked=blocked[-1] - blocked[0])


def analyse(rows):
    table = {(r['arm'], r['sea'], r['start']): r for r in rows}
    results = []
    for sea in SEAS:
        for start in STARTS:
            if len({table[arm, sea, start]['origin'] for arm in ARMS}) != 1:
                raise ValueError(f'Arms start differently {sea} {start}')
    for arm in list(ARMS)[1:]:
        pairs = [(table[arm, s, t], table['full', s, t]) for s in SEAS for t in STARTS]
        d = [math.log(a['whole']['zoo'] / b['whole']['zoo']) for a, b in pairs]
        centre, low, high = parts.interval(d, LIMIT)
        p = float(wilcoxon(d, method='auto' if 0 in d else 'exact').pvalue) if any(d) else 1.
        zoo = sum('zoo' in a['gone'] for a, _ in pairs)
        results.append(dict(arm=arm, title=ARMS[arm], n=len(pairs), d=d, p=p, clear=p <= LIMIT, centre=centre, low=low,
                            high=high, up=sum(x > 0 for x in d), down=sum(x < 0 for x in d), zoo_gone=zoo,
                            any_gone=sum(bool(a['gone']) for a, _ in pairs), blocked=sum(a['blocked'] > 0 for a, _ in pairs),
                            collapsed=zoo >= parts.COLLAPSE * len(pairs),
                            whole={k: median(a['whole'][k] / b['whole'][k] for a, b in pairs) for k in series.GROUPS}))
    soft, rest = results
    held = not soft['any_gone'] and not soft['blocked']
    text = ('Yumuşak kota bütün başlangıçlarda topluluğu taşıdı. ' if held
            else 'Yumuşak kota bütün başlangıçlarda topluluğu taşımadı. ')
    text += ('Küçük yüzücünün kotası kalkınca zooplankton burada da çöktü.' if rest['collapsed']
             else 'Küçük yüzücünün kotası kalkınca zooplankton bu başlangıçlarda çökmedi.')
    return dict(code=revision(), starts=STARTS, steps=STEPS, results=results, held=held, conclusion=text,
                full_gone=sum(bool(r['gone']) for r in rows if r['arm'] == 'full'), runs=rows)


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
    for r in result['results']:
        print(f"{r['title']}: zooplankton oranı {math.exp(r['centre']):.3f} [{math.exp(r['low']):.3f}; {math.exp(r['high']):.3f}]"
              f"  +{r['up']} -{r['down']}  p={r['p']:.4f}  tükenen {r['zoo_gone']}/{r['n']}, grup yitiren {r['any_gone']}, sınıra dayanan {r['blocked']}")
        print('   ', {k: round(v, 2) for k, v in r['whole'].items()})
    print('eski kotayla grup yitiren', result['full_gone'])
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
