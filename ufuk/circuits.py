"""Cumulative SNN experiments. The original PulseBrain stays independently replayable."""
import numpy as np
from .spikes import Cells, PulseBrain, MAX_CHANGE, hidden

STAGES = ('motor', 'polarity', 'stdp', 'delay')
MOTOR_RETENTION = .8


class CircuitCells(Cells):
    def __init__(self, b, mode, genes=None):
        super().__init__(b, 'lif', genes)
        self.mode = mode
        self.stage = STAGES.index(mode) + 1
        self.n, self.end = b.input_size, b.input_size + b.output_size
        self.src, self.dst, self.base, self.size = b._edges
        self.weights = self.base
        # Use the pre-existing signed outgoing sum as the founder's polarity.
        net = np.bincount(self.src, weights=self.base, minlength=self.size)
        # Fixed founder variation. Descendants inherit homologous axon lengths.
        self.delay = np.where(self.ids % 10 < 6, 1, np.where(self.ids % 10 < 9, 2, 3)).astype(np.int8)
        self.history = np.zeros((2, len(self.ids)), dtype=bool)
        self.recurrent = (self.src >= self.end) & (self.dst >= self.end)
        self.pre_trace = np.zeros_like(self.base)
        self.post_trace = np.zeros_like(self.base)
        self.sign = np.where(net[self.ids] < 0, -1, 1).astype(np.int8)
        self.rebuild()

    def hereditary(self):
        return self.sign, self.delay

    def rebuild(self):
        """Rebuild phenotype from immutable genome and cell traits, including after load."""
        if not np.all(np.isin(self.sign, (-1, 1))):
            raise ValueError('Invalid polarity')
        if not np.all((self.delay >= 1) & (self.delay <= 3)):
            raise ValueError('Invalid axon delay')
        self.axons = np.flatnonzero(self.src >= self.end)
        reverse = np.zeros(self.size, dtype=np.intp)
        reverse[self.ids] = np.arange(len(self.ids))
        self.sender = reverse[self.src[self.axons]]
        if self.stage >= 2:
            signs = np.zeros(self.size, dtype=np.int8)
            signs[self.ids] = self.sign
            self.weights = np.where(self.src < self.end, self.base,
                                    signs[self.src] * np.abs(self.base))
            # Plasticity can attenuate or strengthen, never invert a connection.
            w = self.weights
            self.lo = np.maximum(-MAX_CHANGE, np.where(w >= 0., 0., -5.) - w)
            self.hi = np.minimum(MAX_CHANGE, np.where(w <= 0., 0., 5.) - w)

    def inherit(self, child, left, right, seed):
        rng = np.random.default_rng([seed, child.id, 9134])
        def index(a):
            return {a.innovations[k]: i for i, k in enumerate(hidden(a.brain))}
        a, b = index(left), index(right)
        for j, node in enumerate(self.ids):
            tag = child.innovations[node]
            for out, x, y in zip(self.hereditary(), left.brain.cell.hereditary(),
                                 right.brain.cell.hereditary(), strict=True):
                if tag in a:
                    out[j] = y[b[tag]] if tag in b and rng.random() < .5 else x[a[tag]]
        if self.stage >= 2:
            self.sign[rng.random(len(self.ids)) < .05 * child.mutation_rate] *= -1
        if self.stage >= 4:
            mask = rng.random(len(self.ids)) < .25 * child.mutation_rate
            self.delay[mask] = np.clip(self.delay[mask] + rng.choice([-1, 1], mask.sum()), 1, 3)
        self.rebuild()

    def transmit(self, values):
        pre = values[self.src]
        if self.stage >= 4:
            arriving = np.where(self.delay == 1, self.fired,
                                np.where(self.delay == 2, self.history[0], self.history[1]))
            pre[self.axons] = arriving[self.sender]
            self.history[1] = self.history[0]
            self.history[0] = self.fired
        return pre

    def timing(self, pre, post):
        # Both spike vectors are sampled at the same boundary before integration.
        # Equal-time pairs do not contribute. Older events fade over several ticks.
        pair = self.pre_trace * post - 1.05 * self.post_trace * pre
        self.pre_trace = .72 * self.pre_trace + pre
        self.post_trace = .72 * self.post_trace + post
        return pair

    def run(self, inputs, rounds):
        values = np.zeros(self.size)
        values[:self.n] = inputs
        values[self.ids] = self.fired
        motors = slice(self.n, self.end)
        readout = np.zeros(self.end - self.n)
        mass = 0.
        counts = np.zeros(len(self.ids))
        effective = self.weights + self.delta
        pairs = np.zeros_like(self.base)
        watch = getattr(self, 'watch', False)
        if watch:
            self.watch = False
            self.inputs = values[:self.n].tolist()
            self.ticks = [[self.ids[self.fired].tolist(), readout.tolist()]]
            self.raw = []
            self.before = self.delta.copy()
        for _ in range(rounds):
            pre = self.transmit(values)
            if self.stage >= 3:
                timing = self.timing(pre * self.recurrent, values[self.dst] * self.recurrent)
            drive = np.bincount(self.dst, weights=pre * effective, minlength=self.size)
            fired = self.integrate(drive[self.ids])
            values[self.ids] = fired
            counts += fired
            # Recurrent edges still see instantaneous outputs, not the integrated action.
            values[motors] = np.tanh(drive[motors])
            mass = MOTOR_RETENTION * mass + 1.
            readout = MOTOR_RETENTION * readout + values[motors]
            if self.stage >= 3:
                # Only recurrent spikes have event timing. Analogue interfaces use Hebb.
                analogue = np.clip(pre, -1., 1.) * values[self.dst]
                pairs += np.where(self.recurrent, timing * np.sign(self.weights), analogue)
            if watch:
                self.ticks.append([self.ids[fired].tolist(), (readout / mass).tolist()])
                self.raw.append(values[motors].tolist())
        if self.stage >= 3:
            self.reinforce(pairs / rounds)
        self.count = int(counts.sum())
        self.cost = float(np.sum(counts * self.genes[:, 5]))
        return (readout / mass).tolist()


class CircuitBrain(PulseBrain):
    def forward(self, inputs):
        return self.cell.run(inputs, self.rounds)


def install(b, mode, genes=None):
    b.compile_edges()
    b.cell = CircuitCells(b, mode, genes)
    b.__class__ = CircuitBrain
