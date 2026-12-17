"""Discrete leaky integrate-and-fire hidden cells. Time is in network ticks."""
import numpy as np
from brain import EvolvableBrain

MODES = ('lif', 'hebb', 'reward')
ELIGIBILITY = .85
MAX_CHANGE = .60
FORGET = .999
# Columns are aligned to real hidden nodes, never holes left by node deletion.
# Leak retention, threshold, gain, adaptation retention, learning rate, spike cost.
BASE = np.array([.76, .70, 1., .88, .003, .00010])
LOW = np.array([.15, .20, .35, .35, 0., .00002])
HIGH = np.array([.97, 2., 2., .995, .025, .0005])
SIGMA = np.array([.045, .08, .09, .035, .001, .00002])


def hidden(b):
    return [i for i in b.nodes if i >= b.input_size + b.output_size]


def inherited_genes(child, left, right, seed):
    """Align homologous cells by inherited innovation labels even after an eye shift."""
    rng = np.random.default_rng([seed, child.id, 1248])
    def indexed(a):
        return {a.innovations[i]: row for i, row in zip(hidden(a.brain), a.brain.cell.genes, strict=True)}
    a, b = indexed(left), indexed(right)
    rows = []
    for i in hidden(child.brain):
        label = child.innovations[i]
        x = a.get(label, BASE)
        y = b.get(label, x)
        rows.append(np.where(rng.random(len(BASE)) < .5, x, y))
    genes = np.asarray(rows).reshape(-1, len(BASE))
    mask = rng.random(genes.shape) < child.mutation_rate
    return np.clip(genes + mask * rng.normal(size=genes.shape) * SIGMA, LOW, HIGH)


class Cells:
    def __init__(self, b, mode, genes=None):
        if mode not in MODES:
            raise ValueError('Unknown spiking model')
        self.mode = mode
        self.ids = np.array(hidden(b), dtype=np.intp)
        count = len(self.ids)
        size = (count, len(BASE))
        self.genes = np.tile(BASE, (count, 1)) if genes is None else np.array(genes, dtype=float)
        if (self.genes.shape != size or not np.isfinite(self.genes).all()
                or np.any(self.genes < LOW) or np.any(self.genes > HIGH)):
            raise ValueError('Invalid cell genes')
        self.voltage = np.zeros(count)
        self.fired = np.zeros(count, dtype=bool)
        self.adapt = np.zeros(count)
        self.cost = 0.
        self.count = 0
        src, dst, base, size = b._edges
        self.delta = np.zeros_like(base)
        self.eligible = np.zeros_like(base)
        self.reward = 0.
        eta = np.zeros(size)
        eta[self.ids] = self.genes[:, 4]
        # A motor readout uses the presynaptic cell's rate. Direct sensory
        # shortcuts have no plastic cell at either end.
        self.rate = np.where(dst >= b.input_size + b.output_size, eta[dst], eta[src])
        self.lo = np.maximum(-MAX_CHANGE, np.where(base >= 0., 0., -5.) - base)
        self.hi = np.minimum(MAX_CHANGE, np.where(base <= 0., 0., 5.) - base)

    def reinforce(self, activity, modulator=1.):
        # Forget slowly towards birth weights. Preserve sign and bound weights.
        change = modulator * self.rate * activity
        self.delta = np.clip(FORGET * self.delta + change, self.lo, self.hi)

    def integrate(self, drive):
        leak, threshold, gain, decay, _, _ = self.genes.T
        voltage = np.maximum(-2., leak * self.voltage + gain * drive)
        # Absolute refractory period of one tick. Adaptation raises the next threshold.
        voltage[self.fired] = 0.
        self.fired = voltage >= threshold + .20 * self.adapt
        voltage[self.fired] = 0.
        self.voltage = voltage
        self.adapt = decay * self.adapt + (1. - decay) * self.fired
        return self.fired


class PulseBrain(EvolvableBrain):
    """Analogue sensory currents and motor readout, binary hidden spikes."""
    def forward(self, inputs):
        c = self.cell
        src, dst, base, size = self._edges
        n = self.input_size
        end = n + self.output_size
        values = np.zeros(size)
        values[:n] = inputs
        values[c.ids] = c.fired
        counts = np.zeros(len(c.ids))
        weights = base + c.delta
        plastic = c.mode != 'lif'
        if plastic:
            pairs = np.zeros_like(base)
        for _ in range(self.rounds):
            pre = values[src]
            drive = np.bincount(dst, weights=pre * weights, minlength=size)
            fired = c.integrate(drive[c.ids])
            values[n:end] = np.tanh(drive[n:end])
            values[c.ids] = fired
            counts += fired
            if plastic:
                pairs += pre * values[dst]
        if c.mode == 'hebb':
            c.reinforce(pairs / self.rounds)
        elif c.mode == 'reward':
            c.eligible = ELIGIBILITY * c.eligible + (1 - ELIGIBILITY) * pairs / self.rounds
        c.count = int(counts.sum())
        c.cost = float(np.sum(counts * c.genes[:, 5]))
        return values[n:end].tolist()


def install(b, mode, genes=None):
    b.compile_edges()
    b.cell = Cells(b, mode, genes)
    b.__class__ = PulseBrain


def reward_signal(energy, change, ate, reproduced, harm=0.):
    """Bounded model signal. A successful mating's investment is excluded from change."""
    nutrition = .55 * ate + .2 * max(-1., min(1., change))
    hunger = .3 * max(0., 1 - energy / 65.)
    return float(max(-1., min(1., nutrition + .6 * reproduced - hunger - harm)))


def settle(pool, previous):
    """Apply a delayed third factor after energy use, eating and mating."""
    from reef.inheritance import INVEST
    from reef.model import INCUBATION
    parents = {key for egg in pool.eggs if egg.due == pool.step + INCUBATION
               for key in (egg.child.parent, egg.child.second_parent)}
    for a in pool.prey:
        if a.id not in previous:  # just hatched, no decision yet
            continue
        c = a.brain.cell
        reproduced = a.id in parents
        change = float(a.energy - previous[a.id]) + INVEST * reproduced
        ate = bool(a.intake and a.intake[-1][0] == pool.step)
        # No nonlethal wound events in this world. Severe energy loss is a proxy.
        harm = min(.5, max(0., -change - 2.) / 8.)
        c.reward = reward_signal(a.energy, change, ate, reproduced, harm)
        c.reinforce(c.eligible, c.reward)
