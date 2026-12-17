from PIL import Image
from scipy import ndimage as nd
a=D/'ink_r1/out'
reg=read(a/'registration.json')
m=np.load(a/'observations.npz')
tr=m['plate_mask']
y,x=np.where(tr)
boxes=[]
test=np.zeros_like(tr)
for iy,ix in np.unique(np.stack([y//48,x//48],1),axis=0):
    sel=(y//48==iy)&(x//48==ix)
    ys=y[sel]*2;xs=x[sel]*2
    box=[max(0,int(ys.min()-16)),max(0,int(xs.min()-16)),min(7572,int(ys.max()+18)),min(8192,int(xs.max()+18))]
    boxes.append(box)
    t,l,b,r=box
    test[t//2:b//2,l//2:r//2]=True
assert test[tr].all()
save('locator.json',dict(type='bboxes',yxyx_list=boxes,note='LP source ink search envelopes only. A 16 native pixel margin covers typical shoreline fit residuals. Gaps, occlusion, exceptional coastal mismatches and undrawn connectors remain open. These boxes do not prescribe physical channel widths.'))
base=D/'build_r2/out'
back=Image.open(base/'Base.png').convert('RGBA')
back.alpha_composite(Image.open(base/'Borders.png'))
back.alpha_composite(Image.open(a/'Authored.png'))
for layer in ['IDs','Lakes']:back.alpha_composite(Image.open(base/(layer+'.png')))
back.convert('RGB').save(out/'Authored-districts.png')
orig=np.asarray(Image.open(base/'Rivers.png'))
old=(orig[:,:,0]<20)&(orig[:,:,3]>180)
d=nd.distance_transform_edt(~tr)
save('qa.json',dict(boxes=len(boxes),districts=len(reg['touch']),touched_native_sample_points=int(tr.sum()),old_blue_layer_near_new_ink_fraction_8_map_pixels=float((d[old]<=8).mean()),screen_only=True))

