import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from reef.checkpoint import encode_world, decode_world
from reef.branches import compare, fingerprint
from reef.isolation import Monitor, measure
from reef.model import Bays, Experiment


class ResumeTests(unittest.TestCase):
    def test_checkpoint_is_exact(self):
        w = Bays(Experiment(contact=140), archive=True)
        m = Monitor()
        history = [m.sample(measure(w))]
        for _ in range(200):
            w.update()
        history.append(m.sample(measure(w)))
        p = w.pools[1]
        p.lay(*p.prey[:2])
        before = fingerprint(w)
        saved = encode_world(w, m, history)
        for _ in range(160):
            w.update()
        v, tracker, rows = decode_world(saved)
        self.assertEqual(before, fingerprint(v))
        self.assertEqual(tracker, m)
        self.assertEqual(rows, history)
        for _ in range(160):
            v.update()
        self.assertEqual(measure(w), measure(v))
        self.assertEqual(v.archive, w.archive)
        self.assertEqual(fingerprint(v), fingerprint(w))
        self.assertEqual(w.totals, v.totals)

    def test_extinction_between_observations(self):
        from reef.branches import advance
        import time
        with TemporaryDirectory() as folder:
            w = Bays()
            for a in w.animals:
                a.max_age = 1
            m = Monitor()
            series = [m.sample(measure(w))]
            advance(w, m, series, 300, Path(folder)/'test.progress', 'testing', time.monotonic(), None)
            self.assertEqual(series[-1]['step'], 1)
            self.assertEqual(series[-1]['pop'], [0, 0])
            self.assertEqual(series[-1]['state'], 'extinct')

    def test_fork_and_reproduce(self):
        with TemporaryDirectory() as folder:
            p = Path(folder)
            cfg = Experiment(contact=100)
            compare((cfg, ['linked', 'random'], 200, p, None))
            trials = [json.loads(f.read_text(encoding='utf8')) for f in sorted(p.glob('*.json'))]
            self.assertEqual(len(trials), 2)
            self.assertEqual(trials[0]['fork'], trials[1]['fork'])
            self.assertEqual(trials[0]['series'][:2], trials[1]['series'][:2])
            self.assertEqual(trials[1]['config']['mode'], 'random')
            w = Bays(cfg, archive=True)
            for _ in range(200):
                w.update()
            for k, v in measure(w).items():
                self.assertEqual(trials[0]['series'][-1][k], v)

