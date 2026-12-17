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

    def test_fixed_input_comparison(self):
        from .decisions import probe_input,compare
        # Input 0, five outputs, a four-edge route, and a feedback connection.
        g=[1,5,list(range(9)),[(0,6,1.),(6,7,1.),(7,8,1.),(8,1,1.),(1,1,-1.)]]
        scores=probe_input(g,[1.])
        self.assertEqual(scores[3]['paths'],0)
        self.assertEqual(scores[6]['paths'],3)
        self.assertEqual(len(scores[12]['effects']),3)
        self.assertEqual(scores[3]['y'],[0.]*5)
        self.assertEqual(probe_input(g,[0.])[12]['effects'],{})
        a=np.array([[.8,1e-9,.5,.9,.8]])
        b=np.array([[-.6,-.01,.51,.5,.83]])
        pair=compare(a,b)
        self.assertEqual(pair['large'],1)
        self.assertEqual(pair['by_channel'],[1,0,0,1,0])
        self.assertEqual(pair['reversals'],[1,0])
        self.assertEqual(pair['switches'],[1,1,0])
