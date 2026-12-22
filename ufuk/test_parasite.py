import json
from types import SimpleNamespace as Item
import unittest
from unittest.mock import patch
from .balance import STAGES, install, rearrange
from .parasite import DRAIN, IMMUNE, START, arm
from .test_ecology import world


def hosts(rules=('nurseries', 'parasite')):
    p = world()
    p.width, p.height, p.dimensions, p.box = 300, 180, (300, 180), (300, 180, 120)
    p.prey = [Item(id=i, x=10. + i, y=20., z=5., energy=100.) for i in range(1, 31)]
    install(p, rules=list(rules), future=160101)
    p.small_serial, p.small_events = 1, []
    p.taken = []
    p.recycle = lambda item, e: p.taken.append(e)
    return p


class Parasites(unittest.TestCase):
    def test_spread_drain_and_clearance(self):
        p = hosts()
        self.assertEqual(len(p.parasites), START)
        p.parasites = {1: 1.}
        with patch.object(p.parasite_rng, 'random', return_value=.01):
            p.update_parasites()
        # Everyone within reach is infected, the host pays and nothing is lost.
        self.assertEqual(sorted(p.parasites), [1, 2, 3, 4, 5, 6, 7])
        self.assertAlmostEqual(p.prey[0].energy + sum(p.taken), 100.)
        self.assertAlmostEqual(p.taken[0], DRAIN)
        with patch.object(p.parasite_rng, 'random', return_value=0.):
            p.update_parasites()
        self.assertEqual(p.immune[1], p.step + IMMUNE)
        self.assertNotIn(1, p.parasites)
        # A protected neighbour is not infected again.
        p.parasites = {2: 1.}
        with patch.object(p.parasite_rng, 'random', return_value=.0045):
            p.update_parasites()
        self.assertNotIn(1, p.parasites)

    def test_dead_hosts_and_exhaustion(self):
        p = hosts()
        p.parasites = {1: 1., 2: 1.}
        p.prey = p.prey[:1]
        p.prey[0].energy = .05
        with patch.object(p.parasite_rng, 'random', return_value=.9):
            p.update_parasites()
        self.assertEqual(list(p.parasites), [1])
        self.assertEqual(p.parasite_counts['died_infected'], 1)
        self.assertAlmostEqual(p.prey[0].energy, .01)

    def test_roundtrip_and_separate_stream(self):
        p = hosts()
        for _ in range(5):
            p.update_parasites()
        state = json.loads(json.dumps(p.export_layers()['parasite']))
        q = hosts()
        arm(q, state)
        self.assertEqual((q.parasites, q.immune), (p.parasites, p.immune))
        self.assertEqual(q.parasite_rng.random(), p.parasite_rng.random())
        plain = hosts(['nurseries'])
        self.assertNotIn('parasite', plain.export_layers())
        self.assertEqual(plain.small_rng.getstate(), p.small_rng.getstate())
        self.assertEqual(plain.web_rng.getstate(), p.web_rng.getstate())


class Rearranged(unittest.TestCase):
    def test_only_saved_balanced_worlds_and_new_streams(self):
        with self.assertRaises(ValueError):
            rearrange(world(), list(STAGES), 5)
        p = install(world(), 4, future=160101)
        for rules, future in ((list(STAGES), 160101), (list(STAGES), 0), (['wings'], 5)):
            with self.assertRaises(ValueError):
                rearrange(p, rules, future)
        a = rearrange(p, list(STAGES), 5)
        self.assertEqual((a.balance, a.fork['future']), (4, 5))
        b = rearrange(install(world(), 4), list(STAGES[1:]), 5)
        self.assertEqual(a.small_rng.getstate(), b.small_rng.getstate())
        self.assertEqual(a.web_rng.getstate(), b.web_rng.getstate())
        self.assertIsNone(b.balance)
        self.assertNotIn('nurseries', b.rules)


class LateBranch(unittest.TestCase):
    def test_saving_and_exact_continuation(self):
        from .journal import ARCHIVES, restore
        from .world import load, pack
        r = restore(ARCHIVES / 'V-Bal4-Straits-182000-184000.sqlite', 184000)
        rearrange(r.w.pools[0], [*STAGES[1:], 'parasite'], 5)
        r.advance(2)
        saved = pack(r)
        r.advance(3)
        through = pack(r)
        # Worlds in one process share the global random state, so the
        # restored copy may only start after the first one has finished.
        again = load(saved)
        self.assertEqual(pack(again), saved)
        again.advance(3)
        self.assertEqual(pack(again), through)


if __name__ == '__main__':
    unittest.main()
