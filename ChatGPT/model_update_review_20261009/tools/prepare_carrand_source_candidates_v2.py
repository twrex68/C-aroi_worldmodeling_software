"""Create opt-in source candidates from pinned existing terrain producers.

No producer is run and the historical medium chain is not changed. Exact patch
sites are required; retained originals and generated successors are both bound.
"""
from pathlib import Path
import ast
import hashlib
import json

ROOT=Path(__file__).resolve().parents[3]
DEST=ROOT/'ChatGPT/model_update_review_20261009/terrain_candidates_v2'


def change(text,old,new):
    if text.count(old)!=1:raise ValueError('Patch site not unique: '+old[:90])
    return text.replace(old,new)


def main():
    DEST.mkdir(exist_ok=True)
    prelude='''import numpy as np
import sys as _carrand_sys
_carrand_root = Path(__file__).resolve().parents[3]
_carrand_sys.path.insert(0, str(_carrand_root / "v3_new_world/modeling/scripts"))
_carrand_sys.path.insert(0, str(_carrand_root / "ChatGPT/model_update_review_20261009/tools"))
import carrand_source_support_v2 as CARRAND
'''.rstrip()
    rows=[]
    for oldname,newname in (('l3_uplift_field_v25.py','l3_uplift_field_v26_carrand.py'),
        ('l3_mountain_lem_v43.py','l3_mountain_lem_v44_carrand.py'),
        ('l3_seam_grade_v7.py','l3_seam_grade_v8_carrand.py'),
        ('l3_plains_stage_v9.py','l3_plains_stage_v10_carrand.py')):
        source=ROOT/'v3_new_world/modeling/scripts'/oldname
        text=source.read_text(encoding='utf-8');oldtext=text
        text=change(text,'import numpy as np',prelude)
        if 'uplift_field' in oldname:
            text=change(text,'    a = ap.parse_args()',
                '    ap.add_argument("--carrand-source-support", default=None, help="Explicit registered land/water source support pack; pilot candidate, requires downstream carry")\n    a = ap.parse_args()')
            start=text.index('    np.savez_compressed(out / f"{slug}_uplift_field.npz"')
            end=text.index('\n    rep = dict(',start)
            save=text[start:end]
            arguments=save[save.index('u_shape=u'):].rstrip()
            if not arguments.endswith(')'):raise ValueError('Stage C save changed')
            arguments=arguments[:-1]
            block='    carrand_fields = dict('+arguments+')\n'
            block+='    carrand_support = CARRAND.load_pack(a.carrand_source_support, cls.shape) if a.carrand_source_support else None\n'
            block+='    carrand_fields, carrand_report = CARRAND.rebase_stage_c(carrand_fields, z_rec, cls, carrand_support)\n'
            block+='    zs = carrand_fields["z_start"]\n'
            block+='    np.savez_compressed(out / f"{slug}_uplift_field.npz", **carrand_fields)'
            text=text[:start]+block+text[end:]
            text=change(text,'    rep["stamp_base_rise_v25"] = sbr_rep','    rep["stamp_base_rise_v25"] = sbr_rep\n    if carrand_report: rep["carrand_source_support"] = carrand_report')
        elif 'mountain_lem' in oldname:
            line='    z_rec = np.load(RF / part / f"{slug}_elev_feathered.npy")[sw].astype(np.float32)'
            text=change(text,line,line+'\n    z_rec = CARRAND.reference_from_field(F, sw, z_rec)\n    carrand_feature_shift = CARRAND.feature_shift_from_field(F, sw)')
            text=change(text,'UPL_ISL_PRE * upeak[mi] - zs[mi]',
                'CARRAND.island_pre_target(upeak[mi], UPL_ISL_PRE, None if carrand_feature_shift is None else carrand_feature_shift[mi]) - zs[mi]')
        elif 'seam_grade' in oldname:
            line='    z_rec = np.asarray(np.load(prt / f"{slug}_elev_feathered.npy", mmap_mode="r")[sw], np.float32)'
            text=change(text,line,line+'\n    z_rec = CARRAND.reference_from_field(F, sw, z_rec)')
        else:
            line='    z_rec = np.load(RF / part / f"{slug}_elev_feathered.npy")[sw].astype(np.float32)'
            text=change(text,line,line+'\n    carrand_original_reference = z_rec\n    z_rec = CARRAND.reference_from_field(F, sw, z_rec)')
            text=change(text,'    feather_band = np.asarray(z_pre[sw]) != z_rec',
                '    feather_band = np.asarray(z_pre[sw]) != carrand_original_reference')
            line='    z13 = np.load(h13 / f"{slug}_elev_v13.npy")[sw].astype(np.float32)'
            text=change(text,line,line+'\n    z13 = CARRAND.plain_base_from_field(F, sw, z13)')
        ast.parse(text)
        dest=DEST/newname
        with dest.open('x',encoding='utf-8',newline='\n') as f:f.write(text)
        rows.append(dict(original=dict(path=source.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(source.read_bytes()).hexdigest()),
            candidate=dict(path=dest.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(dest.read_bytes()).hexdigest()),
            scope='Source input/carry candidate only; no whole-stage or whole-chain numerical acceptance.'))
    out=DEST/'CARRAND_SOURCE_CANDIDATES_v2.json'
    with out.open('x',encoding='utf-8') as f:json.dump(dict(schema='carrand-source-candidates-v2',producers=rows,installed_in_production_chain=False),f,indent=2);f.write('\n')
    print('Created four opt-in source candidates; originals and production chain unchanged.')


if __name__=='__main__':main()
