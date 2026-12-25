import copy
import pickle
import shutil
import unittest
import numpy as np
from . import brain_lab as lab
from . import circuits
from .decisions import brain
from .native import STATE, accelerate

INPUTS, HIDDEN = 8, 14


def network(seed):
    rng = np.random.default_rng(seed)
    hidden = range(INPUTS + 5, INPUTS + 5 + HIDDEN)
    edges = {(int(rng.integers(INPUTS)), h): float(rng.normal(0, 2)) for h in hidden}
    for _ in range(3 * HIDDEN):
        a, b = rng.choice(hidden, 2)
        edges[int(a), int(b)] = float(rng.normal(0, .3))  # weak enough to be pruned
    for h in hidden:
        edges[h, INPUTS + int(rng.integers(5))] = float(rng.normal(0, 1))
    edges[0, INPUTS] = .4  # direct reflex
    edges[INPUTS + 1, hidden[0]] = .5  # a motor output fed back
    b = brain([INPUTS, 5, [*range(INPUTS + 5), *hidden], [(i, j, w) for (i, j), w in edges.items()]])
    b.rounds = 6
    circuits.install(b, 'regions')
    b.cell.genes[:, 4] = .02
    b.cell.rate[b.cell.rate > 0] = .02
    return b


@unittest.skipUnless(shutil.which('rustc'), 'Rust is not installed')
class Kernel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        accelerate()
        cls.kernel = circuits.KERNEL
        circuits.KERNEL = None

    def tearDown(self):
        circuits.KERNEL = None

    def same(self, a, b, note=''):
        for key in (*STATE, 'weights', 'count', 'cost', 'reward'):
            np.testing.assert_array_equal(getattr(a, key), getattr(b, key), err_msg=f'{key} {note}')

    def pair(self, b, decisions, watch=(), rng=None):
        """The same life in Python and in the kernel."""
        rng = rng or np.random.default_rng(5)
        one, two = copy.deepcopy(b), copy.deepcopy(b)
        for t in range(decisions):
            x = rng.normal(0, 1, INPUTS) * (rng.random(INPUTS) < .6)
            reward = float(rng.uniform(-1, 1))
            outs = []
            for net, kernel in ((one, None), (two, self.kernel)):
                circuits.KERNEL = kernel
                net.cell.watch = t in watch
                outs.append(net.forward(x))
                net.cell.feedback(reward)
            self.assertEqual(*outs, t)
            self.same(one.cell, two.cell, t)
        return one, two

    def test_identical_life_with_learning_and_pruning(self):
        cut = 0
        for seed in range(6):
            one, two = self.pair(network(seed), 260)
            self.assertTrue(one.cell.delta.any())
            self.assertIsNone(one.cell._bound)
            self.assertIsNotNone(two.cell._bound)
            cut += one.cell.cut.sum()
        self.assertGreater(cut, 0)

    def test_viewer_requests_and_new_arrays(self):
        # A watched decision runs in Python and replaces arrays of the cell.
        one, two = self.pair(network(1), 40, watch=(3, 4, 20))
        self.assertEqual(one.cell.ticks, two.cell.ticks)
        for net in (one, two):
            net.cell.rate = np.zeros_like(net.cell.rate)
            net.cell.rebuild()
        self.pair(two, 20)

    def test_copies_do_not_share_addresses(self):
        _, b = self.pair(network(2), 5)
        for clone in (copy.deepcopy(b), pickle.loads(pickle.dumps(b))):
            self.assertIsNone(clone.cell._bound)
            before = b.cell.voltage.copy()
            circuits.KERNEL = self.kernel
            clone.forward(np.ones(INPUTS))
            np.testing.assert_array_equal(b.cell.voltage, before)

    def test_other_models_stay_in_python(self):
        b = network(3)
        self.assertTrue(self.kernel.suits(b.cell))
        b.cell.stage = 7
        self.assertFalse(self.kernel.suits(b.cell))
        b.cell.__class__ = lab.LabCells
        self.assertFalse(self.kernel.suits(b.cell))
        c = network(3)
        c.cell.noise = .1
        with self.assertRaises(ValueError):
            c.forward(np.ones(INPUTS))

    def test_laboratory_arms_are_identical(self):
        from .test_brain_lab import animal
        for arm in lab.ARMS:
            cells, hits = [], []
            for kernel in (None, self.kernel):
                circuits.KERNEL = kernel
                s = lab.Subject(animal(memory=.3), *arm)
                hits.append(lab.session(s, lab.cues(0)[:300], lab.trials(0, 7)[:300]))
                cells.append(s.cell)
            np.testing.assert_array_equal(*hits)
            self.same(*cells, arm)


@unittest.skipUnless(shutil.which('rustc'), 'Rust is not installed')
class FastRecording(unittest.TestCase):
    def test_fast_journal_equals_the_normal_one(self):
        from contextlib import closing, redirect_stdout
        import io
        from pathlib import Path
        import tempfile
        from . import nursery_parts as parts
        from .experiment import continue_run
        from .journal import metadata, readonly
        rows, info = [], []
        with tempfile.TemporaryDirectory() as folder, redirect_stdout(io.StringIO()):
            try:
                for fast in (False, True):
                    r = parts.begin('no-refuge', 'Reference', 162011)
                    file = continue_run(r, 4, directory=Path(folder), name=f'x{int(fast)}', fast=fast)
                    with closing(readonly(file)) as db:
                        rows.append([tuple(x) for x in db.execute('select t,digest from steps')]
                                    + [tuple(x) for x in db.execute('select t,sha from anchors')])
                        info.append(metadata(db))
            finally:
                circuits.KERNEL = None
                import gc
                gc.unfreeze()
        self.assertEqual(*rows)
        self.assertEqual(len(rows[0]), 7)
        self.assertNotIn('engine', info[0])
        self.assertEqual(info[1]['engine']['kernel'], 'rust')


if __name__ == '__main__':
    unittest.main()
