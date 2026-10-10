import unittest

from world_model.contracts import ContractError
from world_model.water_budget import WaterTerm, assess_budget


class WaterBudgetTests(unittest.TestCase):
    def terms(self, inflow=80, outflow=60, storage=20, loss_derivation="independent"):
        return [WaterTerm("input","basin","phase","inflow",inflow,"separate inflow counter","independent"),
                WaterTerm("output","basin","phase","outflow",outflow,"separate outflow counter",loss_derivation),
                WaterTerm("storage","basin","phase","storage_change",storage,"saved end minus saved start","independent")]

    def budget(self, terms, **changes):
        kw = dict(scope_id="basin",period_id="phase",required_terms=dict(input="inflow",output="outflow",storage="storage_change"),
                  absolute_tolerance_m3=1e-9,relative_tolerance=1e-8)
        kw.update(changes)
        return assess_budget(terms,**kw)

    def test_steady_seasonal_and_storage_depletion(self):
        for values in ((80,60,20),(80,80,0),(20,60,-40),(0,0,0)):
            qa = self.budget(self.terms(*values))
            self.assertTrue(qa["passed"])
            self.assertEqual(qa["residual_m3"],0)

    def test_missing_storage_never_becomes_assumed_zero(self):
        qa = self.budget(self.terms()[:2])
        self.assertEqual(qa["status"],"INCOMPLETE")
        self.assertEqual(qa["missing_terms"],["storage"])
        self.assertFalse(qa["passed"])

    def test_residual_defined_loss_never_proves_independent_closure(self):
        qa = self.budget(self.terms(loss_derivation="residual"))
        self.assertTrue(qa["arithmetic_passed"])
        self.assertEqual(qa["status"],"NONINDEPENDENT")
        self.assertFalse(qa["independent_closure_verified"])

    def test_wrong_budget_fails_with_signed_residual(self):
        qa = self.budget(self.terms(80,60,25))
        self.assertFalse(qa["passed"])
        self.assertEqual(qa["residual_m3"],-5)

    def test_scope_roles_duplicates_and_nonfinite_refused(self):
        with self.assertRaises(ContractError):
            self.budget(self.terms(),period_id="other")
        with self.assertRaises(ContractError):
            self.budget(self.terms()+self.terms()[:1])
        with self.assertRaises(ContractError):
            self.budget(self.terms(),required_terms=dict(input="inflow",output="outflow"))
        for values in ((float("nan"),60,20),(-1,60,20),(80,-1,20)):
            with self.assertRaises(ContractError):
                self.terms(*values)

    def test_overflow_and_invalid_tolerances_refused(self):
        with self.assertRaises(ContractError):
            terms = self.terms(1e308,1e308,0) + [WaterTerm("second","basin","phase","inflow",1e308,"another counter","independent")]
            self.budget(terms,required_terms=dict(input="inflow",second="inflow",output="outflow",storage="storage_change"))
        for changes in ({"relative_tolerance":1},{"absolute_tolerance_m3":-1}):
            with self.assertRaises(ContractError):
                self.budget(self.terms(),**changes)
