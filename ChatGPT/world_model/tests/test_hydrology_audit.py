from copy import deepcopy
from dataclasses import asdict
import json
from pathlib import Path
import struct
import tempfile
import unittest
import zipfile

from world_model.contracts import ArrayHeader, ContractError
from world_model.safe_io import load_json
from world_model.tests.test_payload import npy_bytes
from world_model.tools.hydrology_audit_worker_v1 import audit


class PortableHydrologyAuditTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        example = load_json(Path(__file__).resolve().parents[1]/"profiles/example_world_v1.json")
        (self.root/"world.json").write_text(json.dumps(example),encoding="utf-8")
        self.config = deepcopy(load_json(Path(__file__).resolve().parents[1]/"profiles/kal_ushar_historical_payload_audit_v1.json"))
        c = self.config
        c.update(world_id=example["world_id"],shape=[3,4],river_count=4,
            windows=[dict(id="first",center_yx=[1,1],shape=[2,2]),dict(id="second",center_yx=[1,3],shape=[2,2])])
        year = example["planet"]["year_s"]
        c["phase"].update(world_id=example["world_id"],period_s=year,edges_s=[0,year*.1,year*.4,year],authority="Independent synthetic seasonal fixture")
        for key,path in (("archive","flow.npz"),("partition","partition.npz"),("legacy_report","report.json"),("world","world.json")):
            c[key] = dict(root="project",path=path)
        domain = (1,)*11+(0,)
        indices = (0,2,5,7)
        # Unequal phase durations give 25 from rates 10,20,30, not their mean 20.
        rates = (5,5,5,10,10,10,10,20,30,50,50,50)
        annual = (5,0,10,0,0,25,0,50,0,0,0,0)
        definitions = dict(river_idx=((4,),"<i8",indices),river_Q_phase_m3s=((4,3),"<f4",rates),
            Q_ann_m3s=((3,4),"<f4",annual),rcv=((12,),"<i8",(1,2,3,4,5,-1,7,-1,-2,8,9,-3)),
            terminal_lake=((3,4),"|b1",(0,)*8+(1,0,0,0)),valley_lake=((3,4),"|b1",(0,)*9+(1,0,0)))
        c["members"] = {}
        with zipfile.ZipFile(self.root/"flow.npz","w",compression=zipfile.ZIP_DEFLATED) as archive:
            for key,(shape,dtype,values) in definitions.items():
                archive.writestr(key+".npy",npy_bytes(shape,dtype,values))
                c["members"][key] = asdict(ArrayHeader(key,shape,dtype,False,len(values)*int(dtype[2:])))
                c["members"][key]["shape"] = list(shape)
        c["partition_members"] = {}
        with zipfile.ZipFile(self.root/"partition.npz","w",compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("land_final.npy",npy_bytes((3,4),"|b1",domain))
            # Independent little-endian int16 writer for historical lake IDs.
            header = repr(dict(descr="<i2",fortran_order=False,shape=(3,4))).encode("ascii")+b"\n"
            raw = b"\x93NUMPY\x01\x00"+struct.pack("<H",len(header))+header+struct.pack("<12h",*(0,)*8,2,0,0,0)
            archive.writestr("lake_id.npy",raw)
        for key,dtype,size in (("land_final","|b1",1),("lake_id","<i2",2)):
            c["partition_members"][key] = dict(member=key,shape=[3,4],dtype=dtype,fortran_order=False,payload_bytes=12*size)
        c["budgets"].update(chunk_values=6,max_selected_cells=8)
        (self.root/"report.json").write_text(json.dumps(dict(checks=dict(mass_km3=dict(runoff_in=12,sea=10,terminal=0,reservoir_evap=2)),
            reservoirs=dict(terminal_lake_px=1),mountain_breach=dict(valley_lake_px=1))),encoding="utf-8")

    def test_second_world_unequal_phases_and_non_square_grid(self):
        result = audit(self.config,{"project":self.root},"flows")
        self.assertTrue(result["passed"])
        self.assertEqual(result["seasonal_discharge"]["year_s"],21000000)
        self.assertEqual(result["sparse_indices"]["count"],4)
        self.assertEqual(result["samples"][0]["annual_m3s"],25)

    def test_second_world_partial_graph_and_missing_storage(self):
        result = audit(self.config,{"project":self.root},"graph")
        self.assertTrue(result["passed"])
        self.assertEqual(result["receivers"]["counts"]["terminal"],1)
        self.assertEqual(result["windows"][0]["path_resolution_counts"]["unresolved_boundary"],2)
        self.assertEqual(result["water_budget_evidence"]["status"],"INCOMPLETE")

    def test_unbounded_windows_and_ambiguous_numeric_config_refused(self):
        for changes in (dict(river_threshold_m3s=True),dict(mean_relative_tolerance=1),dict(windows=[])):
            with self.assertRaises(ContractError):
                audit(self.config|changes,{"project":self.root},"flows")
        bad = deepcopy(self.config)
        bad["windows"][0]["shape"] = [30,40]
        with self.assertRaises(ContractError):
            audit(bad,{"project":self.root},"graph")
