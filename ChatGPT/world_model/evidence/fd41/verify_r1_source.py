"""Reopen the retained local fjord pair against the original signed controls."""
import os
from pathlib import Path
import sys

import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'fd40'))
from verify_face import (District, FRAME, NATIVE, NativeTransform, declared, dispatch,
    load_json, read_one, save, signed_profiles)


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    candidates=(load_json(p) for p in sorted(HERE.glob('fit_r*/out/BUILT.json'),reverse=True))
    record=next(item for item in candidates if item['status']=='PASS')
    declared.require_inside('lp',record['native_bounds'],root=root)
    source=load_json(HERE.parent/'fa33/sites_r2/out/SITES.json')
    tf=NativeTransform.from_json(root/FRAME)
    profiles=signed_profiles()
    with np.load(root/NATIVE) as native:
        district=District(root,tf,native['cls'],native['lake_id'])
    proof=read_one(record,root,source,tf,profiles,district)
    save(args.out/'VERIFIED.json',proof)


if __name__=='__main__':
    dispatch(main)
