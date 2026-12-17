from PIL import Image
import hashlib
from scipy import ndimage as nd,optimize
src=W/'obligations/records/lp_authored_rivers_20261215/author_map.png'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='6a450e9f554cc44b36fad9f62338117fa2f9c26781bb3870ffa39e2e6a48e937'
im=np.asarray(Image.open(src).convert('RGB'))
r,g,b=im.transpose(2,0,1)
wet=(b>180)&(r<120)&(g>145)
ink=(r<90)&(g>=160)&(g<=170)&(b>=98)&(b<=136)
l,n=nd.label(ink,np.ones((3,3)))
sizes=np.bincount(l.ravel())
valid=sizes>=8
valid[0]=False
mask=valid[l]
a=np.asarray(Image.open(D/'build_r2/out/Base.png'))
water=(a[:,:,2]>a[:,:,0])&(a[:,:,2]>a[:,:,1])&(a[:,:,2]>200)
water=np.zeros_like(water)
for col in [[214,231,239],[160,202,222],[135,201,230],[68,157,199]]:water|=(a==col).all(2)
def shore(w):
    return w&~nd.binary_erosion(w,border_value=1)
y,x=np.where(shore(water))
p=np.column_stack((x,y,np.ones(len(y))))
M=np.array([[1.122,0,782],[0,1.135,85.]])
for scale in [20,6,2,0]:
    def blurred(w):return nd.gaussian_filter(w.astype('float32'),scale)>.5 if scale else w
    ys,xs=np.where(shore(blurred(water)))
    sample=np.column_stack([xs,ys,np.ones(len(ys))])[::5]
    dist=nd.distance_transform_edt(~shore(blurred(wet))).astype('float32')
    def fun(t):return nd.map_coordinates(dist,(t.reshape(2,3)@sample.T)[::-1],order=1,mode='nearest',output=float)
    M=optimize.least_squares(fun,M.ravel(),loss='soft_l1',f_scale=max(2,scale),x_scale='jac',max_nfev=40,diff_step=1e-5).x.reshape(2,3)
err=nd.map_coordinates(dist,(M@p.T)[::-1],order=1,mode='nearest')
y,x=np.where(mask)
uv=np.linalg.solve(M[:,:2],np.array([x,y])-M[:,2,None])
x,y=np.rint(uv).astype(int)
ok=(x>=0)&(x<4096)&(y>=0)&(y<3786)
tr=np.zeros_like(water)
tr[y[ok],x[ok]]=1
ids=np.asarray(Image.open(D/'build_r2/out/Index.png'))
rows=read(D/'build_r2/out/Review.json')['districts']
touch={rows[j-1]['district']:int(v) for j,v in enumerate(np.bincount(ids[tr])) if j and v}
save('registration.json',dict(source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),map_xy1_to_source_xy=M.tolist(),map_pixel_native_step=2,shore_error_source_px_p50_p90_p95_p99=np.percentile(err,[50,90,95,99]).tolist(),ink_pixels=int(mask.sum()),outside=int((~ok).sum()),components=int(valid.sum()),touch=touch))
np.savez_compressed(out/'observations.npz',source_mask=mask,source_unfiltered=ink,plate_mask=tr)
overlay=np.zeros((*water.shape,4),np.uint8)
overlay[nd.binary_dilation(tr,iterations=4)]=[255,255,255,215]
overlay[nd.binary_dilation(tr,iterations=2)]=[7,63,146,255]
layer=Image.fromarray(overlay)
layer.save(out/'Authored.png')
back=Image.fromarray(a).convert('RGBA')
back.alpha_composite(Image.open(D/'build_r2/out/Borders.png'))
back.alpha_composite(layer)
back.convert('RGB').resize((1050,971),Image.Resampling.LANCZOS).save(out/'Check.png')

