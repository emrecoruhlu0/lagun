"""Bir kural eklenmiş veya değiştirilmiş kolları tam denge kayıtlarıyla karşılaştırır.

Ön kayıtlar FIKIRLER.md içindedir: "26 Aralık deneyleri". Karşılaştırma kolu
arşivdeki V-Abl-full kayıtlarıdır, yeniden koşulmaz. Aynı başlangıç, aynı akışlar.

    python -X utf8 -m ufuk.nursery_parts --check -j 4   önce: eski kayıtlar bu kodla aynı mı
    python -X utf8 -m ufuk.series kota --run -j 4       eksik koşular, kaldığı yerden sürer
    python -X utf8 -m ufuk.series kota --archive -j 4   biten koşuları doğrulayıp arşivle
    python -X utf8 -m ufuk.series kota --report         hepsi arşivdeyken sonuç

Seriler: kota, parazit, suzucu, zehir, beyin. Hepsi Rust çekirdeğini kullanır.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
from contextlib import closing
import json
import math
import os
from statistics import fmean, median, pstdev

from scipy.stats import wilcoxon

from . import nursery_parts as parts
from .balance import RULES, STAGES, install
from .experiment import continue_run
from .journal import ARCHIVES, BASE, metadata, readonly, restore, revision, sha
from .nursery_parts import END, HALF, PARENT, SEAS, SMALL, START, STREAMS

OTHERS = [r for r in STAGES if r != 'nurseries']
FULL = 'V-Abl-full-{sea}-{stream}'
GROUPS = ('main', 'plants', *SMALL)
LAYERS = ('apex', 'parasite', 'filterer', 'toxin', 'palate')


def ruled(*names):
    return sorted(names, key=RULES.index)


def quota(kind):
    return ruled(*OTHERS, *([kind] if kind else []), 'early_split', 'refuge')


# Arm: title, file prefix, rules. The primary measure is a mean over all steps.
SERIES = {
    'kota': dict(primary='zoo', arms={
        'soft4': ('Yumuşak kota, üs 4', 'V-Kota-soft4-{sea}-{stream}', quota('quota_soft4')),
        'soft2': ('Yumuşak kota, üs 2', 'V-Kota-soft2-{sea}-{stream}', quota('quota_soft2')),
        'minnow': ('Kota yalnız küçük yüzücüde', 'V-Kota-minnow-{sea}-{stream}', quota('quota_minnow')),
        'rest': ('Kota küçük yüzücü dışında', 'V-Kota-rest-{sea}-{stream}', quota('quota_rest')),
        'apex': ('Kota yerine tepe avcı', 'V-Kota-apex-{sea}-{stream}', ruled(*quota(None), 'apex')),
    }),
    'parazit': dict(primary='main', arms={
        'parasite': ('Parazit', 'V-Para-{sea}-{stream}', ruled(*STAGES, 'parasite'))}),
    'suzucu': dict(primary='zoo', arms={
        'filterer': ('Büyük süzücü', 'V-Suz-{sea}-{stream}', ruled(*STAGES, 'filterer'))}),
    # Learning is judged against the same toxin without learning.
    'zehir': dict(primary='main', base=dict(taste='toxin'), arms={
        'toxin': ('Zehirli bitki', 'V-Zehir-yalniz-{sea}-{stream}', ruled(*STAGES, 'toxin')),
        'taste': ('Tat öğrenme', 'V-Zehir-tat-{sea}-{stream}', ruled(*STAGES, 'toxin', 'taste'))}),
    # The circuit without learning is the control. 'refs' are archived arms of another series.
    'beyin': dict(primary='main', refs=dict(toxin='zehir', taste='zehir'),
                  base=dict(path='toxin', learn='path', learn_slow='path'), arms={
        'path': ('Öğrenmeyen devre', 'V-Beyin-yol-{sea}-{stream}', ruled(*STAGES, 'toxin', 'path')),
        'learn': ('Öğrenen devre', 'V-Beyin-hizli-{sea}-{stream}', ruled(*STAGES, 'toxin', 'path', 'learn')),
        'learn_slow': ('Öğrenen devre, bugünkü hız', 'V-Beyin-yavas-{sea}-{stream}',
                       ruled(*STAGES, 'toxin', 'path', 'learn_slow'))}),
}


def refs(series):
    return SERIES[series].get('refs', {'full': None})


def out(series):
    return BASE / 'history' / f'seri_{series}.json'


def run_name(series, arm, sea, stream):
    if arm != 'full' and arm in refs(series):
        return run_name(refs(series)[arm], arm, sea, stream)
    pattern = FULL if arm == 'full' else SERIES[series]['arms'][arm][1]
    return f'{pattern.format(sea=sea, stream=stream)}-{START}-{END}'


def rules(series, arm):
    if arm != 'full' and arm in refs(series):
        return rules(refs(series)[arm], arm)
    return list(STAGES) if arm == 'full' else SERIES[series]['arms'][arm][2]


def runs(series):
    """All arms of one pair first, so an interrupted series stays balanced."""
    return [(series, arm, sea, stream) for stream in STREAMS for sea in SEAS for arm in SERIES[series]['arms']]


def simulate(job, source):
    series, arm, sea, stream = job
    if parts.versions(True) != source:
        raise ValueError('Code changed during the series')
    r = restore(ARCHIVES / (PARENT.format(sea) + '.sqlite'), START)
    install(r.w.pools[0], rules=rules(series, arm), future=stream)
    continue_run(r, END - START, name=run_name(*job), parent=PARENT.format(sea), fast=True)
    return run_name(*job)


def run(series, jobs):
    if parts.modified():
        raise SystemExit('Önce kodu commitle.')
    if not parts.proven(True):
        raise SystemExit('Bu kodla uyumluluk sınaması yapılmadı. Önce ufuk.nursery_parts --check çalıştır.')
    states = {job: parts.state(run_name(*job)) for job in runs(series)}
    broken = [run_name(*job) for job, s in states.items() if s == 'broken']
    if broken:
        raise SystemExit('Yarım veya açık kayıtlar var. Çalışan koşu yoksa ufuk/journal dışına taşı:\n' + '\n'.join(broken))
    source = parts.versions(True)
    parts.parallel([(simulate, job, source) for job, s in states.items() if s is None], jobs)


def archive(series, jobs):
    # The first stream of every arm is verified by Python, without the kernel.
    parts.parallel([(parts.store, run_name(*job), job[3] != STREAMS[0]) for job in runs(series)
                    if parts.state(run_name(*job)) == 'complete'], jobs)


def measure(job):
    series, arm, sea, stream = job
    name = run_name(*job)
    with closing(readonly(ARCHIVES / (name + '.sqlite'))) as db:
        info = metadata(db)
        if (info['start'], info['end'], info['status'], info['parent'], info['future'], info['balance']) != (
                START, END, 'complete', PARENT.format(sea), stream, dict(version=1, rules=rules(series, arm))):
            raise ValueError('Wrong treatment ' + name)
        first = parts.content(db, START)
        first['fork'].pop('balance')
        for layer in LAYERS:
            first['layers'].pop(layer, None)
        steps, blocked, extra = [], [], {k: [] for k in ('apex', 'parasite', 'filterer')}
        meals = None
        for t, pop, plants, events in db.execute('select t,pop,plants,events from steps order by t'):
            if t != START + len(steps):
                raise ValueError('Missing step ' + name)
            web = json.loads(events)['web']
            steps.append((pop, plants, web['small']['pop']))
            blocked.append(web['small']['counts'].get('blocked', 0))
            for k, values in extra.items():
                if k in web:
                    values.append(web[k]['hosts' if k == 'parasite' else 'pop'])
            if 'toxin' in web:
                meals = web['toxin']['counts']
        if len(steps) != END - START + 1:
            raise ValueError('Short run ' + name)
    late = steps[HALF - START + 1:]
    columns = dict(zip(GROUPS, zip(*[(m, p, *s) for m, p, s in late])))
    return dict(series=series, arm=arm, sea=sea, stream=stream, name=name, code=info['code'],
                origin=sha(json.dumps(first, sort_keys=True).encode()),
                whole=parts.average(steps[1:]), late=parts.average(late),
                swing={k: pstdev(v) / fmean(v) if any(v) else None for k, v in columns.items()},
                gone=[k for k, n in zip(SMALL, steps[-1][2]) if n == 0],
                blocked=blocked[-1] - blocked[0], highest=max(sum(s[2]) for s in steps),
                meals=meals, extra={k: dict(first=v[0], last=v[-1], highest=max(v), mean=fmean(v[1:])) for k, v in extra.items() if v})


def ratio(pairs, part, key):
    values = [a[part][key] / b[part][key] if a[part][key] is not None and b[part][key] else None for a, b in pairs]
    return median(values) if None not in values else None


def compare(rows, series, arm):
    """Log ratio of the primary mean to the full arm, or to the arm's own base, same sea and stream."""
    design = SERIES[series]
    base = design.get('base', {}).get(arm, 'full')
    table = {(r['arm'], r['sea'], r['stream']): r for r in rows}
    pairs = [(table[arm, s, v], table[base, s, v]) for s in SEAS for v in STREAMS]
    alpha, key = .05 / len(design['arms']), design['primary']
    d = [math.log(a['whole'][key] / b['whole'][key]) for a, b in pairs]
    centre, low, high = parts.interval(d, alpha)
    p = float(wilcoxon(d, method='auto' if 0 in d else 'exact').pvalue) if any(d) else 1.
    signs = {k: [sum(a['whole'][k] > b['whole'][k] for a, b in pairs), sum(a['whole'][k] < b['whole'][k] for a, b in pairs)]
             for k in GROUPS}
    zoo = sum('zoo' in a['gone'] for a, _ in pairs)
    share = lambda rows: median(r['meals']['toxic'] / r['meals']['meals'] for r in rows) if all(r.get('meals') for r in rows) else None
    return dict(arm=arm, base=base, title=design['arms'][arm][0], n=len(pairs), toxic=[share([a for a, _ in pairs]), share([b for _, b in pairs])], d=d, p=p, alpha=alpha, clear=p <= alpha,
                centre=centre, low=low, high=high, up=sum(x > 0 for x in d), down=sum(x < 0 for x in d),
                zoo_gone=zoo, any_gone=sum(bool(a['gone']) for a, _ in pairs),
                collapsed=zoo >= parts.COLLAPSE * len(pairs), blocked=sum(a['blocked'] > 0 for a, _ in pairs),
                signs=signs, **{part: {k: ratio(pairs, part, k) for k in GROUPS} for part in ('whole', 'late', 'swing')})


