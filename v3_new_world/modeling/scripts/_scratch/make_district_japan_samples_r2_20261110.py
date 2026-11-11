"""Reuse verified retained tiles and quarantine anomalous source pixels explicitly."""
from pathlib import Path
import hashlib
p=Path(__file__).parent;s=(p/'district_japan_samples_20261110.py').read_text(encoding='utf-8')
s=s.replace("support=np.zeros(shape,dtype='uint8')","support=np.zeros(shape,dtype='uint8');quarantine=np.zeros(shape,dtype='uint8');anomalies=[]")
s=s.replace('https://gbank.gsj.jp/seamless/elev2/','https://tiles.gsj.jp/tiles/elev2/')
needle="                    if key not in cache:\n                        record=dict(key=key,url=url,product=product)"
replacement="""                    if key not in cache:
                        for prior in cfg.get('reuse_campaigns',[]):
                            old=ROOT/prior/'out'/(key+'.json')
                            if not old.exists():continue
                            rr=read(old)
                            if rr.get('status')!='RETAINED':continue
                            payload=ROOT/rr['payload_path'] if rr.get('payload_path') else old.parent/key/'response.bin'
                            assert hashlib.sha256(payload.read_bytes()).hexdigest()==rr['sha256']
                            cache[key]=dict(rr,payload_path=str(payload.relative_to(ROOT)),reused_record=str(old.relative_to(ROOT)),reused_record_sha256=hashlib.sha256(old.read_bytes()).hexdigest());save(OUT/(key+'.json'),cache[key]);break
                    if key not in cache:
                        record=dict(key=key,url=url,product=product)"""
assert needle in s;s=s.replace(needle,replacement)
s=s.replace("raw=(OUT/key/'response.bin').read_bytes()","raw=(ROOT/record['payload_path'] if record.get('payload_path') else OUT/key/'response.bin').read_bytes()")
s=s.replace("                    assert not np.any(valid&((z<-1000)|(z>5000)))","""                    bad=valid&((z<-1000)|(z>5000));assert int(bad.sum())<=64,'Large anomalous region requires separate investigation'
                    if np.any(bad):
                        anomalies.append(dict(key=key,pixels=[dict(row=int(r),col=int(c),height_m=float(z[r,c])) for r,c in np.argwhere(bad)]));quarantine[ys,xs][bad]=1;valid[bad]=False""")
s=s.replace("        valid=height!=-9999;assert np.any(valid),'No fine sample cells'","""        excluded=np.zeros((n,n),dtype='uint8')
        reproject(quarantine,excluded,src_transform=source_transform,src_crs='EPSG:3857',dst_transform=out_transform,dst_crs=f'EPSG:{epsg}',resampling=Resampling.max,num_threads=1,warp_mem_limit=128)
        height[excluded!=0]=-9999;owners[excluded!=0]=0
        valid=height!=-9999;assert np.any(valid),'No fine sample cells'
        result.update(anomalous_source_pixels=anomalies,quarantined_target_cells=int(np.count_nonzero(excluded)),quarantine_rule='Reject out-of-range pixels and any target cell touched by them; preserve raw bytes and explicit mask. This is an invalid-data quarantine, not scientific source admission.')""")
s=s.replace('product_index_nearest=owners','product_index_nearest=owners,invalid_source_quarantine=excluded')
s=s.replace("'shizuoka':0.5","'shizuoka':None")
s=s.replace("limitations=['GSJ lower-zoom","limitations=['Shizuoka native horizontal spacing is unverified; the older 0.5 m claim is corrected by this record.', 'GSJ lower-zoom")
d=p/'district_japan_samples_20261110_r2.py'
with d.open('x',encoding='utf-8') as f:f.write(s)
print(hashlib.sha256(d.read_bytes()).hexdigest())
