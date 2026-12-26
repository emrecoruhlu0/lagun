import json
from types import SimpleNamespace as Item
import unittest
from unittest.mock import patch
import numpy as np
from . import brain_lab as lab, brain_path as path, circuits, series
from .balance import CURVES, PARTS, QUOTAS, SPACE, STAGES, valid
from .filterer import START, arm
from . import long_run, other_starts, palate, toxin
from .toxin import HARM, carrier
from .nursery_parts import SEAS, STREAMS
from .test_ecology import world
from .test_nursery_parts import sea
from .web2 import Small


class Quotas(unittest.TestCase):
    def odds(self, p, kind, count):
        """The largest draw that still lets a kind divide, or None without a draw."""
        b = Item(kind=kind, x=0., y=0., z=0.)
        p.shelter = lambda b: 0.
        asked = []
        low, high = 0., 1.
        for _ in range(40):
            middle = (low + high) / 2
            with patch.object(p.small_rng, 'random', side_effect=lambda: asked.append(1) or middle):
                if p.has_space(b, [count] * 4):
                    low = middle
                else:
                    high = middle
        return high if asked else None

    def test_rule_lists(self):
        for name, design in series.SERIES.items():
            for key, (_, _, rules) in design['arms'].items():
                self.assertTrue(valid(rules), (name, key))
        base = [r for r in STAGES if r != 'nurseries']
        self.assertFalse(valid([*STAGES, 'quota_soft4']))
        self.assertFalse(valid([*base, 'quota', 'quota_soft4']))
        self.assertFalse(valid([*base, 'quota_soft4', 'quota_soft2']))

    def test_same_odds_at_the_usual_density(self):
        means = (412.5, 137.8, 94.3, 157.0)
        full = sea(STAGES)
        for arm_name in ('soft4', 'soft2'):
            p = sea(series.rules('kota', arm_name))
            self.assertEqual(p.nursery, {'early_split', 'refuge'})
            for k, n in enumerate(means):
                a, b = self.odds(full, k, n), self.odds(p, k, n)
                self.assertAlmostEqual(a / b, 1., delta=.04)
                # Gentler on both sides.
                self.assertGreater(self.odds(p, k, 1.5 * n), self.odds(full, k, 1.5 * n))
                self.assertLess(self.odds(p, k, .6 * n), self.odds(full, k, .6 * n))

    def test_quota_for_some_kinds_only(self):
        for name, kinds in (('minnow', {1}), ('rest', {0, 2, 3}), ('apex', set())):
            # The predator needs a real map and has no part in the quota.
            p = sea([r for r in series.rules('kota', name) if r != 'apex'])
            found = {k for k in range(4) if self.odds(p, k, 300) is not None}
            self.assertEqual(found, kinds)
        full, p = sea(STAGES), sea(series.rules('kota', 'minnow'))
        self.assertEqual(self.odds(full, 1, 120), self.odds(p, 1, 120))
        self.assertEqual(set(CURVES), {'quota', *QUOTAS})
        self.assertEqual(CURVES['quota'][:2], (10, SPACE))
        self.assertIn('quota', PARTS)


def pond():
    from .balance import install
    p = world()
    p.width, p.height, p.dimensions, p.box = 300, 180, (300, 180), (300, 180, 120)
    p.floor = lambda x, y: 20.
    p.bound = lambda a, z: min(19., max(1., z))
    install(p, rules=[*STAGES, 'filterer'], future=160101)
    p.small_serial, p.small_events, p.lost = 1, [], []
    p.shelter = lambda b: 0.
    p.recycle = lambda item, e: p.lost.append(e)
    p.plants = []
    return p


