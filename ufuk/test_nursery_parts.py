from contextlib import redirect_stdout
import gzip
import io
import json
import math
from pathlib import Path
import tempfile
from types import SimpleNamespace as Item
import unittest
from unittest.mock import patch
from scipy.stats import wilcoxon
from . import nursery_parts as lab
from .balance import PARTS, RULES, STAGES, install, rearrange, valid, without_parts
from .test_ecology import world
from .web2 import Small

OTHERS = [r for r in STAGES if r != 'nurseries']


def sea(rules):
    p = install(world(), rules=list(rules), future=162011)
    p.small_serial, p.small_events = 1, []
    p.shelter = lambda b: .6
    return p


class Pieces(unittest.TestCase):
    def test_rule_lists_have_one_spelling(self):
        self.assertEqual(RULES[:6], (*STAGES, 'apex', 'parasite'))
        self.assertEqual(lab.rules('no-quota'), [*OTHERS, 'early_split', 'refuge'])
        self.assertEqual(lab.rules('no-early_split'), [*OTHERS, 'quota', 'refuge'])
        self.assertEqual(lab.rules('no-refuge'), [*OTHERS, 'quota', 'early_split'])
        self.assertEqual(without_parts(list(STAGES), PARTS), OTHERS)
        for arm in lab.TITLES:
            self.assertTrue(valid(lab.rules(arm)))
        self.assertFalse(valid([*STAGES, 'quota']))
        self.assertFalse(valid([*OTHERS, *PARTS]))
        for bad in ((OTHERS, ['quota']), (list(STAGES), []), (list(STAGES), ['apex'])):
            with self.assertRaises(ValueError):
                without_parts(*bad)

    def behaviour(self, p):
        """Which pieces act, seen from outside."""
        b = p.micro[0]
        b.kind, b.age, b.energy = 0, 6, 19.
        minnow = Item(id=-9, kind=1, x=.3, y=10., z=1., sense=1., swim=.3, angle=0.)
        found = set()
        if p.can_split(b):
            found.add('early_split')
        with patch.object(p.small_rng, 'random', return_value=.999):
            if not p.has_space(b, [700] * 4):
                found.add('quota')
        with patch('ufuk.defense.Contest.small_food_visible', return_value=True), \
                patch('ufuk.defense.Contest.feed_small') as fed, \
                patch.object(p.small_rng, 'random', return_value=0.):
            hidden = not p.small_food_visible(minnow, b)
            p.feed_small(minnow, b)
            self.assertEqual(hidden, not fed.called)
        if hidden:
            found.add('refuge')
        return found

    def test_each_arm_lacks_exactly_its_piece(self):
        self.assertEqual(self.behaviour(sea(STAGES)), set(PARTS))
        self.assertEqual(self.behaviour(sea(OTHERS)), set())
        for arm, (_, gone) in lab.NEW.items():
            self.assertEqual(self.behaviour(sea(lab.rules(arm))), set(PARTS) - {gone}, arm)

    def test_a_closed_piece_draws_nothing(self):
        minnow = Item(id=-9, kind=1, x=.3, y=10., z=1., sense=1., swim=.3, angle=0.)
        for arm, piece in (('no-quota', 'quota'), ('no-refuge', 'refuge')):
            p = sea(lab.rules(arm))
            b = p.micro[0]
            before = p.small_rng.getstate()
            if piece == 'quota':
                self.assertTrue(p.has_space(b, [700] * 4))
            else:
                with patch('ufuk.defense.Contest.small_food_visible', return_value=True), \
                        patch('ufuk.defense.Contest.feed_small'):
                    self.assertTrue(p.small_food_visible(minnow, b))
                    p.feed_small(minnow, b)
            self.assertEqual(p.small_rng.getstate(), before, arm)
            self.assertFalse([k for k in p.small_counts if k.startswith(('crowding', 'refuge', 'dodge'))])

    def test_arms_start_with_the_same_streams(self):
        worlds = [sea(lab.rules(arm)) for arm in lab.TITLES]
        for stream in ('small_rng', 'web_rng'):
            self.assertEqual(len({getattr(p, stream).getstate() for p in worlds}), 1)

    def test_pieces_survive_a_new_branch(self):
        p = sea(STAGES)
        rearrange(p, lab.rules('no-refuge'), 163003)
        self.assertEqual(p.nursery, {'quota', 'early_split'})
        rearrange(p, list(STAGES), 163019)
        self.assertEqual(p.nursery, set(PARTS))


def rows(zoo, gone=0, blocked=0):
    """zoo: arm -> ratio to the full arm. Streams differ a little."""
    out = []
    for arm in lab.TITLES:
        for s in lab.SEAS:
            for i, v in enumerate(lab.STREAMS):
                n = 400. * (zoo.get(arm, 1.) * (1 + .002 * (i + 1) + .001 * (s == 'Straits')) if arm != lab.FULL else 1.)
                part = dict(main=200., plants=3000., zoo=n, minnow=100., scavenger=80., decomposer=150.)
                out.append(dict(arm=arm, sea=s, stream=v, name=lab.run_name(arm, s, v), origin=f'{s}{v}',
                                whole=part, late=part, gone=arm in (gone or ()) and i < 4, blocked=blocked, highest=900))
    return out


