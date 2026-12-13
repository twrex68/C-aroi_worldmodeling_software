"""Bounded native repair, historical compatibility and ticket-specific admission."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import numpy as np

import l3_plains_stage_v153 as old
import l3_plains_stage_v154 as new
from _s12_patchers.make_plains_stage_v154 import build
from world_model import district_carver as carver
from world_model.harness import native_release as release
from world_model.tests.test_network_first_producer import CONSTRUCTION, TARGETS, frame, level_component, report


class NativeRepairProducer(unittest.TestCase):
    def test_v154_rebuild_and_all_prior_forms(self):
        v154 = Path(new.__file__).read_bytes()
        self.assertEqual(build(), v154)
        self.assertTrue(v154.startswith(Path(old.__file__).read_bytes()))
        self.assertEqual(new.NETWORK_FIRST_PLAINS_FORMS, old.NETWORK_FIRST_PLAINS_FORMS)
        z, a, c, o = level_component()
        for form in [None, *old.NETWORK_FIRST_PLAINS_FORMS]:
            recipe = dict(CONSTRUCTION)
            entry = 'carve_reference_district_network_first'
            if form:
                recipe['form'] = form
                entry += '_form'
            with self.subTest(form=form):
                call = dict(seed=9,taper_m=250.,metric_frame=frame(z.shape),construction=recipe,enabled=True)
                before, fields, expected = getattr(old,entry)(z,a,c,o,TARGETS,**call)
                after, saved, actual = getattr(new,entry)(z,a,c,o,TARGETS,**call)
                self.assertEqual(actual,expected)
                self.assertEqual(fields.keys(),saved.keys())
                for a1,a2 in [(before,after), *((fields[k],saved[k]) for k in fields)]:
                    self.assertEqual((a1.dtype,a1.shape,a1.tobytes()),(a2.dtype,a2.shape,a2.tobytes()))

    def test_native_profile_and_journal(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            def identity(rel):
                return dict(path=rel,sha256=hashlib.sha256((root/rel).read_bytes()).hexdigest())
            def save(rel,value):
                (root/rel).write_text(json.dumps(value), encoding='utf8')
            code = {}
            for rel in carver.NATIVE_NETWORK_CODE_PATHS:
                (root/rel).parent.mkdir(parents=True,exist_ok=True)
                (root/rel).write_text('fixture code identity',encoding='utf8')
                code[rel] = identity(rel)['sha256']
            measures = report()
            for row in measures['sources'].values():
                row['conditioning_ranges']['relief_1km_mw_m']['observed_range'] = [4.,5.]
            measures.update(code=[],manifest=identity(next(iter(code))),profile=identity(next(iter(code))))
            save('measure.json',measures)
            save('verify.json',dict(passed=True,report_sha256=identity('measure.json')['sha256']))
            z,a,c,o = level_component()
            a.fill(False)
            parent = z.astype(np.float64)+1e-8
            np.savez(root/'terrain.npz',height_m=z,pit_repair_parent_m=parent,authored_fixed=a,context_fixed=c,outlets=o)
            profile = dict(schema='district-carver-component-v3',world_id='fixture',generation_id='native',
                control_role='manufactured_component_fixture',code=code,height_datum='fixture',spacing_m=50.,
                metric_frame=frame(z.shape),seed=9,context_taper_m=250.,required_connections=[],
                inputs=dict(terrain=identity('terrain.npz'),measurements=identity('measure.json'),
                            verification=identity('verify.json')),
                connectivity=dict(method='network_first_native',form='plains_feathered_graded_follow_level_v1',**CONSTRUCTION))
            save('profile.json',profile)
            state = carver.execute(root/'profile.json',root,root/'out')
            self.assertEqual(state,carver.execute(root/'profile.json',root,root/'out',resume=True))
            self.assertTrue(state['generation']['component_drainage_pass'])
            self.assertIn('native_pit_repair',state['generation']['constructor'])
            journal = root/'out/journal'
            commit = json.loads((journal/'commit-000001.json').read_bytes())
            with np.load(journal/commit['blob']['path'],allow_pickle=False) as data:
                self.assertEqual({k:str(data[k].dtype) for k in data},carver.NATIVE_NETWORK_FIELD_DTYPES)
                self.assertEqual(data['height_m'][c].tobytes(),parent[c].tobytes())
                self.assertTrue(np.all((data['height_m'] >= data['lower_m']) & (data['height_m'] <= data['upper_m'])))
            with self.assertRaisesRegex(ValueError,'round bit-exactly'):
                carver.network_entry('network_first_native')(z,a,c,o,TARGETS,enabled=True,
                    pit_repair_parent_m=parent+1.,metric_frame=frame(z.shape))

    def test_b_acknowledgement_pins_the_actual_s_close(self):
        from world_model.harness.ticket_budget import QUEUE
        queue = release.read(QUEUE)
        ticket = dict(id=release.TICKET,depends_on=['LP-T001S'],author_release=release.RELEASE_SHA256)
        closes = release.read(release.RELEASE)['acknowledged_closes']
        self.assertTrue(release.acknowledged(queue,ticket,closes))
        self.assertFalse(release.acknowledged(queue,dict(ticket,id='LP-T001C'),closes))
        self.assertFalse(release.acknowledged(queue,ticket,closes[:-1]))
        self.assertFalse(release.acknowledged(queue,dict(ticket,depends_on=['LP-T001A']),closes))
        s = next(t for t in queue['tickets'] if t['id']=='LP-T001S')
        s['status'] = 'blocked'
        self.assertFalse(release.acknowledged(queue,ticket,closes))
