from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout
import copy
import io
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import numpy as np
import config
from agents import Agent
from . import brain_lab as lab
from . import circuits
from .decisions import brain
from .spikes import HIGH

RAYS = 4
N = RAYS + 4
TURN = N


def animal(edges=None, steering=2., memory=0., **more):
    """Inputs 0-7, outputs 8-12, one hidden cell per side."""
    if edges is None:
        edges = [(0, 13, 3.), (3, 14, 3.), (13, TURN, .05), (14, TURN, .05), (5, 9, .2)]
    b = brain([N, 5, [*range(N + 5), 13, 14], edges])
    b.rounds = 6
    circuits.install(b, 'regions')
    return SimpleNamespace(id=7, brain=b, rays=RAYS, steering=steering, memory=memory, **more)


class Task(unittest.TestCase):
    def test_blocks_are_balanced_and_reflex_scores_half(self):
        self.assertEqual([lab.meaning(k * lab.BLOCK) for k in range(5)], [1, -1, 1, -1, 1])
        self.assertEqual(lab.meaning(lab.BLOCK - 1), 1)
        sides = lab.cues(0)
        hits = [lab.judge(s, s * lab.meaning(t))[1] for t, s in enumerate(sides)]
        self.assertEqual(lab.score(np.array(hits)), .5)
        self.assertEqual(lab.judge(0., 1), (0., .5))
        self.assertEqual(lab.judge(-.2, 1), (-1., 0.))
        self.assertEqual(lab.judge(-.2, -1), (1., 1.))

    def test_only_the_ends_of_blocks_two_to_five_count(self):
        hits = np.zeros(lab.BLOCK * lab.BLOCKS)
        hits[:lab.BLOCK] = 1.
        self.assertEqual(lab.score(hits), 0.)
        hits[2 * lab.BLOCK - lab.TAIL:2 * lab.BLOCK] = 1.
        self.assertEqual(lab.score(hits), .25)

    def test_task_can_be_solved_only_by_learning(self):
        self.assertGreaterEqual(lab.check(), lab.SOLVABLE)
        still = np.mean([lab.score(lab.session(lab.Simple(0.), lab.cues(s), lab.trials(s, 0)))
                         for s in range(lab.SEQUENCES)])
        self.assertAlmostEqual(still, .5, delta=.05)

    def test_streams_are_paired_and_distinct(self):
        np.testing.assert_array_equal(lab.trials(1, 7), lab.trials(1, 7))
        self.assertFalse(np.array_equal(lab.trials(1, 7), lab.trials(2, 7)))
        self.assertFalse(np.array_equal(lab.cues(1), lab.cues(2)))
        self.assertAlmostEqual(lab.trials(0, 1).std(), lab.NOISE, delta=.03)


