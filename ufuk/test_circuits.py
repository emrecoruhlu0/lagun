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

    def test_every_model_resumes_and_rejects_corrupt_queue(self):
        from types import SimpleNamespace
        from collections import Counter
        from .memory import MODES, configure, encode, decode, statistics
        from .spikes import STAGES
        for mode in STAGES:
            with self.subTest(mode=mode):
                self.assertIn(mode, MODES)
                b = network(mode, [(0, 4, 1.), (4, 6, .8), (6, 1, .5)], [0, 1, 4, 6])
                a = SimpleNamespace(id=1, brain=b)
                p = SimpleNamespace(prey=[a], eggs=[], brain_mode=mode, rounds=3, tally=Counter())
                b.forward([1.])
                if b.cell.stage >= 6:
                    b.cell.feedback(.5)
                saved, sig = encode(p), statistics(p)
                expected = b.forward([0.])
                configure(p, 'plain')
                decode(p, saved)
                self.assertEqual(statistics(p), sig)
                self.assertEqual(b.forward([0.]), expected)
                saved['states'][0][-1][7] = 'AAA='
                with self.assertRaises(ValueError):
                    decode(p, saved)

    def test_world_checkpoint_and_hatch(self):
        from tempfile import TemporaryDirectory
        from .memory import configure, statistics
        from .journal import Journal, restore, ARCHIVES
        from .world import pack, load
        r = restore(ARCHIVES/'V-R6-lif-75000-75500.sqlite')
        p, = r.w.pools
        old = p.prey[0].brain.cell.voltage.copy()
        configure(p, 'regions')
        np.testing.assert_array_equal(p.prey[0].brain.cell.voltage, old)
        with TemporaryDirectory() as tmp:
            j = Journal(r, directory=tmp)
            try:
                j.advance(r, 4, probe=True)
                sig = statistics(p)
                self.assertTrue(any(a.brain.cell.reward for a in p.prey))
                snapshot = pack(r)
                j.advance(r, 2)
                expected = statistics(p)
            finally:
                j.close()
            other = restore(j.file, 75504)
            self.assertEqual(sig, statistics(other.w.pools[0]))
            other.advance(2)
            self.assertEqual(expected, statistics(other.w.pools[0]))
            fresh = load(snapshot)
            self.assertEqual(sig, statistics(fresh.w.pools[0]))
            self.assertEqual(pack(fresh), snapshot)

    def test_viewer_observation_keeps_the_same_behavior(self):
        from types import SimpleNamespace
        from .neural import listen, capture
        a = SimpleNamespace(id=44, brain=network('regions', rounds=6))
        pool = SimpleNamespace(prey=[a], eggs=[], brain_mode='regions')
        listen(pool)
        y = a.brain.forward([1.])
        reference = network('regions', rounds=6)
        self.assertEqual(y, reference.forward([1.]))
        frames, graphs = {}, {}
        capture(pool, frames, graphs)
        self.assertEqual(frames['pulse'][44]['ticks'][-1][1], y)
        self.assertEqual(len(frames['pulse'][44]['arrivals']), 6)
        self.assertEqual(graphs[44][5]['area'], [3])
        self.assertEqual(a.brain.forward([0.]), reference.forward([0.]))
