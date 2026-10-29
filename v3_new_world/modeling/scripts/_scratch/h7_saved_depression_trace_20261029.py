"""Bounded saved-surface extension of h7_saved_depression_trace_20261024.
REUSE CHECK: searched scratch H7/source-contact audits and the code catalogue;
reuse v62 _fill_from_edge and physical geometry, not a new detector or gate.
This scratch adaptation adds complete footprints, two physical collars, source
contacts and bed-prefix bindings. No erosion, terrain writes or review plates.
"""
import json,os,sys,time,traceback
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
import l3_mountain_lem_v62 as D
import cearoi_s12_sheet_geom_v1 as SG
root=Path(__file__).resolve().parents[4];rf=root/'v3_new_world/modeling/intermediates/rf1';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
receipt=ev/('bed_morphology_contacts_20261029_q2.json' if '--contact-detail' in sys.argv else 'bed_morphology_contacts_20261029.json');assert not receipt.exists();started=time.perf_counter()
def failed(kind,value,tb):
    with receipt.with_suffix('.failure.json').open('x',encoding='utf-8') as f:
        json.dump(dict(error=''.join(traceback.format_exception(kind,value,tb))),f,indent=2);f.flush();os.fsync(f.fileno())
sys.excepthook=failed
proof=json.loads((ev/'bed_prefix5_readback_20261029.json').read_text());assert proof['passed']
audit=json.loads((ev/'bed_prefix_core_audit_20261029.json').read_text())
p=rf/'mountain_lem_20261029_lp_bed_prefix5_v62';old=rf/'mountain_lem_20261027_lp_candidatefirst_prefix5_v61'
with np.load(rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz') as f:
    cls=f['source_cls'];source=f['z_start'];lake=f['source_lake_id'];bank=f['source_fixed_bank'];valley=f['source_valley_active'];prot=f['protect'];outlets=f['outlets']
labels,n=nd.label(cls==5,D.S8_);assert n==252;obj=nd.find_objects(labels);geo=SG.sheet_geom('lp',*cls.shape)
dom=np.load(p/'lp_lem_domain.npy',mmap_mode='r')
surfaces={'source':source,**{k:np.load(p/v,mmap_mode='r') for k,v in [('prepared','lp_lem_start.npy'),('raw','lp_lem_raw.npy'),('fit','lp_lem.npy')]},
    'old_prefix_fit':np.load(old/'lp_lem.npy',mmap_mode='r'),'old_full_fit':np.load(rf/'mountain_lem_20261027_candidatefirst_full_v61_lp/lp_lem.npy',mmap_mode='r'),
    'F80_final':np.load(rf/'drainage_integrity_20261001_c2_lp/lp_elev_integrity.npy',mmap_mode='r')}
contacts={'water':np.isin(cls,(0,1,2))|(lake>0),'fixed_bank':bank,'authored_valley':valley,'protected':prot,'source_outlet':outlets}
preserved=[];protected_detail=[]
for name,m in contacts.items():
    a=surfaces['fit'][m];b=surfaces['old_prefix_fit'][m]
    preserved.append(dict(mask=name,cells=int(m.sum()),changed_cells=int(np.count_nonzero(a!=b)),max_abs_change_m=float(np.max(np.abs(a-b))) if a.size else 0))
    if name=='protected' and '--contact-detail' in sys.argv:
        yy,xx=np.where(m&(surfaces['fit']!=surfaces['old_prefix_fit']));assert len(yy)<=20
        oldprep=np.load(old/'lp_lem_start.npy',mmap_mode='r')
        with np.load(rf/'uplift_field_20261025_full_native_c34_lp/lp_uplift_field.npz') as f: oldsource=f['z_start']
        for y,x in zip(yy,xx):
            protected_detail.append(dict(yx=[int(y),int(x)],cls=int(cls[y,x]),domain=bool(dom[y,x]),source_old=float(oldsource[y,x]),
                source_new=float(source[y,x]),prepared_old=float(oldprep[y,x]),values={k:float(v[y,x]) for k,v in surfaces.items()},
                contacts={k:bool(v[y,x]) for k,v in contacts.items()}))
        del oldsource
rows=[]
for ident in (18,34,70,153,234):
    s=obj[ident-1];expected=next(r for r in audit['rows'] if r['lone']==ident)['full_footprint_cells'];dy,dx=geo.step_at((s[0].start+s[0].stop)/2,(s[1].start+s[1].stop)/2)
    for collar in (12.,24.):
        py,px=int(np.ceil(collar/dy))+2,int(np.ceil(collar/dx))+2
        y0,y1=max(0,s[0].start-py),min(cls.shape[0],s[0].stop+py);x0,x1=max(0,s[1].start-px),min(cls.shape[1],s[1].stop+px)
        ss=np.s_[y0:y1,x0:x1];m=labels[ss]==ident;assert int(m.sum())==expected
        edge=np.zeros(m.shape,bool);edge[[0,-1],:]=True;edge[:,[0,-1]]=True;assert not (m&edge).any()
        ring=nd.binary_dilation(m,D.S8_,2)&~m;active=dom[ss];region=np.ones(m.shape,bool)
        for name,z in surfaces.items():
            zi=np.asarray(z[ss],float);dep=D._fill_from_edge(zi,region)-zi
            # Independently check convergence of the inherited reconstruction.
            filled=zi+dep;inner=nd.binary_erosion(region,D.S8_)
            check=np.where(inner,np.maximum(nd.grey_erosion(filled,footprint=D.S8_),zi),zi)
            assert np.array_equal(check,filled)
            row=dict(lone=ident,stage=name,collar_km=collar,bbox=[y0,x0,y1,x1],footprint_cells=expected,full_footprint=True,
                clipped_sheet_edge=bool(y0==0 or x0==0 or y1==cls.shape[0] or x1==cls.shape[1]),physical_step_yx_km=[dy,dx])
            for kind,mask in [('footprint',m&active),('ring',ring&active)]:
                yy,xx=np.unravel_index(np.argmax(np.where(mask,dep,-np.inf)),dep.shape)
                row[kind]=dict(max_depth_m=float(dep[yy,xx]),closed_over_5m_cells=int(np.count_nonzero(mask&(dep>5))),
                    deepest_yx=[int(y0+yy),int(x0+xx)],deepest_source_class=int(cls[y0+yy,x0+xx]),
                    deepest_contacts={k:bool(v[y0+yy,x0+xx]) for k,v in contacts.items()},
                    closed_contacts={k:int(np.count_nonzero(mask&(dep>5)&v[ss])) for k,v in contacts.items()})
            rows.append(row)
result=dict(schema='saved-bed-prefix-morphology-contacts-v1',seconds=time.perf_counter()-started,diagnostic_only=True,terrain_accepted=False,
    source_and_output_binding=proof['source_field_sha256'],saved_output_hashes=proof['output_sha256'],
    selected_lones=[18,34,70,153,234],selection='Two improved examples plus conspicuous displaced-crest examples; not all-sheet morphology certification',
    changed_source_contacts=preserved,protected_contact_detail=protected_detail,rows=rows,
    limitations='Closed-depth screens are not artificiality labels. Current Stage D domain is used for like-location comparisons, including F80. Source contacts do not prove catchment routing. Two collars test local boundary sensitivity, not whole-catchment completeness. No final-duration prediction.')
with receipt.open('x',encoding='utf-8') as f:
    json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
