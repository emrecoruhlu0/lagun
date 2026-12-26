"""Eklenen her kuralın etkisini eşleştirilmiş koşulardan tek sayfada göster.

    python -X utf8 -m ufuk.effects

Her çift aynı kayıttan ve aynı rastgelelik akışından başlar. Yalnızca eklenti
farklıdır. Ölçüler iki koşuda da aynı adım aralığından hesaplanır. Yeni bir
eklenti için ADDITIONS listesine bir satır eklemek yeterlidir.
Sonuç Etkiler.html ve history/etkiler.json dosyalarına yazılır.
"""
from concurrent.futures import ProcessPoolExecutor
from contextlib import closing
import json
import math
from statistics import median
from scipy.stats import wilcoxon
from .camouflage_control import DRAWS
from .contest_replicates import NEW, OLD
from .journal import ARCHIVES, BASE, ROOT, metadata, readonly

SEAS = dict(Straits='Boğazlar', Reference='Ufuk')
STREAMS = OLD + NEW


def seas(before, after):
    return [(name, before.format(sea=s), after.format(sea=s)) for s, name in SEAS.items()]


def streams(before, after, values):
    return [(f'{name} · {v or "kayıt akışı"}', before.format(sea=s, v=v), after.format(sea=s, v=v))
            for s, name in SEAS.items() for v in values]


ECO = 'V-Eco-{}-{{sea}}-{{v}}-160000-162000'
RACE = 'V-Eco-race-{sea}-0-160000-162000'
CAMO = 'V-Camo-{}-{{sea}}-{{v}}-160000-162000'
ABL = 'V-Abl-{}-{{sea}}-{{v}}-160000-162000'
ABLATION = (162011, 162029, 162043, 162061, 162079, 162097, 162113)
# Rule, title, what it does, the measure chosen before the runs.
REMOVED = [('nurseries', 'Yavru alanları', 'zoo'), ('switching', 'Besin değiştirme', 'variety'),
           ('coordination', 'Sürü ve ava katılma', 'smallRate'), ('nursery_return', 'Üreme alanı', 'isolation')]
