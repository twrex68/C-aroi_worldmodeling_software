"""Approved construction cannot silently lose its source or admit a new form."""
import copy,hashlib,json,tempfile,unittest
from pathlib import Path
from world_model.approved_construction import CATALOG,verify_sources,verify_inputs,verify_approved_output
from world_model.safe_io import file_identity

class ApprovedConstructionTests(unittest.TestCase):
    def test_complete_real_producer_matches_preserved_catalog(self):
        root=Path(__file__).resolve().parents[3]
        manifest=json.loads(CATALOG.read_bytes())
        result=verify_sources(root,manifest)
        self.assertIn('ChatGPT/world_model/evidence/fv31/form.py',result)
        self.assertIn('ChatGPT/world_model/evidence/fv32/relief.py',result)
        self.assertIn('v3_new_world/modeling/scripts/cearoi_native_geom_v1.py',result)

    def test_changed_source_fails_even_if_it_still_imports(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);source=root/'producer.py';source.write_text('VALUE=1\n')
            manifest=dict(schema='approved-construction-v1',sources={'producer.py':dict(identity=file_identity(source))})
            verify_sources(root,manifest)
            source.write_text('VALUE=2\n')
            with self.assertRaisesRegex(ValueError,'source changed'):verify_sources(root,manifest)

    def test_input_change_and_missing_input_are_not_silent(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);source=root/'control.json';source.write_text('{"height":1}\n')
            manifest=dict(inputs=[dict(root='data',path='control.json',identity=file_identity(source))])
            verify_inputs(root,root,root,manifest)
            source.write_text('{"height":2}\n')
            with self.assertRaisesRegex(ValueError,'input changed'):verify_inputs(root,root,root,manifest)
            source.unlink()
            with self.assertRaises(OSError):verify_inputs(root,root,root,manifest)

    def test_relative_path_cannot_escape_source_root(self):
        manifest=dict(schema='approved-construction-v1',sources={'../foreign.py':dict(identity={})})
        with self.assertRaises(ValueError):verify_sources(CATALOG.parent,manifest)

    def test_other_geometry_cannot_inherit_f3_acceptance(self):
        manifest=json.loads(CATALOG.read_bytes())
        changed=copy.deepcopy(manifest)
        changed['approval']['identity']['sha256']=hashlib.sha256(b'new child surface').hexdigest()
        with self.assertRaisesRegex(ValueError,'no bound morphology acceptance'):
            verify_approved_output(Path('.'),changed)

if __name__=='__main__':unittest.main()
