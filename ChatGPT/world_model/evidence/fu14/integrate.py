"""Apply the approved exact v2 scope release without changing numerical code."""
from pathlib import Path
R=Path(__file__).resolve().parents[4]
def replace(rel,old,new):
    p=R/rel;raw=p.read_bytes();a=old.encode();b=new.encode()
    if b'\r\n' in raw:a=a.replace(b'\n',b'\r\n');b=b.replace(b'\n',b'\r\n')
    assert raw.count(a)==1,rel
    p.write_bytes(raw.replace(a,b))
replace('ChatGPT/world_model/district_carver.py','''    # The one full-size attempt exposed infeasible initialization. Keep the
    # existing component ceiling until a replacement construction is proved;
    # a new profile hash alone must not release another full-size attempt.
    component_limits=real_plains.district_execution_limits(scope['main_shape'],p['metric_frame'],None)
    require(limits[0]<=component_limits[0] and limits[1]<=component_limits[1],
        'Full-size construction held pending finite-cut and fixed-outflow feasibility proof')''','''    # Default and legacy real routes remain held. Only the explicitly approved
    # requested-path scope can exceed the component ceiling; a new hash alone
    # is not a release. The owned launcher enforces fresh complete local tests.
    component_limits=real_plains.district_execution_limits(scope['main_shape'],p['metric_frame'],None)
    if limits[0]>component_limits[0] or limits[1]>component_limits[1]:
        release=request.get('requested_guard_amendment')
        require(bounded and isinstance(release,dict) and approval.get('scope_release')==release
            and approval.get('full_suite_required_before_constructor') is True,
            'Full-size construction held without explicit requested-path scope release')
        flags={'real_unit_v2_only','exact_author_approved_request_required',
            'legacy_real_unit_v1_stays_held','full_lp_production_stays_held'}
        counts=dict(main_cells=limits[0],chart_cells=limits[1],
            unchanged_default_component_max_cells=component_limits[0],
            unchanged_default_chart_max_cells=component_limits[1])
        exact_keys(release,flags|set(counts),'scope release')
        require(all(release[k] is True for k in flags) and all(
            type(release[k]) is int and release[k]==v for k,v in counts.items()),
            'Invalid requested-path scope release bounds')
        require(p['inputs']['terrain']==request.get('terrain')
            and interface['inputs']['support']==request.get('support'),
            'Changed approved real terrain/support identity')
        checked(request['terrain']);checked(request['support'])''')
replace('ChatGPT/world_model/tests/test_scoped_requested_execution.py',
    'from world_model.district_carver import REAL_BOUNDED_CODE_PATHS, bounded_stage_budget, execute',
    'from world_model.district_carver import REAL_BOUNDED_CODE_PATHS, bounded_stage_budget, execute, validate_real_authority')
replace('ChatGPT/world_model/tests/test_scoped_requested_execution.py',
    "            self.assertFalse((root/'big').exists())\n            approval['execution_authorized']=False;save('approval.json',approval)",
    """            self.assertFalse((root/'big').exists())
            # Release validation is metadata-only: no large arrays/constructor.
            release=dict(real_unit_v2_only=True,main_cells=11864181,chart_cells=12306987,
                exact_author_approved_request_required=True,unchanged_default_component_max_cells=262144,
                unchanged_default_chart_max_cells=1048576,legacy_real_unit_v1_stays_held=True,
                full_lp_production_stays_held=True)
            released=dict(big,requested_guard_amendment=release,terrain=item('terrain.npz'),support=item('support.npz'))
            save('released_request.json',released)
            released_approval=dict(approval,request=item('released_request.json'),scope_release=release,
                full_suite_required_before_constructor=True)
            save('released_approval.json',released_approval)
            released_profile=dict(p,metric_frame=bigf,authority=dict(request=item('released_request.json'),approval=item('released_approval.json')))
            _,_,accepted=validate_real_authority(released_profile,root)
            self.assertEqual(accepted['main_shape'],[4179,2839])
            self.assertEqual(accepted['chart_shape'],[4257,2891])
            for bad in (None,dict(release,main_cells=11864180)):
                save('released_approval.json',dict(released_approval,scope_release=bad))
                changed=dict(released_profile,authority=dict(released_profile['authority'],approval=item('released_approval.json')))
                with self.assertRaisesRegex(ContractError,'Full-size construction held'):validate_real_authority(changed,root)
            save('released_approval.json',released_approval)
            for key,value in (('real_unit_v2_only',1),('main_cells',11864181.0),('unchanged_default_component_max_cells',999999)):
                bad_release=dict(release,**{key:value});bad_request=dict(released,requested_guard_amendment=bad_release)
                save('invalid_release_request.json',bad_request)
                save('invalid_release_approval.json',dict(released_approval,request=item('invalid_release_request.json'),scope_release=bad_release))
                changed=dict(released_profile,authority=dict(request=item('invalid_release_request.json'),approval=item('invalid_release_approval.json')))
                with self.assertRaisesRegex(ContractError,'scope release bounds'):validate_real_authority(changed,root)
            with self.assertRaisesRegex(ContractError,'recipe'):validate_real_authority(dict(released_profile,seed=10),root)
            with self.assertRaisesRegex(ContractError,'terrain/support'):
                validate_real_authority(dict(released_profile,inputs=dict(p['inputs'],terrain=item('support.npz'))),root)
            control_bytes=(root/'controls.npz').read_bytes();(root/'controls.npz').write_bytes(control_bytes+b'changed')
            with self.assertRaisesRegex(ContractError,'identity'):validate_real_authority(released_profile,root)
            (root/'controls.npz').write_bytes(control_bytes)
            request_bytes=(root/'released_request.json').read_bytes();(root/'released_request.json').write_bytes(request_bytes+b' ')
            with self.assertRaisesRegex(ContractError,'identity'):validate_real_authority(released_profile,root)
            (root/'released_request.json').write_bytes(request_bytes)
            approval['execution_authorized']=False;save('approval.json',approval)""")
print('Approved v2 scope branch and refusal regressions installed; defaults and numerical source unchanged.')