class Filterers(unittest.TestCase):
    def test_takes_both_foods_and_loses_nothing(self):
        p = pond()
        self.assertEqual(len(p.filterers), START)
        a = p.filterers[0]
        p.filterers = [a]
        a.x, a.y, a.z, a.angle, a.energy = 50., 50., 5., 0., 60.
        p.plants = [Item(kind=k, x=50.4, y=50., z=5., alive=True) for k in (0, 1)]
        p.micro = [Small(-1, k, 50.4, 50., 5., 0., 20., 0., .5) for k in (0, 1)]
        with patch.object(p.filter_rng, 'random', return_value=0.), patch.object(p.filter_rng, 'uniform', return_value=0.):
            p.update_filterers()
        # Algae and minnows are left alone.
        self.assertEqual([b.kind for b in p.plants], [1])
        self.assertEqual([b.kind for b in p.micro], [1])
        spent = .16 + .10 * a.gape ** 2
        self.assertAlmostEqual(a.energy + sum(p.lost), 60. - spent + 36. + 20.)
        self.assertEqual((p.filter_counts['phyto'], p.filter_counts['zoo']), (1, 1))

    def test_hunger_and_division(self):
        p = pond()
        a, b = p.filterers[:2]
        p.filterers, p.micro = [a, b], []
        a.energy, b.energy, b.age = .1, 180., 500
        p.update_filterers()
        self.assertNotIn(a, p.filterers)
        self.assertEqual(len(p.filterers), 2)
        self.assertAlmostEqual(p.filterers[0].energy, p.filterers[1].energy)

    def test_roundtrip_and_separate_stream(self):
        p = pond()
        for _ in range(5):
            p.update_filterers()
        state = json.loads(json.dumps(p.export_layers()['filterer']))
        q = pond()
        arm(q, state)
        self.assertEqual(q.filterers, p.filterers)
        self.assertEqual(q.filter_rng.random(), p.filter_rng.random())
        plain = sea(STAGES)
        self.assertNotIn('filterer', plain.export_layers())

    def test_saved_world_continues_exactly(self):
        from .balance import install
        from .journal import ARCHIVES, restore
        from .world import load, pack
        r = restore(ARCHIVES / 'V-Web3-Straits-155000-160000.sqlite', 160000)
        install(r.w.pools[0], rules=[*STAGES, 'filterer'], future=162999)
        r.advance(2)
        saved = pack(r)
        r.advance(3)
        through = pack(r)
        again = load(saved)
        self.assertEqual(pack(again), saved)
        again.advance(3)
        self.assertEqual(pack(again), through)


def rows(arms, **changes):
    """changes: arm -> dict(factor, gone, blocked)"""
    out = []
    for arm_name in ('full', *arms):
        c = changes.get(arm_name, {})
        for s in SEAS:
            for i, v in enumerate(STREAMS):
                f = c.get('factor', 1.) * (1 + .001 * (i + 1)) if arm_name != 'full' else 1.
                part = {k: 100. * f for k in series.GROUPS}
                out.append(dict(arm=arm_name, sea=s, stream=v, origin=f'{s}{v}', whole=part, late=part, swing=part,
                                gone=c.get('gone', []), blocked=c.get('blocked', 0)))
    return out


class Reading(unittest.TestCase):
    def read(self, **changes):
        return series.analyse('kota', rows(series.SERIES['kota']['arms'], **changes))

    def test_design(self):
        self.assertEqual([len(series.runs(k)) for k in series.SERIES], [70, 14, 14, 28, 42])
        self.assertEqual(series.run_name('parazit', 'parasite', 'Straits', 162011),
                         'V-Para-Straits-162011-160000-162000')

    def test_conclusions(self):
        gone = dict(factor=.2, gone=['zoo'])
        text = self.read(rest=gone, apex=gone)['conclusion']
        self.assertIn('keskin sınır gerekli değil', text)
        self.assertIn('küçük yüzücünün kotası koruyor', text)
        self.assertIn('yerini tutmadı', text)
        text = self.read(soft2=dict(gone=['scavenger']), minnow=gone, rest=gone)['conclusion']
        self.assertIn('Üs 4 yetiyor', text)
        self.assertIn('hiçbir kota parçası', text)
        self.assertIn('kotanın yerini tuttu', text)
        text = self.read(soft2=gone, soft4=dict(blocked=5), minnow=gone)['conclusion']
        self.assertIn('bütünüyle taşımadı', text)
        self.assertIn('öteki grupların', text)

    def test_different_starts_are_refused(self):
        data = rows(series.SERIES['suzucu']['arms'])
        data[0]['origin'] = 'başka'
        with self.assertRaises(ValueError):
            series.analyse('suzucu', data)

    def test_archived_arm_is_measured_and_starts_like_the_full_one(self):
        a = series.measure(('kota', 'full', 'Straits', STREAMS[0]))
        self.assertEqual((a['gone'], a['blocked'], a['extra']), ([], 0, {}))
        self.assertGreater(a['whole']['zoo'], 300)
        self.assertGreater(a['swing']['zoo'], 0)


