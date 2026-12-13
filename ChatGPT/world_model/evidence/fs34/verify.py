"""Reopen each mixed chart, validate the retained D-121 floor and bank, and commit only verified joins."""
import os
import sys
import tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parents[1]/'fa33'
sys.path.insert(0,str(HERE))
sys.path.append(str(HERE.parent/'ma33'))
import numpy as np
import rasterio
from scipy import ndimage as nd
from build import NO,SIZE,MASTER,STORE,APPROVED,POLICY,previous,NATIVE
from fine import District,DIGEST
from sites import save,dispatch,signed_profiles,verify_production_inputs,FRAME
from importlib.util import spec_from_file_location,module_from_spec
northern_spec=spec_from_file_location('approved_regional_fjord_check',HERE/'check.py')
northern_reader=module_from_spec(northern_spec);northern_spec.loader.exec_module(northern_reader)
routes=northern_reader.routes
from regional import completed
from faces import DIRECTIONS
from regional_support import shelf
from batches import save_group
from render_relief import render
from cearoi_native_geom_v1 import NativeTransform
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity

LOCAL=Path(__file__).resolve().parent

def signed_valley(batch,product):
    pub=load_json(STORE/('releases/'+batch+'.json'))
    path='terrain/fjords/s13/'+product
    assert file_identity(STORE/path)==pub['files'][path]
    with np.load(STORE/path) as archive:return {k:archive[k] for k in archive.files}

def draw_edges(z,mask):
    numbers=[]
    for axis in (0,1):
        a=[slice(None)]*2;b=a.copy();a[axis]=slice(None,-1);b[axis]=slice(1,None);a,b=tuple(a),tuple(b)
        take=mask[a]!=mask[b]
        for s in (a,b):take&=z[s]!=NO
        numbers.extend(np.abs(z[a][take]-z[b][take]).tolist())
    return [float(q) for q in np.percentile(numbers,[50,95,100])] if numbers else []

