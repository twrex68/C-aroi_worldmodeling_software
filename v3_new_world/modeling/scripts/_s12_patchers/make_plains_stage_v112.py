"""Opt-in exact row-strip boundary certificate for observed rigid placements.
Reuse the full stored-triangle orientation check and exact footprint integrator.
This is a geometric proof optimization, not reduced sampling or terrain detail.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'l3_plains_stage_v111.py').read_text(encoding='utf-8');text=old
text=text.replace('def verify_sampled_feature_map(target_xy_m, source_xy_m):','def verify_sampled_feature_map(target_xy_m, source_xy_m, *, structured_rows=False):',1)
needle='        ring=np.concatenate((xy[0],xy[1:,-1],xy[-1,-2::-1],xy[-2:0:-1,0]))'
addition='''        if structured_rows:
            # Every stored triangle is still checked above. A constant coordinate
            # on each row, strictly ordered rows and strictly ordered samples
            # give disjoint open row strips. The two side chains are monotone in
            # that coordinate and cannot cross: the boundary is simple. This
            # proves the same embedding without quadratic segment-pair searches.
            axes=[]
            for axis in (0,1):
                if not np.all(xy[:,:,axis]==xy[:,0:1,axis]):continue
                dr=np.diff(xy[:,0,axis]);dc=np.diff(xy[:,:,1-axis],axis=1)
                if (np.all(dr>0) or np.all(dr<0)) and (np.all(dc>0) or np.all(dc<0)):axes.append(axis)
            if len(axes)!=1:raise ValueError('Structured-row boundary certificate not applicable')
            return sign,dict(triangles=int(2*s1.size),boundary_vertices=int(2*xy.shape[0]+2*xy.shape[1]-4),
                nonadjacent_boundary_pairs_tested=0,boundary_certificate='strictly ordered disjoint row strips; all stored triangle signs checked')
'''
assert text.count(needle)==1;text=text.replace(needle,addition+needle,1)
text=text.replace('max_source_cells_per_triangle=4096,allow_unobserved=False):','max_source_cells_per_triangle=4096,allow_unobserved=False,structured_rows=False):',1)
start=text.index('def sample_earth_cell_means(');end=text.index('\ndef ',start+5);part=text[start:end]
needle='    embedding=verify_sampled_feature_map(target,mapped)';assert part.count(needle)==1;part=part.replace(needle,'    embedding=verify_sampled_feature_map(target,mapped,structured_rows=structured_rows)',1);text=text[:start]+part+text[end:]
needle='sample_earth_cell_means(z[a:b,c:d],25.,o[a:b,c:d],xy,mapped,allow_unobserved=True)';assert text.count(needle)==1;text=text.replace(needle,needle[:-1]+',structured_rows=True)',1)
ast.parse(text);dest=p/'l3_plains_stage_v112.py';assert not dest.exists();dest.write_text(text,encoding='utf-8');print(dest)