class Toxin(unittest.TestCase):
    def pond(self, *extra):
        from .balance import install
        p = world()
        p.prey = [Item(id=1, energy=100.), Item(id=2, energy=100.)]
        install(p, rules=[*STAGES, *extra], future=160101)
        p.lost, p.links, p.eaten, p.fallback = [], [], [], {}
        p.small_serial, p.small_events = 1, []
        p.recycle = lambda item, e: p.lost.append(e)
        return p

    def eat(self, p, a, k, gain=10.):
        with patch('ufuk.defense.Contest.receive', lambda self, a, k, *rest: self.links.append([a.id, k, 0, gain])):
            p.receive(a, k, 20., None, 'graze')

    def test_carrier_changes_and_harms(self):
        self.assertEqual([carrier(t) for t in (0, 399, 400, 800, 1200)], [0, 0, 1, 2, 0])
        p = self.pond('toxin')
        a, k = p.prey[0], carrier(p.step)
        self.eat(p, a, (k + 1) % 3)
        self.eat(p, a, 5)
        self.assertEqual(a.energy, 100.)
        self.eat(p, a, k)
        self.assertAlmostEqual(a.energy, 100. - HARM * 10.)
        self.assertAlmostEqual(sum(p.lost), HARM * 10.)
        self.assertEqual(p.aversions, {})
        a.energy = 1.
        self.eat(p, a, k)
        self.assertAlmostEqual(a.energy, .01)

    def test_learning_belongs_to_one_life_and_fades(self):
        p = self.pond('toxin', 'taste')
        a, b = p.prey
        k = carrier(p.step)
        self.eat(p, a, k)
        self.assertTrue(p.averted(a, k) and not p.averted(a, (k + 1) % 3) and not p.averted(b, k))
        p.plants = [Item(kind=j) for j in (0, 1, 2, k)]
        with patch('ufuk.defense.Contest.graze', lambda self, a, ids: self.eaten.append((a.id, list(ids)))):
            p.graze(a, range(4))
            p.graze(b, range(4))
        self.assertEqual(p.eaten, [(1, [j for j in range(3) if j != k]), (2, [0, 1, 2, 3])])
        self.assertTrue(p.ignored(a, p.plants[3]))
        steps = 0
        while p.averted(a, k):
            p.fade_aversions()
            steps += 1
        self.assertEqual(steps, 61)
        p.prey = [b]
        p.fade_aversions()
        self.assertEqual(p.aversions, {})

    def test_rules_state_and_streams(self):
        self.assertFalse(valid([*STAGES, 'taste']))
        plain, p, q = self.pond(), self.pond('toxin'), self.pond('toxin', 'taste')
        for name in ('small_rng', 'web_rng'):
            self.assertEqual(len({getattr(w, name).getstate() for w in (plain, p, q)}), 1)
        self.assertNotIn('toxin', plain.export_layers())
        self.eat(q, q.prey[0], carrier(q.step))
        state = json.loads(json.dumps(q.export_layers()['toxin']))
        r = self.pond('toxin', 'taste')
        toxin.arm(r, state)
        self.assertEqual((r.aversions, r.toxin_counts), (q.aversions, q.toxin_counts))
        with self.assertRaises(ValueError):
            toxin.arm(p, state)

    def test_saved_world_continues_exactly(self):
        from .balance import install
        from .journal import ARCHIVES, restore
        from .world import load, pack
        r = restore(ARCHIVES / 'V-Web3-Straits-155000-160000.sqlite', 160000)
        p = install(r.w.pools[0], rules=[*STAGES, 'toxin', 'taste'], future=162999)
        r.advance(6)
        self.assertTrue(p.aversions)
        saved = pack(r)
        r.advance(3)
        through = pack(r)
        again = load(saved)
        self.assertEqual(pack(again), saved)
        again.advance(3)
        self.assertEqual(pack(again), through)

    def test_learning_is_compared_with_the_same_toxin(self):
        data = rows(series.SERIES['zehir']['arms'], toxin=dict(factor=.5), taste=dict(factor=.6))
        result = series.analyse('zehir', data)
        found = {r['arm']: r for r in result['results']}
        self.assertEqual((found['toxin']['base'], found['taste']['base']), ('full', 'toxin'))
        self.assertGreater(found['taste']['centre'], .1)
        self.assertIn('Zehir ana canlı sayısını azalttı', result['conclusion'])
        self.assertIn('öğrenme ana canlı sayısını artırdı', result['conclusion'])


