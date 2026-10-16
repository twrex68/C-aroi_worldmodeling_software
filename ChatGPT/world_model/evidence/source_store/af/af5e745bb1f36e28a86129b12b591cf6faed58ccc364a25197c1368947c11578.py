"""Verify both context extensions and consolidate measured spatial closure."""
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from verify_carrand_context_land_v2 import verify_land
from verify_carrand_fit_region_context_v5 import global_density
from verify_carrand_texture_raw_context_v1 import FIELDS,ALIASES
from carrand_small_preparation_context_v1 import CASTS


def ref(p):return dict(path=p.relative_to(ROOT).as_posix(),**file_identity(p))


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    extension=load_json(bound(cfg['inputs']['extended_candidate']));previous=load_json(bound(cfg['inputs']['contexts_verified']))
    waterproof=load_json(bound(cfg['inputs']['water_verified']));requirements=load_json(bound(cfg['inputs']['requirements']))
    assert all(d['passed'] for d in (extension,previous,waterproof,requirements))
    water={r['initial_region']:r for r in waterproof['regions']}
    checks={};rows=[];total=0;step=(2.246173509136839+1.8429919900679752)/2
    for row in previous['regions']:
        label=row['initial_region'];req=next(r for r in requirements['regions'] if r['initial_region']==label)
        prior=load_json(bound(row['control']));geometry=row['geometry'];payload=row['payload'];context=row['control']
        spatial=dict(prior['preparation_context_checks'])
        if label in (67,89):
            new=next(r for r in extension['regions'] if r['initial_region']==label)
            b=new['native_bbox'];old=new['old_bbox'];core=new['core_bbox'];shape=(b[1]-b[0],b[3]-b[2])
            with np.load(bound(new['raw_payload']),allow_pickle=False) as f:a={k:f[k] for k in f.files}
            with np.load(bound(new['payload']),allow_pickle=False) as f:p={k:f[k] for k in f.files}
            with np.load(bound(new['prior_raw']),allow_pickle=False) as f:before={k:f[k] for k in f.files}
            with np.load(bound(new['prior_post']),allow_pickle=False) as f:after={k:f[k] for k in f.files}
            tile=new['extension_source'];tb=tile['bbox']
            with np.load(bound(tile['payload']),allow_pickle=False) as f:strip={k:f[k] for k in f.files}
            yy,xx=np.indices(shape);gy,gx=yy+b[0],xx+b[2];inside=gx<old[3]
            local={}
            for k in FIELDS:
                expected=np.empty(shape,before[k].dtype)
                expected[inside]=before[k][gy[inside]-old[0],gx[inside]-old[2]]
                expected[~inside]=strip[ALIASES.get(k,k)][gy[~inside]-tb[0],gx[~inside]-tb[2]]
                local[k+'_independent_raw_values']=a[k].dtype==expected.dtype and np.array_equal(a[k],expected,equal_nan=True)
                expected_post=expected.astype(CASTS[k]) if k in CASTS else expected
                local[k+'_original_post_cast']=p[k].dtype==expected_post.dtype and np.array_equal(p[k],expected_post,equal_nan=True)
            own=np.zeros(shape,bool);own[inside]=before['saved_own'][gy[inside]-old[0],gx[inside]-old[2]]
            dom=~p['driver_protect']&(p['u_shape']>0)&(np.isin(p['cls'],(4,5,6,11))|p['lem_extra'])
            local['original_ownership_exact']=np.array_equal(own,p['saved_own']) and np.array_equal(own,a['saved_own']) and int(own.sum())==new['owned_cells']
            local['neutral_saddle_domain_exact']=np.array_equal(dom,p['post_saddle_domain']) and np.array_equal(dom,a['post_saddle_domain'])
            local['every_prior_post_value_exact']=all(np.array_equal(p[k][inside].reshape(v.shape),v,equal_nan=True) for k,v in after.items() if k!='native_bbox')
            local['neutral_saddle_fields']=not any(p[k].any() for k in ('ps_rel','ps_crest','ps_spur','ps_uzone')) and bool((p['ps_wapp']==1).all())
            land,counts=verify_land(cfg,a,b,[tile]);local.update(land)
            delta_y,delta_x=np.mgrid[-4:5,-4:5];disk=delta_y*delta_y+delta_x*delta_x<=16
            labels,_=ndi.label(ndi.binary_dilation(dom,structure=disk),np.ones((3,3),bool))
            selected=np.unique(labels[own]);local['complete_original_growth_component']=len(selected)==1 and selected[0]>0 and np.array_equal(np.isin(labels,selected)&dom,own)
            coremask=(gy>=core[0])&(gy<core[1])&(gx>=core[2])&(gx<core[3])
            omitted=np.minimum.reduce((yy+1,shape[0]-yy,xx+1,shape[1]-xx))
            um=dom&(p['upl_type']>0);ud,ui=ndi.distance_transform_edt(~um,return_indices=True)
            near=ndi.binary_dilation(um,np.ones((3,3),bool),iterations=3);plateau=np.zeros(shape,bool)
            bg=int(4*(10/step)+.5);shape_radius=int(4*(30/step)+.5);stamp_radius=int(4*(15/step)+.5)
            spatial=dict(composed_gaussian_support_complete=bool((omitted[coremask]>bg+max(shape_radius,stamp_radius)).all()),
                actual_local_transient_upland_present=bool(um.any()))
            for klass,name in ((5,'lones'),(6,'hills')):
                lab,_=ndi.label(p['cls']==klass,np.ones((3,3),bool))
                ids=np.unique(lab[coremask&dom&(p['cls']==klass)]);ids=ids[ids>0]
                edges=np.unique(np.concatenate((lab[0],lab[-1],lab[:,0],lab[:,-1])));edges=edges[edges>0]
                mask=np.isin(lab,ids)
                spatial[name+'_whole_components_present']=not bool(np.intersect1d(ids,edges).size)
                spatial[name+'_upland_contact_halo_complete']=not bool((mask&(omitted<=3)).any())
                touched=np.intersect1d(ids,np.unique(lab[near]));touched=touched[touched>0]
                plateau|=np.isin(lab,touched)&dom
            needed=coremask&plateau;bad=needed&(ud>=omitted)
            spatial['all_tile_plateau_stamp_clock_donors_proven']=not bool(bad.any())
            stamps,density,maximum=global_density(cfg,b,step)
            local['global_stamp_mask_exact']=np.array_equal(stamps,np.isin(p['cls'],(5,6)))
            wd=load_json(bound(water[label]['candidate']))
            with np.load(bound(wd['payload']),allow_pickle=False) as f:wr=f['water_row'];wc=f['water_col'];wb=f['native_bbox'].tolist()
            local['water_donors_match_extended_context']=wb==b and wr.shape==shape and wc.shape==shape
            gp=report.parent/('texture_region_%03d_preparation_geometry_v2.npz'%label)
            with gp.open('xb') as f:np.savez_compressed(f,native_bbox=np.asarray(b),water_row=wr,water_col=wc,
                upland_row=(ui[0]+b[0]).astype(np.int32),upland_col=(ui[1]+b[2]).astype(np.int32),stamp_density=density,
                packed_um=np.packbits(um,axis=1,bitorder='little'),packed_clock_bad=np.packbits(bad,axis=1,bitorder='little'),
                packed_plateau_stamp=np.packbits(plateau,axis=1,bitorder='little'))
            local={k:bool(v) for k,v in local.items()};total+=len(local)
            checks['region_%03d_all_extension_fields'%label]=all(local.values())
            dest=report.parent/('texture_region_%03d_extended_verified_v1.json'%label)
            write_new_json(dest,dict(passed=all(local.values()),checks=local,initial_region=label,native_bbox=b,core_bbox=core,
                payload=new['payload'],raw_payload=new['raw_payload'],geometry=ref(gp),extension_source=tile,land_controls=counts,
                preparation_context_checks={k:bool(v) for k,v in spatial.items()},needed_plateau_clock_cells=int(needed.sum()),
                missing_clock_donor_cells=int(bad.sum()),whole_sheet_stamp_density_max=maximum,full_driver_prepared=False))
            context=ref(dest);payload=new['payload'];geometry=ref(gp)
        if label in water:
            wp=load_json(bound(water[label]['control']));wd=load_json(bound(water[label]['candidate']))
            assert wp['passed'] and all(wp['checks'].values()) and wp['candidate']==water[label]['candidate']
            assert wd['original_context']==row['control']
            assert wd['native_bbox']==req['proposed_context_bbox']
            spatial['all_needed_fjord_water_donors_proven']=True
        spatial['all_needed_island_group_maxima_proven']=all(g['all_members_in_context'] for g in req['island_group_closure'])
        spatial={k:bool(v) for k,v in spatial.items()}
        rows.append(dict(initial_region=label,context=context,payload=payload,geometry=geometry,native_bbox=req['proposed_context_bbox'],core_bbox=req['core_bbox'],
            spatial_checks=spatial,spatial_context_complete=all(spatial.values()),water_completion=water.get(label),
            owned_cells=row['owned_cells'],context_cells=(req['proposed_context_bbox'][1]-req['proposed_context_bbox'][0])*(req['proposed_context_bbox'][3]-req['proposed_context_bbox'][2])))
    checks['all_regions_retained']=len(rows)==59 and sum(r['owned_cells'] for r in rows)==28670
    checks['all_measured_spatial_dependencies_closed']=all(r['spatial_context_complete'] for r in rows)
    dest=report.parent/'CARRAND_TEXTURE_EXTENDED_CONTEXTS_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],regions=rows,extension_regional_checks=total,
        context_cells=sum(r['context_cells'] for r in rows),owned_cells=28670,additional_exported_cells=6551,
        original_noise_operands_closed=False,full_driver_prepared=False,terrain_grown=False,
        scope='Independent native-index/source replay for two extended contexts, complete stamp/contact/clock support and independently certified water donors consolidated for all59. Noise operands and original driver execution remain separate requirements.'))
    write_new_json(report,dict(passed=all(checks.values()),control=ref(dest)))
