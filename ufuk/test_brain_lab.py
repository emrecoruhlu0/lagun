import copy
from types import SimpleNamespace
import unittest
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

        def result(rate):
            scores = []
            for sequence in range(4):
                b = brain([N, 5, [*range(N + 5), 13, 14, 15, 16], edges])
                b.rounds = 6
                circuits.install(b, 'regions')
                b.cell.rate[:] = [0.] * 4 + [rate] * 4
                a = SimpleNamespace(id=1, brain=b, rays=RAYS, steering=0., memory=0.)
                scores.append(lab.score(lab.session(lab.Subject(a, 'denemeli', True),
                                                    lab.cues(sequence, 5), lab.trials(sequence, 1, 5))))
            return np.mean(scores)
        self.assertLess(result(HIGH[4]), .56)
        self.assertGreater(result(10 * HIGH[4]), .62)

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
        def rows(gain):
            return [[[.5] * 2, [.5] * 2, [.5 + gain] * 2, [.5] * 2]] * 6
        good, weak = (lab.summarize(rows(g), list(range(6))) for g in (.1, .04))
        self.assertAlmostEqual(good['denemeli']['mean'], .1)
        self.assertAlmostEqual(good['mevcut']['mean'], 0.)
        self.assertTrue(lab.verdict(dict(a=good, b=good)))
        self.assertFalse(lab.verdict(dict(a=good, b=weak)))

    def test_families_widen_the_interval(self):
        values = [0.] * 10 + [1.] * 10
        rng = np.random.default_rng
        single = lab.interval(values, list(range(20)), rng(1))
        family = lab.interval(values, [0] * 5 + [1] * 5 + [2] * 5 + [3] * 5, rng(1))
        self.assertGreater(family['high'] - family['low'], single['high'] - single['low'])


if __name__ == '__main__':
    unittest.main()
