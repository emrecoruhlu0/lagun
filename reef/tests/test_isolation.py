from dataclasses import replace
from itertools import combinations
from statistics import mean
import unittest

from reef.model import Bays, Experiment, chance, category, TRIAL_WINDOW
from reef.isolation import measure, assay, Monitor, PERIOD, PERSIST, checks


def specimen():
    w = Bays()
    for p in w.pools:
        for a in p.prey:
            a.age = 60
            a.eco = .10 + .8*p.side
    return w


class IsolationTests(unittest.TestCase):
    def test_separation_alone_is_inconclusive(self):
        m = Monitor()
        w = specimen()
        for i in range(0, 5000, PERIOD):
            w.step = i
            result = m.sample(measure(w))
            self.assertEqual(result['state'], 'candidate')
            self.assertIsNone(result['observed'])
            self.assertIsNone(m.first)
        w.in_contact = True
        self.assertFalse(checks(measure(w))['contact'])

    def test_measured_against_expected_and_no_kin(self):
        w = specimen()
        p = w.pools[0]
        c = p.lay(p.prey[0], p.prey[1])
        c.age = 80
        p.prey.append(c)
        for mode in ('linked', 'independent', 'random'):
            between, same = [], []
            for a, b in combinations(w.animals, 2):
                if not a.kin.isdisjoint(b.kin):
                    continue
                dest = between if category(a, b) == 1 else same
                dest.append(chance(a, b, mode))
            self.assertAlmostEqual(assay(w.animals, mode), 1-mean(between)/mean(same))

    def test_split_requires_persistence_and_can_be_lost(self):
        w = specimen()
        w.in_contact = True
        a, b = w.pools[0].prey[:2]
        x, y = w.pools[1].prey[:2]
        for i in range(21):
            w.record_attempt(a, w.pools[1].prey[i], False)
            w.record_attempt(a, b, True)
            w.record_attempt(y, x, True)
        self.assertFalse(checks(measure(w))['offspring'])
        for adult in w.animals:
            adult.contact_depth = 2
        m = Monitor()
        for t in range(0, PERSIST, PERIOD):
            w.step = t
            self.assertEqual(m.sample(measure(w))['state'], 'testing')
        w.step = PERSIST
        self.assertEqual(m.sample(measure(w))['state'], 'split')
        self.assertEqual(m.first, PERSIST)
        self.assertEqual(m.episodes, 1)
        for i in range(100):
            w.record_attempt(a, x, True)
        w.step += PERIOD
        self.assertEqual(m.sample(measure(w))['state'], 'candidate')
        self.assertFalse(m.active)
        self.assertEqual(m.first, PERSIST)
        with self.assertRaises(ValueError):
            m.sample(measure(w))

    def test_uniform_or_extinct(self):
        w = specimen()
        for a in w.animals:
            a.eco = .5
        self.assertIsNone(measure(w)['expected'])
        self.assertEqual(Monitor().sample(measure(w))['state'], 'single')
        for p in w.pools:
            p.prey.clear()
        self.assertEqual(Monitor().sample(measure(w))['state'], 'extinct')

    def test_sampling_does_not_change_random_path(self):
        def run(extra):
            w = Bays(Experiment(contact=100, seed=42))
            for _ in range(160):
                if extra:
                    measure(w)
                w.update()
            return measure(w), [(a.x, a.y, a.energy) for a in w.animals]
        self.assertEqual(run(False), run(True))