class Analysis(unittest.TestCase):
    def test_design_has_42_new_runs(self):
        jobs = lab.runs()
        self.assertEqual((len(jobs), len({lab.run_name(*j) for j in jobs})), (42, 42))
        self.assertEqual(len({(s, v) for _, s, v in jobs[:3]}), 1)
        for arm in (lab.FULL, lab.NONE):
            for s in lab.SEAS:
                for v in lab.STREAMS:
                    self.assertTrue((lab.ARCHIVES / (lab.run_name(arm, s, v) + '.sqlite')).is_file())

    def test_interval_agrees_with_the_test(self):
        self.assertEqual(sum(lab.ranks(14)), 2 ** 14)
        for shift in (-.05, -.02, 0., .01, .02, .03, .05, .08):
            d = [shift + .013 * ((k * 5) % 14 - 6.5) / 2 + .0001 * k for k in range(14)]
            centre, low, high = lab.interval(d, lab.LIMIT)
            self.assertTrue(low <= centre <= high)
            p = wilcoxon(d, method='exact').pvalue
            self.assertEqual(p <= lab.LIMIT, low > 0 or high < 0, (shift, p, low, high))
        with self.assertRaises(ValueError):
            lab.interval([1., 2.], lab.LIMIT)

    def test_reading_of_results(self):
        result = lab.analyse(rows({'no-quota': 1.2, 'no-refuge': .9}))
        found = {r['arm']: r for r in result['results']}
        self.assertEqual(set(found), {*lab.NEW, lab.NONE})
        self.assertAlmostEqual(math.exp(found['no-quota']['centre']), 1.2, delta=.03)
        self.assertTrue(found['no-quota']['clear'])
        self.assertIn('ayakta kaldı', result['conclusion'])
        texts = [lab.analyse(rows({}, gone))['conclusion'] for gone in
                 (('no-quota',), ('no-quota', 'no-refuge'), ('no-refuge',))]
        self.assertIn('Dengeyi kota taşıyor', texts[0])
        self.assertIn('yalnız o değil', texts[1])
        self.assertIn('Çöken: Sığınaksız', texts[2])
        with redirect_stdout(io.StringIO()) as text:
            lab.show(lab.analyse(rows({}, blocked=3)))
        self.assertIn('ortak sınıra', text.getvalue())

    def test_different_starts_are_refused(self):
        data = rows({})
        data[0]['origin'] = 'başka'
        with self.assertRaises(ValueError):
            lab.analyse(data)

    def test_archived_run_is_measured(self):
        job = (lab.NONE, 'Straits', lab.STREAMS[0])
        r = lab.measure(job)
        self.assertTrue(r['gone'])
        self.assertGreater(r['whole']['zoo'], r['late']['zoo'])


class Guards(unittest.TestCase):
    def test_run_needs_committed_and_proven_code(self):
        with patch.object(lab, 'parallel') as started:
            with patch.object(lab, 'modified', lambda: [' M x.py']), self.assertRaises(SystemExit):
                lab.run(1)
            with patch.object(lab, 'modified', lambda: []), patch.object(lab, 'proven', lambda fast: False), \
                    self.assertRaises(SystemExit):
                lab.run(1)
            started.assert_not_called()

    def test_run_resumes_and_never_overwrites(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            with patch.object(lab, 'LOCAL', Path(a)), patch.object(lab, 'ARCHIVES', Path(b)), \
                    patch.object(lab, 'modified', lambda: []), patch.object(lab, 'proven', lambda fast: True), \
                    patch.object(lab, 'parallel') as started:
                first, second = lab.runs()[:2]
                (Path(b) / (lab.run_name(*first) + '.sqlite')).touch()
                lab.run(1)
                tasks = started.call_args[0][0]
                self.assertEqual(len(tasks), 41)
                self.assertNotIn(first, [t[1] for t in tasks])
                started.reset_mock()
                (Path(a) / (lab.run_name(*second) + '.sqlite')).touch()
                with self.assertRaises(SystemExit):
                    lab.run(1)
                with self.assertRaises(SystemExit):
                    lab.report(1)
                started.assert_not_called()


class Worlds(unittest.TestCase):
    def test_new_arm_differs_only_in_its_rules_and_is_restorable(self):
        from .journal import encode, observation
        from .world import load, pack
        full = lab.begin(lab.FULL, 'Straits', lab.STREAMS[0])
        arm = lab.begin('no-quota', 'Straits', lab.STREAMS[0])
        a, b = (json.loads(gzip.decompress(pack(r))) for r in (full, arm))
        self.assertEqual(b['fork'].pop('balance')['rules'], lab.rules('no-quota'))
        a['fork'].pop('balance')
        self.assertEqual(encode(a), encode(b))
        # Continue in memory, save, load and compare. Nothing is recorded.
        # Loading restores the global random state, so the copy is loaded last.
        arm.advance(2)
        raw = pack(arm)
        arm.advance(3)
        expected = observation(arm, None)[1][-1]
        copy = load(raw)
        self.assertEqual(copy.w.pools[0].nursery, {'early_split', 'refuge'})
        copy.advance(3)
        self.assertEqual(observation(copy, None)[1][-1], expected)


if __name__ == '__main__':
    unittest.main()
