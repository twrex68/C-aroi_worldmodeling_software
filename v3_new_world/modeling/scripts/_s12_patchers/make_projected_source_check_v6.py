from pathlib import Path
import ast,hashlib
p=Path('v3_new_world/modeling/scripts/_scratch/projected_source_check_20261031_v5.py');raw=p.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='3bfd1045dbc6bc801fb901ed0b7e70bbecd4efa109430be726732f7cde7a0ba3'
s=raw.decode('utf-8');old='                            assert actual.equals(declared,ignore_axis_order=True)'
new="""                            # Test physical definition and transformation, not CRS text identity.
                            assert actual.is_projected and declared.is_projected
                            assert actual.to_authority(min_confidence=100) is not None
                            assert actual.coordinate_operation.to_json_dict()==declared.coordinate_operation.to_json_dict()
                            assert actual.datum.to_json_dict()['id']==declared.datum.to_json_dict()['id']
                            assert actual.ellipsoid==declared.ellipsoid and actual.prime_meridian==declared.prime_meridian
                            assert {v.direction for v in actual.axis_info}=={'east','north'}
                            assert all(v.unit_name=='metre' for v in actual.axis_info)
                            mapping=Transformer.from_crs(actual,declared,always_xy=True)
                            assert mapping.accuracy==0
                            qx=np.array([ds.bounds.left,ds.bounds.right,ds.bounds.left,ds.bounds.right])
                            qy=np.array([ds.bounds.bottom,ds.bounds.bottom,ds.bounds.top,ds.bounds.top])
                            mx,my=mapping.transform(qx,qy)
                            assert np.array_equal(mx,qx) and np.array_equal(my,qy)"""
assert s.count(old)==1;s=s.replace(old,new,1);ast.parse(s)
p=Path('v3_new_world/modeling/scripts/_scratch/projected_source_check_20261031_v6.py');assert not p.exists();p.write_text(s,encoding='utf-8');print(hashlib.sha256(p.read_bytes()).hexdigest())