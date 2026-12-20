"""Check recorded source identity and continuous coverage, without rendering a film."""
from collections import defaultdict
import unittest
from .dive import CUTS, ORIGIN, catalog, load_scene, scan, unpack
from .montage import index, sequence


class TestCut(unittest.TestCase):
    def test_coverage(self):
        observed = defaultdict(list)
        cuts = iter(CUTS)
        for kind, origin, start, size, _ in sequence():
            end = start+size if kind=='map' else next(cuts).hi+1
            observed[origin].extend(range(start,end))
        self.assertEqual(observed['parent'], list(range(199940,200001)))
        self.assertEqual(observed['fresh'], list(range(2956)))
        self.assertEqual(observed['evolved'], list(range(50001)))
        for long,total in [(False,14190),(True,66059)]:
            chapters,n = index(long)
            self.assertEqual(n,total)
            self.assertEqual(len(chapters),19)
            for first,second in zip(chapters,chapters[1:]):
                self.assertLessEqual(first['frame']+first['length'],second['frame'])

    def test_sources(self):
        bases = {}
        chains = {k:catalog(k) for k in ORIGIN}
        self.assertIn(66359, [b[0] for b in unpack(next(scan(chains['evolved'],0,0)))['a']])
        for i,cut in enumerate(CUTS):
            with self.subTest(cut=cut.title):
                s = load_scene(i,chains,bases)
                self.assertEqual(len(s['frames']),cut.hi-cut.lo+1)
                self.assertTrue(all(min(p)>-1 for p in s['focus']))
                self.assertTrue(all(abs(x-y)<1500 for p,q in zip(s['focus'],s['focus'][1:])
                                    for x,y in zip(p,q)))
                if i==0:
                    a = next(b for b in s['frames'][-1]['a'] if b[0]==66359)
                    self.assertEqual(a[9:14],[None,None,None,1,329])


if __name__=='__main__':
    unittest.main()