class Animals(unittest.TestCase):
    def test_present_layout_turns_exactly_like_the_agent(self):
        for memory in (0., .6):
            a = animal(memory=memory, visual_trace=np.array([.2, 0., 0., .1]))
            subject = lab.Subject(a, 'mevcut', True)
            real = copy.deepcopy(a)
            real.alive, real.cruise, real.max_speed, real.energy = True, .3, 1., 100.
            real.x = real.y = real.angle = 0.
            for side in (-1, 1, 1, -1, -1, 1):
                x = np.zeros(N)
                x[0 if side < 0 else RAYS - 1] = 1.
                x[RAYS:RAYS + 2] = lab.SPEED, lab.ENERGY
                old = real.angle
                try:
                    Agent.act(real, x)
                except AttributeError:
                    pass  # The stub has no body beyond the turn.
                change = (real.angle - old + np.pi) % (2 * np.pi) - np.pi
                turn = subject.turn(side, 99.)
                self.assertAlmostEqual(turn * config.MAX_TURN_RATE * config.DT, change)
                self.assertGreater(turn * side, 0)

    def test_original_is_untouched_and_arms_repeat(self):
        a = animal()
        before = copy.deepcopy(a.brain.cell.__dict__)
        for arm in lab.ARMS:
            one, two = (lab.session(lab.Subject(a, *arm), lab.cues(0)[:300], lab.trials(0, 7)[:300])
                        for _ in range(2))
            np.testing.assert_array_equal(one, two)
        for key, value in before.items():
            np.testing.assert_array_equal(value, a.brain.cell.__dict__[key], err_msg=key)
        self.assertIs(type(a.brain.cell), circuits.CircuitCells)

    def test_zero_exploration_keeps_the_archived_trace(self):
        a = animal([(0, 13, 3.), (3, 14, 3.), (13, TURN, .5), (14, TURN, -.5), (0, TURN, .3), (13, 14, .4)])
        plain, noisy = lab.Subject(a, 'mevcut', True), lab.Subject(a, 'denemeli', True)
        for side in (-1, 1, -1, -1, 1):
            plain.turn(side, 0.)
            noisy.turn(side, 0.)
            np.testing.assert_allclose(noisy.cell.eligible, plain.cell.eligible, atol=1e-15)
            np.testing.assert_array_equal(noisy.cell.fired, plain.cell.fired)

    def test_rewarded_trial_moves_the_turn_towards_it(self):
        for noise in (.5, -.5):
            s = lab.Subject(animal(), 'denemeli', True)
            for _ in range(5):
                s.turn(-1, noise)
                s.learn(1.)
            # Edge 2 joins the left cell to the turn output.
            self.assertGreater(s.cell.delta[2] * noise, 0.)

    def test_ideal_network_learns_only_above_the_present_rate_limit(self):
        # A signed pair of cells per side can represent both meanings.
        edges = [(0, 13, 3.), (0, 14, 3.), (3, 15, 3.), (3, 16, 3.),
                 (13, TURN, .3), (14, TURN, -.3), (15, TURN, .3), (16, TURN, -.3)]

        def result(layout):
            scores = []
            for sequence in range(4):
                b = brain([N, 5, [*range(N + 5), 13, 14, 15, 16], edges])
                b.rounds = 6
                circuits.install(b, 'regions')
                b.cell.rate[:] = [0.] * 4 + [HIGH[4]] * 4
                a = SimpleNamespace(id=1, brain=b, rays=RAYS, steering=0., memory=0.)
                scores.append(lab.score(lab.session(lab.Subject(a, layout, True),
                                                    lab.cues(sequence, 5), lab.trials(sequence, 1, 5))))
            return np.mean(scores)
        self.assertLess(result('denemeli'), .56)
        self.assertGreater(result('hızlı'), .62)

    def test_fast_layout_changes_only_the_rate(self):
        a = animal([(0, 13, 3.), (3, 14, 3.), (13, TURN, .05), (14, TURN, .05), (0, TURN, .3)])
        slow, fast = lab.Subject(a, 'denemeli', True), lab.Subject(a, 'hızlı', True)
        direct = (slow.cell.src < N) & (slow.cell.dst < N + 5)
        self.assertEqual(direct.sum(), 1)
        self.assertFalse(fast.cell.rate[direct].any())
        self.assertTrue((fast.cell.rate[~direct] == lab.FAST).all())
        self.assertAlmostEqual(lab.FAST, 10 * HIGH[4])
        # Before the first reward both layouts decide alike.
        self.assertEqual(slow.turn(-1, .2), fast.turn(-1, .2))
        np.testing.assert_array_equal(slow.cell.eligible, fast.cell.eligible)
        lab.session(fast, lab.cues(0)[:100], lab.trials(0, 7)[:100])
        self.assertFalse(fast.cell.delta[direct].any())
        self.assertLessEqual(np.abs(fast.cell.delta).max(), .6)

    def test_exploring_layouts_can_share_the_closed_arm(self):
        one, two = (lab.Subject(animal(), layout, False) for layout in ('denemeli', 'hızlı'))
        np.testing.assert_array_equal(*(lab.session(s, lab.cues(0)[:300], lab.trials(0, 7)[:300])
                                        for s in (one, two)))
        for key, value in one.cell.__dict__.items():
            other = two.cell.__dict__[key]
            pairs = zip(value, other, strict=True) if isinstance(value, list) else [(value, other)]
            for x, y in pairs:
                np.testing.assert_equal(x, y, err_msg=key)

    def test_closed_arm_has_no_learning(self):
        for layout in ('mevcut', 'denemeli'):
            s = lab.Subject(animal(), layout, False)
            lab.session(s, lab.cues(0)[:100], lab.trials(0, 7)[:100])
            self.assertFalse(s.cell.delta.any())
            self.assertNotEqual(s.cell.tone[0], 0.)
            s = lab.Subject(animal(), layout, True)
            lab.session(s, lab.cues(0)[:100], lab.trials(0, 7)[:100])
            self.assertTrue(s.cell.delta.any())

    def test_expectation_removes_a_constant_reward(self):
        s = lab.Subject(animal(), 'denemeli', True)
        for _ in range(300):
            s.learn(1.)
        self.assertLess(abs(s.cell.reward), 1e-4)