# Title, what changed, what it is compared with, first step, last step, pairs,
# and optionally the main measure chosen before the runs.
ADDITIONS = [
    ('İlk besin ağı', 'Leş, yumurta ve av yenebilir. Mineral döngüsü başlar.', 'Eski beslenme kuralları',
     77000, 77600, [('Ufuk', 'V-Base-77000-77600', 'V-Web-77000-77600')]),
    ('Dört küçük grup', 'Zooplankton, küçük yüzücü, leşçil ve ayrıştırıcı. Av seçimi ve sindirim de değişti.', 'İlk besin ağı',
     150000, 155000, seas('V-Web1-{sea}-150000-155000', 'V-Web2-{sea}-150000-155000')),
    ('Bölünme, sığınak, sınırlı algı', 'Küçük canlılar daha erken bölünür, örtüye saklanır ve daha az görülür.', 'Dört küçük grup',
     150000, 155000, seas('V-Web2-{sea}-150000-155000', 'V-Web3-{sea}-150000-155000')),
    ('Geniş nüfus sınırları', 'Ana sınır 506 yerine 1.024. Küçükler için ortak sınır 3.072.', 'Eski sınırlar',
     160000, 162000, streams(ECO.format('control'), ECO.format('room'), STREAMS)),
    ('Savunma', 'Küçük canlılara kamuflaj, ani kaçış ve sürü desteği.', 'Geniş nüfus sınırları',
     160000, 162000, streams(ECO.format('room'), ECO.format('race'), STREAMS)),
    ('Yalnız kamuflaj', 'Kamuflaj işliyor ve enerji harcatıyor. Değerler bireyler arasında karıştırıldı.', 'Etkisiz kamuflaj',
     160000, 162000, streams(CAMO.format('neutral'), CAMO.format('active'), DRAWS)),
    ('Yavru alanları', 'Kalabalıkta bölünme zorlaşır. Zooplankton erken bölünür ve kaçabilir.', 'Savunma',
     160000, 161000, seas(RACE, 'V-Bal1-{sea}-160000-161000')),
    ('Besin değiştirme', 'Avını bulamayan avcı başka besine yönelir.', 'Yavru alanları',
     160000, 161000, seas('V-Bal1-{sea}-160000-161000', 'V-Bal2-{sea}-160000-161000')),
    ('Sürü ve ava katılma', 'Küçükler birlikte yüzer. Yetişkinler yakındaki takibe katılabilir.', 'Besin değiştirme',
     160000, 161000, seas('V-Bal2-{sea}-160000-161000', 'V-Bal3-{sea}-160000-161000')),
    ('Üreme alanı', 'Yetişkin doğduğu yere benzer yer arar. Sırtlar karşılaşmayı engeller.', 'Sürü ve ava katılma',
     160000, 161000, seas('V-Bal3-{sea}-160000-161000', 'V-Bal4-{sea}-160000-162000')),
    ('Tepe avcı', 'Küçük yüzücüleri avlayan 12 basit avcıyla başlar. Bölünerek çoğalır.', 'Tam denge',
     160000, 162000, streams(ABL.format('full'), ABL.format('apex'), ABLATION), 'minnow'),
    ('Parazit', 'Ana canlıların enerjisini azaltan, yakın temasla yayılan parazit.', 'Tam denge',
     160000, 162000, streams(ABL.format('full'), 'V-Para-{sea}-{v}-160000-162000', ABLATION), 'main'),
    ('Büyük süzücü', 'Yavaş yüzen büyük canlı. Fitoplankton ile zooplanktonu birlikte süzer, 10 bireyle başlar.', 'Tam denge',
     160000, 162000, streams(ABL.format('full'), 'V-Suz-{sea}-{v}-160000-162000', ABLATION), 'zoo'),
    ('Yumuşak kota', 'Kalabalıkta bölünme aniden değil, yavaş yavaş zorlaşır (üs 2).', 'Tam denge, eski kota',
     160000, 162000, streams(ABL.format('full'), 'V-Kota-soft2-{sea}-{v}-160000-162000', ABLATION), 'zoo'),
    ('Zehirli bitki', 'Üç bitki türünden biri dönüşümlü olarak zehirlidir.', 'Tam denge',
     160000, 162000, streams(ABL.format('full'), 'V-Zehir-yalniz-{sea}-{v}-160000-162000', ABLATION), 'main'),
    ('Tat öğrenme', 'Hastalanan canlı o bitkiden bir süre kaçınır.', 'Zehirli bitki',
     160000, 162000, streams('V-Zehir-yalniz-{sea}-{v}-160000-162000', 'V-Zehir-tat-{sea}-{v}-160000-162000', ABLATION), 'main'),
    ('Öğrenen devre', 'Canlı zehirli bitkiden kaçınmayı sinir hücreleriyle öğrenir.', 'Zehirli bitki, öğrenmeyen devre',
     160000, 162000, streams('V-Beyin-yol-{sea}-{v}-160000-162000', 'V-Beyin-hizli-{sea}-{v}-160000-162000', ABLATION), 'main'),
] + [(f'{title} · çıkarma deneyi', f'Dört denge kuralının hepsi ile {title.lower()} çıkarılmış hâli karşılaştırılır.',
      f'{title} olmadan', 160000, 162000, streams(ABL.format('no-' + rule), ABL.format('full'), ABLATION), key)
     for rule, title, key in REMOVED]
# key, label, unit, decimals
MEASURES = [
    ('main', 'Ana canlı', 'ortalama', 0), ('plants', 'Üretici', 'ortalama', 0),
    ('zoo', 'Zooplankton', 'ortalama', 0), ('minnow', 'Küçük yüzücü', 'ortalama', 0),
    ('scavenger', 'Küçük leşçil', 'ortalama', 0), ('decomposer', 'Ayrıştırıcı', 'ortalama', 0),
    ('groups', 'Yaşayan küçük grup', 'son adımda, 4 üzerinden', 0),
    ('mainRate', 'Ana av sıklığı', '100.000 canlı-adımda', 1),
    ('smallRate', 'Küçük av sıklığı', '100.000 canlı-adımda', 0),
    ('meat', 'Canlı avın enerji payı', '%', 2),
    ('variety', 'Besin çeşitliliği', 'eşdeğer besin sayısı', 2),
    ('isolation', 'Gözlenen yalıtım', 'son ölçüm, %', 1),
    ('apex', 'Tepe avcı', 'ortalama', 1),
]
SMALL = ('zoo', 'minnow', 'scavenger', 'decomposer')


