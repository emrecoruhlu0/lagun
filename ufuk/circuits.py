"""Cumulative SNN experiments. The original PulseBrain stays independently replayable."""
import numpy as np
from .spikes import Cells, PulseBrain, MAX_CHANGE, hidden, STAGES

QUIET = 64
MOTOR_RETENTION = .8
# Set by native.accelerate(). The Python code below stays the reference.
KERNEL = None


class CircuitCells(Cells):
    # Exploratory turn of the brain laboratory. Worlds never set it.
    noise = 0.
    _bound = None

    def __getstate__(self):
        # Addresses of the native kernel belong to this object only.
        return {k: v for k, v in self.__dict__.items() if k != '_bound'}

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
        self.slow = np.zeros_like(self.base)
        self.streak = np.zeros(len(self.base), dtype=np.int8)
        self.tone = np.zeros(2)  # signed reward and slowly relaxing distress
        self.silent = np.zeros(len(self.base), dtype=np.uint8)
        self.cut = np.zeros(len(self.base), dtype=bool)
        self.recurrent = (self.src >= self.end) & (self.dst >= self.end)
        self.pre_trace = np.zeros_like(self.base)
        self.post_trace = np.zeros_like(self.base)
        self.sign = np.where(net[self.ids] < 0, -1, 1).astype(np.int8)
        # Areas follow the inherited pathways. A direct motor projection takes
        # priority for a neuron which also receives direct sensory input.
        self.area = np.zeros(len(self.ids), dtype=np.uint8)
        self.regional_gain = np.ones(len(self.ids))
        self.regional_leak = np.ones(len(self.ids))
        if self.stage >= 8:
            sensory = np.isin(self.ids, self.dst[self.src < self.n])
            projection = np.isin(self.ids, self.src[(self.dst >= self.n) & (self.dst < self.end)])
            self.area[:] = np.where(projection, 3, np.where(sensory, 1, 2))
            # Sensory cells favor fast transients. Association cells integrate
            # longer. Motor cells have higher sensitivity to weak inputs.
            self.regional_gain[:] = np.choose(self.area - 1, [1.15, 1., 1.25])
            leak = self.genes[:, 0]
            self.regional_leak[:] = np.choose(self.area - 1, [.60, (.5 + .5 * leak) / leak, .9])
        self.rebuild()

    def extra_state(self):
        return (self.sign, self.delay, self.pre_trace, self.post_trace, self.history,
                self.silent, self.cut, self.tone, self.streak, self.slow)

    def validate(self):
        self.rebuild()
        if (np.any(self.silent > QUIET) or np.any(self.cut & ~self.recurrent)
                or np.any(self.cut & (self.delta != 0))
                or np.any((self.pre_trace < 0.) | (self.pre_trace > 4.))
                or np.any((self.post_trace < 0.) | (self.post_trace > 4.))
                or not (-1. <= self.tone[0] <= 1. and 0. <= self.tone[1] <= 1.)
                or np.any(self.streak < -8) or np.any(self.streak > 8)
                or np.any(self.slow < self.lo) or np.any(self.slow > self.hi)):
            raise ValueError('Invalid circuit state')
        inactive = [(3, self.delta), (4, self.history), (5, self.cut), (6, self.tone),
                    (7, self.slow)]
        if any(self.stage < limit and np.any(value) for limit, value in inactive):
            raise ValueError('State from a later model')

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
            if getattr(self, 'record_delays', False):
                self.arrivals.append(self.ids[arriving].tolist())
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

    def routes(self, active):
        """A bit per sensor. Preserve every currently reachable sensor/action pair."""
        reach = [1 << i if i < self.n else 0 for i in range(self.size)]
        edges = list(zip(self.src[active], self.dst[active]))
        changed = True
        while changed:
            changed = False
            for src, dst in edges:
                if reach[src] & ~reach[dst]:
                    reach[dst] |= reach[src]
                    changed = True
        return reach[self.n:self.end]

    def prune(self, used):
        # A silent, weak internal edge can be removed only in this lifetime.
        self.silent[used] = 0
        waiting = self.recurrent & ~self.cut & ~used & (self.silent < QUIET)
        self.silent[waiting] += 1
        weights = np.abs(self.weights + self.delta)
        ready = np.flatnonzero(waiting & (self.silent == QUIET) & (weights < .25))
        if not len(ready):
            return
        active = ~self.cut & (weights > 0)
        keep = self.routes(active)
        for j in ready:
            active[j] = False
            if self.routes(active) == keep:
                self.cut[j] = True
                self.delta[j] = self.eligible[j] = self.slow[j] = 0.
                self.streak[j] = 0
            else:
                active[j] = True

    def consolidate(self, gain):
        # delta includes BOTH stores. Separate the labile component to avoid
        # counting the same experience twice when transferring to the slow store.
        change = gain * self.rate * self.eligible
        direction = np.sign(change).astype(np.int8)
        persistent = direction * self.streak > 0
        self.streak = np.where(np.abs(change) < 1.e-6, 0,
                               np.where(persistent, np.clip(self.streak + direction, -8, 8),
                                        direction)).astype(np.int8)
        self.delta = np.clip(.999 * (self.delta - self.slow) + .99998 * self.slow + change,
                             self.lo, self.hi)
        self.slow *= .99998
        keep = (np.abs(self.streak) == 8) & (direction * self.delta > 0)
        self.slow[keep] += .025 * (self.delta[keep] - self.slow[keep])
        self.slow[self.cut] = 0.

    def feedback(self, reward):
        # Two abstract modulators. The body supplies a signed outcome after acting.
        self.reward = reward
        if KERNEL is not None and KERNEL.suits(self):
            KERNEL.feedback(self, reward)
            return
        self.tone[0] = .70 * self.tone[0] + .30 * reward
        self.tone[1] = .92 * self.tone[1] + .08 * max(0., -reward)
        gain = .5 * reward + .5 * self.tone[0]
        if self.stage >= 7:
            self.consolidate(gain)
        else:
            self.reinforce(self.eligible, gain)
        self.delta[self.cut] = 0.

    def run(self, inputs, rounds):
        if KERNEL is not None and KERNEL.suits(self) and not getattr(self, 'watch', False):
            return KERNEL.run(self, inputs, rounds)
        if self.noise:
            raise ValueError('Exploration needs the laboratory cell or the native kernel')
        values = np.zeros(self.size)
        values[:self.n] = inputs
        values[self.ids] = self.fired
        motors = slice(self.n, self.end)
        readout = np.zeros(self.end - self.n)
        mass = 0.
        counts = np.zeros(len(self.ids))
        effective = self.weights + self.delta
        pairs = np.zeros_like(self.base)
        if self.stage >= 5:
            effective[self.cut] = 0.
            used = np.zeros_like(self.cut)
        watch = getattr(self, 'watch', False)
        self.record_delays = watch and self.stage >= 4
        if watch:
            self.arrivals = []
            self.watch = False
            self.inputs = values[:self.n].tolist()
            self.ticks = [[self.ids[self.fired].tolist(), readout.tolist()]]
            self.raw = []
            self.before = self.delta.copy()
            self.mask_before = self.cut.copy()
        for _ in range(rounds):
            pre = self.transmit(values)
            if self.stage >= 5:
                pre[self.cut] = 0.
                used |= pre != 0.
            if self.stage >= 3:
                timing = self.timing(pre * self.recurrent, values[self.dst] * self.recurrent)
            drive = np.bincount(self.dst, weights=pre * effective, minlength=self.size)
            current = drive[self.ids]
            if self.stage >= 6:
                current *= 1. + .25 * self.tone[1]
            if self.stage >= 8:
                current *= self.regional_gain
                self.voltage = self.voltage * self.regional_leak
            fired = self.integrate(current)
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
            pairs[self.cut] = 0.
            if self.stage >= 6:
                self.eligible = .85 * self.eligible + .15 * np.clip(pairs / rounds, -1., 1.)
            else:
                self.reinforce(pairs / rounds)
        if self.stage >= 5:
            self.prune(used)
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