class Analysis(unittest.TestCase):
    def test_shared_parents_join_families(self):
        def child(i, a, b):
            return SimpleNamespace(id=i, parent=a, second_parent=b)
        g = lab.families([child(1, 10, 11), child(2, 11, 12), child(3, 13, 14), child(4, None, None),
                          child(5, 12, 15)])
        self.assertEqual(g[0], g[1])
        self.assertEqual(g[0], g[4])
        self.assertEqual(len(set(g)), 3)

    def test_threshold_needs_both_seas(self):
        def rows(gain, fast):
            return [[[.5] * 2, [.5] * 2, [.5 + gain] * 2, [.5] * 2, [.5 + fast] * 2]] * 6
        good, weak, fast = (lab.summarize(rows(*g), list(range(6))) for g in ((.1, 0.), (.04, 0.), (0., .2)))
        self.assertAlmostEqual(good['denemeli']['mean'], .1)
        self.assertAlmostEqual(good['mevcut']['mean'], 0.)
        self.assertTrue(lab.verdict(dict(a=good, b=good)))
        self.assertFalse(lab.verdict(dict(a=good, b=weak)))
        # The diagnostic layout is read separately and cannot pass the experiment.
        self.assertAlmostEqual(fast['hızlı']['mean'], .2)
        self.assertFalse(lab.verdict(dict(a=fast, b=fast)))
        texts = [lab.conclusion(dict(a=s, b=s)) for s in (good, fast, weak)]
        self.assertEqual(len(set(texts)), 3)
        self.assertIn('katsayısı sınırlayıcı', texts[1])

    def test_whole_run_on_artificial_animals(self):
        # Threads replace processes so the workers see the artificial animals.
        herd = [animal(parent=k // 2, second_parent=None) for k in range(4)]
        for k, a in enumerate(herd):
            a.id = k
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / 'sonuc.json'
            with (patch.object(lab, 'OUT', out), patch.object(lab, 'SEQUENCES', 1),
                  patch.object(lab, 'RESAMPLES', 200), patch.object(lab, 'modified', lambda: []),
                  patch.object(lab, 'population', lambda sea: (herd, 'yapay')),
                  patch.object(lab, 'ProcessPoolExecutor', ThreadPoolExecutor),
                  patch.dict(lab.ANIMALS, {sea: herd for sea in lab.SEAS}),
                  redirect_stdout(io.StringIO()) as text):
                lab.run(1, False)
                with self.assertRaises(SystemExit):
                    lab.run(1, False)
            result = json.loads(out.read_text(encoding='utf8'))
        self.assertEqual(len(result['arms']), 5)
        self.assertEqual(np.shape(result['records']['Straits']['scores']), (4, 5, 1))
        self.assertEqual(result['summary']['Straits']['families'], 2)
        self.assertEqual(set(lab.CLOSED) - set(result['summary']['Reference']), set())
        self.assertIn(result['conclusion'], text.getvalue())

    def test_families_widen_the_interval(self):
        values = [0.] * 10 + [1.] * 10
        rng = np.random.default_rng
        single = lab.interval(values, list(range(20)), rng(1))
        family = lab.interval(values, [0] * 5 + [1] * 5 + [2] * 5 + [3] * 5, rng(1))
        self.assertGreater(family['high'] - family['low'], single['high'] - single['low'])


if __name__ == '__main__':
    unittest.main()
