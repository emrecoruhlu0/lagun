import unittest
from .adaptation import Descendants


class Lineage(unittest.TestCase):
    def test_starting_eggs_and_two_parents(self):
        cohort=Descendants(dict(actors=[{'fields':{'id':1}},{'fields':{'id':2}}],
                               eggs=[[70001,{'fields':{'id':3}}]]))
        cohort.apply({'hatched':[3]})
        self.assertEqual(cohort.live[3],0)
        cohort.apply({'eggs':[[4,1,3,70018,101]]})
        cohort.apply({'hatched':[4],'dead':[1]})
        cohort.apply({'eggs':[[5,2,4,70051,105]]})
        cohort.apply({'hatched':[5],'dead':[4]})
        self.assertEqual(cohort.live,{2:0,3:0,5:2})
        self.assertEqual(cohort.first.intersection(cohort.live),{2})
        self.assertEqual(cohort.longest,2)
        with self.assertRaises(ValueError):
            cohort.apply({'eggs':[[5,2,3,70061,107]]})
