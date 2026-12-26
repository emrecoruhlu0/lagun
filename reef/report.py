"""Audit paired trials, generate the CSV and a portable comparison dashboard."""
from statistics import median
import argparse
import csv
import json
from .playback import ROOT, compress
from .isolation import Monitor

SETS = {
    'ana': ('linked', 'random', 'independent', 'gradient'),
    'gecit': ('gradient', 'full_any', 'channel', 'channel_any')
}
SEEDS = tuple(range(120,132))
EXP = ROOT/'experiments'


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


def rounded(v):
    return round(v,5) if v is not None else None


def find_at(rows, step):
    return next((x for x in reversed(rows) if x['step'] <= step), None)


def audit(d):
    series = d['series']
    end = series[-1]
    assert end['step'] == d['steps'] or end['state']=='extinct', (d['name'],d['initial']['seed'])
    assert all(a['step'] < b['step'] for a,b in zip(series,series[1:]))
    assert all(a['births'] <= b['births'] for a,b in zip(series,series[1:]))
    monitor = Monitor()
    for m in series:
        if m['step'] % 100 and m['state']!='extinct':
            assert m['step'] == d['initial']['contact'] - 1
            continue
        assert monitor.sample(dict(m)) == m
        assert all(ok <= count for ok,count in zip(m['yes'],m['tries']))
        if m['state']=='split':
            assert m['contact'] and all(m['flags'].values())
        if m['contact'] and d['config']['mode']=='random':
            assert m['tries'] == m['yes']
    assert all(ok<=count for ok,count in zip(d['accepted'],d['attempts']))
    if d['config']['mode']=='random':
        assert d['attempts']==d['accepted']
        assert end['first'] is None


def extract(d):
    series = d['series']
    end = series[-1]
    contact = d['initial']['contact']
    before = find_at(series,contact-1)
    good = [m for m in series if m['state']=='split']
    response = [m for m in series if m['contact']]
    both = all(before['pop'])
    return dict(seed=d['initial']['seed'], arm=d['name'], cutoff=end['step'],
                west=before['pop'][0], east=before['pop'][1], viable=int(both),
                first=end['first'], last_confirmed=good[-1]['step'] if good else None,
                confirmed_samples=len(good), episodes=end['episodes'],
                final=int(end['state']=='split'), state=end['state'], alive=sum(end['pop']),
                births=end['births'], gen=end['gen'], moved=end['moved'], hunts=end['hunts'],
                cap_steps=end['cap'], attempts=d['attempts'][1], accepted=d['accepted'][1],
                pre_gap=rounded(before['gap']), gap=rounded(end['gap']), isolation=rounded(end['observed']),
                ancestry=rounded(end['diversity']), active_at_48000=int(find_at(series,48000)['state']=='split'),
                trace=[[m['step'], rounded(m['gap']), rounded(m['observed']), rounded(m['diversity']),
                        sum(m['pop']), m['state'], m['tries'][1], m['yes'][1]] for m in response])


def paired(folder, names, seed):
    raw = [load(folder/f'{name}-{seed}.json') for name in names]
    prev = raw[0]
    for name,d in zip(names,raw):
        assert d['name']==name and d['initial']['seed']==seed
        assert d['fork']==prev['fork'] and d['initial']==prev['initial']
        assert d['steps']==prev['steps']
        assert [m for m in prev['series'] if not m['contact']]==[m for m in d['series'] if not m['contact']]
        audit(d)
    return [extract(d) for d in raw]


def energy(seed):
    files = [EXP/'enerji'/f'linked-{seed}.json', EXP/'enerji'/f'early-{seed}.json',
             EXP/'enerji'/f'reserve-{seed}.json']
    row = []
    for path in files:
        data = load(path)
        series = data['series']
        m = find_at(series,9999)
        assert not m['contact']
        assert m['step']==9999 or m['state']=='extinct'
        row.append(m['pop'])
    return row


def summary(rows, names):
    out = {}
    for name in names:
        group = [r for r in rows if r['arm']==name]
        gaps = [r['gap'] for r in group if r['gap'] is not None]
        exact = [r['accepted']/r['attempts'] for r in group if r['attempts']>=20]
        out[name] = dict(n=len(group), two=sum(r['viable'] for r in group),
                         ever=sum(r['first'] is not None for r in group),
                         final=sum(r['final'] for r in group),
                         extinct=sum(r['state']=='extinct' for r in group),
                         med_gap=rounded(median(gaps)) if gaps else None, gap_n=len(gaps),
                         med_cross=rounded(median(exact)) if exact else None, cross_n=len(exact),
                         peak=max(r['gen'] for r in group))
    return out


