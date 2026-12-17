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

    def test_process_policy_append_preserves_geography_and_rejects_other_changes(self):
        _,previous=self.documents()
        current=copy.deepcopy(previous)
        current['obligations'].append(dict(obligation_id=epoch.POLICY_IDENTIFIER,
            source_id='AUTHOR-20261129-CARVER-READINESS',date='2026-11-29',sheets=['world','lp'],
            source_file=epoch.POLICY_SOURCE,source_line=3,author_verbatim=epoch.POLICY_QUOTE,
            status='CURRENT',carrier='STANDING_RULE',preserves_specific_terrain_rulings=True,
            locator=dict(type='bbox',yxyx=[0,0,7572,8192])))
        self.assertEqual(epoch.qualify_reference_policy_append(previous,current)['obligation_id'],epoch.POLICY_IDENTIFIER)
        for mutation in ('geography','quote','extra','metadata'):
            changed=copy.deepcopy(current)
            if mutation=='geography':changed['obligations'][0]['locator']={}
            elif mutation=='quote':changed['obligations'][-1]['author_verbatim']='Different advice'
            elif mutation=='extra':changed['obligations'].append(copy.deepcopy(changed['obligations'][-1]))
            else:changed['meta']['other']='changed'
            with self.subTest(mutation=mutation),self.assertRaises(ValueError):
                epoch.qualify_reference_policy_append(previous,changed)

    def test_policy_epoch_is_one_way_and_does_not_rewrite_batch_origins(self):
        record=dict(current_registry_sha256=epoch.REFERENCE_POLICY,
            compatible_epochs=[epoch.LEGACY,epoch.RESTORED,epoch.REFERENCE_POLICY])
        with patch.object(epoch,'bridge',return_value=record):
            for prior in (epoch.LEGACY,epoch.RESTORED):
                self.assertTrue(epoch.permits_fjord_checkpoint(prior,epoch.REFERENCE_POLICY))
                self.assertFalse(epoch.permits_fjord_checkpoint(epoch.REFERENCE_POLICY,prior))
            self.assertTrue(epoch.permits_fjord_checkpoint(epoch.LEGACY,epoch.RESTORED))
            self.assertFalse(epoch.permits_fjord_checkpoint(epoch.RESTORED,'unknown'))
            with self.assertRaises(ValueError):epoch.require_fjord_epoch('unknown')

    def test_grouped_append_checks_each_row_and_mixed_line_endings(self):
        current = json.loads(epoch.geography_predecessor((epoch.HERE / 'REGISTRY.json').read_bytes()))
        group, last = epoch.recovery_steps()[-2:]
        prior = epoch._restore_group(current, last, epoch.ROOT)
        self.assertEqual(hashlib.sha256(prior).hexdigest(), group['current_registry_sha256'])
        for row in group['rows']:
            with self.subTest(row=row['obligation_id']):
                changed = json.loads(prior)
                target = next(r for r in changed['obligations'] if r['obligation_id'] == row['obligation_id'])
                target['decision'] += ' changed'
                with self.assertRaisesRegex(ValueError, 'Recovery decision changed'):
                    epoch._restore_group(changed, group, epoch.ROOT)
        damaged = dict(last, prior_suffix=last['prior_suffix'].replace('\n', '\r\n'))
        live = json.loads(epoch.geography_predecessor((epoch.HERE / 'REGISTRY.json').read_bytes()))
        with self.assertRaisesRegex(ValueError, 'Prior terrain registry bytes changed'):
            epoch._restore_group(live, damaged, epoch.ROOT)

    def test_live_policy_transition_recovers_exact_previous_registry(self):
        record=json.loads((epoch.HERE/'records/CARVER_READINESS_REGISTRY_APPEND_2026-11-29.json').read_text(encoding='utf-8'))
        raw=(epoch.HERE/'REGISTRY.json').read_bytes()
        raw,_=epoch.recovery_predecessor(raw)
        previous=epoch.reference_policy_predecessor(raw,record)
        self.assertEqual(len(previous['obligations']),430)
        changed=json.loads(raw);changed['obligations'][0]['locator']={}
        with self.assertRaises(ValueError):epoch.reference_policy_predecessor(json.dumps(changed).encode(),record)

    def test_live_recovery_chain_preserves_policy_and_is_one_way(self):
        raw=(epoch.HERE/'REGISTRY.json').read_bytes()
        recovered,epochs=epoch.recovery_predecessor(raw)
        self.assertEqual(hashlib.sha256(recovered).hexdigest(),epoch.REFERENCE_POLICY)
        self.assertEqual(len(json.loads(recovered)['obligations']),431)
        live=hashlib.sha256(raw).hexdigest()
        self.assertEqual(epoch.bridge()['current_registry_sha256'],live)
        for prior in epochs[:-1]:
            self.assertFalse(epoch.permits_fjord_checkpoint(prior,live))
            self.assertFalse(epoch.permits_fjord_checkpoint(live,prior))
        changed=json.loads(raw);changed['obligations'][0]['locator']={}
        with self.assertRaises(ValueError):epoch.recovery_predecessor(json.dumps(changed).encode())

    def test_mixed_amendment_preserves_historical_compatibility_only(self):
        raw = (epoch.HERE/'REGISTRY.json').read_bytes()
        current = json.loads(raw)['obligations']
        prior = json.loads(epoch.geography_predecessor(raw))['obligations']
        step = epoch.geography_transition()
        self.assertEqual([r['obligation_id'] for r in current[len(prior):]], step['added'])
        self.assertEqual([r['obligation_id'] for r,p in zip(current,prior) if r != p], step['amended'])
        self.assertTrue(epoch.permits_fjord_checkpoint(epoch.REFERENCE_POLICY, step['previous_registry_sha256']))
        self.assertTrue(epoch.permits_fjord_checkpoint(step['current_registry_sha256'], step['current_registry_sha256']))
        with self.assertRaises(ValueError):
            epoch.geography_predecessor(raw + b' ')

    def test_recovery_source_tamper_cannot_be_compatibility(self):
        raw=(epoch.HERE/'REGISTRY.json').read_bytes()
        steps=epoch.recovery_steps()
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises((OSError,ValueError)):
                epoch.recovery_predecessor(raw,steps,root)

    def source_transition(self,root,text,quote,mode=None):
        source=root/'source.txt';source.write_text(text,encoding='utf-8')
        previous=dict(meta=dict(counts={}),obligations=[])
        row=dict(obligation_id='audit',author_verbatim=quote)
        current=dict(meta=dict(counts={'rows':1}),obligations=[row])
        encode=lambda value:(json.dumps(value,indent=1,ensure_ascii=False)+'\n').encode()
        before=encode(previous);after=encode(current)
        step=dict(previous_registry_sha256=hashlib.sha256(before).hexdigest(),
            current_registry_sha256=hashlib.sha256(after).hexdigest(),
            row_sha256=hashlib.sha256(json.dumps(row,sort_keys=True,ensure_ascii=False).encode()).hexdigest(),
            obligation_id='audit',source_file='source.txt',source_line=1,
            source_identity=file_identity(source),author_verbatim=quote,prior_counts={},
            prior_serialization=dict(indent=1,ensure_ascii=False,trailing_newline=True,newline='\n'))
        if mode is not None:step['source_mode']=mode
        return before,after,step

    def test_multiline_audit_source_is_exact(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);text='First instruction\nSecond instruction\n'
            before,after,step=self.source_transition(root,text,text,'whole_file')
            with patch.object(epoch,'REFERENCE_POLICY',hashlib.sha256(before).hexdigest()):
                recovered,_=epoch.recovery_predecessor(after,[step],root)
                self.assertEqual(recovered,before)
                (root/'source.txt').write_text(text+'Added instruction\n',encoding='utf-8')
                with self.assertRaisesRegex(ValueError,'author source changed'):
                    epoch.recovery_predecessor(after,[step],root)

    def test_line_source_keeps_quote_marker_and_rejects_unknown_mode(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name)
            for text,mode,valid in [('> Instruction\n',None,True),
                                    ('Instruction\n',None,False),
                                    ('> Instruction\n','unknown',False)]:
                with self.subTest(text=text,mode=mode):
                    before,after,step=self.source_transition(root,text,'Instruction',mode)
                    with patch.object(epoch,'REFERENCE_POLICY',hashlib.sha256(before).hexdigest()):
                        if valid:
                            self.assertEqual(epoch.recovery_predecessor(after,[step],root)[0],before)
                        else:
                            with self.assertRaises(ValueError):
                                epoch.recovery_predecessor(after,[step],root)

    def test_plain_author_sources_are_exact_and_tamper_evident(self):
        cases=[('Instruction\n','plain_line',True),
               ('Author answer: Instruction\n','answer_line',True),
               ('> Instruction\n','plain_line',False),
               ('Instruction\n','answer_line',False),
               ('Assistant answer: Instruction\n','answer_line',False)]
        for text,mode,valid in cases:
            with self.subTest(mode=mode,text=text),tempfile.TemporaryDirectory() as name:
                root=Path(name)
                before,after,step=self.source_transition(root,text,'Instruction',mode)
                with patch.object(epoch,'REFERENCE_POLICY',hashlib.sha256(before).hexdigest()):
                    if not valid:
                        with self.assertRaises(ValueError):
                            epoch.recovery_predecessor(after,[step],root)
                        continue
                    self.assertEqual(epoch.recovery_predecessor(after,[step],root)[0],before)
                    (root/'source.txt').write_text(text+'Unapproved addition\n',encoding='utf-8')
                    with self.assertRaisesRegex(ValueError,'author source changed'):
                        epoch.recovery_predecessor(after,[step],root)

    def test_unrecorded_future_append_is_still_rejected(self):
        current=json.loads((epoch.HERE/'REGISTRY.json').read_bytes())
        current['obligations'].append(dict(obligation_id='unapproved-future'))
        with self.assertRaisesRegex(ValueError,'Unknown recovery registry epoch'):
            epoch.recovery_predecessor(json.dumps(current).encode())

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
