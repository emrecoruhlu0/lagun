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

    def test_stdp_order_ties_and_decay(self):
        def pair(early, late, gap=0):
            c = network('stdp', [(4, 6, .5)], [0, 1, 4, 6]).cell
            c.timing(*early)
            for _ in range(gap):
                c.timing(0., 0.)
            return c.timing(*late)[0]
        pre, post = (1., 0.), (0., 1.)
        self.assertGreater(pair(pre, post), 0.)
        self.assertLess(pair(post, pre), 0.)
        self.assertEqual(pair((0., 0.), (1., 1.)), 0.)
        self.assertLess(pair(pre, post, 5), pair(pre, post))
        b = network('stdp', [(0, 4, 1.), (4, 6, 1.), (6, 1, 1.)], [0, 1, 4, 6])
        b.forward([1.])
        self.assertGreater(b.cell.delta[1], 0.)
        b.forward([0.])
        self.assertTrue(np.all(np.isfinite(b.cell.delta)))

    def test_delayed_spike_crosses_decisions_once(self):
        for delay in (1, 2, 3):
            b = network('delay', rounds=1)
            b.cell.delay[:] = delay
            outputs = [b.forward([float(i == 0)])[0] for i in range(6)]
            self.assertEqual([i for i, x in enumerate(outputs) if x > 0], [delay])
        b.cell.delay[:] = 0
        with self.assertRaises(ValueError):
            b.cell.rebuild()

    def test_prune_preserves_last_route_and_genome(self):
        edges = [(0, 4, 1.), (4, 6, .15), (6, 1, .9), (4, 7, .1), (7, 6, .15)]
        b = network('prune', edges, [0, 1, 4, 6, 7])
        c = b.cell
        original = c.routes(~c.cut)
        for _ in range(net.QUIET-1):
            b.forward([0.])
        self.assertFalse(c.cut.any())
        b.forward([0.])
        self.assertEqual(np.flatnonzero(c.cut).tolist(), [1])
        self.assertEqual(c.routes(~c.cut), original)
        self.assertEqual(b.copy().connections, b.connections)
        self.assertFalse(hasattr(b.copy(), 'cell'))

    def test_reward_and_distress_have_distinct_time_courses(self):
        c = network('modulate').cell
        c.eligible.fill(.6)
        c.feedback(-1.)
        self.assertLess(c.delta[0], 0)
        self.assertAlmostEqual(c.tone[1], .08)
        old = c.tone.copy()
        c.feedback(0.)
        self.assertAlmostEqual(c.tone[0], .70 * old[0])
        self.assertAlmostEqual(c.tone[1], .92 * old[1])
        c.feedback(1.)
        self.assertGreater(c.tone[0], 0)
        self.assertTrue(np.all(np.abs(c.delta) <= .6))

    def test_repetition_consolidates_but_not_in_genome(self):
        b = network('consolidate')
        c = b.cell
        c.eligible.fill(.8)
        for i in range(7):
            c.feedback(1.)
        self.assertFalse(np.any(c.slow))
        for i in range(120):
            c.feedback(1.)
        self.assertTrue(np.all(c.slow > 0.))
        start = c.delta.copy()
        c.eligible.fill(0.)
        for i in range(1000):
            c.feedback(0.)
        self.assertTrue(np.all(c.delta > .6 * start))
        self.assertTrue(np.all(c.delta < start))
        child = b.copy()
        net.install(child, 'consolidate')
        self.assertFalse(np.any(child.cell.slow))
        self.assertFalse(np.any(child.cell.delta))

    def test_three_regions_change_integration_without_rewiring(self):
        edges = [(0, 4, .1), (4, 6, .9), (6, 7, .8), (7, 1, 1.)]
        b = network('regions', edges, [0, 1, 4, 6, 7], 1)
        np.testing.assert_array_equal(b.cell.area, [1, 2, 3])
        b.cell.voltage.fill(.2)
        b.forward([0.])
        self.assertLess(b.cell.voltage[0], b.cell.voltage[2])
        self.assertLess(b.cell.voltage[2], b.cell.voltage[1])
        self.assertEqual(len(b.connections), len(edges))