def hunting(partial):
    result = {}
    for label,folder in [('off','ana/linked'),('base','kontrol/wild'),('long','av/recovery')]:
        files = [EXP/f'{folder}-{seed}.json' for seed in SEEDS]
        if partial and not all(p.exists() for p in files):
            continue
        data = [load(p) for p in files]
        if label=='long':
            for d in data:
                assert d['config']['hunt_interval']==180 and d['config']['hunts']
                assert d['steps']==20000 and d['config']['contact']==36000
                d['initial'] = d['config']
                audit(d)
        points = [find_at(d['series'],20000) for d in data]
        assert all(r['step']==20000 or r['state']=='extinct' for r in points)
        # Approximate total organism-steps by trapezoids at the recorded sample times.
        exposure = 0.
        for d in data:
            timeline = [m for m in d['series'] if m['step']<=20000]
            for a,b in zip(timeline,timeline[1:]):
                exposure += (sum(a['pop'])+sum(b['pop']))*(b['step']-a['step'])*.5
        rate = 1000*sum(r['hunts'] for r in points)/exposure
        result[label] = dict(both=sum(all(r['pop']) for r in points), rate=rounded(rate),
                              none=sum(not any(r['pop']) for r in points),
                              hunts=sum(r['hunts'] for r in points),
                              population=median(sum(r['pop']) for r in points))
    return result


def controls(partial):
    groups = {}
    for name in ('linked', 'uniform', 'wild'):
        values = []
        for seed in SEEDS:
            folder = 'ana' if name == 'linked' else 'kontrol'
            path = EXP/folder/f'{name}-{seed}.json'
            if not path.exists() and partial:
                continue
            d = load(path)
            if name != 'linked':
                d['initial'] = d['config']
                audit(d)
            before = find_at(d['series'],35999)
            end = d['series'][-1]
            viable = all(before['pop'])
            diff = abs(before['bays'][1]-before['bays'][0]) if viable else None
            values.append(dict(seed=seed, viable=viable, diff=diff, hunts=end['hunts'],
                               first=end['first'], final=end['state']=='split',
                               extinct=end['state']=='extinct', gen=end['gen']))
        if values:
            diffs = [v['diff'] for v in values if v['viable']]
            groups[name] = dict(total=len(values), both=len(diffs),
                median=rounded(median(diffs)) if diffs else None,
                ever=sum(v['first'] is not None for v in values),
                final=sum(v['final'] for v in values),
                extinct=sum(v['extinct'] for v in values),
                hunts=sum(v['hunts'] for v in values),
                hunting=sum(v['hunts']>0 for v in values), records=values)
    return groups


def traits(partial):
    rows = []
    for step in (100,18000,35999,54000,100000):
        folder = 'uzun' if step==100000 else 'gecit'
        paths = [EXP/folder/f'channel-{s}.json' for s in SEEDS]
        if partial and not all(p.exists() for p in paths):
            continue
        samples = [find_at(load(p)['series'], step) for p in paths]
        assert all(s['step']==step for s in samples)
        def med(values):
            present = [v for v in values if v is not None]
            return rounded(median(present)) if present else None
        rows.append(dict(step=step, west=med(m['bays'][0] for m in samples),
            east=med(m['bays'][1] for m in samples), diet=med(m['diet'] for m in samples),
            width=med(m['width'] for m in samples), gen=med(m['gen'] for m in samples),
            count_w=sum(m['bays'][0] is not None for m in samples),
            count_e=sum(m['bays'][1] is not None for m in samples)))
    return rows


def reason(m):
    """Describe the sampled outcome. Never infer fusion from a missing assay."""
    f = m['flags']
    if m['state']=='split':
        return 'S'
    if not f['clusters']:
        return 'G'
    if (not f['contact'] and f['assay'] and f['offspring'] and min(m['yes'][::2])>=8
            and (f['isolation'] or m['observed'] is None)):
        return 'C'
    if all(f.values()):
        return 'T'
    return 'O'


