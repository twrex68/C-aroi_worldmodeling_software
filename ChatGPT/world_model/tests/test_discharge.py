from dataclasses import replace
from decimal import Decimal, localcontext
import struct
import unittest

from world_model.contracts import ContractError, GridSpec
from world_model.discharge import DischargeVolume
from world_model.fields import AxisSpec, CellIndexSpec, PhaseAxis, TemporalSpec, TensorFieldSpec

OBSERVATIONS = []


def fixture(*,world="other",edges=(0.,10.,40.,100.)):
    grid = GridSpec("grid",world,(3,5),"geographic_degrees","frame","center")
    phase = PhaseAxis("year",world,edges[-1],edges,"fixture epoch","explicit synthetic values")
    index = CellIndexSpec("indices","grid",4,"<i8","C")
    field = TensorFieldSpec("rates",world,"grid","discharge","m3/s",None,"validity","<f4",False,
        "indexed_grid",(AxisSpec("entity","entity",4),AxisSpec("phase","phase",len(edges)-1)),TemporalSpec("interval_mean","year"),"indices")
    return grid,phase,index,field


class DischargeTests(unittest.TestCase):
    def operator(self,rates=None,validity=(True,True,False,True),**changes):
        values = dict(indices=(0,3,8,14),rates=rates or ((30,2,1),(0,0,0),(100,100,100),(.1,.2,.3)),validity=validity,max_values=12)
        values.update(changes)
        return DischargeVolume(*fixture(),**values)

    def test_unequal_duration_mask_zero_and_independent_decimal_budget(self):
        op = self.operator()
        actual = op.prefix(3)
        self.assertEqual(actual[:3],(420,0,0))
        with localcontext() as context:
            context.prec=60
            expected = tuple(sum(Decimal.from_float(v)*Decimal.from_float(dt) for v,dt in zip(row,op.phase.durations_s)) if valid else Decimal(0) for row,valid in zip(op.rates,op.validity))
            for a,e in zip(actual,expected):
                self.assertLessEqual(abs(Decimal.from_float(a)-e),Decimal("1e-12"))
        result = op.result(actual)
        self.assertEqual(result["validity"],[True,True,False,True])
        self.assertEqual(result["section_sum_m3"],445.)
        self.assertIn("not basin outflow",result["sum_meaning"])
        OBSERVATIONS.append({"case":"unequal_discharge_integral", "volume_m3":list(actual), "oracle":"60-digit Decimal from exact input floats", "tolerance_m3":1e-12})

    def test_checkpoint_floating_bytes_exact_at_every_prefix(self):
        op = self.operator()
        for k in range(4):
            state = op.prefix(k)
            raw = op.encode(state)
            self.assertEqual(op.encode(op.recover(raw,k)),raw)
            resumed = op.recover(raw,k)
            for j in range(k,3):
                resumed = op.step(resumed,j)
            self.assertEqual(op.encode(resumed),op.encode(op.prefix(3)))
        with self.assertRaises(ContractError):
            op.recover(struct.pack("<dddd",420,0,0,24),3)
        with self.assertRaises(ContractError):
            op.recover(op.encode(op.prefix(2)),1)

    def test_malformed_nonfinite_negative_duplicates_and_bounds_refused(self):
        for changes in ({"indices":(0,0,8,14)},{"indices":(0,3,8,15)},{"indices":(0,3,8,True)},
                        {"validity":(True,False)},{"validity":(1,1,0,1)},{"max_values":11},
                        {"rates":((1,2),)*4},{"rates":((1,float("nan"),3),)*4},{"rates":((1,-1,3),)*4}):
            with self.assertRaises(ContractError):
                self.operator(**changes)

    def test_state_meaning_units_order_and_mask_identity_refused(self):
        g,p,i,f = fixture()
        for field in (replace(f,units="mm"),replace(f,quantity="snow"),replace(f,axes=tuple(reversed(f.axes))),replace(f,validity_asset_id=None)):
            with self.assertRaises(ContractError):
                DischargeVolume(g,p,i,field,(0,3,8,14),((1,2,3),)*4,(True,True,False,True),max_values=12)

    def test_empty_network_second_world_and_different_phase_count(self):
        g,p,i,f = fixture(world="moon",edges=(0.,2.,9.))
        i = replace(i,count=0)
        f = replace(f,axes=(AxisSpec("entity","entity",0),AxisSpec("phase","phase",2)))
        op = DischargeVolume(g,p,i,f,(),(),(),max_values=1)
        self.assertEqual(op.result(op.prefix(2))["section_sum_m3"],0)
        self.assertEqual(op.recover(b"",1),())

    def test_overflow_and_invalid_partial_states_refused(self):
        op = self.operator(rates=((1e308,1e308,1e308),)*4)
        with self.assertRaises(ContractError):
            op.prefix(1)
        op = self.operator()
        for state,k in (((-1.,0.,0.,0.),0),((0.,0.,1.,0.),0),((0.,0.),0),((0.,0.,0.,0.),True)):
            with self.assertRaises(ContractError):
                op.step(state,k)
        with self.assertRaises(ContractError):
            op.result(op.prefix(1))
