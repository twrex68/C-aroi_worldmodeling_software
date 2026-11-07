"""One diagnosed correction: register connected donor landforms by actual contacts.
REUSE CHECK: same F108 join and reviewed six windows. No own-truth input,
amplitude changes, noise, blend bands, fitted-output sweep or new source extent.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'_scratch/source_gap_reconstruction_20261106.py').read_text(encoding='utf-8');new=old.replace("source_gap_reconstruction_20261106'","source_gap_reconstruction_20261106_r2'").replace("_w_sgr_20261106'","_w_sgr_20261106_r2'")
start=new.index(' for donor in cases:');end=new.index(' if not choices:',start)
new=new[:start]+''' # Height-only matching at one arbitrary source position can place a donor
 # ridge across the recipient valley. Use the existing contact-gradient rule
 # and integer registration inside the SAME reviewed source windows instead.
 # No derivative or search score uses hidden target ground.
 base=np.where(observed,values,0.);target_e=np.diff(base,axis=1);target_s=np.diff(base,axis=0)
 contact_e=observed[:,:-1]&observed[:,1:]&(perimeter[:,:-1]|perimeter[:,1:]);contact_s=observed[:-1]&observed[1:]&(perimeter[:-1]|perimeter[1:]);assert contact_e.any() and contact_s.any()
 required=ndimage.binary_dilation(unknown,structure=np.ones((3,3),bool),iterations=2)
 ry,rx=np.nonzero(required);ey,ex=np.nonzero(contact_e);sy,sx=np.nonzero(contact_s);h,w=values.shape
 for donor in cases:
  if donor['id']==case['id']:continue
  assert sha(donor['truth'])==donor['truth_sha256']
  with load(donor['truth']) as f:z=f['height_m'];valid=f['truth_valid'] if 'truth_valid' in f.files else np.ones(z.shape,bool)
  for quarter in (0,2):
   native=np.rot90(z,quarter).copy();native_valid=np.rot90(valid,quarter).copy();assert native.shape==values.shape
   east0=np.diff(native,axis=1);south0=np.diff(native,axis=0);best=None;tested=0
   for dy in range(-int(ry.min()),h-int(ry.max())):
    for dx in range(-int(rx.min()),w-int(rx.max())):
     if not native_valid[ry+dy,rx+dx].all():continue
     de=target_e[ey,ex]-east0[ey+dy,ex+dx];ds=target_s[sy,sx]-south0[sy+dy,sx+dx];cost=float((np.dot(de,de)+np.dot(ds,ds))/(len(de)+len(ds)));tested+=1
     key=(cost,abs(dy)+abs(dx),dy,dx)
     if best is None or key<best:best=key
   if best is None:
    ranked.append(dict(reference_id=donor['id'],quarter_turn=quarter,eligible=False,reason='No fully observed registered support inside reviewed window'));continue
   cost,_,dy,dx=best;source=np.zeros(values.shape);source[ry,rx]=native[ry+dy,rx+dx];delta=values[perimeter]-source[perimeter]
   record=dict(reference_id=donor['id'],quarter_turn=quarter,source_shift_yx=[dy,dx],eligible=True,datum_offset_m=float(delta.mean()),boundary_height_mse_m2=float(np.var(delta)),contact_gradient_mse_m2=cost,registration_positions_tested=tested,source_payload_sha256=donor['truth_sha256']);ranked.append(record);choices.append((cost,donor['id'],quarter,source,record))
''' +new[end:]
new=new.replace("'Existing boundary height mismatch after one datum offset; no amplitude or scale change; fixed0/180degree whole-context orientation.'","'Minimum observed cardinal contact-gradient residual; integer translation and0/180degree rotation within same reviewed donor window; no scale/amplitude change, no target truth or fitted-output search.'")
ast.parse(new);dest=p/'_scratch/source_gap_reconstruction_20261106_r2.py';assert not dest.exists();dest.write_text(new,encoding='utf-8');print(dest)
