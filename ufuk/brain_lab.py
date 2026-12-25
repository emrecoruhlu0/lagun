"""Tek canlının, anlamı tersine dönen bir ipucunu öğrenip öğrenemediğini sınar.

Kayıtlı canlıların kopyaları kullanılır. Dünya ilerletilmez, kayıt değişmez.
Ön kayıt FIKIRLER.md içindedir: "Yeni iki deney, ön kayıt", 1. deney.

    python -X utf8 -m ufuk.brain_lab --check      görev çözülebilir mi
    python -X utf8 -m ufuk.brain_lab --pilot      hız ve sağlamlık, sonucu göstermez
    python -X utf8 -m ufuk.brain_lab --run -j 4   asıl deney

Her kararda soldaki veya sağdaki ışın yanar. A bölümünde besin ışığın olduğu
yanda, B bölümünde karşı yandadır. Mevcut düzen canlının kendi karar yoludur.
Denemeli düzende refleks kapalıdır, dönüşe rastgele deneme eklenir ve ödülden
beklenti çıkarılır. Deneme, motor bağlarının öğrenme izine de girer.
Rust çekirdeği (ufuk/native.py) aynı sonucu daha hızlı verir. --python onu kapatır.
Hızlı düzen, öğrenme katsayısı 0,25 olan denemeli düzendir. Tanı içindir,
geçme koşuluna girmez. Öğrenme kapalıyken ikisi aynı olduğundan kapalı kol ortaktır.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import copy
import json
import os
import subprocess
import time

import numpy as np

from . import circuits
from .circuits import CircuitCells
from .journal import ARCHIVES, BASE, restore, revision, sha

STEP = 200000
SEAS = dict(Straits='Boğazlar', Reference='Ufuk')
RECORD = 'V-Bal4-{}-198000-200000.sqlite'
OUT = BASE / 'history' / 'beyin_laboratuvari.json'
# Fixed in the preregistration, before any code.
SEED, SEQUENCES = 231226, 10
BLOCK, BLOCKS, TAIL = 200, 5, 50
NOISE, EXPECT = .3, .05
FAST = .25  # Ten times the inherited upper limit. Added on 25 December, before any run.
PASS, SOLVABLE = .05, .70
SPEED, ENERGY = .4, .6
ARMS = [('mevcut', True), ('mevcut', False), ('denemeli', True), ('denemeli', False), ('hızlı', True)]
# Without learning the rate has no effect, so both exploring layouts share one closed arm.
CLOSED = dict(mevcut='mevcut', denemeli='denemeli', hızlı='denemeli')
STILL = 1e-9
RESAMPLES = 10000


def cues(sequence, seed=SEED):
    """-1 for the leftmost ray, 1 for the rightmost. Shared by all animals and arms."""
    return np.random.default_rng([seed, sequence]).integers(0, 2, BLOCK * BLOCKS) * 2 - 1


def trials(sequence, animal, seed=SEED):
    """Exploratory turns. Independent of the arm, so arms stay paired."""
    return np.random.default_rng([seed, sequence, animal]).normal(0., NOISE, BLOCK * BLOCKS)


def meaning(t):
    """1 in blocks A (towards the light), -1 in blocks B."""
    return 1 if t // BLOCK % 2 == 0 else -1


def judge(turn, correct):
    """Reward and the share counted as correct. No turn is neither right nor wrong."""
    if abs(turn) < STILL:
        return 0., .5
    good = turn * correct > 0
    return (1., 1.) if good else (-1., 0.)


def score(hits):
    """Mean over the ends of blocks 2-5, where both meanings are equally frequent."""
    return float(np.mean([hits[(k + 1) * BLOCK - TAIL:(k + 1) * BLOCK] for k in range(1, BLOCKS)]))


class LabCells(CircuitCells):
    """The archived cell, plus an exploratory turn that enters the learning trace."""

    def transmit(self, values):
        pre = super().transmit(values)
        # run() masks pruned edges in this same array before using it.
        self.sent.append(pre)
        return pre

    def explore(self, noise, before):
        """Replace the trace of edges into the turn output, as if it had been noisy."""
        edges = np.flatnonzero((self.dst == self.n) & ~self.cut)
        pairs = np.zeros(len(edges))
        for pre, raw in zip(self.sent, self.raw, strict=True):
            pairs += np.clip(pre[edges], -1., 1.) * (raw[0] + noise)
        pairs /= len(self.sent)
        self.eligible[edges] = .85 * before[edges] + .15 * np.clip(pairs, -1., 1.)


class Subject:
    """One copied animal in one arm. The original is never touched."""

    def __init__(self, a, layout, learning):
        self.brain = copy.deepcopy(a.brain)
        self.cell = c = self.brain.cell
        if c.mode != 'regions':
            raise ValueError('The laboratory expects the regions mode')
        self.layout = layout
        self.rays, self.memory, self.steering = a.rays, getattr(a, 'memory', 0), a.steering
        self.trace = np.array(a.visual_trace, copy=True) if hasattr(a, 'visual_trace') else None
        if not learning:
            # Same mode, spikes, pruning and reward tone. Only the learning gain is zero.
            c.rate = np.zeros_like(c.rate)
        elif layout == 'hızlı':
            # Direct sensory-motor edges stay closed, as in the archived rule.
            c.rate = np.where(c.rate > 0, FAST, 0.)
        # The native kernel adds the exploratory turn to the trace by itself.
        self.native = circuits.KERNEL is not None and circuits.KERNEL.suits(c)
        if layout in ('denemeli', 'hızlı'):
            if not self.native:
                c.__class__ = LabCells
        elif layout != 'mevcut':
            raise ValueError('Unknown layout')
        self.expected = 0.

    def inputs(self, side):
        x = np.zeros(self.brain.input_size)
        x[0 if side < 0 else self.rays - 1] = 1.
        x[self.rays:self.rays + 2] = SPEED, ENERGY
        if self.memory:
            # As in Agent.act: the brain and the reflex see a fading image.
            current = x[:self.rays].copy()
            previous = current if self.trace is None else self.trace
            self.trace = self.memory * previous + (1 - self.memory) * current
            x[:self.rays] = self.trace
        return x

    def turn(self, side, noise):
        x = self.inputs(side)
        c = self.cell
        if self.layout == 'mevcut':
            out = self.brain.forward(x)[0]
            k = int(np.argmax(np.abs(x[:self.rays])))
            bearing = (k + .5) * 2 / self.rays - 1
            return float(np.clip(out + self.steering * bearing * x[k], -1, 1))
        if self.native:
            c.noise = float(noise)
            return float(np.clip(self.brain.forward(x)[0] + noise, -1, 1))
        before = c.eligible.copy()
        c.sent, c.watch = [], True
        out = self.brain.forward(x)[0]
        c.explore(noise, before)
        return float(np.clip(out + noise, -1, 1))

    def learn(self, reward):
        if self.layout != 'mevcut':
            surprise = reward - self.expected
            self.expected += EXPECT * surprise
            reward = float(np.clip(surprise, -1., 1.))
        self.cell.feedback(reward)


def session(subject, sides, noises):
    hits = np.empty(len(sides))
    for t, (side, noise) in enumerate(zip(sides, noises, strict=True)):
        reward, hits[t] = judge(subject.turn(side, noise), side * meaning(t))
        subject.learn(reward)
    return hits


class Simple:
    """Known solution of the task: one adjustable turn per light, same trials and rewards."""

    def __init__(self, gain=1.):
        self.weights, self.gain, self.expected = {-1: 0., 1: 0.}, gain, 0.

    def turn(self, side, noise):
        self.last = side, noise
        return float(np.clip(self.weights[side] + noise, -1, 1))

    def learn(self, reward):
        side, noise = self.last
        surprise = reward - self.expected
        self.expected += EXPECT * surprise
        self.weights[side] = float(np.clip(self.weights[side] + self.gain * surprise * noise, -1, 1))


def check():
    """The preregistered test of the task itself."""
    return float(np.mean([score(session(Simple(), cues(s), trials(s, 0))) for s in range(SEQUENCES)]))


def families(animals):
    """Animals connected through any shared parent form one group for resampling."""
    root = {}

    def find(x):
        while root.setdefault(x, x) != x:
            x = root[x]
        return x

    for a in animals:
        for parent in (a.parent, a.second_parent):
            if parent is not None:
                root[find(('parent', parent))] = find(('animal', a.id))
    names = {}
    return [names.setdefault(find(('animal', a.id)), len(names)) for a in animals]


def interval(values, groups, rng):
    """Mean and 95 % interval, resampling whole families."""
    values = np.asarray(values, dtype=float)
    _, index = np.unique(groups, return_inverse=True)
    totals, sizes = np.bincount(index, weights=values), np.bincount(index)
    picks = rng.integers(0, len(sizes), (RESAMPLES, len(sizes)))
    means = totals[picks].sum(axis=1) / sizes[picks].sum(axis=1)
    low, high = np.quantile(means, (.025, .975))
    return dict(mean=float(values.mean()), low=float(low), high=float(high))


def summarize(rows, groups):
    """rows[animal][arm][sequence], arms in the order of ARMS."""
    data = np.asarray(rows, dtype=float).mean(axis=2)
    result = dict(animals=len(data), families=len(set(groups)))
    for k, (layout, closed) in enumerate(CLOSED.items()):
        on, off = data[:, ARMS.index((layout, True))], data[:, ARMS.index((closed, False))]
        result[layout] = dict(on=float(on.mean()), off=float(off.mean()),
                              **interval(on - off, groups, np.random.default_rng([SEED, k])))
    return result


def verdict(summary, layout='denemeli'):
    return all(s[layout]['mean'] >= PASS and s[layout]['low'] > 0 for s in summary.values())


def conclusion(summary):
    """The preregistered reading. The fast layout never changes the pass condition."""
    if verdict(summary):
        return 'Geçme koşulu sağlandı. Refleks gücünü evrime bırakan kural tasarlanabilir.'
    if verdict(summary, 'hızlı'):
        return ('Geçme koşulu sağlanmadı, hızlı düzen eşiği geçti. Öğrenme katsayısı sınırlayıcı. '
                'Önce öğrenme kuralı değiştirilir.')
    return ('Geçme koşulu sağlanmadı, hızlı düzen de eşiği geçmedi. Katsayıyı artırmak yetmiyor. '
            'Önce ağların yapısı incelenir.')


def population(sea):
    file = ARCHIVES / RECORD.format(sea)
    return restore(file, STEP).w.pools[0].prey, sha(file.read_bytes())


ANIMALS = {}


def examine(job):
    sea, index, sequences, seed, fast = job
    if fast:
        from .native import accelerate
        accelerate()
    if sea not in ANIMALS:
        ANIMALS[sea] = population(sea)[0]
    a = ANIMALS[sea][index]
    return [[score(session(Subject(a, *arm), cues(s, seed), trials(s, a.id, seed)))
             for s in sequences] for arm in ARMS]


def modified():
    """Uncommitted changes in tracked files or new Python files."""
    text = subprocess.check_output(['git', 'status', '--porcelain'], cwd=BASE, text=True, encoding='utf8')
    return [line for line in text.splitlines() if not line.startswith('??') or line.endswith('.py')]


def pilot(fast=True):
    """Another seed, few animals. Reports speed and validity only, never the comparison."""
    start = time.perf_counter()
    rows = [examine((sea, i, [0], SEED + 1, fast)) for sea in SEAS for i in (0, 1)]
    if not np.all((np.array(rows) >= 0) & (np.array(rows) <= 1)):
        raise ValueError('Invalid scores')
    decisions = len(rows) * len(ARMS) * BLOCK * BLOCKS
    seconds = time.perf_counter() - start
    print(f'{decisions} karar, {seconds:.1f} sn (kayıt yükleme dahil), karar başına {1000 * seconds / decisions:.2f} ms')


def run(jobs, fast=True):
    if OUT.exists():
        raise SystemExit(f'{OUT.name} zaten var. Üzerine yazılmaz.')
    if modified():
        raise SystemExit('Önce kodu commitle.')
    solved = check()
    if solved < SOLVABLE:
        raise SystemExit(f'Görev sınaması {solved:.3f}, en az {SOLVABLE} gerekli. Deney başlamadı.')
    code, summary, records = revision(), {}, {}
    for sea in SEAS:
        animals, digest = population(sea)
        groups = families(animals)
        work = [(sea, i, range(SEQUENCES), SEED, fast) for i in range(len(animals))]
        rows = []
        with ProcessPoolExecutor(jobs) as pool:
            for row in pool.map(examine, work):
                rows.append(row)
                if len(rows) % 20 == 0:
                    print(f'{SEAS[sea]} {len(rows)}/{len(work)}', flush=True)
        summary[sea] = summarize(rows, groups)
        records[sea] = dict(source=RECORD.format(sea), sha=digest, step=STEP, ids=[a.id for a in animals],
                            families=groups, scores=rows)
    if fast:
        from .native import identity
    result = dict(code=code, engine=identity() if fast else 'python', seed=SEED, sequences=SEQUENCES, block=BLOCK, blocks=BLOCKS, tail=TAIL,
                  noise=NOISE, expectation=EXPECT, fast=FAST, threshold=PASS, task=solved,
                  arms=[f'{layout}, öğrenme {"açık" if on else "kapalı"}' for layout, on in ARMS],
                  summary=summary, passed=verdict(summary), conclusion=conclusion(summary), records=records)
    temporary = OUT.with_suffix('.tmp')
    temporary.write_text(json.dumps(result, ensure_ascii=False, separators=(',', ':')), encoding='utf8')
    os.replace(temporary, OUT)
    report(result)


def report(result):
    for sea, s in result['summary'].items():
        print(f'{SEAS[sea]}: {s["animals"]} canlı, {s["families"]} aile')
        for layout in CLOSED:
            r = s[layout]
            print(f'  {layout:9} açık {r["on"]:.3f}  kapalı {r["off"]:.3f}  '
                  f'fark {r["mean"]:+.4f} [{r["low"]:+.4f}; {r["high"]:+.4f}]')
    print(result['conclusion'])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--check', action='store_true', help='basit öğreniciyle görevi sına')
    group.add_argument('--pilot', action='store_true', help='dört canlıyla hız denemesi')
    group.add_argument('--run', action='store_true', help='asıl deney')
    parser.add_argument('-j', '--jobs', type=int, default=4)
    parser.add_argument('--python', action='store_true', help='Rust çekirdeğini kullanma')
    args = parser.parse_args(argv)
    if args.check:
        solved = check()
        print(f'Basit öğrenici {solved:.3f}, gereken en az {SOLVABLE:.2f}: '
              + ('görev çözülebilir.' if solved >= SOLVABLE else 'görev düzeltilmeli.'))
        return 0 if solved >= SOLVABLE else 1
    if not args.python:
        from .native import build
        build()
    if args.pilot:
        pilot(not args.python)
    else:
        run(args.jobs, not args.python)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
