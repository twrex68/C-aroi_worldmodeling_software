"""Prepare actual native-ground sections for scoped fine-use review, not admission."""
import json
from pathlib import Path
import numpy as np
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from world_model.evidence.wa33.common import dispatch


def main(a):
    import rasterio
    from rasterio.warp import transform as coordinates
    from PIL import Image,ImageDraw,ImageFont
    from scipy.ndimage import binary_erosion
    assert declared.record()['declaration']['kind']=='earth_reference_data'
    store=Path('F:/LP-terrain/ChatGPT/world_model/evidence')
    metadata=load_json(store/'he56/terrain_r1/out/TERRAIN.json')
    # Complete existing source exclusions are contextual support, not a claim
    # that every 2019 2 m pixel has independently surveyed error or ice state.
    with np.load(store/'he56/maskfix_r1/out/upper_engadine/ROLE_SUPPORT.npz') as mask:
        eligible=mask['internal'] & mask['ground_union'] & mask['numeric'] & ~mask['boundary_uncertain']
    eligible=binary_erosion(eligible,iterations=1,border_value=0)
    with rasterio.open(metadata['grid50']['path']) as src:
        context_transform=src.transform;context_crs=src.crs
    rows=[]
    canvas=Image.new('RGB',(1600,1140),'white');draw=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',19)
    small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',15)
    draw.text((15,12),'SOURCE SUPPORT REVIEW | Swiss ground 2019 | 1 km tiles | fine use not admitted',font=font,fill='black')
    for n,path in enumerate(sorted((store/'he56/terrain_r1/out').glob('swissalti3d_*/response.bin'))):
        with rasterio.open(path) as src:
            z=src.read(1).astype(float);valid=src.read_masks(1)>0
            factor=int(round(50./src.res[0]));ny,nx=z.shape
            if src.res[0]!=src.res[1] or ny%factor or nx%factor:
                raise ValueError('Complete native 50 m child blocks required')
            ground=z.reshape(ny//factor,factor,nx//factor,factor).mean(axis=(1,3))
            complete=valid.reshape(ny//factor,factor,nx//factor,factor).all(axis=(1,3))
            yy,xx=np.indices(ground.shape)
            east=src.bounds.left+(xx+.5)*50.
            north=src.bounds.top-(yy+.5)*50.
            lon,lat=coordinates(src.crs,'EPSG:4326',east.ravel().tolist(),north.ravel().tolist())
            cx,cy=coordinates(src.crs,context_crs,east.ravel().tolist(),north.ravel().tolist())
            cc,rr=(~context_transform)*(np.asarray(cx),np.asarray(cy))
            rr=np.floor(rr).astype(int);cc=np.floor(cc).astype(int)
            inside=(rr>=0)&(cc>=0)&(rr<eligible.shape[0])&(cc<eligible.shape[1])
            good=np.zeros(len(rr),bool);good[inside]=eligible[rr[inside],cc[inside]]
            good=good.reshape(ground.shape)&complete
            output=a.out/(path.parent.name+'-50m.npz')
            np.savez_compressed(output,height_m=ground,eligible=good,east_m=east,north_m=north,
                                longitude=np.array(lon).reshape(ground.shape),latitude=np.array(lat).reshape(ground.shape))
            # Display source support and screened holes, not a numerically
            # calibrated relative descriptor outside an admitted use.
            gy,gx=np.gradient(z,src.res[1],src.res[0])
            shade=np.uint8(255*np.clip((.42*gx+.57*gy+.70)/np.sqrt(1+gx*gx+gy*gy),0,1))
            rgb=np.repeat(shade[:,:,None],3,axis=2)
            view=Image.fromarray(rgb).resize((500,500))
            screened=np.repeat(np.repeat(good,factor,axis=0),factor,axis=1)
            overlay=np.asarray(view).copy()
            screened_view=np.asarray(Image.fromarray(np.uint8(screened)*255).resize((500,500),Image.Resampling.NEAREST))>0
            overlay[~screened_view]=(overlay[~screened_view]*.45+np.array([140,25,45])*.55).astype(np.uint8)
            left,top=20+(n%2)*800,58+(n//2)*535
            canvas.paste(Image.fromarray(overlay),(left,top+24))
            draw.text((left,top),path.parent.name+' / '+str(int(good.sum()))+' eligible 50 m cells',font=small,fill='black')
            draw.text((left+515,top+30),'1 km source tile\n2 m original\n50 m complete means\n\nRed: excluded\nor uncertain\n\nQualitative\nsupport review only',font=small,fill='black',spacing=8)
            rows.append(dict(source=dict(path=str(path),**file_identity(path)),native_spacing_m=list(src.res),
                source_epoch='2019-01-01',source_crs=str(src.crs),source_bounds=list(src.bounds),
                complete_native_50m_cells=int(complete.sum()),eligible_50m_cells=int(good.sum()),
                output=dict(path=str(output),**file_identity(output)),fine_use_admitted=False))
    canvas.save(a.out/'SWISS-NATIVE-SUPPORT.png')
    (a.out/'FINE_SUPPORT.json').write_text(json.dumps(dict(status='PROPOSED_LOCAL_FINE_SOURCE_SUPPORT',rows=rows,
        limitations=['2019 original ground, current contextual exclusions; epoch-specific works and surface state remain uncertain.',
                     'One-cell additional mask guard is a conservative exclusion, not measured positional uncertainty.',
                     'No absolute-height fusion, raw-patch seed, erosion rate, individual causal glacial attribution, target range, or bank-wide fine qualification.'],
        source_use_permissions_changed=False,new_world_cells=0),indent=2)+'\n',encoding='utf-8')
    print('Original source sections and guarded exclusions prepared, not admitted.')


if __name__=='__main__':dispatch(main)
