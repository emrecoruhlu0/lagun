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
