"""Checks for the verified two-sea comparison, without starting more experiments."""
import unittest
from contextlib import closing
from .journal import ARCHIVES,readonly,restore,sha,metadata
from .world import pack
from .web2 import install
from .hunting import collect,START,END


def check_migration(label,folder=ARCHIVES):
    old=ARCHIVES/f'V-{label}-147000-150000.sqlite'
    new=folder/f'V-Web2-{label}-150000-155000.sqlite'
    with closing(readonly(old)) as db:
        source=db.execute('select sha from anchors where t=?',(START,)).fetchone()[0]
    with closing(readonly(new)) as db:
        target=metadata(db)['source_sha']
    r=restore(old,START)
    if sha(pack(r))!=source:
        raise ValueError('Original checkpoint changed')
    install(r.w.pools[0])
    if sha(pack(r))!=target:
        raise ValueError('Cannot reproduce the extended checkpoint')


class Predation(unittest.TestCase):
    def test_founder_digests(self):
        for label in ('Straits','Reference'):
            with self.subTest(label=label):
                check_migration(label)

    def test_series(self):
        for a in collect():
            with self.subTest(name=a['name']):
                samples=a['samples']
                full,*parts=a['periods']
                self.assertEqual(len(samples),1+(END-START)//100)
                self.assertEqual(len(parts),5)
                self.assertEqual(full['exposure'],sum(p['exposure'] for p in parts))
                self.assertEqual(full['later'],a['offspringHunters']['n'])
                self.assertLessEqual(a['family']['knownParent'],full['later'])
                for j,g in enumerate(full['groups']):
                    self.assertEqual(g['pop'],g['start']+g['born']-g['died'])
                    for metric in ('hunts','born','died','small','prey'):
                        self.assertEqual(g[metric],sum(p['groups'][j][metric] for p in parts))
                    if g['energy']:
                        self.assertAlmostEqual(sum(g['energy']),1.)
                if a['version']==2:
                    self.assertEqual(sum(full['meals'][6:]),full['groups'][0]['small'])
                    self.assertEqual(len(samples[-1]['nutrition']),3)
                else:
                    self.assertEqual(full['groups'][0]['small'],0)
                    self.assertNotIn('small',samples[-1])


if __name__=='__main__':
    unittest.main()