def followup(partial):
    rows = []
    for seed in SEEDS:
        path = EXP/'uzun'/f'channel-{seed}.json'
        if partial and not path.exists():
            continue
        d = load(path)
        earlier = load(EXP/'gecit'/path.name)
        audit(d)
        initial = earlier['series']
        assert d['fork'] == earlier['fork']
        assert d['series'][:len(initial)] == initial, seed
        extra = d['series'][len(initial):]
        assert len(extra)==460 and extra[-1]['step']==100000
        codes = ''.join(reason(r) for r in extra)
        confirmed = codes.count('S')
        end = extra[-1]
        rows.append(dict(seed=seed, before=initial[-1]['state']=='split', after=end['state']=='split',
            samples=confirmed, few_encounters=codes.count('C'), clusters_missing=codes.count('G'),
            pending=codes.count('T'), other=codes.count('O'), final_code=codes[-1],
            gap_never_failed='G' not in codes,
            intervals=codes, episodes=end['episodes'], first=end['first'], generation=end['gen'],
            gap=rounded(end['gap']), alive=sum(end['pop']), births=end['births']))
    return rows


def single_shore(partial):
    """Follow the three paired runs that lost one shore before contact."""
    result={}
    for seed in SEEDS:
        path = EXP/'uzun'/f'channel-{seed}.json'
        if partial and not path.exists():
            continue
        series = load(path)['series']
        pre = find_at(series,35999)
        if not sum(pre['pop']) or all(pre['pop']):
            continue
        empty = pre['pop'].index(0)
        alive = 1 - empty
        last_present = max(x['step'] for x in series if not x['contact'] and x['pop'][empty])
        # No mixed ancestry in groups descending from the single remaining founder pool.
        for m in series:
            if m['contact']:
                assert all(v==alive or v is None for v in m['origins'])
        result[seed] = dict(empty=empty, absent_by=last_present+100, before=pre['pop'],
            first=series[-1]['first'],
            rows=[[x['step'],*x['pop'],*[rounded(b) for b in x['bays']],x['gen'],
                   x['tries'][1],x['yes'][1],x['state'],rounded(x['gap'])]
                  for x in series if x['step']%100==0])
    return result


def generate(partial=False):
    result = {}
    for key,names in SETS.items():
        folder = EXP/key
        records = []
        for seed in SEEDS:
            if partial and not all((folder/f'{name}-{seed}.json').exists() for name in names):
                continue
            records.extend(paired(folder,names,seed))
        if not records:
            continue
        agg = summary(records,names)
        print(key,[(k,v['n'],v['ever'],v['final']) for k,v in agg.items()])
        result[key] = dict(arms=names, records=records, summary=agg)
    energy_data = {}
    for seed in SEEDS:
        if partial and not all(p.exists() for p in [EXP/'enerji'/f'linked-{seed}.json',
            EXP/'enerji'/f'early-{seed}.json', EXP/'enerji'/f'reserve-{seed}.json']):
            continue
        energy_data[seed] = energy(seed)
    # With no remix before step 10,000, a living population cannot reappear.
    counts = [sum(all(row[k]) for row in energy_data.values()) for k in range(3)]
    print('energy',len(energy_data),counts)
    return dict(experiments=result,energy=energy_data,counts=counts,controls=controls(partial),long=followup(partial), traits=traits(partial), hunting=hunting(partial),cases=single_shore(partial))


def save_csv(out,data):
    with out.open('w',encoding='utf-8-sig',newline='') as f:
        writer = None
        for key,group in data['experiments'].items():
            for row in group['records']:
                compact = {'experiment':key,**{k:v for k,v in row.items() if k!='trace'}}
                if writer is None:
                    writer = csv.DictWriter(f,fieldnames=compact)
                    writer.writeheader()
                writer.writerow(compact)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--partial',action='store_true')
    args = p.parse_args()
    data = generate(args.partial)
    dest, tables = (EXP/'preview',)*2 if args.partial else (ROOT.parent/'raporlar', ROOT.parent/'veri')
    dest.mkdir(parents=True,exist_ok=True)
    save_csv(tables/'Bogaz-sonuclar.csv',data)
    if data['long']:
        with (tables/'Bogaz-uzun.csv').open('w',encoding='utf-8-sig',newline='') as f:
            writer = csv.DictWriter(f, fieldnames=[k for k in data['long'][0] if k!='intervals'],extrasaction='ignore')
            writer.writeheader()
            writer.writerows(data['long'])
    html = (ROOT/'static/report.html').read_text(encoding='utf8')
    html = html.replace('/*DATA*/null',json.dumps(compress(data)))
    (dest/'Bogaz-sonuclar.html').write_text(html,encoding='utf8')


if __name__ == '__main__':
    main()
