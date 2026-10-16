"""Group overlapping water searches while retaining all original query regions."""
import argparse
from prepare_carrand_texture_dependencies_v1 import base,finish
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save


def area(b):return (b[1]-b[0])*(b[3]-b[2])


def union(a,b):return [min(a[0],b[0]),max(a[1],b[1]),min(a[2],b[2]),max(a[3],b[3])]


def main():
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=('build','verify'));a=ap.parse_args()
    module='build_carrand_texture_water_v1' if a.stage=='build' else 'verify_carrand_texture_water_v1'
    stem='carrand_texture_water_donors_v1' if a.stage=='build' else 'carrand_texture_water_verified_v1'
    cfg,deps,sources=base(stem,module)
    rr,receipt=passed('carrand_texture_driver_requirements_v2');doc=read(rr['result']['control']['path'])
    cfg['inputs']['requirements']=rr['result']['control']
    cfg['execution']['prerequisites'].append(dict(stage='original_driver_requirements',receipt=receipt,control=rr['result']['control']))
    if a.stage=='build':
        groups=[]
        for row in doc['regions']:
            if not row['missing_water_cells']:continue
            b=row['proposed_context_bbox'];expanded=[max(0,b[0]-512),min(7572,b[1]+512),max(0,b[2]-512),min(8192,b[3]+512)]
            groups.append(dict(bbox=expanded,regions=[row]))
        while True:
            best=None
            for i in range(len(groups)):
                for j in range(i+1,len(groups)):
                    b=union(groups[i]['bbox'],groups[j]['bbox']);saving=area(groups[i]['bbox'])+area(groups[j]['bbox'])-area(b)
                    if saving>0 and (best is None or saving>best[0]):best=(saving,i,j,b)
            if best is None:break
            _,i,j,b=best;groups[i]=dict(bbox=b,regions=groups[i]['regions']+groups[j]['regions']);groups.pop(j)
        for i,g in enumerate(groups):g['id']=i+1
        plan=E+'carrand_texture_water_plan_v1.json'
        save(plan,dict(passed=True,requirements=rr['result']['control'],padding_px=512,groups=groups,
            regions=sorted(r['initial_region'] for g in groups for r in g['regions']),sample_cells=sum(area(g['bbox']) for g in groups),
            scope='Greedy merges only when bounding-union sampling is cheaper than separate rectangles. Original512-pixel support per context is preserved. Numeric clearance and physical-water replay still required.'))
    else:
        plan=E+'carrand_texture_water_plan_v1.json'
        r,rr=passed('carrand_texture_water_donors_v1');cfg['inputs']['candidate']=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='water_donors',receipt=rr,control=r['result']['control']))
    cfg['inputs']['water_plan']=ref(plan)
    sources[T+'prepare_carrand_texture_water_v1.py']=ref(T+'prepare_carrand_texture_water_v1.py')
    finish(stem,cfg,deps,sources)


if __name__=='__main__':main()
