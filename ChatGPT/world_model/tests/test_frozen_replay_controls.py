"""Gate, consumer and restart contracts. Only the live terrain source read is substituted."""
from copy import deepcopy
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from world_model import frozen_replay as consumer, frozen_replay_controls as controls
from world_model.obligations import obligations_gate as gate
from world_model.safe_io import file_identity, load_json
from world_model.tests.test_obligations_gate import row


def installed(size):
    return load_json(controls.REPO/controls.profile_path(size))


class FrozenReplay(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.registry = self.folder/'registry.json'
        self.rows = [row(controls.PROXY, 'NOT_CARRIED', [4081, 3742, 4096, 3744]),
                     row(controls.RIVER, 'STAGED_CONTROL', controls.ENVELOPE)]
        self.rows[1]['locator'] = dict(type='bboxes', yxyx_list=[controls.ENVELOPE])
        registry = gate.Registry
        self.enterContext(patch.object(gate, 'Registry', side_effect=lambda root, path: registry(root, self.registry)))
        self.enterContext(patch.object(controls, 'build_input', side_effect=lambda root, size: installed(size)))

    def gate(self, size='small', request=None, **options):
        self.registry.write_text(json.dumps(dict(obligations=self.rows)), encoding='utf8')
        args = dict(worker=controls.REPO/controls.CONSUMER, job=size+'_r1', check_only=True)
        return gate.evaluate(self.folder, controls.declaration(size) if request is None else request,
                             **(args | options))

    def test_both_exact_boxes_signed_fields_and_positive(self):
        for size, front, plain, shared in (
            ('small', [4086,3742,4095,3744], [4085,3757,4095,3765], 50),
            ('large', [4081,3742,4096,3744], [4081,3753,4096,3765], 75)):
            ok, record = self.gate(size)
            self.assertTrue(ok, record['refusals'])
            receipt = record['replay_input']
            self.assertEqual([r['bbox'] for r in record['regions']], [front, plain])
            self.assertEqual(receipt['registration']['plain']['halo_subcells'], 1)
            geo = receipt['collision']
            self.assertEqual((geo['descending_plate'], geo['overriding_plate'], geo['dip']), ('Lishan','Palantine','east'))
            self.assertEqual(geo['ranges']['LP-R05'], dict(district='LP-E008', range_id=5, front_bearing_deg=270))
            self.assertEqual(geo['contact']['role'], 'hinterland')
            self.assertFalse(geo['contact']['apply_collision_front'])
            self.assertEqual(receipt['archived_front']['front_placement']['status'], 'fail')
            self.assertEqual((receipt['plain_river_envelope_cells'], receipt['plain_authored_segments'],
                              receipt['plain_fitted_parts']), (shared, 0, 0))
            p = installed(size)['positive']
            self.assertEqual(p['guide_yx'], [[4006,x] for x in range(3725,3729)])
            self.assertEqual(p['authored']['mega_river_segment_index'], [[12,0]])
            self.assertEqual(p['authored']['mega_river_segment_yx'], [[[4005.5133827,3724.6565364],[4005.5133827,3728.5]]])
            self.assertEqual(p['authored']['mega_river_segment_fraction'], [[0.,0.30944086159586487]])
            edge, = p['edges']
            self.assertEqual((edge['id'], edge['system_id'], edge['flow']['upstream_node'], edge['flow']['downstream_node']),
                             ('ink-07-e01','system-06','ink-07-n01','ink-07-n02'))
            self.assertEqual(self.gate(size)[1]['replay_input'], receipt)

    def test_original_refusals_other_rulings_and_hold(self):
        d = controls.declaration('small')
        plain = {k: v for k, v in d.items() if k != 'replay_control'}
        ok, rec = self.gate(request=plain, worker=None)
        self.assertFalse(ok)
        self.assertEqual([r['blocking'] for r in rec['results']], [[controls.PROXY], [controls.RIVER]])
        self.assertFalse(self.gate(request=plain)[0])
        for options in (dict(worker='different.py'), dict(job='large_r1'), dict(command=['unrelated']),
                        dict(check_only=False)):
            self.assertFalse(self.gate(**options)[0])
        self.rows.append(row('other', 'NOT_CARRIED', d['regions'][0]['bbox']))
        ok, rec = self.gate()
        self.assertFalse(ok)
        self.assertFalse(rec['input_check_passed'])
        self.assertEqual(rec['results'][0]['blocking'], ['other'])

    def test_declaration_and_installed_control_cannot_be_substituted(self):
        d = controls.declaration('small')
        for k, v in dict(case='east_large', bounds=controls.CASES['large'], regions=d['regions'][:1],
                         replay_control=controls.profile_path('large').as_posix(), control_sha256=controls.IDENTITIES['small'],
                         accept=[dict(obligation_id=controls.RIVER, reason='carried in the input', authority='D-112')]).items():
            self.assertFalse(self.gate(request=d | {k: v})[0], k)
        shifted = deepcopy(d)
        shifted['regions'][1]['bbox'][0] += .25
        self.assertFalse(self.gate(request=shifted)[0])
        with patch.object(controls, 'REPO', self.folder):
            with self.assertRaises(FileNotFoundError):
                controls.read_control(self.folder, 'small', d)
            profile = self.folder/controls.profile_path('small')
            profile.parent.mkdir(parents=True)
            profile.write_bytes((controls.MODEL/'profiles'/profile.name).read_bytes() + b' ')
            with self.assertRaisesRegex(ValueError, 'companion identity'):
                controls.read_control(self.folder, 'small', d)
        for section, key, value in [('collision','dip','west'), ('collision','descending_plate','Palantine'),
                                    ('positive','edges',[]), ('sources', 'signed-source', 'wrong')]:
            changed = installed('small')
            changed[section][key] = value
            with patch.object(controls, 'build_input', return_value=changed):
                self.assertFalse(self.gate()[0])

    def test_equal_count_relocated_envelope_is_refused(self):
        # Both strips cover 5 of the small plain's 8 columns.
        self.rows[1]['locator']['yxyx_list'] = [[4016, 3700, 4157, 3762]]
        ok, record = self.gate()
        self.assertFalse(ok)
        self.assertTrue(any('envelope placement differs' in why for why in record['refusals']))

    def test_consumer_rechecks_gate_and_cannot_execute_from_check_only(self):
        ok, record = self.gate()
        self.assertTrue(ok)
        record.update(allowed=False, registry_sha256=file_identity(controls.MODEL/'obligations/REGISTRY.json')['sha256'])
        self.assertEqual(consumer.consumer_input(self.folder, 'small', record)[1], record['replay_input'])
        for bad in (dict(allowed=True, regions=record['regions']),
                    record | dict(replay_input=dict(control_sha256=controls.IDENTITIES['small'])),
                    record | dict(replay_input=self.gate('large')[1]['replay_input'])):
            with self.assertRaises(ValueError):
                consumer.consumer_input(self.folder, 'small', bad)
        receipt_file = self.folder/'precheck.json'
        with patch.dict(os.environ, CEAROI_OBLIGATIONS_RECORD=str(receipt_file)):
            receipt_file.write_text(json.dumps(record))
            with self.assertRaisesRegex(RuntimeError, 'did not allow'):
                consumer.replay(self.folder, self.folder/'small_r1/w', 'small')
            receipt_file.write_text(json.dumps(record | dict(allowed=True, execution_held=False)))
            with self.assertRaisesRegex(ValueError, 'Live gate refuses'):
                consumer.replay(self.folder, self.folder/'small_r1/w', 'small')

    def test_both_orders_and_interrupted_restart_read_saved_component_inputs(self):
        from world_model.evidence.ja21.candidate import dispatch_saved
        class Interrupted(Exception):
            pass
        def stop(_):
            raise Interrupted()
        for size in controls.CASES:
            control, receipt = controls.read_control(self.folder, size, controls.declaration(size))
            jobs = {d: lambda: (np.full((2,3), 1.), {}, {}) for d in consumer.DISTRICTS}
            forward = tuple(jobs)
            reverse = forward[::-1]
            saved = []
            for name, order in (('forward', forward), ('reverse', reverse), ('restart', reverse)):
                output = self.folder/(size+name)
                output.mkdir()
                if name == 'restart':
                    with self.assertRaises(Interrupted):
                        consumer.dispatch_with_inputs(dispatch_saved, control, receipt, output, jobs, order=forward, on_saved=stop)
                _, records, built = consumer.dispatch_with_inputs(dispatch_saved, control, receipt, output, jobs,
                                                                  order=order, resume=name=='restart')
                self.assertEqual(built, [forward[1]] if name=='restart' else list(order))
                saved.append({d: r['replay_input'] for d,r in records.items()})
                self.assertEqual(consumer.saved_inputs(output, control, receipt), saved[-1])
            self.assertEqual(saved, [saved[0]]*3)
            self.assertEqual(saved[0][forward[1]]['control_sha256'], controls.IDENTITIES[size])
            bad = load_json(output/'FRONT.json')
            bad['replay_input']['control_sha256'] = '0'*64
            (output/'FRONT.json').write_text(json.dumps(bad))
            with self.assertRaisesRegex(ValueError, 'different replay input'):
                consumer.saved_inputs(output, control, receipt)
            with self.assertRaisesRegex(ValueError, 'different replay input'):
                consumer.dispatch_with_inputs(dispatch_saved, control, receipt, output, jobs, order=reverse, resume=True)
            missing = self.folder/(size+'_missing')
            missing.mkdir()
            with self.assertRaisesRegex(ValueError, 'missing its saved front receipt'):
                consumer.dispatch_with_inputs(dispatch_saved, control, receipt, missing, jobs, order=reverse, resume=True)
