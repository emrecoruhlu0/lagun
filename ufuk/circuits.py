"""Cumulative SNN experiments. The original PulseBrain stays independently replayable."""
import numpy as np
from .spikes import Cells, PulseBrain

STAGES = ('motor',)
MOTOR_RETENTION = .8


class CircuitCells(Cells):
    def __init__(self, b, mode, genes=None):
        super().__init__(b, 'lif', genes)
        self.mode = mode
        self.stage = STAGES.index(mode) + 1
        self.n, self.end = b.input_size, b.input_size + b.output_size
        self.src, self.dst, self.base, self.size = b._edges
        self.weights = self.base

    def run(self, inputs, rounds):
        values = np.zeros(self.size)
        values[:self.n] = inputs
        values[self.ids] = self.fired
        motors = slice(self.n, self.end)
        readout = np.zeros(self.end - self.n)
        mass = 0.
        counts = np.zeros(len(self.ids))
        effective = self.weights + self.delta
        watch = getattr(self, 'watch', False)
        if watch:
            self.watch = False
            self.inputs = values[:self.n].tolist()
            self.ticks = [[self.ids[self.fired].tolist(), readout.tolist()]]
            self.raw = []
            self.before = self.delta.copy()
        for _ in range(rounds):
            pre = values[self.src]
            drive = np.bincount(self.dst, weights=pre * effective, minlength=self.size)
            fired = self.integrate(drive[self.ids])
            values[self.ids] = fired
            counts += fired
            # Recurrent edges still see instantaneous outputs, not the integrated action.
            values[motors] = np.tanh(drive[motors])
            mass = MOTOR_RETENTION * mass + 1.
            readout = MOTOR_RETENTION * readout + values[motors]
            if watch:
                self.ticks.append([self.ids[fired].tolist(), (readout / mass).tolist()])
                self.raw.append(values[motors].tolist())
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
