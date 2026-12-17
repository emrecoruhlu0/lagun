import unittest
import numpy as np
from . import circuits as net
from .decisions import brain


def network(mode, edges=None, nodes=None, rounds=3):
    if nodes is None:
        nodes = [0, 1, 4]
    if edges is None:
        edges = [(0, 4, 1.), (4, 1, 1.)]
    b = brain([1, 1, nodes, edges])
    b.rounds = rounds
    net.install(b, mode)
    return b


class Circuits(unittest.TestCase):
    def test_normalized_motor_preserves_early_signal(self):
        from .test_spikes import toy
        old = toy('lif', 3)
        new = network('motor')
        new.cell.watch = True
        self.assertEqual(old.forward([1.]), [0.])
        y = new.forward([1.])
        self.assertAlmostEqual(y[0], np.tanh(1.) * .8 / (1 + .8 + .64))
        self.assertEqual(new.cell.raw[-1], [0.])
        self.assertEqual(new.cell.ticks[-1][1], y)
        constant = network('motor', [(0, 1, -.5)], [0, 1], 12)
        self.assertAlmostEqual(constant.forward([1.])[0], np.tanh(-.5))
