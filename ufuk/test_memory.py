import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from .decisions import brain
from .memory import install,configure,newborn,RETENTION,GAIN,statistics
from .journal import Journal,restore
from .world import load,pack,path,configure_rounds
from .neural import listen,capture


def toy():
    return brain([1,1,[0,1,2],[(0,2,1.),(2,1,1.)]])


class Memory(unittest.TestCase):
    def test_delayed_response_and_decay(self):
        b=toy()
        baseline=b.forward([1.])
        install(b,6)
        self.assertEqual(b.forward([1.]),baseline)
        m=(1-RETENTION)*np.tanh(1.)
        self.assertAlmostEqual(b.trace[0],m)
        self.assertEqual(len(b.trace),1)
        self.assertAlmostEqual(b.forward([0.])[0],np.tanh(np.tanh(GAIN*m)))
        self.assertLess(b.trace[0],m)
        self.assertEqual(toy().forward([0.]),[0])
        for i in range(80):
            b.forward([0.])
        self.assertLess(abs(b.trace[0]),1e-5)

    def test_birth_and_validation(self):
        a=SimpleNamespace(brain=toy())
        install(a.brain,12)
        a.brain.forward([1.])
        child=SimpleNamespace(brain=a.brain.copy())
        newborn(SimpleNamespace(rounds=12,brain_mode='trace'),child,a,a)
        self.assertTrue(np.any(a.brain.trace))
        self.assertFalse(np.any(child.brain.trace))
        self.assertEqual(child.brain.forward([0.]),[0.])
        for bad in ([],[2.],[float('nan')],[[0.]]):
            with self.assertRaises(ValueError):
                install(toy(),3,bad)

    def test_recording_and_restore(self):
        raw=path('V',69000).read_bytes()
        r=load(raw)
        p=r.w.pools[0]
        configure(p,'trace')
        configure(p,'plain')
        self.assertEqual(pack(r),raw)
        configure_rounds(p,6)
        configure(p,'trace')
        with TemporaryDirectory() as tmp:
            j=Journal(r,directory=Path(tmp))
            try:
                j.advance(r,3,probe=True)
                f={}
                capture(p,f,{})
                self.assertTrue(any(any(m) for m in f['traces'].values()))
                sig=statistics(p)
                state=pack(r)
                j.advance(r,2)
                expected=pack(r)
            finally:
                j.close()
            other=restore(j.file,69003)
            self.assertEqual(pack(other),state)
            self.assertEqual(statistics(other.w.pools[0]),sig)
            listen(other.w.pools[0])
            other.advance(2)
            self.assertEqual(pack(other),expected)

    def test_weaker_memory_keeps_cold_start(self):
        full=toy()
        weak=toy()
        install(full,6)
        install(weak,6,mode='soft')
        self.assertEqual(weak.forward([1.]),full.forward([1.]))
        first=weak.forward([0.])[0]
        self.assertGreater(first,0.)
        self.assertLess(first,full.forward([0.])[0])

    def test_cost_is_proportional_and_checkpointed(self):
        from collections import Counter
        from .memory import charge,ENERGY_PER_EDGE,encode,decode
        for rounds in (3,6,12):
            a=SimpleNamespace(brain=toy(),energy=1.,id=7)
            p=SimpleNamespace(tally=Counter(),prey=[a],eggs=[],rounds=rounds)
            configure(p,'cost')
            charge(p,a)
            self.assertEqual(p.tally['neural_operations'],2*rounds)
            self.assertAlmostEqual(a.energy,1.-2*rounds*ENERGY_PER_EDGE)
            obj=encode(p)
            decode(p,obj)
            obj['price']=1.
            with self.assertRaises(ValueError):
                decode(p,obj)

    def test_inheritance_and_mutation(self):
        from collections import Counter
        from .memory import inherited,encode,decode
        import random
        state=random.getstate()
        population=[inherited(9,j,3,12) for j in range(500)]
        self.assertEqual(population,[inherited(9,j,3,12) for j in range(500)])
        self.assertEqual(set(population),{(3,False),(12,False),(6,True)})
        self.assertEqual(random.getstate(),state)
        a=SimpleNamespace(brain=toy(),id=7)
        b=SimpleNamespace(brain=toy(),id=8)
        p=SimpleNamespace(prey=[a,b],eggs=[],fork={'seed':9},tally=Counter(),rounds=6)
        configure(p,'inherit')
        a.brain.rounds,b.brain.rounds=3,12
        a.brain.forward([1.])
        for i in range(500):
            c=SimpleNamespace(brain=a.brain.copy(),id=i)
            newborn(p,c,a,b)
            self.assertEqual(c.brain.rounds,population[i][0])
            self.assertFalse(np.any(c.brain.trace))
        self.assertEqual(p.tally['round_mutations'],sum(changed for n,changed in population))
        snapshot=encode(p)
        configure(p,'inherit')
        self.assertEqual(snapshot,encode(p))
        configure(p,'plain')
        decode(p,snapshot)
        self.assertEqual((a.brain.rounds,b.brain.rounds),(3,12))
        self.assertEqual(snapshot,encode(p))
