import unittest
import numpy as np
from run import run
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.r=run(); cls.d=cls.r['statements']
    def test_cases(self): self.assertEqual(len(self.r['summary']),24)
    def test_balance(self): np.testing.assert_allclose(self.d.balance_check,0,atol=1e-7)
    def test_cash(self):
        d=self.d
        delta=d.groupby(['sector','scenario']).cash.diff().fillna(d.cash)
        np.testing.assert_allclose(delta,d.operating_cf+d.investing_cf+d.financing_cf,atol=1e-7)
    def test_debt(self):
        d=self.d
        delta=d.groupby(['sector','scenario']).closing_debt.diff().fillna(d.closing_debt)
        np.testing.assert_allclose(delta,d.debt_draw-d.principal,atol=1e-7)
        np.testing.assert_allclose(d.groupby(['sector','scenario']).closing_debt.last(),0,atol=1e-7)
    def test_profit(self):
        d=self.d
        np.testing.assert_allclose(d.net_income,d.revenue-d.opex-d.depreciation-d.interest-d.tax)
    def test_sensitivity(self): self.assertEqual(len(self.r['sensitivity']),96)
    def test_capex(self):
        d=self.r['summary'].pivot(index='sector',columns='scenario',values='total_capex')
        self.assertTrue((d.downside>d.base).all())
    def test_no_negative_cash(self): self.assertTrue((self.d.cash>=-1e-7).all())