def conclusion(series, results):
    """The preregistered reading of the quota series. The others have one arm and speak for themselves."""
    if series == 'zehir':
        found = {r['arm']: ('artırdı' if r['centre'] > 0 else 'azalttı') if r['clear'] else 'değiştirmedi' for r in results}
        return f"Zehir ana canlı sayısını {found['toxin']}. Zehirli dünyada öğrenme ana canlı sayısını {found['taste']}."
    if series == 'beyin':
        found = {r['arm']: ('artırdı' if r['centre'] > 0 else 'azalttı') if r['clear'] else 'değiştirmedi' for r in results}
        return (f"Devrede öğrenme ana canlı sayısını {found['learn']}. "
                f"Bugünkü öğrenme hızı {found['learn_slow']}.")
    if series != 'kota':
        r, = results
        if not r['clear']:
            return 'Ana ölçüde fark bulunmadı.'
        return 'Ana ölçü ' + ('arttı.' if r['centre'] > 0 else 'azaldı.')
    fell = {r['arm'] for r in results if r['collapsed']}
    # A gentler curve only counts when no group is lost and the shared ceiling is never reached.
    whole = {r['arm'] for r in results if not r['collapsed'] and not r['any_gone'] and not r['blocked']}
    text = []
    if 'soft2' in whole:
        text.append('En yumuşak eğri de topluluğu taşıyor, keskin sınır gerekli değil.')
    elif 'soft4' in whole:
        text.append('Üs 4 yetiyor, üs 2 yetmiyor.')
    else:
        text.append('Yumuşak eğriler topluluğu bütünüyle taşımadı.')
    if 'rest' in fell and 'minnow' not in fell:
        text.append('Zooplanktonu küçük yüzücünün kotası koruyor.')
    elif 'minnow' in fell and 'rest' not in fell:
        text.append('Zooplanktonu öteki grupların kotası koruyor.')
    elif 'minnow' in fell:
        text.append('Tek başına hiçbir kota parçası yetmiyor.')
    else:
        text.append('İki kota parçasının her biri tek başına çöküşü önlüyor.')
    text.append('Tepe avcı 2.000 adımda kotanın yerini ' + ('tutmadı.' if 'apex' in fell else 'tuttu: zooplankton çökmedi.'))
    return ' '.join(text)


