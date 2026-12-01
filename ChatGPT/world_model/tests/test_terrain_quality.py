import tempfile
from pathlib import Path
import unittest
from world_model.terrain_quality import require_reusable, F3_SHA256, F3_ACCEPTANCE
from world_model.lp_production_store import publish
from world_model.safe_io import file_identity


class TerrainQualityTests(unittest.TestCase):
    def test_retired_generator_outputs_cannot_be_reused_or_published(self):
        record=self.record('renamed-wrapper')
        record['origins'][0]['parents']=[dict(run_id='tf111/continuous_r5')]
        for purpose in ('seed','restart','development_input'):
            with self.assertRaises(ValueError):require_reusable(record,purpose)
        with tempfile.TemporaryDirectory() as name:
            folder=Path(name);source=folder/'tf111/continuous_r5/out/terrain'
            source.parent.mkdir(parents=True);source.write_bytes(b'historical failed terrain')
            with self.assertRaises(ValueError):
                publish(folder/'store','bad',{'terrain/x':(source,file_identity(source))},{},
                        dict(cap_bytes=100000,min_free_bytes=0),folder/'w')
            self.assertFalse((folder/'store').exists())

    def record(self, run='new-structural-fixture', **kw):
        return dict(schema='terrain-quality-state-v1', origins=[dict(run_id=run)],
            morphology_state='development', **kw)

    def test_rejected_parent_cannot_be_wrapped_as_new_candidate(self):
        record=self.record()
        record['origins'][0]['parents']=[dict(run_id='LV87')]
        record.update(morphology_state='author_accepted',author_acceptance_obligation_id='invented',
                      all_software_tests_pass=True, reference_bank_qualified=True)
        for purpose in ('development_input','seed','restart','qualification','production'):
            with self.subTest(purpose=purpose),self.assertRaisesRegex(ValueError,'rejected'):
                require_reusable(record,purpose)

    def test_f3_is_not_revoked_and_test_pass_is_not_acceptance(self):
        record=self.record('fv32')
        require_reusable(record,'development_input')
        record.update(all_software_tests_pass=True,F3_visual_engineering_review_passed=True)
        with self.assertRaises(ValueError):require_reusable(record,'production')
        record.update(morphology_state='author_accepted',
                      author_acceptance_obligation_id=F3_ACCEPTANCE)
        record['origins'][0]['sha256']=F3_SHA256
        require_reusable(record,'production')

    def test_accepted_parent_or_fabricated_acceptance_cannot_accept_a_new_surface(self):
        record=self.record('new-candidate')
        record.update(morphology_state='author_accepted',author_acceptance_obligation_id=F3_ACCEPTANCE)
        record['origins'][0]['parents']=[dict(run_id='fv32',sha256=F3_SHA256)]
        with self.assertRaisesRegex(ValueError,'candidate geometry'):require_reusable(record,'production')

    def test_publication_refuses_direct_and_declared_derived_rejected_terrain_before_writes(self):
        with tempfile.TemporaryDirectory() as name:
            folder=Path(name);source=folder/'lv87'/'candidate';source.parent.mkdir();source.write_bytes(b'bad terrain')
            files={'terrain/new-name':(source,file_identity(source))}
            for direct in (True,False):
                summary={}
                if not direct:
                    new=folder/'renamed';new.write_bytes(source.read_bytes())
                    files={'restart/new-name':(new,file_identity(new))}
                    summary['terrain_quality']=self.record('lv87')
                with self.assertRaises(ValueError):
                    publish(folder/'store','test',files,summary,dict(cap_bytes=100000,min_free_bytes=0),folder/'w')
                self.assertFalse((folder/'store').exists())

    def test_unknown_or_missing_origin_fails_closed(self):
        for origins in ([],None,[{}]):
            record=self.record();record['origins']=origins
            with self.assertRaises(ValueError):require_reusable(record,'seed')

    def test_failed_new_specimen_cannot_be_renamed_or_restarted(self):
        record=self.record('qr91/specimens_r2')
        with self.assertRaises(ValueError):require_reusable(record,'restart')
        with tempfile.TemporaryDirectory() as name:
            folder=Path(name);source=folder/'qr91/specimens_r1/out/renamed'
            source.parent.mkdir(parents=True);source.write_bytes(b'known failed specimen location')
            with self.assertRaises(ValueError):
                publish(folder/'store','bad',{'terrain/x':(source,file_identity(source))},{},
                        dict(cap_bytes=100000,min_free_bytes=0),folder/'w')
            self.assertFalse((folder/'store').exists())

    def test_author_rejected_canyon_and_alpine_targets_cannot_seed_or_restart(self):
        from world_model.terrain_quality import _rejected_experiments
        rejected=_rejected_experiments()
        targets=[r for r in rejected['experiments'] if r.get('author_rejection')]
        self.assertEqual({r['run_id'] for r in targets},
            {'cd106/target_r2','cd106/target_r3','ad107/build_r1','ad107/build_r2'})
        for target in targets:
            for purpose in ('development_input','seed','restart','qualification','production'):
                with self.subTest(target=target['run_id'],purpose=purpose),self.assertRaisesRegex(ValueError,'rejected'):
                    require_reusable(self.record(target['run_id']),purpose)
            disguised=self.record('renamed')
            disguised['origins'][0]['sha256']=target['assets'][0]['sha256']
            with self.assertRaises(ValueError):require_reusable(disguised,'seed')
