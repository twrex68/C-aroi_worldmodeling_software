"""Trace changed dry cells, recheck native null interpolation and isolate lawful R13 controls."""
import numpy as np
from contact import HERE,EVIDENCE,Coast,inputs,inventoried,output,save,tiles
from world_model.evidence.cb23.readback import drainage
from mouth import read


def terminals(h,wet):
    rec=drainage(h,wet).ravel()
    while True:
        step=rec[rec]
        if np.array_equal(step,rec):
            return rec.reshape(h.shape)
        rec=step


def coast_results():
    model=Coast()
    src=HERE/'build_r1/out'
    witnesses=read(HERE/'check_r1/out/READBACK.json')['results']
    results=[]
    for row,evidence in zip(read(src/'TILES.json')['tiles'],witnesses):
        f,m=tiles.read_tile(src/row['tile']['file'])
        h=f['height_m']
        wet=np.isfinite(f['stage_m'])
        n=len(h)
        xy=model.chart(n)
        raw=xy@model.inv+model.center-model.origin
        p=np.floor(raw).astype(int)
        dy,dx=(raw-p).transpose(2,0,1)
        y,x=p.transpose(2,0,1)
        null=sum(model.z[y+a,x+b]*(dy if a else 1-dy)*(dx if b else 1-dx)
                 for a in (0,1) for b in (0,1))
        yy,xx=np.floor(raw+.5).astype(int).transpose(2,0,1)
        null=np.where(wet,0,np.where(f['editable'],null,model.z[yy,xx]))
        band=m['landward_band_km']
        native=(np.stack([yy,xx],axis=-1)+model.origin).reshape(-1,2)
        if not band:
            assert np.max(abs(h-null))<1e-9
            base=h
            ref=terminals(h,wet)
        active=abs(h-base)>1e-8
        dest=terminals(h,wet)
        effect=active & np.any(native[dest]!=native[ref],axis=-1)
        # Separate downstream reassignment from a newly created local dry minimum.
        before_wet=wet.ravel()[ref]
        after_wet=wet.ravel()[dest]
        # Exercise independent producer calls for half tiles in reverse order.
        for part in (slice(n//2,n),slice(0,n//2)):
            cut,_=model.sample(xy[:,part],band)
            np.testing.assert_array_equal(cut['height_m'],h[:,part])
        peak=np.unravel_index(np.argmax(abs(h-base)),h.shape)
        banks=[]
        for p in evidence['witnesses']:
            rr,cc=np.array(p['path_rc']).T
            assert p['reached_expected'] and p['steps']==len(rr)-1 and np.all(np.diff(h[rr,cc])<0)
            banks.append(float(h[rr[-2],cc[-2]]))
        results.append(dict(extent_km=m['extent_km'], band_km=band,changed_over_1e_8_m=int(active.sum()),
            changed_native_terminal_on_changed_land=int(effect.sum()),
            changed_land_ocean_to_dry=int((active & before_wet & ~after_wet).sum()),
            changed_land_dry_to_ocean=int((active & ~before_wet & after_wet).sum()),
            coast_to_dry_all_starts=int((before_wet & ~after_wet).sum()),
            native_terminal_changes_all_starts=int(np.any(native[dest]!=native[ref],axis=-1).sum()),
            last_dry_heights_m=banks,max_change_native_yx=native[np.ravel_multi_index(peak,h.shape)].tolist(),
            max_site_before_after_m=[float(base[peak]),float(h[peak])],split_exact=True))
    return results


def r13_controls(out):
    # D-89 stored the authored sill and v7 centers under a single source grade.
    # Import only the matched sill coordinate and water stage into the fresh-bed fixture.
    old=EVIDENCE/'rs22'
    manifest=inventoried(old,'build_r2/out/APPROACH_TILES.json')
    result={}
    for body in ('1','2'):
        row=manifest[body]['via_floor']['tile']
        src=old/'build_r2/out'
        f,_=tiles.read_tile(src/row['file'])
        assert tiles.verify_committed(src,row,sorted(f))==(True,'ok')
        fm=EVIDENCE/'fm22'
        folder='build_r4/out' if body=='1' else 'check_r8/out/export'
        mouths=inventoried(fm,folder+'/TILES.json')['records']
        for mouth in mouths:
            g,meta=tiles.read_tile(fm/folder/mouth['file'])
            assert tiles.verify_committed(fm/folder,mouth,sorted(g))==(True,'ok')
            np.testing.assert_array_equal(meta['offshore_face_yx'],f['native_yx'][0])
            assert np.any(g['bed_250']==-170) and g['shelf_control_only_m_250'][0]==-170
        assert f['bed_m'][0]==-170 and f['station_m'][0]==0 and np.all(f['water_stage_m']==0)
        control=np.full(len(f['station_m']),np.nan)
        control[0]=-170.
        fields=dict(native_yx=f['native_yx'],station_m=f['station_m'],stage_m=f['water_stage_m'],
                    authored_bed_m=control)
        tile=tiles.write_tile(out,'r13_'+body+'_fresh_controls',fields,dict(
            ruling='R117-3 and R117-6',role='Registration and sill only on the diagnostic transect',
            projection='Native LP chart coordinates, Cëaroi sea level'),sorted(fields))
        test,_=tiles.read_tile(out/tile['file'])
        assert tiles.verify_committed(out,tile,sorted(test))==(True,'ok')
        assert np.isnan(test['authored_bed_m'][1:]).all() and test['authored_bed_m'][0]==-170
        result[body]=dict(receiving_profile=tile,archived_values_excluded=int(np.isfinite(f['bed_m'][1:]).sum()),
                          fixed_bed_samples=1,stage_samples=len(control),unconstrained_bed_samples=len(control)-1)
    return result


if __name__=='__main__':
    out=output()
    save(out/'QUALIFICATION.json',dict(coast=coast_results(),r13=r13_controls(out)))
