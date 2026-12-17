from PIL import Image
from world_model.lp_terrain_bindings import LPGeologyMap
p=np.load(RF/'partition_20260924_v17d_lp/lp_partition.npz')
c=p['cls']
i=np.load(RF/'districts_20260920_v9/lp_districts.npz')['instance']
a=np.load(RF/'lp_rf1_masks.npz')
save('info.json',dict(keys=p.files,classes=str(np.unique(c,return_counts=True)),shape=str(i.shape),idx=str(np.unique(i)),masks={k:str((a[k].shape,a[k].dtype,np.unique(a[k][::16,::16])[:16])) for k in ['land','drain','lakes','ranges','lone','foot','rift','passes']},land=str(np.unique(c[a['land'].astype(bool)],return_counts=True))))
Image.fromarray(np.uint8(c*39)).resize((900,832)).save(out/'test.png')
g=LPGeologyMap.load()
save('geo.json',str(g.sample(*np.mgrid[:7572:8,:8192:8]).shape))