def analyse(series, rows):
    for sea in SEAS:
        for stream in STREAMS:
            if len({r['origin'] for r in rows if (r['sea'], r['stream']) == (sea, stream)}) != 1:
                raise ValueError(f'Arms start differently {sea} {stream}')
    results = [compare(rows, series, arm) for arm in SERIES[series]['arms']]
    return dict(series=series, code=revision(), start=START, end=END, primary=SERIES[series]['primary'],
                collapse=parts.COLLAPSE, results=results, conclusion=conclusion(series, results), runs=rows)


def report(series, jobs):
    wanted = runs(series) + [(series, arm, sea, stream) for arm in refs(series) for sea in SEAS for stream in STREAMS]
    missing = [run_name(*job) for job in wanted if parts.state(run_name(*job)) != 'archived']
    if missing:
        raise SystemExit(f'{len(missing)} koşu arşivde değil. Yarım sonuca bakılmaz.')
    target = out(series)
    if target.exists():
        raise SystemExit(f'{target.name} zaten var. Üzerine yazılmaz.')
    with ProcessPoolExecutor(jobs) as pool:
        result = analyse(series, list(pool.map(measure, wanted)))
    temporary = target.with_suffix('.tmp')
    temporary.write_text(json.dumps(result, ensure_ascii=False, allow_nan=False, indent=1) + '\n', encoding='utf8')
    os.replace(temporary, target)
    show(result)


