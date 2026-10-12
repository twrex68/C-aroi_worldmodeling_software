"""Sparse verified pre-hole source inputs and complete finite-support crops."""
import numpy as np
from adopt_saral_feature_cuts_v2 import read,arrays

def load_context(inputs):
    rr={key:[] for key in ('native_index','u_shape','k_mult')}
    for i in range(1,7):
        doc=read(inputs[f'prefix_{i}']);assert doc['passed']
        for row in doc['ranges']:
            a=arrays(row['payload'])
            for key in rr:rr[key].append(a[key].copy())
            del a
    ranges={k:np.concatenate(v) for k,v in rr.items()};del rr
    order=np.argsort(ranges['native_index']);ranges={k:v[order] for k,v in ranges.items()};del order
    hh={key:[] for key in ('native_index','u_shape','k_mult','ceiling')}
    for i in (1,2):
        a=arrays(read(inputs[f'margin_{i}'])['payload']);sel=a['hole_enclosed']
        for key in hh:hh[key].append(a[key][sel])
    holes={k:np.concatenate(v) for k,v in hh.items()};del hh,a
    doc=read(inputs['donors']);d=arrays(doc['payload']);sel=d['hole_enclosed'];table=d['source_table_row'][sel]
    assert np.array_equal(holes['native_index'],d['margin_native_index'][sel])
    donors={k:d['source_'+k][table] for k in ('u_shape','k_mult','acc_crit_km2','d_mult','ceiling')}
    return doc['native_shape'],ranges,holes,donors

def crop(data,box,width):
    idx=data['native_index'];i,j=np.searchsorted(idx,[box[0]*width,box[1]*width]);ids=idx[i:j]
    yy,xx=np.divmod(ids,width);keep=(xx>=box[2])&(xx<box[3]);pos=np.arange(i,j)[keep]
    return pos,yy[keep]-box[0],xx[keep]-box[2]
