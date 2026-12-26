"""Optional learned choice of plants with the spiking cells of the brain laboratory.

With 'path' every main animal carries a small circuit beside its brain: one
input per producer, two relay cells per input and one motor for biting. As in
ufuk/brain_path.py one relay of a pair excites the motor, the other inhibits it.
They cancel at birth, so the circuit carries the information without a
preference. An inborn appetite makes a naive animal eat nearly everything.

With 'learn' the synapses change by the unchanged rule of the laboratory, at its
fast rate. 'learn_slow' uses the inherited upper limit instead. After a meal the
taste stays present for LINGER steps, together with the net energy of that meal
relative to the animal's own expectation. Nobody tells the animal which
producer is toxic. The circuit is not in the genome and eggs start without
experience. Its spikes cost no energy in any arm.

A refused producer enters the same 'aversions' table as the written memory of
the 'taste' rule, so both have the same power: not steering to it, not biting it.
"""
from types import SimpleNamespace
import numpy as np

from . import circuits
from .circuits import CircuitCells
from .spikes import BASE as GENES, HIGH

RATES = dict(learn=.25, learn_slow=float(HIGH[4]))
KINDS, MOTORS, PAIR = 3, 5, 2           # the native kernel expects five motors
INPUT, OUTPUT = 3., .3                  # as in the laboratory path
EXPECT = .05                            # as in the laboratory: how fast the expectation moves
# The answer of a circuit stays within 0.40, so learning can overcome the appetite.
APPETITE, MOOD = .25, .15               # inborn drive to bite, spread of exploration
LINGER, WINDOW = 20, 20                 # steps of aftertaste, steps per mood
PROBE = 12
STATE = ('delta', 'eligible', 'slow', 'streak', 'cut', 'silent', 'pre_trace', 'post_trace', 'voltage',
         'adapt', 'fired', 'history', 'tone')
TASTES = np.eye(KINDS)


def template():
    first = KINDS + MOTORS
    src, dst, weight = [], [], []
    for k in range(KINDS):
        for j in range(PAIR):
            relay = first + PAIR * k + j
            src += [k, relay]
            dst += [relay, KINDS]
            weight += [INPUT, -OUTPUT if j else OUTPUT]
    size = first + PAIR * KINDS
    return SimpleNamespace(input_size=KINDS, output_size=MOTORS, nodes=list(range(size)),
                           _edges=(np.array(src, dtype=np.intp), np.array(dst, dtype=np.intp), np.array(weight), size))


def circuit(rate):
    genes = np.tile(GENES, (PAIR * KINDS, 1))
    c = CircuitCells(template(), 'regions', genes)
    c.delay[:] = 1
    c.rebuild()
    c.rate = np.full(len(c.base), float(rate))
    return c


def chew(c, taste, rounds):
    """One run while the taste is present. The executed bite enters the learning trace."""
    if circuits.KERNEL is not None and circuits.KERNEL.suits(c):
        c.noise = 1.
        c.run(taste, rounds)
        c.noise = 0.
        return
    from .brain_lab import LabCells
    before = c.eligible.copy()
    c.__class__ = LabCells
    c.n, c.sent, c.watch = KINDS, [], True
    c.run(taste, rounds)
    c.explore(1., before)
    c.__class__ = CircuitCells
    for name in ('sent', 'arrivals', 'inputs', 'ticks', 'raw', 'before', 'mask_before', 'record_delays', 'watch'):
        c.__dict__.pop(name, None)


class Reader:
    """Answers of a circuit at rest. A separate cell, so reading never disturbs learning."""

    def __init__(self):
        self.cell = circuit(0.)

    def __call__(self, c, k):
        r = self.cell
        for name in STATE:
            getattr(r, name)[...] = 0
        r.delta[:] = c.delta
        return r.run(TASTES[k], PROBE)[0]


class Palate:
    def __init__(self, rate):
        self.cell = circuit(rate)
        self.expected = 0.
        self.meal = None                # producer, steps left, surprise
        self.answers = [0.] * KINDS

    def swallow(self, k, value):
        surprise = value - self.expected
        self.expected += EXPECT * surprise
        self.meal = [k, LINGER, float(np.clip(surprise, -1., 1.))]

    def step(self, rounds, reader, refresh):
        c = self.cell
        if self.meal is None:
            if c.delta.any():
                c.feedback(0.)
                if refresh:
                    self.answers = [reader(c, k) for k in range(KINDS)]
            return
        k, left, surprise = self.meal
        chew(c, TASTES[k], rounds)
        c.feedback(surprise)
        self.answers[k] = reader(c, k)
        self.meal = [k, left - 1, surprise] if left > 1 else None

    def export(self):
        return [self.expected, self.meal, self.answers, [getattr(self.cell, k).tolist() for k in STATE]]

    def restore(self, state):
        self.expected, meal, answers, arrays = state
        self.meal, self.answers = None if meal is None else list(meal), list(answers)
        for name, value in zip(STATE, arrays, strict=True):
            target = getattr(self.cell, name)
            target[...] = np.array(value, dtype=target.dtype).reshape(target.shape)
        self.cell.validate()


def rate(rules):
    return next((RATES[k] for k in RATES if k in rules), 0.)


def arm(p, state, future=0):
    p.reader = Reader()
    p.moods = {}
    p.palates = {}
    for i, row in state['palates'] if state is not None else ():
        p.palates[i] = Palate(rate(p.rules))
        p.palates[i].restore(row)


def export(p):
    return dict(palates=[[i, x.export()] for i, x in p.palates.items()])


def stats(p):
    rows = [p.palates[a.id].answers for a in p.prey if a.id in p.palates]
    return dict(circuits=len(rows), answers=np.mean(rows, axis=0).round(6).tolist() if rows else [])


class Tasters:
    """Mixed into Balanced."""

    def swallow(self, a, k, value):
        self.palates.setdefault(a.id, Palate(rate(self.rules))).swallow(k, value)

    def mood(self, a):
        # Stateless draws. The same animal has the same moods in every arm.
        key = a.id, self.step // WINDOW
        if key not in self.moods:
            self.moods[key] = np.random.default_rng([self.fork['future'], *key]).normal(0., MOOD, KINDS).tolist()
        return self.moods[key]

    def choose(self):
        """Aftertaste, learning and the choices for the next step."""
        window = self.step // WINDOW
        self.moods = {k: v for k, v in self.moods.items() if k[1] == window}
        kept, rows = {}, {}
        for a in self.prey:
            x = self.palates.get(a.id)
            answers = (0.,) * KINDS
            if x is not None:
                x.step(self.rounds, self.reader, self.step % WINDOW == 0)
                kept[a.id] = x
                answers = x.answers
            row = [float(APPETITE + y + m <= 0.) for y, m in zip(answers, self.mood(a))]
            if any(row):
                rows[a.id] = row
        self.palates, self.aversions = kept, rows
