"""Av ve savunma deneyini daha fazla rastgelelik akışıyla tekrar eden çözümleme.

Ölçütler ufuk.contest_report ile aynıdır. Her akış aynı 160.000 kurucularından
başlar. Akış numarası üç kolu eşleştirir. Kollar arasındaki farklar aynı akış
içinde hesaplanır. Wilcoxon işaretli sıra testi tam dağılımla, iki yönlü yapılır.

    python -X utf8 -m ufuk.contest_replicates

Bütün akışlar history/runs içindeki doğrulanmış arşivlerden okunur. --local yeni
akışları freeze_run öncesinde ufuk/journal içinden okur.
Sonuç history/av_savunma_tekrar.json ve .csv dosyalarına yazılır.
"""
from concurrent.futures import ProcessPoolExecutor
from contextlib import closing
import csv
import json
from statistics import median
from scipy.stats import wilcoxon
from . import contest_report as report
import sys
from .journal import ARCHIVES, BASE, LOCAL, metadata, readonly

OLD = report.FUTURES
NEW = (160101, 160137, 160159, 160187)
MINNOW, CAMOUFLAGE = 1, 2
MEASURES = dict(smallRate='Küçük av sıklığı', mainRate='Ana av sıklığı', pop='Son ana nüfus',
                small='Son küçük nüfus', smallEnergy='Küçük avın enerji payı, %')


def folder(future):
    return LOCAL if future not in OLD and '--local' in sys.argv else ARCHIVES


def one(job):
    label, mode, future = job
    code = dict(report.ARMS)[label]
    with closing(readonly(ARCHIVES / f'V-Web3-{label}-155000-{report.START}.sqlite')) as db:
        m = metadata(db)
    atlas = (report.straits if code == report.STRAITS else report.basin)(m['contrast'])
    base = report.founders(ARCHIVES, label, atlas)
    arm = report.read_arm(folder(future), label, atlas, base, mode, future)
    with closing(readonly(folder(future) / (arm['name'] + '.sqlite'))) as db:
        code_version = metadata(db)['code']
    row = dict(sea=label, mode=mode, future=future, name=arm['name'], code=code_version,
               archived=future in OLD, **report.outcomes(arm))
    shift = arm['selection'][MINNOW]
    if mode == 'race' and shift:
        c = shift[CAMOUFLAGE]
        row.update(camoStart=c['start'], camoEnd=c['end'], camoBetween=c['between'], camoWithin=c['within'])
        # Every trait of the defended minnows. Shifts that are only lineage drift
        # should not favour one trait or one direction.
        row['traits'] = {name: shift[i] for i, name in enumerate(report.TRAITS)}
    return row


def paired(rows, sea, a, b, key):
    """Differences b − a for every stream present in both treatments."""
    def pick(mode):
        return {(r['sea'], r['future']): r[key] for r in rows if r['mode'] == mode and sea in (None, r['sea'])}
    x, y = pick(a), pick(b)
    d = [y[k] - x[k] for k in sorted(set(x) & set(y))]
    test = wilcoxon(d, method='exact') if len(d) >= 5 and any(d) else None
    return dict(n=len(d), up=sum(v > 0 for v in d), down=sum(v < 0 for v in d),
                median=median(d), low=min(d), high=max(d),
                p=None if test is None else float(test.pvalue))


def summarize(rows):
    out = []
    for sea in ('Straits', 'Reference', None):
        for key, label in MEASURES.items():
            for a, b in (('control', 'room'), ('room', 'race'), ('control', 'race')):
                out.append(dict(sea=sea or 'İkisi', measure=label, key=key, change=f'{a} → {b}',
                                **paired(rows, sea, a, b, key)))
        race = [r for r in rows if r['mode'] == 'race' and 'camoEnd' in r and (sea is None or r['sea'] == sea)]
        d = [r['camoEnd'] - r['camoStart'] for r in race]
        test = wilcoxon(d, method='exact') if len(d) >= 5 else None
        out.append(dict(sea=sea or 'İkisi', measure='Küçük yüzücü kamuflajı, son − başlangıç', key='camouflage',
                        change='race', n=len(d), up=sum(v > 0 for v in d), down=sum(v < 0 for v in d),
                        median=median(d), low=min(d), high=max(d), p=None if test is None else float(test.pvalue),
                        between=median(r['camoBetween'] for r in race), within=median(r['camoWithin'] for r in race)))
        for name in report.TRAITS:
            if name == report.TRAITS[CAMOUFLAGE]:
                continue
            parts = [r['traits'][name] for r in race]
            d = [x['end'] - x['start'] for x in parts]
            test = wilcoxon(d, method='exact') if len(d) >= 5 and any(d) else None
            out.append(dict(sea=sea or 'İkisi', measure=f'Küçük yüzücü {name.lower()}, son − başlangıç',
                            key='trait', change='race', n=len(d), up=sum(v > 0 for v in d), down=sum(v < 0 for v in d),
                            median=median(d), low=min(d), high=max(d), p=None if test is None else float(test.pvalue),
                            between=median(x['between'] for x in parts), within=median(x['within'] for x in parts)))
    return out


def main():
    jobs = [(label, mode, future) for label, _ in report.ARMS for mode in report.MODES for future in OLD + NEW]
    with ProcessPoolExecutor(6) as pool:
        rows = list(pool.map(one, jobs))
    for r in rows:
        print(r['name'], r['code'][:7], round(r['smallRate'], 1), r['pop'], r['small'], flush=True)
    summary = summarize(rows)
    data = dict(old=OLD, new=NEW, runs=rows, summary=summary)
    target = BASE / 'history' / 'av_savunma_tekrar.json'
    temp = target.with_suffix('.partial')
    temp.write_text(json.dumps(data, ensure_ascii=False, allow_nan=False, indent=1) + '\n', encoding='utf8')
    temp.replace(target)
    with open(BASE / 'history' / 'av_savunma_tekrar.csv', 'w', newline='', encoding='utf-8-sig') as f:
        fields = ['sea', 'measure', 'change', 'n', 'up', 'down', 'median', 'low', 'high', 'p', 'between', 'within']
        w = csv.DictWriter(f, fields, extrasaction='ignore')
        w.writeheader()
        for s in summary:
            w.writerow({k: (round(v, 5) if isinstance(v, float) else v) for k, v in s.items()})
    for s in summary:
        p = '' if s['p'] is None else f"p={s['p']:.4f}"
        print(f"{s['sea']:9} {s['change']:17} {s['measure']:40} n={s['n']:2} +{s['up']} -{s['down']} "
              f"ortanca {s['median']:.4g} [{s['low']:.4g}, {s['high']:.4g}] {p}")


if __name__ == '__main__':
    main()
