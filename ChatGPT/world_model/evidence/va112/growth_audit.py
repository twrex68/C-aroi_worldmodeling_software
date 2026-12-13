"""Read the published growth fixture, its receiving interface and directions."""
import hashlib
import json
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
from world_model.evidence.va112.audit import drainage
from world_model.evidence.wa33.common import dispatch, write
from world_model.obligations import declared


def identity(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def audit_contact(data, spacing):
    z = data['height_m']
    axis = data['axis_m']
    roots = data['roots'].ravel()
    rec = data['receiver'].ravel()
    raw_rec = data['raw_receiver'].ravel() if 'raw_receiver' in data else rec
    flat = z.ravel()
    nx = z.shape[1]
    row, col = np.indices(z.shape).reshape(2,-1)
    fixed = data['fixed']
    assert np.isfinite(z).all() and np.all(np.diff(axis)==spacing)
    assert np.array_equal(fixed.ravel(),roots) and np.array_equal(roots,col==nx-1)
    assert np.array_equal(z[fixed],data['fixed_height_m'][fixed])
    base = 250.-.003*axis[col]+.0007*axis[row]
    assert np.array_equal(flat[roots],base[roots])
    active = raw_rec >= 0
    assert np.array_equal(rec[~roots],raw_rec[~roots])
    if 'raw_receiver' in data:
        assert np.all(rec[roots]==-1)
    best = drainage(z).reshape(8,-1).max(axis=0)
    dy, dx = row[raw_rec[active]]-row[active], col[raw_rec[active]]-col[active]
    assert np.all(abs(dy)<=1) and np.all(abs(dx)<=1)
    actual = (flat[active]-flat[raw_rec[active]])/np.hypot(dy,dx)
    np.testing.assert_array_equal(actual,best[active])
    assert np.all(actual>0.) and np.all(best[~active]<=0.) and np.all(roots[~active])

    cells = np.ones(z.size,np.int64)
    visited = np.zeros(z.size,bool)
    descending = np.argsort(-flat,kind='stable')
    for point in descending:
        if not roots[point]:
            visited[point]=True
            cells[rec[point]]+=cells[point]
    area = cells*spacing**2
    np.testing.assert_array_equal(area,data['area_m2'].ravel())
    receipt = np.where(roots,area,0.)
    np.testing.assert_array_equal(receipt,data['receiver_receipt_m2'].ravel())
    assert cells[roots].sum() == z.size and np.all(visited|roots)

    movement = np.array([(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)])
    weights = np.maximum(drainage(z).reshape(8,-1)/spacing,0.)**1.1
    total = weights.sum(axis=0)
    mfd = np.full(z.size,spacing**2)
    for point in descending:
        if roots[point]:
            continue
        for direction in np.flatnonzero(weights[:,point]):
            yy, xx = movement[direction]
            receiver = point+yy*nx+xx
            mfd[receiver] += mfd[point]*weights[direction,point]/total[point]
    np.testing.assert_allclose(mfd,data['mfd_area_m2'].ravel(),rtol=1.e-12,atol=1.e-8)
    assert np.isclose(mfd[roots].sum(),z.size*spacing**2,rtol=1.e-12,atol=1.e-8)
    highest_d8 = int(np.argmax(receipt))
    side = (row==0)|(row==z.shape[0]-1)|(col==0)|(col==nx-1)
    bands = dict(upland=(-6400,-2000),transition=(-2000,2500),foreland=(2500,6400))
    hist = {}
    for name,(lo,hi) in bands.items():
        active_band = active & ~roots & (axis[col]>=lo)&(axis[col]<hi)&(abs(axis[row])<=6400.)
        groups = {}
        for lower in (0.,.25,1.,4.):
            use = active_band & (area>=1e6*lower)
            selected = rec[use]
            group = np.column_stack([row[selected]-row[use],col[selected]-col[use]])
            counts = np.count_nonzero(np.all(group[:,None,:]==movement[None,:,:],axis=2),axis=0)
            groups[str(lower)] = counts.tolist()
        hist[name] = groups
    return dict(cells=z.size, native_spacing_m=spacing, contact_cells=int(roots.sum()),
                raw_strict_d8_sinks=int(np.count_nonzero(~active)),
                raw_receiver_links_along_contact=int(np.count_nonzero(active&roots)),
                two_area_totals_m2=[float(area[roots].sum()),float(mfd[roots].sum())],
                d8_largest_contact_xy_m=[float(axis[col[highest_d8]]),float(axis[row[highest_d8]])],
                d8_largest_contact_km2=float(area[highest_d8]/1e6),
                d8_contacts_gt_1km2=int(np.count_nonzero(area[roots]>1e6)),
                mfd_largest_contact_km2=float(mfd[roots].max()/1e6),
                mfd_contacts_gt_1km2=int(np.count_nonzero(mfd[roots]>1e6)),
                raw_links_along_noncontact_perimeter=int(np.count_nonzero(side[active]&~roots[active]&side[raw_rec[active]])),
                d8_receivers_by_band_and_minimum_km2=hist,
                directions_yx=movement.tolist())


def terrain_directions(surface, axis, spacing):
    result = {}
    for name, detail in (
        ('native',surface),
        ('fine_residual_at_150m',surface-gaussian_filter(surface,3.)),
        ('regional_at_150m',gaussian_filter(surface,3.)),
    ):
        gy,gx = np.gradient(detail,spacing)
        slope = np.hypot(gy,gx)
        angles = np.degrees(np.arctan2(gy,gx))%180.
        groups = {}
        for band,lo,hi in [('upland',-6400.,-2000.),('transition',-2000.,2500.),('foreland',2500.,6400.)]:
            select = (abs(axis[:,None])<=6400.)&(axis[None,:]>=lo)&(axis[None,:]<hi)
            vector = angles[select]
            magnitudes = slope[select]
            weight = np.minimum(magnitudes,np.percentile(magnitudes,99))
            delta = abs((vector[:,None]-np.array([0.,45.,90.,135.])[None,:]+90.)%180.-90.)
            mass = (weight[:,None]*(delta<=7.5)).sum(axis=0)/weight.sum()
            groups[band] = dict(slope_weight_in_15deg_about_grid_aspects_E_NE_N_NW=mass.tolist(),
                                grid_aspect_mass=float(mass.sum()),
                                slope_percentiles=np.percentile(magnitudes,[50,90,99]).tolist())
        result[name] = groups
    return result


def shade(z):
    gy,gx = np.gradient(z,50.)
    light = (.42*gx+.57*gy+.70)/np.sqrt(1.+gx*gx+gy*gy)
    brightness = np.clip(1.+.64*(light-.70),.58,1.27)
    rgb = np.uint8(np.clip(brightness[:,:,None]*np.array([183,184,157])[None,None,:],0,255))
    return Image.fromarray(rgb[::-1]).resize((440,440),Image.Resampling.NEAREST)


def main(args):
    assert declared.record()['declaration']['no_world_region']
    base=Path(os.environ.get('CEAROI_VA_INPUT','F:/LP-terrain/ChatGPT/world_model/evidence/tf111/growth_r1/out'))
    metadata=json.loads((base/'TERRAIN.json').read_bytes())
    for producer in metadata['sources']:
        path=Path(producer['saved'])
        assert path.parent == base.resolve()/'producer' and identity(path) == producer['sha256']
    reports=[]
    for record in metadata['records']:
        path=Path(record['file']['path'])
        assert path.parent == base.resolve() and identity(path) == record['file']['sha256']
        with np.load(path) as data:
            axis=data['axis_m']
            spacing=record['native_spacing_m']
            contact=audit_contact(data,spacing)
            fields={k:data[k] for k in ('initial_m','uplift_increment_m','pre_material_m','height_m')}
        directional={name:terrain_directions(surface,axis,spacing) for name,surface in fields.items()}
        controls=dict(contact=contact, orientations=directional)
        diff=fields['height_m']-fields['pre_material_m']
        controls['final_vs_pre_material'] = dict(percentiles_m=np.percentile(diff,[0,1,5,50,95,99,100]).tolist(),
                                                changed_gt_1m=int(np.count_nonzero(abs(diff)>1.)))
        reports.append(dict(family=record['family'], file=record['file'],**controls))
        crop=abs(axis)<=6400.
        plate=Image.new('RGB',(930,500),'white'); draw=ImageDraw.Draw(plate)
        for k,(name,title) in enumerate((('pre_material_m','After concurrent growth and erosion'),('height_m','Final saved alpine surface'))):
            left=15+460*k
            draw.text((left,15),title,fill='black')
            plate.paste(shade(fields[name][np.ix_(crop,crop)]),(left,35))
        draw.text((15,480),'Same native 50 m core, physical slope lighting. Cut and ridge orientation before and after final banks.',fill='black')
        plate.save(args.out/(record['family']+'-'+str(int(record['core_half_m']))+'-stages.png'))
    write(args.out/'GROWTH_AUDIT.json',dict(metadata=str(base/'TERRAIN.json'),records=reports))


if __name__=='__main__':
    dispatch(main)
