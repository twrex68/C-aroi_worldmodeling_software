"""Check the registered contact between the independently saved mouth and receiving profile."""
import numpy as np
from mouth import D,geom,output,read,save,tiles


def run(out):
    folder=D/'build_r4/out'
    frame=geom.sheet_geom('lp')
    results={}
    for row in read(folder/'TILES.json')['records']:
        fields,meta=tiles.read_tile(folder/row['file'])
        assert tiles.verify_committed(folder,row,sorted(fields))==(True,'ok')
        size=meta['extent_km']
        counts={}
        for pitch in (50,250):
            bed=fields[f'bed_{pitch}']
            stage=fields[f'stage_{pitch}']
            coords=fields[f'shelf_yx_{pitch}']
            xy=fields[f'shelf_along_across_m_{pitch}']
            diag=fields[f'shelf_diagnostic_m_{pitch}']
            supported=fields[f'shelf_control_only_m_{pitch}']
            np.testing.assert_array_equal(coords[0],meta['offshore_face_yx'])
            np.testing.assert_allclose(frame.latlon(*coords[-1]),meta['offshore_endpoint_latlon'],rtol=0,atol=1e-9)
            np.testing.assert_allclose(xy@np.linalg.inv(meta['native_to_along_across_m'])+meta['chart_center_yx'],coords,atol=1e-9,rtol=0)
            assert np.array_equal(np.isfinite(supported),fields[f'shelf_control_{pitch}'])
            assert np.isnan(supported[1:-1]).all() and np.all(supported[[0,-1]]==[-170,-8])
            # Check the actual raster footprint around the fractional registered seam
            # point. All four nodes must retain stage and every known mouth bed the sill.
            rc=xy[0,::-1]/pitch+(len(bed)-1)/2
            r,c=np.floor(rc).astype(int)
            neighborhood=bed[r:r+2,c:c+2]
            assert np.all(stage[r:r+2,c:c+2]==0)
            assert np.isfinite(neighborhood).any() and np.all(neighborhood[np.isfinite(neighborhood)]==diag[0])
            counts[pitch]=dict(shared_face_residual_m=0.,wet_face_nodes=4,
                mouth_face_nodes=int(np.isfinite(neighborhood).sum()),unknown_between_endpoint_stations=int(np.isnan(supported).sum()))
        results[size]=counts
    save(out/'TILE_CHECK.json',dict(verified=True,fixtures=results))


if __name__=='__main__':
    run(output())