class Learner(unittest.TestCase):
    def meals(self, rate, toxic, n=12, x=None):
        reader, x = palate.Reader(), x or palate.Palate(rate)
        for t in range(n * palate.LINGER):
            if t % palate.LINGER == 0:
                k = t // palate.LINGER % 3
                x.swallow(k, -.6 if k == toxic else 1.)
            x.step(6, reader, False)
        return x

    def test_only_learning_makes_a_choice(self):
        self.assertEqual(self.meals(0., 1).answers, [0., 0., 0.])
        for rate in palate.RATES.values():
            x = self.meals(rate, 1)
            self.assertLess(x.answers[1], -.1)
            self.assertGreater(min(x.answers[0], x.answers[2]), .1)
        # The meaning can change within one life.
        x = self.meals(.25, 2, 36, self.meals(.25, 1))
        self.assertLess(x.answers[2], -.1)
        self.assertGreater(x.answers[1], .1)

    def test_python_and_kernel_agree_and_state_returns(self):
        from . import circuits, native
        saved = circuits.KERNEL
        try:
            circuits.KERNEL = None
            slow = self.meals(.25, 1)
            native.accelerate()
            fast = self.meals(.25, 1)
        finally:
            circuits.KERNEL = saved
        self.assertEqual(slow.export(), fast.export())
        fast.swallow(0, 1.)
        again = palate.Palate(.25)
        again.restore(json.loads(json.dumps(fast.export())))
        reader = palate.Reader()
        for x in (fast, again):
            for t in range(30):
                x.step(6, reader, t == 25)
        self.assertEqual(fast.export(), again.export())

    def test_rules(self):
        for extra, good in ((['path'], False), (['toxin', 'path'], True), (['toxin', 'learn'], False),
                            (['toxin', 'taste', 'path'], False), (['toxin', 'path', 'learn'], True),
                            (['toxin', 'path', 'learn', 'learn_slow'], False)):
            self.assertEqual(valid([*STAGES, *extra]), good, extra)

    def test_saved_world_continues_exactly(self):
        from .balance import install
        from .journal import ARCHIVES, restore
        from .world import load, pack
        r = restore(ARCHIVES / 'V-Web3-Straits-155000-160000.sqlite', 160000)
        p = install(r.w.pools[0], rules=[*STAGES, 'toxin', 'path', 'learn'], future=162999)
        r.advance(6)
        self.assertTrue(p.palates and any(any(x.answers) for x in p.palates.values()))
        saved = pack(r)
        r.advance(3)
        through = pack(r)
        again = load(saved)
        self.assertEqual(pack(again), saved)
        again.advance(3)
        self.assertEqual(pack(again), through)

    def test_comparison(self):
        self.assertEqual(series.run_name('beyin', 'taste', 'Straits', 162011), series.run_name('zehir', 'taste', 'Straits', 162011))
        self.assertEqual(series.rules('beyin', 'toxin'), series.rules('zehir', 'toxin'))
        data = rows(['toxin', 'taste', *series.SERIES['beyin']['arms']], learn=dict(factor=1.4))
        result = series.analyse('beyin', data)
        found = {r['arm']: r for r in result['results']}
        self.assertEqual([found[k]['base'] for k in ('path', 'learn', 'learn_slow')], ['toxin', 'path', 'path'])
        self.assertIn('Devrede öğrenme ana canlı sayısını artırdı', result['conclusion'])
        self.assertIn('hızı değiştirmedi', result['conclusion'])


class Long(unittest.TestCase):
    def test_design_and_reading(self):
        self.assertEqual(len(set(long_run.runs())), 12)
        for job in long_run.runs():
            self.assertTrue((long_run.ARCHIVES / (long_run.parent(*job) + '.sqlite')).is_file(), job)
        def data(**gone):
            part = {k: 10. for k in series.GROUPS}
            return [dict(arm=a, sea=s, stream=v, mean=part, swing=part, gone=gone.get(a, []), blocked=0)
                    for a, s, v in long_run.runs()]
        self.assertTrue(long_run.analyse(data())['held'])
        self.assertIn('taşımadı', long_run.analyse(data(soft2=['zoo']))['conclusion'])
        self.assertIn('Eski kotayla da 6', long_run.analyse(data(full=['zoo']))['conclusion'])


