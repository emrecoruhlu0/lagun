import random
from types import SimpleNamespace
import unittest
import numpy as np
from .decisions import brain
from .spikes import BASE, HIGH, LOW, inherited_genes, install


def toy(mode='lif', rounds=1):
    b = brain([1, 1, [0, 1, 4], [(0, 4, 1.), (4, 1, 1.)]])
    b.rounds = rounds
    install(b, mode)
    return b


class PulseTests(unittest.TestCase):
    def test_leak_fire_reset_and_refractory(self):
        b = toy()
        self.assertEqual(b.forward([.45]), [0.])
        self.assertAlmostEqual(b.cell.voltage[0], .45)
        b.forward([.45])
        self.assertTrue(b.cell.fired[0])
        self.assertEqual(b.cell.voltage[0], 0)
        self.assertAlmostEqual(b.cell.cost, BASE[5])
        self.assertAlmostEqual(b.forward([1.])[0], np.tanh(1.))
        self.assertFalse(b.cell.fired[0])
        self.assertEqual(b.cell.cost, 0.)
        b.forward([.2])
        b.forward([0.])
        self.assertAlmostEqual(b.cell.voltage[0], .2 * BASE[0])

    def test_dynamic_threshold_and_analogue_readout(self):
        b = toy(rounds=3)
        b.forward([.71])
        self.assertEqual(b.cell.count, 1)
        self.assertFalse(b.cell.fired[0])
        bare = brain([1, 1, [0, 1], [(0, 1, -2.)]])
        install(bare, 'lif')
        self.assertAlmostEqual(bare.forward([.5])[0], np.tanh(-1))
        self.assertEqual(bare.cell.count, 0)

    def test_genes_follow_label_without_touching_world_rng(self):
        a = SimpleNamespace(brain=toy(), innovations={4: 99})
        a.brain.cell.genes[0, 1] = .9
        child = SimpleNamespace(brain=brain([2, 1, [0, 1, 2, 5, 8], []]),
                                innovations={5: 99, 8: 198}, id=198, mutation_rate=0.)
        before = random.getstate()
        g = inherited_genes(child, a, a, 24)
        np.testing.assert_array_equal(g, [a.brain.cell.genes[0], BASE])
        child.mutation_rate = 1.
        new = inherited_genes(child, a, a, 24)
        self.assertFalse(np.array_equal(g, new))
        self.assertTrue(np.all((new >= LOW) & (new <= HIGH)))
        self.assertEqual(before, random.getstate())
        np.testing.assert_array_equal(new, inherited_genes(child, a, a, 24))

    def test_hebb_temporal_alignment_and_bound(self):
        b = toy('hebb', rounds=2)
        self.assertAlmostEqual(b.forward([1.])[0], np.tanh(1.))
        self.assertTrue(np.all(b.cell.delta > 0))
        for _ in range(1500):
            b.forward([1.])
        self.assertTrue(np.all(b.cell.delta <= .60))
        self.assertEqual(b.connections, {(0, 4): 1., (4, 1): 1.})
        b.cell.reinforce(np.array([-1e5, 1e5]))
        np.testing.assert_allclose(b.cell.delta, [-.6, .6])

    def test_no_hebbian_change_without_a_pair(self):
        b = toy('hebb')
        b.forward([.1])
        self.assertFalse(np.any(b.cell.delta))
        b = toy('lif', rounds=6)
        b.forward([1.])
        self.assertFalse(np.any(b.cell.delta))

    def test_delayed_credit_and_opposite_reward(self):
        b = toy('reward', 2)
        b.forward([1.])
        self.assertFalse(np.any(b.cell.delta))
        first = b.cell.eligible.copy()
        b.forward([0.])
        np.testing.assert_allclose(b.cell.eligible, .85 * first)
        b.cell.reinforce(b.cell.eligible, 1.)
        positive = b.cell.delta.copy()
        self.assertTrue(np.all(positive > 0))
        b.cell.delta.fill(0.)
        b.cell.reinforce(b.cell.eligible, -1.)
        np.testing.assert_allclose(b.cell.delta, -positive)

    def test_reward_factors_and_newborn(self):
        from .spikes import settle, reward_signal
        from reef.model import INCUBATION
        from reef.inheritance import INVEST
        self.assertLess(reward_signal(10, 0, False, False), 0)
        self.assertLess(reward_signal(90, 0, False, False, .3), 0)
        self.assertEqual(reward_signal(90, 1, True, True), 1.)
        a = SimpleNamespace(id=8, brain=toy('reward', 2), intake=[], energy=250.-INVEST)
        a.brain.forward([1.])
        egg = SimpleNamespace(due=10+INCUBATION, child=SimpleNamespace(parent=8, second_parent=1))
        p = SimpleNamespace(prey=[a, SimpleNamespace(id=9)], eggs=[egg], step=10)
        settle(p, {8: 250.})
        self.assertAlmostEqual(a.brain.cell.reward, .6)
        self.assertTrue(np.any(a.brain.cell.delta > 0))

    def test_genome_only_at_birth_and_checkpoint_validation(self):
        from collections import Counter
        from .memory import configure, newborn, encode, decode, statistics
        a = SimpleNamespace(id=1, brain=toy('reward', 6), innovations={4: 30})
        a.brain.forward([1.])
        c = a.brain.cell
        c.reward = 1.
        c.reinforce(c.eligible, c.reward)
        self.assertTrue(np.any(c.delta))
        child = SimpleNamespace(id=2, brain=a.brain.copy(), innovations=a.innovations, mutation_rate=0.)
        p = SimpleNamespace(prey=[a, child], eggs=[], brain_mode='reward', rounds=6,
                            fork={'seed': 42}, tally=Counter())
        newborn(p, child, a, a)
        self.assertEqual(child.brain.connections, a.brain.connections)
        self.assertFalse(np.any(child.brain.cell.delta))
        self.assertFalse(np.any(child.brain.cell.eligible))
        self.assertFalse(np.any(child.brain.cell.adapt))
        saved = encode(p)
        check = statistics(p)
        configure(p, 'reward')
        self.assertEqual(encode(p), saved)
        configure(p, 'plain')
        self.assertFalse(hasattr(a.brain, 'cell'))
        decode(p, saved)
        self.assertEqual(check, statistics(p))
        saved['states'][0][0] = 2
        with self.assertRaises(ValueError):
            decode(p, saved)

    def test_legacy_roundtrip_and_world_replay(self):
        from tempfile import TemporaryDirectory
        from .memory import configure, statistics
        from .journal import Journal, restore
        from .world import load, pack, path, configure_rounds
        raw = path('V', 69000).read_bytes()
        r = load(raw)
        p, = r.w.pools
        configure(p, 'soft')
        configure(p, 'lif')
        configure(p, 'plain')
        self.assertEqual(pack(r), raw)
        configure_rounds(p, 6)
        configure(p, 'reward')
        with TemporaryDirectory() as tmp:
            log = Journal(r, directory=tmp)
            try:
                log.advance(r, 4, probe=True)
                sig = statistics(p)
                self.assertGreater(sig['spikes'], 0)
                self.assertGreater(sig['changed'], 0)
                snapshot = pack(r)
                log.advance(r, 1)
                expected = statistics(p)
            finally:
                log.close()
            other = restore(log.file, 69004)
            self.assertEqual(statistics(other.w.pools[0]), sig)
            self.assertEqual(pack(other), snapshot)
            other.advance(1)
            self.assertEqual(statistics(other.w.pools[0]), expected)

    def test_counterfactual_leaves_lifetime_state_untouched(self):
        from .pulse_study import trial
        from .spikes import state
        b = toy('hebb', 2)
        b.forward([1.])
        before = [a.copy() for a in state(b.cell)]
        self.assertNotEqual(trial(b, [1.], True)['y'], trial(b, [1.], False)['y'])
        for old, new in zip(before, state(b.cell), strict=True):
            np.testing.assert_array_equal(old, new)
        self.assertFalse(hasattr(b.cell, 'ticks'))

    def test_probe_distinguishes_early_and_final_motor_response(self):
        from .pulse_study import probe
        b = brain([5, 1, list(range(7)), [(0, 6, 1.), (6, 5, .1)]])
        b.rounds = 3
        install(b, 'hebb')
        b.cell.delta[1] = .5
        result = probe([SimpleNamespace(id=1, brain=b, rays=1)])
        self.assertEqual(result['any_tick'], 1)
        self.assertEqual(result['average'], 1)
        self.assertEqual(result['affected'], 0)
        self.assertEqual(result['spike_change'], 0)
