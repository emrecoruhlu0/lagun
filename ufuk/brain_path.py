"""Işından dönüşe giden bir yol eklenirse aynı canlı aynı görevi öğrenebilir mi?

Beyin laboratuvarının devamıdır (ufuk/brain_lab.py). Görev, canlılar, ipuçları,
denemeler ve ölçü aynıdır. Dünya ilerletilmez, kayıt değişmez.
Ön kayıt FIKIRLER.md içindedir: "26 Aralık deneyleri", beyinde yol.

    python -X utf8 -m ufuk.brain_path --run -j 4

Her kopyaya dört ara hücre eklenir. İkisi sol, ikisi sağ yarıdaki ışınlardan
beslenir. Her çiftin biri dönüşü artırır, öteki azaltır. Başta birbirlerini
götürürler, yani yol bilgi taşır ama yön vermez. Yönü ancak öğrenme verebilir.
"Yalnız" düzenlerinde dönüşe giren eski bağlar da kapatılır.
"""
import argparse
import copy
from concurrent.futures import ProcessPoolExecutor
import json
import os
from types import SimpleNamespace

import numpy as np

from . import brain_lab as lab
from .brain_lab import SEAS, SEED, SEQUENCES, cues, families, interval, score, session, trials
from .circuits import install
from .journal import BASE, revision
from .spikes import BASE as GENES, HIGH

OUT = BASE / 'history' / 'beyin_yolu.json'
INPUT, OUTPUT = 3., .3     # ray to relay, relay to turn
SLOW, FAST = float(HIGH[4]), lab.FAST
# Layout: old edges into the turn kept, learning rate of the relays and of the rest.
LAYOUTS = {'yol, bugünkü hız': (True, SLOW), 'yol, hızlı': (True, FAST),
           'yalnız yol, bugünkü hız': (False, SLOW), 'yalnız yol, hızlı': (False, FAST)}
ARMS = [('yol', True, 0.), *[(k, *v) for k, v in LAYOUTS.items() if v[0]],
        ('yalnız yol', False, 0.), *[(k, *v) for k, v in LAYOUTS.items() if not v[0]]]
MAIN = 'yol, hızlı'
PREFIXED = ('voltage', 'adapt', 'fired', 'sign', 'delay')


def graft(a, keep):
    """A copy of the animal's network with four relay cells. The original is not touched."""
    old = a.brain
    b = copy.deepcopy(old)
    c, n = old.cell, old.input_size
    first = max(old.nodes) + 1
    relays = list(range(first, first + 4))
    b.nodes = [*old.nodes, *relays]
    if not keep:
        b.connections = {(i, j): 0. if j == n else w for (i, j), w in b.connections.items()}
    half = a.rays // 2
    for k, relay in enumerate(relays):
        side = range(half) if k < 2 else range(a.rays - half, a.rays)
        for ray in side:
            b.connections[ray, relay] = INPUT
        b.connections[relay, n] = OUTPUT if k % 2 == 0 else -OUTPUT
    extra = np.tile(GENES, (4, 1))
    extra[:, 4] = SLOW
    install(b, c.mode, np.vstack([c.genes, extra]))
    d = b.cell
    cells, edges = len(c.ids), len(c.base)
    if not (np.array_equal(d.ids[:cells], c.ids) and np.array_equal(d.src[:edges], c.src)
            and np.array_equal(d.dst[:edges], c.dst)):
        raise ValueError('The old network must stay in place')
    # The lifetime state of the old cells and edges continues.
    for name in PREFIXED:
        getattr(d, name)[:cells] = getattr(c, name)
    d.history[:, :cells] = c.history
    d.tone[:] = c.tone
    for name in ('delta', 'eligible', 'slow', 'streak', 'silent', 'cut', 'pre_trace', 'post_trace'):
        getattr(d, name)[:edges] = getattr(c, name)
    d.delay[cells:] = 1
    d.rebuild()
    if not keep:
        closed = np.flatnonzero(d.dst[:edges] == n)
        d.delta[closed] = d.slow[closed] = d.eligible[closed] = 0.
        d.rate[closed] = 0.
    b.rounds = old.rounds
    return b


