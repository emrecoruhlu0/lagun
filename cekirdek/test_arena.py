import unittest
import numpy as np
from arena import Arena, SPEC, match, initial

class ArenaTests(unittest.TestCase):
    def test_geometry(self):
        w=Arena(SPEC,42)
        p,a=w.predators[0],w.prey[0]
        w.predators,w.prey,w.plants=[p],[a],[]
        p.x,p.y,p.angle=59,10,0
        a.x,a.y,a.angle=2,10,np.pi
        w.cache_frame_data()
        self.assertAlmostEqual(p.vision[1],1-3/p.sight)
        self.assertAlmostEqual(a.vision[2],-(1-3/a.sight))
        a.x=52
        w.cache_frame_data()
        self.assertFalse(p.vision.any())

    def test_visual_trace(self):
        a=initial()[0][0]
        a.memory=.6
        x=np.zeros(a.brain.input_size)
        x[0]=1
        a.act(x)
        a.act(x*0)
        self.assertAlmostEqual(a.visual_trace[0],.6)
        c=a.reproduce(100)
        self.assertFalse(hasattr(c,'visual_trace'))
        self.assertTrue(0<=c.memory<=.95)

    def test_repeat(self):
        g=initial()
        scores,metrics,frames=match((g,42,20,True))
        self.assertEqual((scores,metrics),match((g,42,20,False))[:2])
        self.assertEqual(len(frames),21)
        self.assertFalse(hasattr(g[0][0],'visual_trace'))
        self.assertEqual(metrics[0]+metrics[1],24)
    def test_compiled(self):
        from unittest.mock import patch
        from brain import EvolvableBrain
        g=initial()
        with patch.object(EvolvableBrain,'compile_edges',lambda self:None):
            slow=match((g,43,30,True))
        self.assertEqual(slow,match((g,43,30,True)))
        b=g[0][0].brain
        b.compile_edges()
        b.mutate(.2)
        self.assertIsNone(b._edges)
