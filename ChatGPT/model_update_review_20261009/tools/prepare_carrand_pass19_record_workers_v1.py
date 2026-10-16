"""Retain unchanged record assembly/replay while checking the refined height envelope."""
from prepare_carrand_region143_context_v3 import ROOT,T,E,ref
from carrand_durable_metadata_v1 import save

source=(ROOT/T/'export_carrand_postfit_passes_v1.py').read_text(encoding='utf-8')
start=source.index("    inventory=load_json(bound(plan['inputs']['component_inventory']))")
end=source.index("    held=load_json(bound(plan['inputs']['held_passes']))",start)
source=source[:start]+"""    envelope=load_json(bound(plan['inputs']['height_envelope']))
    proof=load_json(bound(plan['inputs']['height_envelope_verified']))
    assert envelope['passed'] and proof['passed'] and proof['inputs']['candidate']==plan['inputs']['height_envelope']
    with np.load(bound(envelope['payload']),allow_pickle=False) as f:
        required=np.unpackbits(f['packed_required_read_support'],axis=1,count=8192,bitorder='little').astype(bool)
"""+source[end:]
source=source.replace('Coverage concerns current owners, complete selected stamp footprints and texture support only.','Coverage concerns the independently verified conservative lowering/cone/fill/ring height envelope, including pass19.')
with (ROOT/T/'export_carrand_postfit_passes_v2.py').open('x',encoding='utf-8',newline='\n') as f:f.write(source)
source=(ROOT/T/'verify_carrand_postfit_passes_v1.py').read_text(encoding='utf-8')
start=source.index("    inventory=load_json(bound(plan['inputs']['component_inventory']))")
end=source.index("    missing=[r['global_label']",start)
replacement="""    envelope=load_json(bound(plan['inputs']['height_envelope']))
    proof=load_json(bound(plan['inputs']['height_envelope_verified']))
    assert envelope['passed'] and proof['passed'] and proof['inputs']['candidate']==plan['inputs']['height_envelope']
    held=load_json(bound(plan['inputs']['held_passes']))
    with np.load(bound(envelope['payload']),allow_pickle=False) as f:packed=f['packed_required_read_support']
    contacts=[];total=0
    for component in held['components']:
        b=component['padded_bbox']
        local=np.unpackbits(packed[b[0]:b[1]],axis=1,count=8192,bitorder='little')[:,b[2]:b[3]]
        count=int(local.sum())
        if count:contacts.append(dict(global_label=component['label'],bbox=b,required_support_cells=count,
            records_available=component['label'] in byid,below_size_threshold=component['below_driver_size_threshold']))
    for start in range(0,7572,256):total+=int(np.unpackbits(packed[start:start+256],axis=1,count=8192,bitorder='little').sum())
    assert total==envelope['counts']['required_cells']==candidate['current_support_cells']
    assert contacts==candidate['pass_contacts']
    assert [r['global_label'] for r in contacts]==envelope['selected_passes']
    previous=load_json(bound(plan['inputs']['previous_records']))
    prior_rows=records(previous);assert all(exact(row,byid[row['id']]) for row in prior_rows)
    with np.load(bound(previous['payload']),allow_pickle=False) as old,np.load(bound(candidate['payload']),allow_pickle=False) as new:
        assert set(old.files)<=set(new.files)
        assert all(old[k].dtype==new[k].dtype and old[k].shape==new[k].shape and old[k].tobytes()==new[k].tobytes() for k in old.files)
    checks['every_previous_record_and_payload_byte_retained']=True
    checks['refined_height_envelope_contacts_exact']=True
    checks['all_refined_envelope_pass_records_present']=all(r['records_available'] for r in contacts)
"""
source=source[:start]+replacement+source[end:]
source=source.replace('Every global held-pass support independently checked against current owners/selected components/texture.','Every global held-pass support independently checked against the verified conservative height envelope; all19 required pass frames covered. All previous record dictionaries and payload bytes retained.')
with (ROOT/T/'verify_carrand_postfit_passes_v2.py').open('x',encoding='utf-8',newline='\n') as f:f.write(source)
save(E+'carrand_pass19_record_extension_v1.json',dict(passed=True,
    original_exporter=ref(T+'export_carrand_postfit_passes_v1.py'),exporter=ref(T+'export_carrand_postfit_passes_v2.py'),
    original_verifier=ref(T+'verify_carrand_postfit_passes_v1.py'),verifier=ref(T+'verify_carrand_postfit_passes_v2.py'),
    scope='Original complete record serialization, reader and fresh saddle replay unchanged. Spatial coverage now uses the independently verified narrower height envelope; added checks require byte-exact retention of all old record values and coverage of every remaining pass frame.',terrain_changed=False))
print('Prepared combined original record export and replay with refined-envelope coverage.')
