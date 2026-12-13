"""Locate a retained natural-bedrock window for local fine-use assessment."""
import json
from pathlib import Path
import numpy as np
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
from world_model.evidence.wa33.common import dispatch


def main(a):
    import rasterio
    from rasterio.warp import transform as coordinates
    from scipy.ndimage import binary_erosion,uniform_filter
    from PIL import Image,ImageDraw,ImageFont
    assert declared.record()['declaration']['kind']=='earth_reference_data'
    store=Path('F:/LP-terrain/ChatGPT/world_model/evidence')
    path=store/'he56/maskfix_r1/out/upper_engadine/ROLE_SUPPORT.npz'
    with np.load(path) as data:
        mask=data['internal']&data['ground_union']&data['numeric']&~data['boundary_uncertain']
    guarded=binary_erosion(mask,iterations=1)
    support=uniform_filter(guarded.astype(float),size=61,mode='constant')
    y,x=np.unravel_index(np.argmax(support),support.shape)
    box=[int(y-30),int(x-30),int(y+31),int(x+31)]
    metadata=load_json(store/'he56/terrain_r1/out/TERRAIN.json')
    with rasterio.open(metadata['grid50']['path']) as src:
        z=src.read(1,window=rasterio.windows.Window(x-30,y-30,61,61))
        transform=src.window_transform(rasterio.windows.Window(x-30,y-30,61,61))
        crs=src.crs
        native_path=Path(metadata['native']['path'])
        bounds=rasterio.windows.bounds(rasterio.windows.Window(x-30,y-30,61,61),src.transform)
    lon,lat=coordinates(crs,'EPSG:4326',[(bounds[0]+bounds[2])/2],[(bounds[1]+bounds[3])/2])
    with rasterio.open(native_path) as src:
        from rasterio.warp import transform_bounds
        native_bounds=transform_bounds(crs,src.crs,*bounds,densify_pts=40)
        window=rasterio.windows.from_bounds(*native_bounds,src.transform).round_offsets().round_lengths()
        original=src.read(1,window=window,masked=True)
        if np.ma.getmaskarray(original).any():raise ValueError('Native source void in proposed window')
        np.savez_compressed(a.out/'NATIVE-CONTEXT.npz',height_m=np.asarray(original),
            transform=np.array(tuple(src.window_transform(window))),spacing_m=np.array(src.res))
    eligible=guarded[y-30:y+31,x-30:x+31]
    gy,gx=np.gradient(z.astype(float),50.)
    shade=np.uint8(255*np.clip((.42*gx+.57*gy+.70)/np.sqrt(1+gx*gx+gy*gy),0,1))
    rgb=np.repeat(shade[:,:,None],3,axis=2)
    rgb[~eligible]=(rgb[~eligible]*.45+np.array([140,25,45])*.55).astype(np.uint8)
    canvas=Image.new('RGB',(1050,860),'white');draw=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
    small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',16)
    draw.text((15,12),'PROPOSED LOCAL FINE SUPPORT | existing Swiss ground | not admitted',font=font,fill='black')
    canvas.paste(Image.fromarray(rgb).resize((760,760),Image.Resampling.NEAREST),(15,65))
    draw.text((790,100),f'{lat[0]:.4f} N\n{lon[0]:.4f} E\n\n3.05 km square\n50 m display\n10 m source\n\nRed: held\nor uncertain\n\nNo raw seed\nNo local error\ncalibration',font=small,fill='black',spacing=8)
    canvas.save(a.out/'BEDROCK-SUPPORT.png')
    np.savez_compressed(a.out/'BEDROCK-50m.npz',height_m=z,eligible=eligible,transform=np.array(tuple(transform)))
    (a.out/'BEDROCK-SUPPORT.json').write_text(json.dumps(dict(status='PROPOSED_LOCAL_SOURCE_SUPPORT_NOT_ADMITTED',
        parent_mask=dict(path=str(path),**file_identity(path)),source=metadata,
        box_yxyx=box,centre_lon_lat=[lon[0],lat[0]],eligible_50m_cells=int(eligible.sum()),
        total_50m_cells=int(eligible.size),source_use_permissions_changed=False,
        purpose='Candidate local relative-shape support for ridge and valley organization. Not a raw seed or absolute-height source.',
        limitations=['Mapped former-ice occupancy does not identify the cause of each local feature.',
                     'Finer works, survey-era state, exact causal boundaries and local absolute error remain uncertain.',
                     'Admit only complete eligible relative stencils after actual visual and original-resolution readback.']),indent=2)+'\n',encoding='utf-8')
    print('Natural bedrock window prepared:',box,'eligible',int(eligible.sum()),'of',eligible.size)


if __name__=='__main__':dispatch(main)
