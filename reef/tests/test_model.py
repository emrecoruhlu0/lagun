import math
import random
import unittest
from dataclasses import replace
from unittest.mock import patch
from reef.model import Bays, Experiment, ADULT, INVEST, INCUBATION, TRIAL_WINDOW, chance
from reef.inheritance import cross_network, offspring, TRAITS


class ModelTests(unittest.TestCase):
    def setUp(self):
        self.w = Bays(Experiment(seed=123, contact=2000), archive=True)
        self.p, self.q = self.w.pools
        self.a, self.b = self.p.prey[:2]

    def ready(self):
        self.p.prey = [self.a, self.b]
        for a in self.p.prey:
            a.age = ADULT
            a.x = a.y = .5
            a.energy = 160.

    def test_initial(self):
        self.assertFalse(self.p.walls or self.q.walls)
        self.assertEqual(len(self.w.archive), 58)
        self.assertEqual(len({a.id for a in self.w.animals}), 58)
        for a in self.w.animals:
            self.assertEqual(a.brain.connections, self.a.brain.connections)
            self.assertEqual(a.eco, .5)
            self.assertEqual(a.signal, .5)
            self.assertEqual(a.innovations, self.a.innovations)
            self.assertIsNone(a.second_parent)
            self.assertEqual(a.natal_speed, self.a.natal_speed)
            self.assertEqual(a.genes, self.a.genes)

    def test_no_clone_or_immature_mate(self):
        self.ready()
        self.p.prey = [self.a]
        self.p.manage_population()
        self.assertFalse(self.p.eggs)
        self.p.prey.append(self.b)
        self.b.age -= 1
        self.p.manage_population()
        self.assertFalse(self.p.eggs)
        self.b.age += 1
        self.b.energy = 50
        self.p.manage_population()
        self.assertFalse(self.p.eggs)
        with self.assertRaises(ValueError):
            offspring(self.a, self.a, 500, 0, 0, False, self.p.settings)

    def test_budget_midpoint_and_orphan_hatching(self):
        self.ready()
        self.b.x = self.p.width - .5
        self.p.manage_population()
        self.assertEqual(len(self.p.eggs), 1)
        egg = self.p.eggs[0]
        c = egg.child
        self.assertLess(min(c.x, self.p.width-c.x), 1.5)
        self.assertEqual({c.parent, c.second_parent}, {self.a.id, self.b.id})
        self.assertEqual(self.a.energy, 160-INVEST)
        self.assertEqual(self.b.energy, 160-INVEST)
        self.assertEqual(self.a.energy+self.b.energy+c.energy, 320)
        self.assertEqual(c.generation, 1)
        self.assertEqual(self.w.archive[c.id]['hatch'], INCUBATION)
        self.p.manage_population()
        self.assertEqual(len(self.p.eggs), 1)
        self.p.prey = []
        self.p.step = egg.due-1
        self.p.manage_population()
        self.assertFalse(self.p.prey)
        self.p.step = egg.due
        self.p.manage_population()
        self.assertEqual(self.p.prey, [c])
        self.assertEqual(self.p.ancestors[c.id], (c.parent, c.second_parent))
        self.assertEqual(self.p.births[0], 1)

    def test_short_range_direct_kin_and_half_siblings(self):
        self.ready()
        self.b.x = 22
        self.p.manage_population()
        self.assertFalse(self.p.eggs)
        c = self.p.lay(self.a, self.b)
        d = self.p.lay(self.q.prey[0], self.b)
        for group in ([self.a, c], [self.b, c], [c, d]):
            self.p.prey = group
            for a in group:
                a.age, a.energy, a.x, a.y, a.spawn_after = 90, 200, 9, 9, 0
            self.p.manage_population()
            self.assertEqual(len(self.p.eggs), 2)

    def test_hunting_excludes_both_parents(self):
        self.ready()
        self.p.tune(allow_hunts=True)
        c = self.p.lay(self.a, self.b)
        for parent in (self.a, self.b):
            parent.genes = replace(parent.genes, meat=.95)
            parent.x, parent.y, parent.angle = 1, 1, 0
            parent.energy = 100
            c.x, c.y = 1.1, 1
            self.p.prey = [parent, c]
            self.p.plants = []
            self.p.sense_targets()
            self.assertFalse(parent.vision.any())
            self.p.update_interactions()
            self.assertTrue(c.alive)
        self.assertEqual(self.p.hunts, 0)

    def test_hunt_interval_controls_actual_cooldown(self):
        from tide import can_pursue
        p = Bays(Experiment(hunts=True, hunt_interval=180)).pools[0]
        a, b = p.prey[:2]
        p.prey = [a, b]
        p.step = 15
        a.age = b.age = ADULT
        a.x = a.y = b.x = b.y = 1.
        a.genes = replace(a.genes, meat=.93)
        a.energy = 90
        p.update_interactions()
        self.assertEqual(p.hunts, 1)
        self.assertEqual(a.ready, 195)
        a.gut = 0
        self.assertFalse(can_pursue(a, 194))
        self.assertTrue(can_pursue(a, 195))
        with self.assertRaises(ValueError):
            Experiment(hunt_interval=0)

    def test_equal_mate_chance_symmetry(self):
        a, b = self.a, self.b
        a.eco, b.eco = .1, .9
        a.width, b.width = .12, .2
        self.assertLess(chance(a, b, 'linked'), .01)
        self.assertEqual(chance(a, b, 'linked'), chance(b, a, 'linked'))
        self.assertEqual(chance(a, b, 'random'), 1)
        self.assertEqual(chance(a, b, 'independent'), 1)
        b.eco = .1
        a.ancestry, b.ancestry = 0., 1.
        self.assertEqual(chance(a, b, 'linked'), 1.)

    def test_donor_ownership_independent_brains(self):
        a, b = self.a, self.b
        a.ancestry, b.ancestry = 0., 1.
        initial = a.brain.connections.copy()
        for i in range(12):
            c = offspring(a, b, self.w.new_id(), 0, 0, True, self.p.settings)
            self.assertTrue(0 < c.sources < 2**len(TRAITS)-1)
            self.assertGreater(c.links_b, 0)
            self.assertEqual(c.ancestry, .5)
            self.assertEqual(c.contact_depth, 1)
            self.assertAlmostEqual(c.eco, sum(c.eco_loci)/len(c.eco_loci))
            c.brain.connections.clear()
            self.assertEqual(a.brain.connections, initial)
            self.assertEqual(b.brain.connections, initial)

    def test_align_network_at_unequal_ray_counts(self):
        a, b = self.a, self.b
        h = min(a.innovations)
        a.brain.connections = {(0, a.rays+4): 1., (a.rays, a.rays+4): 2., (h, a.rays+4): 3.}
        b.rays += 1
        b.innovations = {h: 586}
        b.brain.connections = {(0, b.rays+4): 11., (b.rays, b.rays+4): 22., (h, b.rays+4): 33.}
        with patch('reef.inheritance.random.getrandbits', return_value=1):
            net, _, _, links = cross_network(a, b, 66, 0)
        self.assertEqual(list(net.connections.values()), [1., 22., 3.])
        self.assertEqual(links, 1)

    def test_many_network_generations(self):
        a, b = self.a, self.b
        for i in range(160):
            c = offspring(a, b, self.w.new_id(), 0, 0, True, self.p.settings)
            net = c.brain
            self.assertEqual(net.input_size, c.rays+4)
            hidden = set(net.nodes) - set(range(net.input_size+net.output_size))
            self.assertEqual(set(c.innovations), hidden)
            self.assertEqual(len(set(c.innovations.values())), len(hidden))
            for src, dst in net.connections:
                self.assertIn(src, net.nodes)
                self.assertIn(dst, net.nodes)
                self.assertGreaterEqual(dst, net.input_size)
            net.compile_edges()
            self.assertTrue(all(map(math.isfinite, net.forward([0.]*net.input_size))))
            a, b = c, a

    def test_mix_early_preserves_eggs_and_ids(self):
        c = self.p.lay(self.a, self.b)
        ids = {a.id for a in self.w.animals}
        self.w.open_now()
        self.w.update()
        self.assertTrue(self.w.in_contact)
        self.assertEqual(self.w.mixes, 1)
        self.assertGreater(self.w.moved, 0)
        self.assertEqual(ids, {a.id for a in self.w.animals})
        self.assertEqual(self.p.eggs[0].child.id, c.id)
        self.assertEqual((self.p.optimum, self.q.optimum), (.5, .5))
        self.w.open_now()
        self.assertEqual(self.w.contact_at, 1)
        self.w.record_attempt(self.a, self.b, False)
        self.w.step = TRIAL_WINDOW
        self.w.update()
        self.assertFalse(self.w.attempts)

    def test_rejections_are_not_paid_or_logged_as_eggs(self):
        self.ready()
        self.a.eco, self.b.eco = .05, .95
        self.w.in_contact = True
        with patch('reef.model.random.random', return_value=.9):
            self.p.manage_population()
        self.assertEqual(self.w.attempts[0][:3], (0, 1, 0))
        self.assertEqual(self.a.energy, 160.)
        self.assertEqual(self.b.energy, 160.)
        self.assertFalse(self.p.eggs)

    def test_channel_keeps_residents_and_eggs(self):
        self.w.cfg = replace(self.w.cfg, mixing=0., common=False)
        ids = [[a.id for a in p.prey] for p in self.w.pools]
        self.w.mix()
        self.assertEqual(self.w.moved, 0)
        self.assertEqual(ids, [[a.id for a in p.prey] for p in self.w.pools])
        self.assertLess(self.p.optimum, self.q.optimum)
        self.w.cfg = replace(self.w.cfg, mixing=.1)
        for _ in range(100):
            self.w.mix()
            self.assertEqual({a.id for a in self.w.animals},set(range(1,59)))
        self.assertTrue(140 < self.w.moved < 440)

    def test_config_validation(self):
        for bad in [dict(seed=-1), dict(contact=0), dict(hunts=1), dict(mode='xx'),
                    dict(contrast=float('nan')), dict(width=0), dict(radius=True), dict(mixing=-.001), dict(mixing=1.001)]:
            with self.assertRaises(ValueError):
                Experiment(**bad)

