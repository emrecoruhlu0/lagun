"""'Yavru alanları' kuralının hangi parçası zooplanktonu koruyor?

Ön kayıt FIKIRLER.md içindedir: "Yeni iki deney, ön kayıt", 2. deney.
Kural üç parçadır: kota, erken bölünme ve sığınak. Her yeni kol birini çıkarır.
Tam kol ve parçasız kol arşivdeki V-Abl kayıtlarıdır, yeniden koşulmaz.

    python -X utf8 -m ufuk.nursery_parts --check -j 4     eski kayıtlar yeni kodla aynı mı
    python -X utf8 -m ufuk.nursery_parts --run -j 4       42 yeni koşu, kaldığı yerden sürer
    python -X utf8 -m ufuk.nursery_parts --archive -j 4   biten koşuları doğrulayıp arşivle
    python -X utf8 -m ufuk.nursery_parts --report         42 koşu da arşivdeyken sonuç

Koşular Rust çekirdeğini kullanır (ufuk/native.py). --check hem onu hem Python'u
sınar. Arşivlerken ilk akışın altı koşusu Python ile, kalanı Rust ile doğrulanır.
--python her şeyi Rust olmadan yapar.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from contextlib import closing, redirect_stdout
import gzip
import io
import json
import math
import os
from statistics import fmean, median

from scipy.stats import wilcoxon

from .balance import PARTS, STAGES, install, without_parts
from .brain_lab import modified
from .ecology import MOBILE
from .experiment import continue_run
from .journal import ARCHIVES, BASE, LOCAL, metadata, observation, readonly, restore, revision, sha, source_hash
from .world import pack

SEAS = dict(Straits='Boğazlar', Reference='Ufuk')
STREAMS = (162011, 162029, 162043, 162061, 162079, 162097, 162113)
START, HALF, END = 160000, 161000, 162000
PARENT = 'V-Web3-{}-155000-160000'
FULL, NONE = 'full', 'no-nurseries'
# Arm, title and the piece it lacks.
NEW = {'no-quota': ('Kotasız', 'quota'), 'no-early_split': ('Erken bölünmesiz', 'early_split'),
       'no-refuge': ('Sığınaksız', 'refuge')}
TITLES = {FULL: 'Tam', **{arm: title for arm, (title, _) in NEW.items()}, NONE: 'Hiçbiri'}
LIMIT = .05 / len(NEW)
# An arm collapses when zooplankton is gone at the end of at least half its runs.
COLLAPSE = .5
# Two archived arms in both seas, replayed in full.
SAMPLE = [(arm, sea, STREAMS[0]) for arm in (FULL, NONE) for sea in SEAS]
PROOF = LOCAL / 'denge_parcalari_uyum.json'
OUT = BASE / 'history' / 'denge_parcalari.json'
SMALL = ('zoo', 'minnow', 'scavenger', 'decomposer')


def rules(arm):
    if arm == FULL:
        return list(STAGES)
    if arm == NONE:
        return [r for r in STAGES if r != 'nurseries']
    return without_parts(list(STAGES), [NEW[arm][1]])


def run_name(arm, sea, stream):
    return f'V-Abl-{arm}-{sea}-{stream}-{START}-{END}'


def runs():
    """All arms of one pair first, so an interrupted series stays balanced."""
    return [(arm, sea, stream) for stream in STREAMS for sea in SEAS for arm in NEW]


def begin(arm, sea, stream):
    r = restore(ARCHIVES / (PARENT.format(sea) + '.sqlite'), START)
    install(r.w.pools[0], rules=rules(arm), future=stream)
    return r


# Compatibility of the archived arms with the present code.

def engine(fast):
    if fast:
        from .native import accelerate
        return accelerate()


def same_start(job):
    """The present code must build the archived starting world, byte for byte."""
    with closing(readonly(ARCHIVES / (run_name(*job) + '.sqlite'))) as db:
        expected = metadata(db)['source_sha']
    if sha(pack(begin(*job))) != expected:
        raise ValueError('Different start ' + run_name(*job))
    return run_name(*job), START, START, 'python'


def same_steps(job, lo, hi, fast):
    """Replay between two stored checkpoints and compare every step."""
    engine(fast)
    file = ARCHIVES / (run_name(*job) + '.sqlite')
    r = restore(file, lo)
    previous = {a.id for a in r.w.pools[0].prey}
    with closing(readonly(file)) as db:
        steps = db.execute('select t,digest from steps where t>? and t<=? order by t', (lo, hi)).fetchall()
        final = db.execute('select sha from anchors where t=?', (hi,)).fetchone()[0]
    if [t for t, _ in steps] != list(range(lo + 1, hi + 1)):
        raise ValueError('Missing steps')
    for t, digest in steps:
        r.advance(1)
        previous, row = observation(r, previous)
        if r.w.step != t or row[-1] != digest:
            raise ValueError(f'{run_name(*job)} differs at {t}')
    if sha(pack(r)) != final:
        raise ValueError(f'{run_name(*job)} ends differently at {hi}')
    return run_name(*job), lo, hi, 'rust' if fast else 'python'


def quiet(function, *args):
    from reef.trials import priority
    priority()
    with redirect_stdout(io.StringIO()):
        return function(*args)


def parallel(tasks, jobs):
    """Print each finished task. Report all failures at the end, never hide one."""
    done, failed = [], []
    with ProcessPoolExecutor(jobs, max_tasks_per_child=1) as pool:
        waiting = {pool.submit(quiet, *task): task for task in tasks}
        for future in as_completed(waiting):
            try:
                done.append(future.result())
                print(f'{len(done)}/{len(tasks)}', done[-1], flush=True)
            except Exception as error:
                failed.append(f'{waiting[future][1:]}: {type(error).__name__}: {error}')
                print('HATA', failed[-1], flush=True)
    if failed:
        raise SystemExit(f'{len(failed)} iş başarısız.')
    return done


def versions(fast):
    from .native import identity
    return dict(source_hash=source_hash(), kernel=identity() if fast else None)


def check(jobs, fast=True):
    source = versions(fast)
    tasks = [(same_steps, job, lo, hi, kernel) for kernel in ((False, True) if fast else (False,))
             for job in SAMPLE for lo, hi in ((START, HALF), (HALF, END))]
    tasks += [(same_start, job) for job in SAMPLE]
    done = parallel(tasks, jobs)
    if versions(fast) != source:
        raise SystemExit('Sınama sürerken kod değişti. Yeniden çalıştır.')
    PROOF.parent.mkdir(parents=True, exist_ok=True)
    PROOF.write_text(json.dumps(dict(source, checked=sorted(done))), encoding='utf8')
    print('Eski kayıtlar bu kodla adım adım aynı çıktı.')


def proven(fast=True):
    """A check of the kernel also covers Python, not the other way round."""
    if not PROOF.is_file():
        return False
    proof = json.loads(PROOF.read_text(encoding='utf8'))
    return all(proof.get(k) == v for k, v in versions(fast).items() if v is not None)


# New runs.

def state(name):
    """'archived', 'complete', 'broken' or None."""
    if (ARCHIVES / (name + '.sqlite')).exists():
        return 'archived'
    file = LOCAL / (name + '.sqlite')
    if not file.exists():
        return None
    try:
        with closing(readonly(file)) as db:
            return 'complete' if metadata(db).get('status') == 'complete' else 'broken'
    except Exception:
        return 'broken'


def simulate(job, source, fast):
    if versions(fast) != source:
        raise ValueError('Code changed during the series')
    r = begin(*job)
    continue_run(r, END - START, name=run_name(*job), parent=PARENT.format(job[1]), fast=fast)
    return run_name(*job)


def run(jobs, fast=True):
    if modified():
        raise SystemExit('Önce kodu commitle.')
    if not proven(fast):
        raise SystemExit('Bu kodla uyumluluk sınaması yapılmadı. Önce --check çalıştır.')
    states = {job: state(run_name(*job)) for job in runs()}
    broken = [run_name(*job) for job, s in states.items() if s == 'broken']
    if broken:
        raise SystemExit('Yarım veya açık kayıtlar var. Çalışan koşu yoksa ufuk/journal dışına taşı:\n' + '\n'.join(broken))
    source = versions(fast)
    parallel([(simulate, job, source, fast) for job, s in states.items() if s is None], jobs)


def store(name, fast):
    from .freeze_run import publish
    engine(fast)
    return str(publish(name)), 'rust' if fast else 'python'


def archive(jobs, fast=True):
    # Independent of the kernel in one stream: every arm in both seas.
    parallel([(store, run_name(*job), fast and job[2] != STREAMS[0]) for job in runs()
              if state(run_name(*job)) == 'complete'], jobs)


# Analysis.

def content(db, t):
    digest, raw = db.execute('select sha,content from anchors where t=?', (t,)).fetchone()
    if sha(raw) != digest:
        raise ValueError('Corrupt checkpoint')
    return json.loads(gzip.decompress(raw))


def average(rows):
    """Means over the given steps. rows: (main, plants, small counts)."""
    result = dict(main=fmean(r[0] for r in rows), plants=fmean(r[1] for r in rows))
    result.update((k, fmean(r[2][i] for r in rows)) for i, k in enumerate(SMALL))
    return result


def measure(job):
    arm, sea, stream = job
    name = run_name(*job)
    with closing(readonly(ARCHIVES / (name + '.sqlite'))) as db:
        info = metadata(db)
        if (info['run'], info['start'], info['end'], info['status'], info['parent'], info['future'],
                info['balance']) != (name, START, END, 'complete', PARENT.format(sea), stream,
                                     dict(version=1, rules=rules(arm))):
            raise ValueError('Wrong treatment ' + name)
        first = content(db, START)
        first['fork'].pop('balance')
        steps, blocked = [], []
        for t, pop, plants, events in db.execute('select t,pop,plants,events from steps order by t'):
            if t != START + len(steps):
                raise ValueError('Missing step ' + name)
            small = json.loads(events)['web']['small']
            steps.append((pop, plants, small['pop']))
            blocked.append(small['counts'].get('blocked', 0))
        if len(steps) != END - START + 1:
            raise ValueError('Short run ' + name)
    return dict(arm=arm, sea=sea, stream=stream, name=name, code=info['code'], source_hash=info['source_hash'],
                origin=sha(json.dumps(first, sort_keys=True).encode()),
                whole=average(steps[1:]), late=average(steps[HALF - START + 1:]),
                gone=steps[-1][2][0] == 0, blocked=blocked[-1] - blocked[0],
                highest=max(sum(s[2]) for s in steps))


def ranks(n):
    """How many of the 2**n sign patterns give each signed-rank sum."""
    ways = [1]
    for rank in range(1, n + 1):
        new = ways + [0] * rank
        for total, count in enumerate(ways):
            new[total + rank] += count
        ways = new
    return ways


def interval(d, alpha):
    """Hodges-Lehmann centre and the interval that inverts the exact signed-rank test."""
    walsh = sorted((d[i] + d[j]) / 2 for i in range(len(d)) for j in range(i, len(d)))
    # c: the largest rank sum the test still rejects.
    tail, c = 0, -1
    for ways in ranks(len(d)):
        tail += ways
        if 2 * tail / 2 ** len(d) > alpha:
            break
        c += 1
    if c < 0:
        raise ValueError('Too few pairs for this interval')
    return median(walsh), walsh[c], walsh[-c - 1]


def compare(rows, arm):
    """Log ratio of mean zooplankton to the full arm, same sea and stream."""
    table = {(r['arm'], r['sea'], r['stream']): r for r in rows}
    pairs = [(table[arm, s, v], table[FULL, s, v]) for s in SEAS for v in STREAMS]
    result = dict(arm=arm, title=TITLES[arm], n=len(pairs), gone=sum(a['gone'] for a, _ in pairs),
                  blocked=sum(a['blocked'] > 0 for a, _ in pairs), highest=max(a['highest'] for a, _ in pairs))
    for part in ('whole', 'late'):
        ratios = {}
        for k in ('zoo', 'minnow', 'main', 'plants'):
            # Extinct before the second half: the ratio is 0, its logarithm does not exist.
            values = [a[part][k] / b[part][k] if b[part][k] else None for a, b in pairs]
            ratios[k] = median(values) if None not in values else None
        result[part] = ratios
    d = [math.log(a['whole']['zoo'] / b['whole']['zoo']) for a, b in pairs]
    centre, low, high = interval(d, LIMIT)
    p = float(wilcoxon(d, method='auto' if 0 in d else 'exact').pvalue) if any(d) else 1.
    result.update(d=d, up=sum(x > 0 for x in d), down=sum(x < 0 for x in d), p=p, clear=p <= LIMIT,
                  centre=centre, low=low, high=high, collapsed=result['gone'] >= COLLAPSE * len(pairs))
    return result


def conclusion(results):
    """The preregistered reading. Collapse, not significance, drives the decision."""
    fell = {r['arm'] for r in results if r['collapsed']} & set(NEW)
    if fell == {'no-quota'}:
        return 'Yalnız kotasız kol çöktü. Dengeyi kota taşıyor. Sonraki adım daha yumuşak bir eğri.'
    if 'no-quota' in fell:
        return 'Kotasız kol çöktü, ama yalnız o değil. Dengeyi tek başına kotaya bağlayamayız.'
    text = 'Kotasız kol ayakta kaldı. Kotanın kaldırılması uzun koşuda sınanabilir.'
    if fell:
        text += ' Çöken: ' + ', '.join(TITLES[a] for a in NEW if a in fell) + '.'
    return text


def report(jobs, fast=True):
    wanted = [(arm, sea, stream) for arm in TITLES for sea in SEAS for stream in STREAMS]
    missing = [run_name(*job) for job in wanted if state(run_name(*job)) != 'archived']
    if missing:
        raise SystemExit(f'{len(missing)} koşu arşivde değil. Yarım sonuca bakılmaz.')
    if OUT.exists():
        raise SystemExit(f'{OUT.name} zaten var. Üzerine yazılmaz.')
    with ProcessPoolExecutor(jobs) as pool:
        rows = list(pool.map(measure, wanted))
    result = analyse(rows)
    temporary = OUT.with_suffix('.tmp')
    temporary.write_text(json.dumps(result, ensure_ascii=False, allow_nan=False, indent=1) + '\n', encoding='utf8')
    os.replace(temporary, OUT)
    show(result)


def analyse(rows):
    for sea in SEAS:
        for stream in STREAMS:
            if len({r['origin'] for r in rows if (r['sea'], r['stream']) == (sea, stream)}) != 1:
                raise ValueError(f'Arms start differently {sea} {stream}')
    results = [compare(rows, arm) for arm in TITLES if arm != FULL]
    return dict(code=revision(), start=START, end=END, limit=LIMIT, collapse=COLLAPSE, ceiling=MOBILE,
                results=results, conclusion=conclusion(results), runs=rows)


def show(result):
    for r in result['results']:
        known = ' (önceden bilinen, sınama dışı)' if r['arm'] == NONE else ''
        print(f"{r['title']}{known}: zooplankton oranı {math.exp(r['centre']):.3f} "
              f"[{math.exp(r['low']):.3f}; {math.exp(r['high']):.3f}]  +{r['up']} -{r['down']}  p={r['p']:.4f}"
              f"{' *' if r['clear'] and not known else ''}  tükenen {r['gone']}/{r['n']}")
        late = r['late']
        print('   ikinci yarı oranları: ' + ', '.join(f'{k} {late[k]:.2f}' for k in late if late[k] is not None))
        if r['blocked']:
            print(f"   {r['blocked']} koşu {result['ceiling']} canlılık ortak sınıra dayandı.")
    print(result['conclusion'])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    group = parser.add_mutually_exclusive_group(required=True)
    for name, action in (('check', check), ('run', run), ('archive', archive), ('report', report)):
        group.add_argument('--' + name, dest='action', action='store_const', const=action)
    parser.add_argument('-j', '--jobs', type=int, default=4)
    parser.add_argument('--python', action='store_true', help='Rust çekirdeğini kullanma')
    args = parser.parse_args(argv)
    # Workers inherit this. One thread each keeps parallel runs from competing.
    os.environ.setdefault('OMP_NUM_THREADS', '1')
    if not args.python and args.action is not report:
        from .native import build
        build()
    args.action(args.jobs, not args.python)


if __name__ == '__main__':
    main()
