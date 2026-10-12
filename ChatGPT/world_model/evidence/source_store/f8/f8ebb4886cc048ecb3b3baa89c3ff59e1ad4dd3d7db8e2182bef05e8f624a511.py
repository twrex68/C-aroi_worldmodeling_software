"""Original regional prominence rule over every complete lone mountain."""
import faulthandler
faulthandler.enable(all_threads=True)
import ast
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
PROFILE=PKG/'profiles/carrand_regional_lone_targets_v1.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    for key in cfg['verified_parts']:assert read(cfg['inputs'][key])['passed'],key
    raw=read(cfg['inputs']['raw_stamps']);a=arrays(raw['stamps']['lone']['payload']);h,w=raw['native_shape'];lidx=a['native_index'];labels=a['stamp_label'];reference=np.load(paths['reference'],mmap_mode='r',allow_pickle=False)
    prior=arrays(read(cfg['inputs']['fjord_targets'])['payload']);parts=[];peaks=[];regions=[]
    for key in cfg['numeric_parts']:
        doc=read(cfg['inputs'][key]);assert doc['passed'];p=ROOT/doc['payload']['path'];assert file_identity(p)['sha256']==doc['payload']['sha256']
        with np.load(p,allow_pickle=False) as f:parts.append(f['native_index']);peaks.append(f['upl_peak']);regions.append(f['region_id'])
    ridx=np.concatenate(parts);rpeak=np.concatenate(peaks);rgroup=np.concatenate(regions);del parts,peaks,regions
    assert len(ridx)==1903615 and (np.diff(ridx)>0).all()
    tree=ast.parse(paths['source'].read_text(encoding='utf-8'));rule=next(n for n in ast.walk(tree) if isinstance(n,ast.For) and ast.unparse(n.target)=='li' and ast.unparse(n.iter)=='ids16');code=compile(ast.Module([rule],[]),str(paths['source'])+'[whole-regional-lone-rule]','exec')
    constant=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='LONE_PROM_MIN16' for t in n.targets));scope={};exec(compile(ast.Module([constant],[]),str(paths['source']),'exec'),scope);minimum=scope['LONE_PROM_MIN16']
    rows=[];out_targets=prior['target_peak_m'].copy();contacts=np.zeros(252,np.int32);ring_p90=np.full(252,np.nan);edge_median=ring_p90.copy();relief=ring_p90.copy();dominant=np.zeros(252,np.int16);raised=[]
    for rec in raw['stamps']['lone']['components']['records']:
        ident=rec['label'];b=rec['bbox'];box=[max(0,b[0]-4),min(h,b[1]+4),max(0,b[2]-4),min(w,b[3]+4)];shape=(box[1]-box[0],box[3]-box[2])
        li=lidx[labels==ident];y,x=np.divmod(li,w);mask=np.zeros(shape,bool);mask[y-box[0],x-box[2]]=True;lab=np.where(mask,ident,0).astype(np.int32)
        start,stop=np.searchsorted(ridx,[box[0]*w,box[1]*w]);ry,rx=np.divmod(ridx[start:stop],w);sel=(rx>=box[2])&(rx<box[3]);rc=np.zeros(shape,bool);rc[ry[sel]-box[0],rx[sel]-box[2]]=True
        peak=np.zeros(shape,np.float32);peak[rc]=rpeak[start:stop][sel];region=np.zeros(shape,np.int16);region[rc]=rgroup[start:stop][sel]
        ring=ndi.binary_dilation(mask,np.ones((3,3),bool),3)&~mask&rc;contacts[ident-1]=int(ring.sum())
        current=prior['target_peak_m'][ident-1];target=np.where(mask,current,0.).astype(np.float32);ceiling=target.copy();ref=reference[box[0]:box[1],box[2]:box[3]]
        objs=[None]*252;objs[ident-1]=(slice(b[0]-box[0],b[1]-box[0]),slice(b[2]-box[2],b[3]-box[2]))
        s=dict(np=np,ndimage=ndi,ids16=[ident],objs16=objs,H=shape[0],W=shape[1],lab_l=lab,RC16=rc,upl_peak=peak,lone_target=target,ceiling=ceiling,z_rec=ref,LONE_PROM_MIN16=minimum,region_id=region,lones16=[],n_chk16=0)
        exec(code,s);assert np.unique(target[mask]).size==1 and np.array_equal(target[mask],ceiling[mask]);out_targets[ident-1]=target[mask][0]
        if ring.any():
            ring_p90[ident-1]=s['pr_'];edge_median[ident-1]=s['rb_'];relief[ident-1]=s['rl_'];dominant[ident-1]=int(np.bincount(region[ring]).argmax())
            rows.append(dict(component=ident,bbox=b,ring_cells=int(ring.sum()),prior_target_m=float(current),ring_peak_p90_m=s['pr_'],reference_edge_median_m=s['rb_'],reference_relief_m=s['rl_'],target_m=float(out_targets[ident-1]),region_id=int(dominant[ident-1]),raised=bool(s['lones16'])))
        if s['lones16']:raised.append(ident)
    checks=dict(all_252_complete_components_retained=len(out_targets)==252,all_noncontact_targets_unchanged=np.array_equal(out_targets[contacts==0],prior['target_peak_m'][contacts==0]),no_source_target_lowered=bool((out_targets>=prior['target_peak_m']).all()),every_target_uniform_and_ceiling_equal=True,
        regional_prominence_margin_met=bool((out_targets[contacts>0].astype(np.float64)>=ring_p90[contacts>0]+minimum-.001).all()))
    assert all(checks.values()),checks
    dest=report.parent/'CARRAND_REGIONAL_LONE_TARGETS_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,component_id=np.arange(1,253,dtype=np.int32),prior_target_m=prior['target_peak_m'],target_m=out_targets,regional_ring_cells=contacts,ring_peak_p90_m=ring_p90,reference_edge_median_m=edge_median,reference_relief_m=relief,dominant_region_id=dominant)
    out=report.parent/'CARRAND_REGIONAL_LONE_TARGETS_v1.json';write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,components=252,contact_components=int((contacts>0).sum()),raised_components=raised,raised_cells=int(np.isin(labels,raised).sum()),maximum_increment_m=float((out_targets-prior['target_peak_m']).max()),minimum_prominence_m=minimum,contacts=rows,payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),
        scope='Original R100-5 regional lone-prominence source rule on every complete component, with full three-cell regional ring and actual blended regional peak targets. Assign each resulting target to every cell of its original component. NaN ring diagnostics mark components without a regional ring, never missing target heights. Island peaks, final stamp-base rise/current datum carry and terrain growth remain separate.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    cfg=load_json(PROFILE);r=cfg['inputs']['provenance_dependencies'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256'];extra=[]
    for row in load_json(ROOT/r['path'])['sources']:
        p=ROOT/row['path'];assert file_identity(p)['sha256']==row['sha256'];extra.append(p)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(extra)))