class Starts(unittest.TestCase):
    def test_design_and_reading(self):
        self.assertEqual(len({other_starts.run_name(*j) for j in other_starts.runs()}), 30)
        for _, s, t in other_starts.runs():
            self.assertTrue((other_starts.ARCHIVES / (other_starts.parent(s, t) + '.sqlite')).is_file())
        def data(gone=(), **factor):
            out = []
            for i, (arm_name, s, t) in enumerate(other_starts.runs()):
                part = {k: 10. * factor.get(arm_name, 1.) * (1 + .001 * i) for k in series.GROUPS}
                out.append(dict(arm=arm_name, sea=s, start=t, origin=f'{s}{t}', whole=part, late=part, blocked=0,
                                gone=['zoo'] if arm_name in gone else []))
            return out
        result = other_starts.analyse(data(['rest'], rest=.2, soft2=1.2))
        self.assertTrue(result['held'] and all(r['clear'] for r in result['results']))
        self.assertIn('burada da çöktü', result['conclusion'])
        result = other_starts.analyse(data(['soft2']))
        self.assertIn('taşımadı', result['conclusion'])
        self.assertIn('çökmedi', result['conclusion'])

    def test_arms_differ_only_in_the_rule(self):
        from .journal import restore
        start = 168000
        worlds = []
        for arm_name in other_starts.ARMS:
            r = restore(other_starts.ARCHIVES / (other_starts.parent('Straits', start) + '.sqlite'), start)
            p = other_starts.rearrange(r.w.pools[0], series.rules('kota', arm_name), other_starts.STARTS[start])
            worlds.append((p.small_rng.getstate(), p.web_rng.getstate(), len(p.prey), p.fork['future']))
            self.assertEqual(p.curve, CURVES[dict(full='quota', soft2='quota_soft2', rest='quota_rest')[arm_name]])
        self.assertEqual(worlds[0], worlds[1])
        self.assertEqual(worlds[0], worlds[2])


class Path(unittest.TestCase):
    def tearDown(self):
        circuits.KERNEL = None

    def test_graft_keeps_the_old_network(self):
        from .test_brain_lab import animal
        a = animal(memory=.3)
        before = a.brain.cell.delta.copy()
        b = path.graft(a, True)
        c, d = a.brain.cell, b.cell
        self.assertEqual(len(d.ids), len(c.ids) + 4)
        np.testing.assert_array_equal(d.weights[:len(c.weights)], c.weights)
        np.testing.assert_array_equal(d.rate[:len(c.rate)], c.rate)
        new = np.arange(len(c.base), len(d.base))
        into = new[d.dst[new] == d.n]
        self.assertEqual(sorted(d.weights[into]), [-.3, -.3, .3, .3])
        self.assertTrue((d.rate[into] == path.SLOW).all())
        only = path.graft(a, False).cell
        old = np.flatnonzero(only.dst[:len(c.base)] == only.n)
        self.assertTrue(len(old) and not (only.weights + only.delta)[old].any() and not only.rate[old].any())
        np.testing.assert_array_equal(a.brain.cell.delta, before)

    def test_closed_arm_does_not_learn_and_seeds_are_shared(self):
        from .test_brain_lab import animal
        s = path.subject(animal(), True, 0.)
        lab.session(s, lab.cues(0)[:50], lab.trials(0, 1)[:50])
        self.assertFalse(s.cell.delta[-12:].any())

    def test_kernel_and_python_agree(self):
        import shutil
        if not shutil.which('rustc'):
            self.skipTest('Rust is not installed')
        from .native import accelerate
        from .test_brain_lab import animal
        for _, keep, rate in path.ARMS:
            found = []
            for fast in (False, True):
                circuits.KERNEL = None
                if fast:
                    accelerate()
                s = path.subject(animal(memory=.3), keep, rate)
                found.append((lab.session(s, lab.cues(0)[:250], lab.trials(0, 7)[:250]), s.cell.delta.copy()))
            np.testing.assert_array_equal(found[0][0], found[1][0])
            np.testing.assert_array_equal(found[0][1], found[1][1])

    def test_reading(self):
        def summary(*good):
            return {s: {k: dict(mean=.2 if k in good else 0., low=.1 if k in good else -.1) for k in path.LAYOUTS}
                    for s in SEAS}
        self.assertIn('Eksik olan yapıydı', path.conclusion(summary(path.MAIN)))
        self.assertIn('Bugünkü öğrenme hızı yetmiyor', path.conclusion(summary(path.MAIN)))
        self.assertIn('eski bağlar kapatılınca', path.conclusion(summary('yalnız yol, hızlı', 'yalnız yol, bugünkü hız')))
        self.assertIn('sağlamadı', path.conclusion(summary('yol, bugünkü hız')))


if __name__ == '__main__':
    unittest.main()
