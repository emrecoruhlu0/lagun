"""Kamuflajın etkisini karıştırılmış başlangıç değerleriyle sınayan çözümleme.

Her çekiliş 160.000'deki küçük canlıların kamuflaj değerlerini aynı grubun
bireyleri arasında yeniden dağıtır. İki kol aynı dağıtımı ve aynı rastgelelik
akışlarını kullanır. 'active' kolunda kamuflaj görülme mesafesini azaltır ve
enerji harcatır. 'neutral' kolunda ikisini de yapmaz, yalnız kalıtılır.

Ana ölçü koşulardan önce seçildi: küçük yüzücülerde kamuflaj ortalamasının
160.000–162.000 değişimi, aynı deniz ve çekilişte active − neutral.

    python -X utf8 -m ufuk.camouflage_control
"""
from concurrent.futures import ProcessPoolExecutor
from contextlib import closing
import csv
import gzip
import json
from statistics import fmean, median
from scipy.stats import wilcoxon
from .defense import CAMOUFLAGE
from .journal import ARCHIVES, BASE, metadata, readonly, sha

DRAWS = (161003, 161017, 161039, 161051, 161077, 161093, 161111)
SEAS = ('Straits', 'Reference')
START, END = 160000, 162000
KINDS = ('zooplankton', 'küçük yüzücü', 'küçük leşçil', 'ayrıştırıcı')
MINNOW = 1


def snapshot(db, t):
    digest, raw = db.execute('select sha,content from anchors where t=?', (t,)).fetchone()
    if sha(raw) != digest:
        raise ValueError('Corrupt checkpoint')
    return digest, json.loads(gzip.decompress(raw))


def one(job):
    sea, draw, effect = job
    name = f'V-Camo-{effect}-{sea}-{draw}-{START}-{END}'
    with closing(readonly(ARCHIVES / (name + '.sqlite'))) as db:
        info = metadata(db)
        config = dict(version=1, effect=effect, draw=draw)
        if (info['camouflage'], info['future'], info['start'], info['end'], info['status']) != (
                config, draw, START, END, 'complete'):
            raise ValueError('Wrong treatment ' + name)
        _, first = snapshot(db, START)
        digest, last = snapshot(db, END)
        # Identical in both arms once the label is removed.
        first['fork'].pop('camouflage')
        origin = sha(json.dumps(first, sort_keys=True).encode())
        root = {b[0]: b[0] for b in first['layers']['animals']}
        exposure = hunted = 0
        previous = None
        for t, pop, events in db.execute('select t,pop,events from steps order by t'):
            web = json.loads(events)['web']
            if previous is not None:
                exposure += previous
                for e in web['small']['events']:
                    if e[0] == 'bud':
                        root[e[2]] = root[e[1]]
            else:
                base = sum(web['meals'][6:])
            previous = pop
        hunted = sum(web['meals'][6:]) - base
        small = web['small']['pop']
    def values(x):
        guard = {k: v[0] for k, *v in x['layers']['guard']}
        return [{b[0]: guard[b[0]] for b in x['layers']['animals'] if b[1] == k} for k in range(4)]
    kinds = []
    for a, b in zip(values(first), values(last), strict=True):
        if not b:
            kinds.append(None)
            continue
        start, end = fmean(a.values()), fmean(b.values())
        inherited = fmean(a[root[i]] for i in b)
        kinds.append(dict(start=start, end=end, change=end - start, between=inherited - start,
                          within=end - inherited, n=len(b), lines=len({root[i] for i in b})))
    return dict(sea=sea, draw=draw, effect=effect, name=name, code=info['code'], end=digest, origin=origin,
                pop=pop, small=sum(small), smallRate=1e5 * hunted / exposure, kinds=kinds)


def test(d):
    return dict(n=len(d), up=sum(v > 0 for v in d), down=sum(v < 0 for v in d), median=median(d),
                low=min(d), high=max(d), p=float(wilcoxon(d, method='exact').pvalue) if any(d) else None)


def summarize(rows):
    table = {(r['sea'], r['draw'], r['effect']): r for r in rows}
    out = []
    def add(sea, measure, pick):
        keys = [(s, d) for s in SEAS for d in DRAWS if sea in (None, s)]
        pairs = [(pick(table[s, d, 'active']), pick(table[s, d, 'neutral'])) for s, d in keys]
        pairs = [(a, b) for a, b in pairs if a is not None and b is not None]
        if len(pairs) < 5:
            return
        a, b = zip(*pairs)
        for label, values in (('active', a), ('neutral', b), ('active − neutral', [x - y for x, y in pairs])):
            if label != 'active − neutral' and not measure.startswith('Kamuflaj'):
                out.append(dict(sea=sea or 'İkisi', measure=measure, arm=label, n=len(values), median=median(values),
                                low=min(values), high=max(values), up=None, down=None, p=None))
            else:
                out.append(dict(sea=sea or 'İkisi', measure=measure, arm=label, **test(values)))
    for sea in (*SEAS, None):
        for k in (MINNOW, 0, 2, 3):
            for key, label in (('change', 'değişim'), ('between', 'soy payları'), ('within', 'soy içi')):
                if key == 'change' or k == MINNOW:
                    add(sea, f'Kamuflaj, {KINDS[k]}, {label}', lambda r: r['kinds'][k] and r['kinds'][k][key])
        for key, label in (('smallRate', 'Küçük av sıklığı'), ('pop', 'Son ana nüfus'), ('small', 'Son küçük nüfus')):
            add(sea, label, lambda r: r[key])
    return out


def main():
    jobs = [(s, d, e) for s in SEAS for d in DRAWS for e in CAMOUFLAGE]
    with ProcessPoolExecutor(6) as pool:
        rows = list(pool.map(one, jobs))
    for a, b in zip(rows[::2], rows[1::2], strict=True):
        if a['origin'] != b['origin']:
            raise ValueError('Paired arms start differently ' + a['name'])
    if len({r['origin'] for r in rows}) != len(rows) // 2:
        raise ValueError('Repeated draw')
    summary = summarize(rows)
    target = BASE / 'history' / 'kamuflaj_kontrol.json'
    target.write_text(json.dumps(dict(draws=DRAWS, runs=rows, summary=summary), ensure_ascii=False,
                                 allow_nan=False, indent=1) + '\n', encoding='utf8')
    with open(target.with_suffix('.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, ['sea', 'measure', 'arm', 'n', 'up', 'down', 'median', 'low', 'high', 'p'])
        w.writeheader()
        for s in summary:
            w.writerow({k: round(v, 5) if isinstance(v, float) else v for k, v in s.items()})
    for s in summary:
        sign = '' if s['up'] is None else f"+{s['up']} -{s['down']} p={s['p']:.4f}"
        print(f"{s['sea']:9} {s['measure']:38} {s['arm']:17} n={s['n']:2} {s['median']:9.4f} [{s['low']:.4f}, {s['high']:.4f}] {sign}")


if __name__ == '__main__':
    main()
