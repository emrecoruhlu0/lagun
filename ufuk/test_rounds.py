import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from brain import EvolvableBrain
from .world import path,load,pack,configure_rounds
from .journal import Journal,readonly,metadata,restore


class Rounds(unittest.TestCase):
    def test_long_path_and_reset(self):
        # Four edges from sensory node 0 to output 1.
        b=EvolvableBrain()
        b.input_size=b.output_size=1
        b.nodes=list(range(5))
        b.connections={(0,2):1.,(2,3):1.,(3,4):1.,(4,1):1.}
        self.assertEqual(b.forward([1.]),[0.])
        b.rounds=6
        expected=b.forward([1.])
        self.assertGreater(expected[0],.4)
        self.assertEqual(b.copy().rounds,6)
        b.compile_edges()
        self.assertEqual(b.forward([1.]),expected)
        self.assertEqual(b.forward([0.]),[0.])
        b.rounds=12
        self.assertEqual(b.forward([1.]),expected)
        self.assertEqual(EvolvableBrain().rounds,3)
        np.testing.assert_equal(b.forward_batch_gpu([b],[[1.]]),[expected])

    def test_round_world(self):
        raw=path('V',69000).read_bytes()
        r=load(raw)
        p=r.w.pools[0]
        self.assertEqual(p.rounds,3)
        self.assertEqual(pack(r),raw)
        for invalid in [None,True,3.,0,5,'6',24]:
            with self.assertRaises(ValueError):
                configure_rounds(p,invalid)
        configure_rounds(p,12)
        self.assertTrue(all(a.brain.rounds==12 for a in p.prey+[e.child for e in p.eggs]))
        with TemporaryDirectory() as d:
            log=Journal(r,directory=Path(d))
            try:
                log.advance(r,5,probe=True)
            finally:
                log.close()
            with closing(readonly(log.file)) as db:
                self.assertEqual(metadata(db)['rounds'],12)
            state=pack(r)
            replay=restore(log.file)
            self.assertEqual(state,pack(replay))
            self.assertEqual(replay.w.pools[0].rounds,12)
            self.assertEqual(load(raw).w.pools[0].rounds,3)
