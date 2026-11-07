from pathlib import Path
import ast,hashlib
p=Path('v3_new_world/modeling/scripts/_scratch/projected_source_check_20261031_v4.py');s=p.read_text(encoding='utf-8');s=s.replace('import rasterio\n','import rasterio\nfrom pyproj import CRS, Transformer\n',1)
old="                            assert ds.count==1 and ds.crs.to_epsg()==group['epsg']"
new="""                            assert ds.count==1
                            actual=CRS.from_user_input(ds.crs);declared=CRS.from_epsg(group['epsg'])
                            assert actual.equals(declared,ignore_axis_order=True)
                            cx=(ds.bounds.left+ds.bounds.right)/2;cy=(ds.bounds.bottom+ds.bounds.top)/2
                            tx,ty=Transformer.from_crs(actual,declared,always_xy=True).transform(cx,cy)
                            assert abs(tx-cx)<1e-5 and abs(ty-cy)<1e-5
                            assert np.max(np.abs(np.array(ds.bounds)-row['native_bbox_epsg25830']))<=group['native_step_m']+1e-5"""
assert s.count(old)==1;s=s.replace(old,new,1);ast.parse(s)
p=Path('v3_new_world/modeling/scripts/_scratch/projected_source_check_20261031_v5.py');assert not p.exists();p.write_text(s,encoding='utf-8');print(hashlib.sha256(p.read_bytes()).hexdigest())