"""The restored R151 rule permits only its documented, one-way checkpoint lineage."""
import ast
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from world_model.obligations import epoch
from world_model.lp_production_store import publish
from world_model.safe_io import file_identity

class RegistryEpochTests(unittest.TestCase):
    def documents(self):
        previous=dict(meta=dict(counts={},other='unchanged'),obligations=[dict(obligation_id='existing',locator={'old':True})])
        current=copy.deepcopy(previous)
        current['obligations'].append(dict(obligation_id=epoch.IDENTIFIER,source_id='R151',date='2026-10-29',
            sheets=['lp'],source_file='AUTHOR_RULINGS_2026-10-28_R151.md',source_line=25,
            author_verbatim=epoch.QUOTE,status='CURRENT',carrier='STANDING_RULE',
            locator=dict(type='bbox',yxyx=[0,0,7572,8192])))
        return previous,current

    def test_exact_restoration_preserves_prior_rows(self):
        previous,current=self.documents();before=copy.deepcopy(previous)
        self.assertEqual(epoch.qualify_restoration(previous,current)['obligation_id'],epoch.IDENTIFIER)
        self.assertEqual(previous,before)

    def test_changed_prior_row_rejected(self):
        previous,current=self.documents();current['obligations'][0]['locator']={}
        with self.assertRaises(ValueError):epoch.qualify_restoration(previous,current)

    def test_multiple_rows_rejected(self):
        previous,current=self.documents();current['obligations'].append(copy.deepcopy(current['obligations'][-1]))
        with self.assertRaises(ValueError):epoch.qualify_restoration(previous,current)

    def test_wrong_author_carrier_or_footprint_rejected(self):
        for field,value in [('author_verbatim','new advice'),('carrier','CONTROL_SURFACE'),('locator',dict(type='bbox',yxyx=[1,0,7572,8192]))]:
            with self.subTest(field=field):
                previous,current=self.documents();current['obligations'][-1][field]=value
                with self.assertRaises(ValueError):epoch.qualify_restoration(previous,current)

    def test_only_forward_restoration_is_compatible(self):
        with patch.object(epoch,'bridge',return_value=dict(current_registry_sha256='restored')):
            self.assertTrue(epoch.permits_fjord_checkpoint(epoch.LEGACY,'restored'))
            self.assertTrue(epoch.permits_fjord_checkpoint('restored','restored'))
            self.assertFalse(epoch.permits_fjord_checkpoint('restored',epoch.LEGACY))
            self.assertFalse(epoch.permits_fjord_checkpoint('unknown','restored'))
            self.assertFalse(epoch.permits_fjord_checkpoint(epoch.LEGACY,'future'))
            with self.assertRaises(ValueError):epoch.require_fjord_epoch('future')

    def test_batch_origins_remain_exact(self):
        epoch.validate_batch_epoch(dict(registry='old',products=[dict(registry='old')]),'old')
        with self.assertRaises(ValueError):
            epoch.validate_batch_epoch(dict(registry='old',products=[dict(registry='restored')]),'old')

    def test_unbridged_local_wave_cannot_shadow_or_defer(self):
        with patch.object(epoch,'bridge',return_value=dict(current_registry_sha256='restored')):
            wave=dict(registry='future',products=[dict(registry='future',tile=[1,2])],deferred=[dict(tile=[3,4])])
            self.assertFalse(epoch.supports_local_wave(wave,'restored'))
            wave['registry']=epoch.LEGACY
            with self.assertRaises(ValueError):epoch.supports_local_wave(wave,'restored')

    def test_mixed_queue_preserves_origins(self):
        with patch.object(epoch,'bridge',return_value=dict(current_registry_sha256='restored')):
            note=dict(registry='restored');queue=dict(registry='restored',completed=[dict(registry=epoch.LEGACY),dict(registry='restored')])
            epoch.validate_installation_epoch(note,queue,'restored')
            queue['completed'].append(dict(registry='future'))
            with self.assertRaises(ValueError):epoch.validate_installation_epoch(note,queue,'restored')
            with self.assertRaises(ValueError):epoch.validate_installation_epoch(note,dict(queue,registry=epoch.LEGACY),'restored')

    def test_catalogue_key_preserves_legacy_and_separates_successor(self):
        xml=b'<VRT/>';qualified='qualified';deferred=[dict(tile=[1,2])]
        old=hashlib.sha256(b'checked-batch-v1'+xml+qualified.encode()+str(deferred).encode()).hexdigest()[:12]
        self.assertEqual(epoch.fjord_catalogue_key(xml,qualified,deferred,epoch.LEGACY),old)
        new=epoch.fjord_catalogue_key(xml,qualified,deferred,'restored')
        self.assertNotEqual(new,old)
        self.assertEqual(new,epoch.fjord_catalogue_key(xml,qualified,deferred,'restored'))

    def test_restart_product_key_captures_epoch_and_actual_producer(self):
        same=dict(sha256='same',bytes=1);producer={'adapter.py':same}
        key=epoch.fjord_product_tag(same,producer,'restored',same)
        self.assertEqual(key,epoch.fjord_product_tag(same,producer,'restored',same))
        self.assertNotEqual(key,epoch.fjord_product_tag(same,producer,epoch.LEGACY,same))
        self.assertNotEqual(key,epoch.fjord_product_tag(same,{'adapter.py':dict(same,bytes=2)},'restored',same))

    def test_numeric_operator_functions_are_unchanged(self):
        evidence=Path(epoch.__file__).resolve().parents[1]/'evidence'
        def functions(file):
            return {node.name:ast.dump(node,include_attributes=False) for node in ast.parse(file.read_text(encoding='utf-8')).body
                    if isinstance(node,(ast.FunctionDef,ast.ClassDef)) and node.name not in ('run','main')}
        self.assertEqual(functions(evidence/'fa33/build.py'),functions(evidence/'rr46/fjord/build.py'))

    def test_changed_epoch_publication_is_distinct_and_replays(self):
        with tempfile.TemporaryDirectory() as name:
            folder=Path(name);store=folder/'s';scratch=folder/'w';scratch.mkdir()
            file=folder/'surface';file.write_bytes(b'unchanged geometry')
            policy=dict(cap_bytes=1000000,min_free_bytes=0)
            outputs=[]
            for reg in (epoch.LEGACY,'restored','restored'):
                key=epoch.fjord_catalogue_key(b'<VRT/>','',[],reg)
                outputs.append(publish(store,'e-'+key,{'restart/'+key+'/surface':(file,file_identity(file))},
                    dict(registry=reg),policy,scratch))
            self.assertNotEqual(outputs[0]['manifest'],outputs[1]['manifest'])
            self.assertEqual(outputs[1]['sha256'],outputs[2]['sha256'])