def subject(a, keep, rate):
    item = SimpleNamespace(brain=graft(a, keep), rays=a.rays, memory=getattr(a, 'memory', 0), steering=a.steering)
    if hasattr(a, 'visual_trace'):
        item.visual_trace = a.visual_trace
    s = lab.Subject(item, 'denemeli', rate > 0)
    if rate > 0:
        s.cell.rate = np.where(s.cell.rate > 0, rate, 0.)
    return s


ANIMALS = {}


def examine(job):
    sea, index, sequences, fast = job
    if fast:
        from .native import accelerate
        accelerate()
    if sea not in ANIMALS:
        ANIMALS[sea] = lab.population(sea)[0]
    a = ANIMALS[sea][index]
    return [[score(session(subject(a, keep, rate), cues(s), trials(s, a.id))) for s in sequences]
            for _, keep, rate in ARMS]


def summarize(rows, groups):
    data = np.asarray(rows, dtype=float).mean(axis=2)
    names = [k for k, _, _ in ARMS]
    result = dict(animals=len(data), families=len(set(groups)))
    for k, (layout, (keep, _)) in enumerate(LAYOUTS.items()):
        on, off = data[:, names.index(layout)], data[:, names.index('yol' if keep else 'yalnız yol')]
        result[layout] = dict(on=float(on.mean()), off=float(off.mean()), learners=int((on - off >= lab.PASS).sum()),
                              **interval(on - off, groups, np.random.default_rng([SEED, 100 + k])))
    return result


def conclusion(summary):
    passed = {k for k in LAYOUTS if lab.verdict(summary, k)}
    if MAIN in passed:
        text = 'Yol eklenince canlılar öğrendi. Eksik olan yapıydı.'
    elif 'yalnız yol, hızlı' in passed:
        text = 'Yol tek başına yetmedi. Dönüşe giren eski bağlar kapatılınca canlılar öğrendi.'
    else:
        return 'Yol eklemek öğrenmeyi sağlamadı. Öğrenme kuralı yeniden ele alınmalı.'
    slow = {'yol, bugünkü hız', 'yalnız yol, bugünkü hız'} & passed
    return text + (' Bugünkü öğrenme hızı da yetiyor.' if slow else ' Bugünkü öğrenme hızı yetmiyor.')


def run(jobs, fast=True):
    if OUT.exists():
        raise SystemExit(f'{OUT.name} zaten var. Üzerine yazılmaz.')
    if lab.modified():
        raise SystemExit('Önce kodu commitle.')
    code, summary, records = revision(), {}, {}
    for sea in SEAS:
        animals, digest = lab.population(sea)
        groups = families(animals)
        with ProcessPoolExecutor(jobs) as pool:
            rows = list(pool.map(examine, [(sea, i, range(SEQUENCES), fast) for i in range(len(animals))]))
        summary[sea] = summarize(rows, groups)
        records[sea] = dict(source=lab.RECORD.format(sea), sha=digest, step=lab.STEP, ids=[a.id for a in animals],
                            families=groups, scores=rows)
        print(SEAS[sea], 'bitti', flush=True)
    result = dict(code=code, seed=SEED, sequences=SEQUENCES, input=INPUT, output=OUTPUT, slow=SLOW, fast=FAST,
                  threshold=lab.PASS, main=MAIN, arms=[k for k, _, _ in ARMS], summary=summary,
                  conclusion=conclusion(summary), records=records)
    temporary = OUT.with_suffix('.tmp')
    temporary.write_text(json.dumps(result, ensure_ascii=False, separators=(',', ':')), encoding='utf8')
    os.replace(temporary, OUT)
    for sea, s in summary.items():
        print(f'{SEAS[sea]}: {s["animals"]} canlı, {s["families"]} aile')
        for k in LAYOUTS:
            r = s[k]
            print(f'  {k:24} açık {r["on"]:.3f}  kapalı {r["off"]:.3f}  fark {r["mean"]:+.4f} '
                  f'[{r["low"]:+.4f}; {r["high"]:+.4f}]  öğrenen {r["learners"]}')
    print(result['conclusion'])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--run', action='store_true', required=True)
    parser.add_argument('-j', '--jobs', type=int, default=4)
    parser.add_argument('--python', action='store_true', help='Rust çekirdeğini kullanma')
    args = parser.parse_args(argv)
    if not args.python:
        from .native import build
        build()
    run(args.jobs, not args.python)


if __name__ == '__main__':
    main()
