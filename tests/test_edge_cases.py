import unittest
import pandas as pd
from run import ROOT
from engine import model
class EdgeTests(unittest.TestCase):
    def test_zero_debt(self):
        p=next(pd.read_csv(ROOT/'data/projects.csv').itertuples(index=False))._replace(debt_fraction=0)
        s=next(pd.read_csv(ROOT/'data/scenarios.csv').itertuples(index=False))
        d=model(p,s)
        self.assertTrue(d.dscr.isna().all())
        self.assertAlmostEqual(d.closing_debt.sum(),0)
    def test_zero_interest(self):
        p=next(pd.read_csv(ROOT/'data/projects.csv').itertuples(index=False))._replace(rate=0)
        s=next(pd.read_csv(ROOT/'data/scenarios.csv').itertuples(index=False))._replace(rate_shift=0)
        d=model(p,s)
        self.assertAlmostEqual(d.interest.sum(),0)
        self.assertAlmostEqual(d.principal.sum(),d.debt_draw.sum())
