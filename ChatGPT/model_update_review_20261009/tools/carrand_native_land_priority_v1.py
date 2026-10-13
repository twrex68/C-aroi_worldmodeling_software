"""Carry approved native Saral bank/valley targets after regional datum carry.

Native targets already include the accepted mapped relief, valley grading and
bank-aware plain calibration. Move absolute quantities together; keep erosion
coefficients unchanged. Only the approved inner banks become fixed dry cells.
"""
import numpy as np


class NativeLandPriority:
    def __init__(self, inventory):
        self.a=inventory

    def rectangle(self, box):
        shape=(box[1]-box[0],box[3]-box[2])
        target=np.full(shape,np.nan);bank=np.zeros(shape,bool);valley=np.zeros(shape,bool)
        for name,key,mask in (('valley','target_m',valley),('bank','bank_target_m',bank)):
            index=self.a['approved_'+name+'_native_index'];y,x=index//8192,index%8192
            use=(y>=box[0])&(y<box[1])&(x>=box[2])&(x<box[3])
            yy,xx=y[use]-box[0],x[use]-box[2]
            target[yy,xx]=self.a['approved_'+name+'_'+key][use];mask[yy,xx]=True
        core=np.zeros(shape,bool);index=self.a['native_index'];y,x=index//8192,index%8192
        use=self.a['bank_core']&(self.a['bank_contributors']>0)&(y>=box[0])&(y<box[1])&(x>=box[2])&(x<box[3])
        core[y[use]-box[0],x[use]-box[2]]=True
        assert not (core&~bank).any() and np.isfinite(target[bank|valley]).all()
        return target,bank,valley,core

    def apply(self, fields, box):
        target,bank,valley,core=self.rectangle(box);active=bank|valley
        out={k:v.copy() for k,v in fields.items()}
        reference=fields['carrand_reference_m'].astype(np.float64)
        delta=np.zeros(reference.shape,np.float64);delta[active]=target[active]-reference[active]
        # Uniform absolute dtypes allow the full source buffer to be assembled
        # from parts regardless of whether a particular part hits a control.
        for key in ('z_start','ceiling'):
            value=fields[key].astype(np.float64);use=active&np.isfinite(value)
            value[use]+=delta[use];out[key]=value
        for key,domain in (('upl_mean',fields['upl_type']>0),('upl_peak',fields['upl_type']>0),
                           ('lone_target',fields['lone_target']>0),('canyon_base',fields['canyon_h']>0)):
            value=fields[key].astype(np.float64);use=active&domain
            value[use]+=delta[use];out[key]=value
        out['z_start'][core]=target[core]
        reference[active]=target[active];out['carrand_reference_m']=reference
        out.update(saral_native_bank_active=bank,saral_native_valley_active=valley,
                   saral_native_land_target_m=target,saral_native_land_shift_m=delta,
                   saral_native_inner_bank=core)
        return out
