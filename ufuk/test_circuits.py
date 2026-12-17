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

    def test_one_sign_per_axon_and_genetic_copy(self):
        from types import SimpleNamespace
        edges = [(0, 4, .9), (4, 1, .4), (4, 6, -1.), (6, 1, 1.)]
        b = network('polarity', edges, [0, 1, 4, 6])
        np.testing.assert_allclose(b.cell.weights, [.9, -.4, -1., 1.])
        b.cell.reinforce(np.ones(4) * 1e5)
        self.assertLessEqual(b.cell.weights[1] + b.cell.delta[1], 0.)
        self.assertEqual(b.connections[4, 1], .4)
        a = SimpleNamespace(brain=b, innovations={4: 50, 6: 51})
        c = network('polarity', [(0, 7, 1.), (7, 1, 1.)], [0, 1, 7])
        child = SimpleNamespace(id=12, innovations={7: 50}, mutation_rate=0)
        c.cell.inherit(child, a, a, 42)
        self.assertEqual(c.cell.sign[0], -1)
        self.assertEqual(c.cell.weights[1], -1.)
