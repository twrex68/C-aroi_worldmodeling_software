"""Versioned full-pack readers; preserve installed and earlier candidates."""
import ast
from pathlib import Path

R=Path(__file__).resolve().parents[3]
T=R/'ChatGPT/model_update_review_20261009/tools'
C=R/'ChatGPT/model_update_review_20261009/terrain_candidates_v2'


def publish(path, text):
    ast.parse(text)
    with path.open('x',encoding='utf-8',newline='') as f:
        f.write(text)


old=(T/'carrand_receiving_seals_v2.py').read_text(encoding='utf-8')
old=old.replace('from carrand_bounded_job_v1 import ROOT, file_identity',
    'from carrand_bounded_job_v1 import ROOT, file_identity\nfrom carrand_control_pack_v1 import ControlPack')
anchor="    for key, actual in [('control_npz', supplied), ('control_json', supplied.with_suffix('.json'))]:\n        if file_identity(actual)['sha256'] != record[key]['sha256']:\n            raise ValueError('Receiving-seal contract is bound to a different control pack')"
replacement="""    if 'control_manifest' in record:
        if file_identity(supplied)['sha256'] != record['control_manifest']['sha256']:
            raise ValueError('Receiving-seal contract is bound to a different full control pack')
        pack = ControlPack(json.loads(supplied.read_text(encoding='utf-8')))
        pack.close()  # Validate every immutable part before admitting any cell.
    else:
        for key, actual in [('control_npz', supplied), ('control_json', supplied.with_suffix('.json'))]:
            if file_identity(actual)['sha256'] != record[key]['sha256']:
                raise ValueError('Receiving-seal contract is bound to a different control pack')"""
assert old.count(anchor)==1
publish(T/'carrand_receiving_seals_v3.py',old.replace(anchor,replacement))
source=(C/'l3_uplift_field_v28_carrand.py').read_text(encoding='utf-8')
assert 'import carrand_receiving_seals_v2 as RECEIVING_SEALS' in source
publish(C/'l3_uplift_field_v29_carrand.py',source.replace('import carrand_receiving_seals_v2 as RECEIVING_SEALS','import carrand_receiving_seals_v3 as RECEIVING_SEALS'))
glacial=(C/'l3_glacial_v14_carrand.py').read_text(encoding='utf-8')
glacial=glacial.replace('import carrand_receiving_seals_v2 as RECEIVING_SEALS',
    'import carrand_receiving_seals_v3 as RECEIVING_SEALS\nimport carrand_control_pack_v1 as CONTROL_PACK')
anchor='''        json_path = ctrl_path.with_suffix(".json")
        cdz = np.load(ctrl_path)
        cdesign = json.loads(json_path.read_text(encoding="utf-8"))'''
replacement='''        cdz, cdesign, complete_control_pack = CONTROL_PACK.open_control(ctrl_path)
        json_path = ctrl_path if complete_control_pack else ctrl_path.with_suffix(".json")'''
assert glacial.count(anchor)==1
glacial=glacial.replace(anchor,replacement)
anchor='''            st = feat["stations"]'''
assert glacial.count(anchor)==1
glacial=glacial.replace(anchor,'''            if complete_control_pack:
                CONTROL_PACK.require_supported_centres(cy, cx, (H, W), fid)
            st = feat["stations"]''')
anchor='''        sculpt_ctrl = (RECEIVING_SEALS.admitted_domain'''
assert glacial.count(anchor)==1
glacial=glacial.replace(anchor,'''        cdz.close()
        sculpt_ctrl = (RECEIVING_SEALS.admitted_domain''')
publish(C/'l3_glacial_v15_carrand.py',glacial)
print('Prepared C29/glacial15/helper3; original candidates unchanged. Complete-pack cropped runs refuse incomplete terrain context.')