def run(a):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    reg=declared.record()['registry_sha256'];old,_,_=completed(reg)
    plan=load_json(HERE/'sites_r2/out/SITES.json');verify_production_inputs(plan)
    from canonical import canonical_profiles
    profile=signed_profiles();revised_axes,_,canonical_identity=canonical_profiles()
    tf=NativeTransform.from_json(root/FRAME)
    with np.load(root/NATIVE) as native:district=District(root,tf,native['cls'],native['lake_id'])
    floors=signed_valley('lp-fjord-revised-795-dry-valley-v1','revised-795-dry-valley-50m.npz')
    flanks=signed_valley('lp-fjord-revised-795-dry-flanks-v1','revised-795-dry-flanks-50m.npz')
    assert len(floors['dry_grid_rc'])==121089 and len(floors['inlet_grid_rc'])==472 and len(flanks['grid_rc'])==8808
    inputs={}
    for f in sorted(LOCAL.glob('join_r*/out/BUILT.json')):
        for rec in load_json(f)['products']:
            rec['specialist_source']=file_identity(LOCAL/(f.parents[1].name+'_source.py'))
            inputs[tuple(rec['tile'])]=rec
    checks=[];held=[];passed=[];payload={};shore=None
    with tempfile.TemporaryDirectory(dir=a.work) as tmp,rasterio.open(STORE/MASTER) as master,rasterio.open(load_json(APPROVED)['terrain']) as accepted:
        work=Path(tmp)
        for rc,rec in inputs.items():
            if rc in old and rec.get('prior_same_window')!=old[rc]['terrain']:continue
            rel=load_json(STORE/rec['staged_release'])
            for k in ('terrain','ownership','candidate_restart'):
                name=rec[k];assert file_identity(STORE/name)==rel['files'][name]
            with rasterio.open(STORE/rec['terrain']) as ds:
                d=ds.read();base=previous(master,ds.transform,(SIZE,SIZE));ref=previous(accepted,ds.transform,(SIZE,SIZE))
                s=shelf(STORE,ds.transform,(SIZE,SIZE),ds.crs);sc=s[0]!=NO;base[:,sc]=s[:,sc]
                land,detail=district.window(ds.transform,(SIZE,SIZE));outside=land&~detail&(ref[0]==NO)
                wet=d[1]!=NO;dry=(d[0]!=NO)&~wet;prior_dry=(base[0]!=NO)&(base[1]==NO)
                np.testing.assert_array_equal(d[:,outside],base[:,outside]);assert not np.any(land&detail&(d[0]==NO))
                np.testing.assert_array_equal(d[:,prior_dry],base[:,prior_dry])
                with np.load(STORE/rec['ownership']) as masks:
                    fixed=masks['fixed'];wall=masks['special_wall'] if 'special_wall' in masks else np.zeros(dry.shape,bool)
                    np.testing.assert_array_equal(d[:,fixed],base[:,fixed])
                    np.testing.assert_array_equal(d[:,masks['drawn_pins']],base[:,masks['drawn_pins']])
                oldwet=base[1]!=NO;labels,_=nd.label(wet)
                exits=np.unique(np.r_[labels[0],labels[-1],labels[:,0],labels[:,-1],labels[oldwet|(ref[0]!=NO)]])
                newwet=(base[0]==NO)&wet
                isolated=int((newwet&~np.isin(labels,exits[exits!=0])).sum())
                try:
                    signed=routes(rec,ds,d,base,profile,tf)
                    if rec.get('canonical_profile_identity'):
                        assert rec['canonical_profile_identity']==canonical_identity
                        routes(rec,ds,d,base,revised_axes,tf)
                except AssertionError as error:
                    held.append(dict(tile=rc,reason='Drawn route lost a previously wetted centre',details=str(error)));continue
                source_hits={}
                for name,coords,z,stage in [('floor',floors['dry_grid_rc'],floors['dry_height_m'],NO),
                        ('sidewall',flanks['grid_rc'],flanks['height_m'],NO),('original_inlet',floors['inlet_grid_rc'],floors['inlet_bed_m'],0.)]:
                    rr,cc=(coords-np.array(rc)*SIZE).T;inside=(rr>=0)&(cc>=0)&(rr<SIZE)&(cc<SIZE)
                    rr,cc=rr[inside],cc[inside];np.testing.assert_array_equal(d[0,rr,cc],z[inside].astype('float32'))
                    assert np.all(d[1,rr,cc]==stage);source_hits[name]=int(inside.sum())
                # For all retained local dry cells directly affected by the fit, verify that no newly
                # introduced dry or wet cell offers a steeper descent than any previously available receiver.
                existing=base[0]!=NO
                center=d[0,1:-1,1:-1]
                oldbest=np.zeros(center.shape);newbest=np.zeros(center.shape);newtouch=np.zeros(center.shape,bool)
                for dr,dc in ((i,j) for i in (-1,0,1) for j in (-1,0,1) if i or j):
                    rr=slice(1+dr,SIZE-1+dr);cc=slice(1+dc,SIZE-1+dc);span=50*np.hypot(dr,dc)
                    oldbest=np.maximum(oldbest,np.where(existing[rr,cc],(center-base[0,rr,cc])/span,0.))
                    new=(~existing[rr,cc])&(d[0,rr,cc]!=NO)
                    newbest=np.maximum(newbest,np.where(new,(center-d[0,rr,cc])/span,0.));newtouch|=new
                owner=prior_dry[1:-1,1:-1]&newtouch
                diverted=int((owner&(newbest>oldbest+1.e-7)).sum())
                uncontrolled=[]
                for side,dy,dx in DIRECTIONS:
                    nei=old.get((rc[0]+dy,rc[1]+dx))
                    if nei and side not in rec.get('seam_controls',{}):uncontrolled.append(side)
                shoreline=None
                if rec.get('registered_shore'):
                    if shore is None:
                        from shore import RevisedShore
                        from types import SimpleNamespace
                        g=SimpleNamespace(cls=district.native,origin=district.origin,step=district.step)
                        shore=RevisedShore(g)
                    coverage,mapped,weights=shore.classify(ds.transform,(SIZE,SIZE))
                    exact=(weights>=1.);stable=coverage&~((base[0]!=NO)&(weights<1.))&~outside
                    bad=stable&(wet!=mapped);absent=stable&(d[0]==NO)
                    shoreline=dict(author_core=int(exact.sum()),author_wet=int((exact&mapped).sum()),
                        missing_or_changed_inside_drawn_rectangle=int(((wet!=mapped)|(d[0]==NO))[exact].sum()),
                        mismatched_coastal_classes=int(bad.sum()),missing_mapped_samples=int(absent.sum()),
                        measured_collar_priority=int((coverage&(weights<1.)&existing&(wet!=mapped)).sum()))
                report=dict(tile=rc,plate=rec['plate'],branch=rec['branch'],dry_valley_795=rec['dry_valley_795'],
                    retained_original_dry=int(prior_dry.sum()),source_hits=source_hits,held_old_cells=int(fixed.sum()),
                    added_dry=int((dry&~existing&(ref[0]==NO)).sum()),added_wet=int(newwet.sum()),
                    wet_orphan=isolated,changed_downstream_choice=diverted,exposed_dry_receivers_tested=int(owner.sum()),
                    wall_cells=int(wall.sum()),wall_perimeter_step_p50_p95_max_m=draw_edges(d[0],wall),
                    ordinary_parent_child_routes=signed,unsigned_face=uncontrolled,registered_shore=shoreline)
                if rec['dry_valley_795'] and dry.any() and wet.any():
                    report['view']=render(a.out,dict(release=rec['staged_release'],terrain=rec['terrain']),f'D121-{rc[0]}-{rc[1]}.png')
                grant=LOCAL/'WALL_REVIEW.json'
                if (rec['dry_valley_795'] or rec.get('registered_shore')) and (not grant.is_file() or rec['identity']['sha256'] not in load_json(grant).get('accepted_sha256',[])):
                    held.append(dict(tile=rc,reason='Specialist shore or dry wall awaits contour-free relief inspection',readback=report));continue
                ruled_mismatch=bool(shoreline and (shoreline['missing_or_changed_inside_drawn_rectangle'] or shoreline['mismatched_coastal_classes'] or shoreline['missing_mapped_samples']))
                if isolated or diverted or uncontrolled or ruled_mismatch:
                    held.append(dict(tile=rc,reason='Disconnected water, new lower dry outlet, or unproven adjacent face',readback=report));continue
                checks.append(report)
                # A live ordinary checker independently opens these same signed products before putting them in the mosaic.
                item={k:v for k,v in rec.items() if k not in ('staged_release','candidate_restart')}
                item['specialist_readback']=report
                for k in ('terrain','ownership'):
                    path=item[k];payload[path]=(STORE/path,file_identity(STORE/path))
                restart=rec['candidate_restart'].replace('restart.json','verified.json')
                l=work/(str(len(passed))+'.json');save(l,item);payload[restart]=(l,file_identity(l));passed.append(item)
        added=save_group(STORE,work,payload,passed,reg,load_json(POLICY))
    save(a.out/'MIXED.json',dict(status='PASS',registry=reg,added=len(added),products=added,observations=checks,held=held))
if __name__=='__main__':
    dispatch(run)
