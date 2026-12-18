"""Archive regression checks for the two continuations after the fixed map fork."""
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from .journal import ARCHIVES, readonly
from .paired import collect, END, FINAL, parts, key, summary
from .timeline import list_runs


class Continuations(unittest.TestCase):
    def test_chain_and_totals(self):
        with TemporaryDirectory() as tmp:
            groups={g['key']:g for g in list_runs(Path(tmp))}
        for arm in collect():
            series=arm['series']
            name=arm['name']
            label=name.split('-')[1]
            with self.subTest(name=name):
                self.assertEqual(key(label),name)
                self.assertEqual([p['run'] for p in groups[name]['parts']],
                                 [p[0] for p in parts(label)])
                self.assertEqual([s['t'] for s in series],list(range(END,FINAL+1,100)))
                self.assertEqual(sum(arm['summary']['states'].values()),476)
                self.assertEqual(series[0]['mates']['tries'],[0]*3)
                # Compare the joined, event-based census against independent
                # cumulative simulator counters at every segment boundary.
                initial=None
                for file,lo,hi in parts(label):
                    with closing(readonly(ARCHIVES/(file+'.sqlite'))) as db:
                        for t,pop,eggs,births,deaths in db.execute(
                                'select t,pop,eggs,births,deaths from steps where t in (?,?) order by t',(lo,hi)):
                            if initial is None:
                                initial=(births,deaths)
                            s=series[(t-END)//100]
                            g=s['groups'][0]
                            self.assertEqual((g['pop'],s['eggs']),(pop,eggs))
                            self.assertEqual((g['born'],g['died']),(births-initial[0],deaths-initial[1]))
                for s in series:
                    g=s['groups']
                    for field in ('pop','born','died','prey'):
                        for partition in (g[1:3],g[3:]):
                            self.assertEqual(sum(q[field] for q in partition),g[0][field])

    def test_inherited_history_and_transient_split(self):
        def sample(t,episodes,state,observed):
            return dict(t=t,state=state,observed=observed,
                        isolation=dict(episodes=episodes,flags={},gap=.4,core=.1,
                                       expected=.9,duration=1200 if state=='split' else 0))
        result=summary([sample(100,2,'single',.99),sample(200,3,'split',.91),
                        sample(300,3,'single',.12)])
        self.assertEqual(result['episodes'],1)
        self.assertEqual(result['states'],{'split':1,'single':1})
        self.assertEqual(result['peaks']['observed'],dict(t=200,value=.91))


if __name__=='__main__':
    unittest.main()