def measure(job):
    name, lo, hi = job
    with closing(readonly(ARCHIVES / (name + '.sqlite'))) as db:
        info = metadata(db)
        if info['start'] != lo or info['end'] < hi:
            raise ValueError('Wrong interval ' + name)
        rows = db.execute('select t,pop,plants,observed,events from steps where t<=? order by t', (hi,))
        n = exposure = main = plants = apex = 0
        isolation = None
        small = [0] * 4
        energy = [0.] * 10
        first = previous = web = None
        for t, pop, plant, observed, events in rows:
            if observed is not None and t > lo:
                isolation = observed
            events = json.loads(events)
            web = events.get('web')
            if previous is None:
                first = web
            else:
                exposure += previous
                n += 1
                main += pop
                plants += plant
                if web:
                    for _, k, _, gain, *_ in events['links']:
                        energy[k] += gain
                    apex += web.get('apex', {}).get('pop', 0)
                    if 'small' in web:
                        small = [a + b for a, b in zip(small, web['small']['pop'], strict=True)]
            previous = pop
        if n != hi - lo:
            raise ValueError('Missing steps ' + name)
    out = dict(main=main / n, plants=plants / n)
    if isolation is not None:
        out['isolation'] = 100 * isolation
    if web and 'apex' in web:
        out['apex'] = apex / n
    if web:
        out['mainRate'] = 1e5 * (sum(web['tactics']) - sum(first['tactics'])) / exposure
        total = sum(energy)
        out['meat'] = 100 * sum(energy[5:]) / total
        # Exponential Shannon index: 3 means as varied as three equal foods.
        out['variety'] = math.exp(-sum(e / total * math.log(e / total) for e in energy if e))
        if 'small' in web:
            out.update(zip(SMALL, (s / n for s in small), strict=True))
            out['groups'] = sum(v > 0 for v in web['small']['pop'])
            out['smallRate'] = 1e5 * (sum(web['meals'][6:]) - sum(first['meals'][6:])) / exposure
    return name, info['source_sha'], info['code'], out


def verdict(n, up, down, p):
    """Words used by the page. Nothing below seven pairs is called clear."""
    if up == down == 0:
        return 'same'
    if n < 7:
        return 'hint'
    return 'clear' if p is not None and p < .01 else 'weak' if p is not None and p < .05 else 'open'


def compare(pairs, data):
    result = {}
    for key, *_ in MEASURES:
        points = [(label, data[a][key], data[b][key]) for label, a, b in pairs if key in data[a] and key in data[b]]
        if not points:
            continue
        d = [y - x for _, x, y in points]
        up, down = sum(v > 0 for v in d), sum(v < 0 for v in d)
        p = float(wilcoxon(d, method='auto' if 0 in d else 'exact').pvalue) if len(d) >= 7 and any(d) else None
        before, after = median(x for _, x, _ in points), median(y for _, _, y in points)
        change = [100 * (y / x - 1) for _, x, y in points if x]
        result[key] = dict(points=points, up=up, down=down, p=p, before=before, after=after,
                           percent=median(change) if change else None, verdict=verdict(len(d), up, down, p))
    return result


def build():
    jobs = sorted({(name, a[3], a[4]) for a in ADDITIONS for pair in a[5] for name in pair[1:]})
    with ProcessPoolExecutor(6) as pool:
        found = list(pool.map(measure, jobs))
    table = {(job[0], job[2]): out for job, (*_, out) in zip(jobs, found, strict=True)}
    additions = []
    for title, what, against, lo, hi, pairs, *primary in ADDITIONS:
        data = {name: table[name, hi] for pair in pairs for name in pair[1:]}
        additions.append(dict(title=title, what=what, against=against, first=lo, last=hi, primary=primary[0] if primary else None,
                              pairs=[dict(label=label, before=a, after=b) for label, a, b in pairs],
                              effects=compare(pairs, data)))
    return dict(measures=[dict(zip(('key', 'label', 'unit', 'digits'), m)) for m in MEASURES], additions=additions,
                runs={name: dict(start=sha, code=code) for name, sha, code, _ in found})


def main():
    data = build()
    text = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(',', ':'))
    (BASE / 'history' / 'etkiler.json').write_text(text + '\n', encoding='utf8')
    html = (ROOT / 'effects.html').read_text(encoding='utf8').replace('/*DATA*/null', text.replace('<', '\\u003c'))
    (BASE / 'raporlar/Etkiler.html').write_text(html, encoding='utf8')
    for a in data['additions']:
        print(a['title'], len(a['pairs']))
        for m in data['measures']:
            e = a['effects'].get(m['key'])
            if e:
                print(f"   {m['label']:24} {e['before']:9.2f} → {e['after']:9.2f}  +{e['up']} -{e['down']} {e['verdict']} {e['p']}")


if __name__ == '__main__':
    main()