def show(result):
    text = lambda values: ', '.join(f'{k} {v:.2f}' if v is not None else f'{k} -' for k, v in values.items())
    for r in result['results']:
        print(f"{r['title']}: {result['primary']} oranı {math.exp(r['centre']):.3f} "
              f"[{math.exp(r['low']):.3f}; {math.exp(r['high']):.3f}]  +{r['up']} -{r['down']}  p={r['p']:.4f}"
              f"{' *' if r['clear'] else ''}  zoo tükenen {r['zoo_gone']}/{r['n']}, grup yitiren {r['any_gone']}, sınıra dayanan {r['blocked']}")
        if r['toxic'][0] is not None:
            print('   zehirli öğün payı:', *[f'{x:.3f}' if x is not None else '-' for x in r['toxic']])
        for part, title in (('whole', 'bütün'), ('late', 'ikinci yarı'), ('swing', 'dalgalanma')):
            print(f'   {title}: {text(r[part])}')
    print(result['conclusion'])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('series', choices=SERIES)
    group = parser.add_mutually_exclusive_group(required=True)
    for name, action in (('run', run), ('archive', archive), ('report', report)):
        group.add_argument('--' + name, dest='action', action='store_const', const=action)
    parser.add_argument('-j', '--jobs', type=int, default=4)
    args = parser.parse_args(argv)
    os.environ.setdefault('OMP_NUM_THREADS', '1')
    if args.action is not report:
        from .native import build
        build()
    args.action(args.series, args.jobs)


if __name__ == '__main__':
    main()
