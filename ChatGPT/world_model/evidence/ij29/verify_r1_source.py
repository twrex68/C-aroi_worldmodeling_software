"""Rebuild the inland panels in the reverse order and compare every saved field with the installed unit."""
import argparse
import os
from pathlib import Path
import tempfile
import traceback
import numpy as np
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from census import HERE,POLICY,save
from build import run as rebuild

def verify(work,out):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    record=load_json(HERE/'export_r1/out/PUBLISHED.json');product=record['product']
    declared.require_inside('lp',product['native_bbox'],root=root)
    store=Path(load_json(POLICY)['destination']);meta=store/record['receipt']['manifest']
    assert file_identity(meta)['sha256']==record['receipt']['sha256']
    installed=store/product['receiver_and_restart'];commit=load_json(meta)
    assert file_identity(installed)==commit['files'][product['receiver_and_restart']]
    source=load_json(store/product['construction']);work.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=work) as temp:
        tmp=Path(temp)
        rebuild(tmp,contact_record=HERE/'census_r1/out/CONTACT.json',inland_first=True)
        again=load_json(tmp/'BUILD.json')
        for key in ('panels','frame','joined_frame','metrics','routes','area_km2','source_receivers_bit_exact'):
            assert again[key]==source[key],key
        with np.load(installed) as a,np.load(tmp/'INLAND.npz') as b:
            assert a.files==b.files
            for key in a.files:assert np.array_equal(a[key],b[key],equal_nan=True),key
            names=a.files
    save(out/'VERIFIED.json',dict(status='PASS',active_registry_sha256=declared.record()['registry_sha256'],
        source_release=product['source_release'],installed_release=record['receipt']['manifest'],readback_identity=file_identity(installed),
        matched_fields=names,construction_order=['landward panel first','seaward panel second'],matched_all_heights_receivers_and_outlets=True,
        matched_panel_and_full_metrics=True,dry_samples=product['dry_samples'],dry_area_km2=product['dry_area_km2']))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--work',type=Path,required=True)
    a,_=p.parse_known_args();a.out.mkdir(exist_ok=True,parents=True)
    try:verify(a.work,a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
