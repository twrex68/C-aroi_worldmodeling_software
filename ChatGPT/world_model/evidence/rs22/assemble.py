"""Write the 250 m shelf approaches with explicit depth gaps and source grades."""
import numpy as np
from approach import HERE, archived, geom, metric, output, save, sources, tiles
from mouth import read


def run(out):
    build = HERE/'build_r1/out'
    support = HERE/'check_r3/out'
    land,bed = archived()
    lat,lon = metric.world_latlon(bed.shape)
    with np.load(sources()['partition']) as z:
        native = z['cls']
    frame = geom.sheet_geom('lp',*native.shape)
    results = {}
    for body, modes in read(build/'APPROACH.json').items():
        group = {}
        for mode,record in modes.items():
            f,_ = tiles.read_tile(build/record['tile']['file'])
            with np.load(support/f'fj{body}_{mode}_support.npz') as z:
                np.testing.assert_array_equal(z['station_m'],f['station_m'])
                regional = z['regional_water_only_bed_m']
                supported = z['water_only_stencil']
            fixed = np.isfinite(f['fixed_bed_m'])
            assert not (fixed & supported).any()
            combined = np.where(fixed,f['fixed_bed_m'],regional)
            source = np.where(fixed,2,supported.astype(np.uint8))
            fields = dict(station_m=f['station_m'],native_yx=f['native_yx'],water_stage_m=f['stage_m'],
                          bed_m=combined,source_grade=source)
            meta = dict(pitch_m=250,grade_0='unknown',grade_1='coarse model on four wet native rays',
                        grade_2='fixed sill or retained model center',datum='Cëaroi sea level')
            row = tiles.write_tile(out,f'r13_{body}_{mode}_supported',fields,meta,sorted(fields))
            loaded,labels = tiles.read_tile(out/row['file'])
            assert tiles.verify_committed(out,row,sorted(loaded))==(True,'ok')
            assert labels['grade_0']=='unknown'
            z = loaded['bed_m']
            assert np.array_equal(np.isfinite(z),fixed|supported) and np.all(loaded['water_stage_m']==0)
            assert np.array_equal(z[supported],regional[supported])
            assert np.array_equal(z[fixed],f['fixed_bed_m'][fixed]) and z[0]==-170
            group[mode]=dict(tile=row, fixed=int(fixed.sum()),regional=int(supported.sum()),
                             unfilled=int(np.isnan(z).sum()))
        slat,slon=frame.latlon(*f['native_yx'][0])
        dist=metric.gc_km(slat,slon,lat[:,None],lon[None,:])
        rr,cc=np.where((dist<=150) & ~land & np.isfinite(bed) & (bed < -8))
        y,x=frame.inverse(lat[rr],lon[cc])
        cells=np.floor(np.column_stack((y,x))+.5).astype(int)
        inside=np.all((cells>=0)&(cells<native.shape),axis=1)
        group['deeper_within_150_km_straight_line']=dict(regional_centers=len(cells),
            on_lp_native_ocean=int((native[tuple(cells[inside].T)]==0).sum()))
        results[body]=group
    save(out/'APPROACH_TILES.json',results)


if __name__=='__main__':
    run(output())
