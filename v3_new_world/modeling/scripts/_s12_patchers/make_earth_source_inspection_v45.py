"""Single-grid source/control-field review in the existing inspector.
REUSE CHECK: inspector44 native-art and registered-grid views, geometry3,
source26 receipt. No terrain renderer, new height recipe or reference bank.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1]
old=(p/'_scratch/earth_source_inspection_20261031_v44.py').read_text(encoding='utf-8')
fn=r'''
def inspect_single_grid_support():
    from scipy import ndimage
    import cearoi_s12_sheet_geom_v3 as G
    ap=argparse.ArgumentParser()
    for key in ('single-grid-support','native-inventory','flat-art','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();src=Path(a.single_grid_support);out=Path(a.out);out.mkdir()
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    def digest(p):
        h=hashlib.sha256()
        with Path(p).open('rb') as f:
            for b in iter(lambda:f.read(1048576),b''):h.update(b)
        return h.hexdigest()
    r=read(src/'READBACK.json');n=Path(a.native_inventory);nr=read(n/'READBACK.json')
    assert digest(src/'read_support.npz')==r['payload_sha256'] and digest(n/'native_inventory.npz')==nr['inventory_sha256']
    with np.load(n/'native_inventory.npz') as data:
        origin=data['origin_yx'];parent=data['parent_tributary'];pilot=data['pilot_native_support'];oldcorners=data['fine_frame_native_corners_yx']
    with np.load(src/'read_support.npz') as data:
        locator=data['native_basin_locator'];assert locator.shape==(r['frame']['H'],r['frame']['W'])
        assert not data['authored_protected'].any() and not data['water'].any()
    g=G.sheet_geom('lp');fine=G.sheet_geom('lp',frame=r['frame']);h,w=locator.shape
    corners=np.array([[-.5,-.5],[-.5,w-.5],[h-.5,w-.5],[h-.5,-.5]])
    lat,lon=fine.latlon(corners[:,0],corners[:,1]);ny,nx=g.inverse(lat,lon)
    y0,y1,x0,x1=r['frame']['source_bounds_yxyx'];y0-=3;y1+=3;x0-=3;x1+=3
    sl=np.s_[y0-origin[0]:y1-origin[0],x0-origin[1]:x1-origin[1]]
    Image.MAX_IMAGE_PIXELS=100_000_000
    with Image.open(a.flat_art) as im:rgb=np.asarray(im.convert('RGB').crop((x0,y0,x1,y1))).copy()
    m=parent[sl];rgb[m]=np.uint8(.65*rgb[m]+.35*np.array([20,170,70]))
    border=m&~ndimage.binary_erosion(m);rgb[border]=[0,100,45]
    p=pilot[sl];rgb[p&~ndimage.binary_erosion(p)]=[0,215,220]
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',28);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',23)
    page=Image.new('RGB',(2400,1850),'white');d=ImageDraw.Draw(page)
    d.text((25,15),'Single 25 m production grid | proposed source/control field, NOT carved terrain',font=font,fill='black')
    d.text((25,58),'LP-E024 rolling plains | Green: complete native parent locator. Cyan: accepted pilot source support.',font=small,fill='black')
    d.text((25,92),'Blue: new read frame. Magenta: old pilot frame, retained only as evidence. Red: unchanged physical outlet anchor.',font=small,fill='black')
    sy,sx=g.step_at((y0+y1)/2,(x0+x1)/2);ratio=(y1-y0)*sy/((x1-x0)*sx)
    width=min(1000,round(1120/ratio));height=round(width*ratio);px,py=25,190
    page.paste(Image.fromarray(rgb).resize((width,height),Image.Resampling.NEAREST),(px,py))
    def xy(y,x):return px+(x-x0+.5)/(x1-x0)*width,py+(y-y0+.5)/(y1-y0)*height
    for coords,col in [(np.column_stack((ny,nx)),(35,80,210)),(oldcorners,(200,30,175))]:
        points=[xy(*q) for q in coords];d.line(points+[points[0]],fill=col,width=4)
    ay,ax=g.inverse(*r['anchor_latlon']);cx,cy=xy(ay,ax);d.ellipse((cx-7,cy-7,cx+7,cy+7),fill='red')
    d.text((px,145),'Unchanged author art and native control locators',font=font,fill='black')
    bar=20/((x1-x0)*sx)*width;d.line((px,py+height+16,px+bar,py+height+16),fill='black',width=4)
    d.text((px+bar+12,py+height+2),'20 km | north up',font=small,fill='black')
    d.text((1110,145),'Retained source field: basin locator and read context',font=font,fill='black')
    # Render the saved actual fine mask; visual reduction never changes storage.
    overview=np.empty((h,w,3),np.uint8);overview[:]=[226,233,242];overview[locator]=[105,185,135]
    fw,fh=round(width*.78),round(height*.78);page.paste(Image.fromarray(overview).resize((fw,fh),Image.Resampling.NEAREST),(1110,190))
    ay,ax=r['anchor_yx'];cx=1110+(ax+.5)/w*fw;cy=190+(ay+.5)/h*fh
    d.ellipse((cx-5,cy-5,cx+5,cy+5),fill='red')
    d.text((1110,190+fh+15),'Green is a coarse-derived locator, NOT a frozen fitting edge.',font=small,fill='black')
    lines=[f"{h:,} x {w:,} = {h*w:,} actual fine cells; one consistent grid.",
           f"Complete parent: {r['parent_native_area_km2']:,.2f} km2 / {r['complete_native_basin_cells']:,} native cells.",
           'All saved cells valid; no recorded protected/water/design-fixed overlap.',
           'The two-native-cell read margin is numerical context, not proven bank width.',
           f"Outlet: {r['anchor_latlon'][0]:.8f} N, {r['anchor_latlon'][1]:.8f} E; retained target {r['retained_physical_anchor_height_m']:.5f} m.",
           'Pilot arrays remain exact. No old pilot heights were pasted into this grid.',
           'No held/editable mask published; specific fitting remains open.',
           'Natural banks, outside continuation and actual target fit still need qualification.']
    top=1370
    for i,line in enumerate(lines):d.text((25,top+37*i),line,font=small,fill='black')
    d.text((25,1755),'Review: accept this geographic source/control field for continued bank and holistic-placement qualification?',font=font,fill='black')
    d.text((25,1805),'This does not approve a terrain launch, smooth terrain, new erosion, final joins or a budget change.',font=small,fill='black')
    target=out/'comparison.png';page.save(target)
    report=dict(status='SINGLE_GRID_CONTROL_FIELD_REVIEW_PENDING',plate_sha256=digest(target),support_sha256=r['payload_sha256'],
        native_inventory_sha256=nr['inventory_sha256'],author_art_sha256=digest(a.flat_art),visible_native_parent_cells=int(parent[sl].sum()),
        saved_fine_locator_cells=int(locator.sum()),frame=r['frame'],native_crop=[y0,y1,x0,x1],layouts=1,terrain_attempts=0,
        geographic_bounds=dict(north=float(lat.max()),south=float(lat.min()),west=float(lon.min()),east=float(lon.max())),
        limitations=['Control field only; not a morphology comparison or complete-bank certification.'])
    assert report['visible_native_parent_cells']==r['complete_native_basin_cells']
    (out/'READBACK.json').write_text(json.dumps(report,indent=2),encoding='utf-8')

if '--single-grid-support' in sys.argv:
    inspect_single_grid_support();raise SystemExit(0)

'''
marker='def inspect_production_geography():'
assert old.count(marker)==1
new=old.replace(marker,fn+marker);ast.parse(new)
target=p/'_scratch/earth_source_inspection_20261031_v45.py';assert not target.exists()
target.write_text(new,encoding='utf-8');print(target)
