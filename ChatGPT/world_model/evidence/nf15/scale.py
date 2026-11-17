"""nf15 scale measurement for the floors-follow plains form. Consuming step: README shortest path step 3 (planning only).

Question: what time and memory does network_first.construct need per cell in the form
plains_feathered_graded_follow_v1, so the cost of the 11,864,181-cell inland frame can be stated before any request?
Analytical input only: a plane falling 0.07 m per km (the median fall measured on the real plain, probe_r16) with a
1 km fixed collar, one authored point, constant 50 m metric and smoothed random noise. Three sizes. No real control,
no registered surface, no saved heights. Gates: fixed exact, complete drainage. Reported: seconds and peak process
memory per size, and a straight-line projection to the full frame (a projection, not a measurement).
"""
import argparse,ctypes,json,sys,time,traceback
from ctypes import wintypes
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
class PMC(ctypes.Structure):
    _fields_=[('cb',wintypes.DWORD),('PageFaultCount',wintypes.DWORD)]+[(k,ctypes.c_size_t) for k in ('PeakWorkingSetSize','WorkingSetSize','QuotaPeakPagedPoolUsage','QuotaPagedPoolUsage','QuotaPeakNonPagedPoolUsage','QuotaNonPagedPoolUsage','PagefileUsage','PeakPagefileUsage')]
def peak():
    c=PMC();c.cb=ctypes.sizeof(PMC);h=ctypes.windll.kernel32.GetCurrentProcess;h.restype=wintypes.HANDLE
    f=ctypes.windll.psapi.GetProcessMemoryInfo;f.argtypes=[wintypes.HANDLE,ctypes.POINTER(PMC),wintypes.DWORD];assert f(h(),ctypes.byref(c),c.cb);return int(c.PeakWorkingSetSize)
try:
    import numpy as np
    from scipy import ndimage
    import l3_plains_stage_v150 as producer
    from world_model import network_first as nf
    from world_model.tests.test_witness_construction import raw_oracle
    targets=dict(slope_p50_deg=2.3127,slope_p90_deg=5.3556,relief_1km_mw_m=30.1313,structure_hurst=.5546);relief=targets['relief_1km_mw_m']
    form=dict(producer.NETWORK_FIRST_PLAINS_FORMS['plains_feathered_graded_follow_v1']);settings=dict(design_relief_m=form.pop('design_over_relief_target')*relief,**form)
    rows=[];full=11864181
    for h,w in ((347,511),(700,1000),(1100,1500)):
        y,x=np.mgrid[:h,:w];base=(310.-.07*.05*(y+x)/np.sqrt(2.)).astype(np.float32);collar=20
        context=(y<collar)|(y>=h-collar)|(x<collar)|(x>=w-collar);authored=np.zeros((h,w),bool);authored[h//2,w//2]=True;ports=(y==h-1)|(x==w-1)
        geometry={k:np.full((h,w),v) for k,v in dict(gyy=.05,gxy=0.,gyx=0.,gxx=.05,area_km2=.0025).items()}
        noise=ndimage.gaussian_filter(np.random.default_rng(20261116).standard_normal((h,w)),6.);noise=(noise-noise.mean())/noise.std()
        distance=ndimage.distance_transform_edt(~(authored|context))*50.;del y,x
        before=peak();start=time.perf_counter()
        z,stages,report=nf.construct(base,authored,context,ports,geometry,noise,distance,targets=targets,max_raise_m=2*relief,max_lower_m=30.,taper_m=1000.,**settings)
        seconds=time.perf_counter()-start;after=peak();fixed=authored|context
        rows.append(dict(shape=[h,w],cells=h*w,seconds=seconds,peak_process_bytes=after,peak_before_bytes=before,fixed_exact=bool(np.array_equal(z[fixed],base[fixed])),
            drains=bool(raw_oracle(z,ports)==base.size),channel_cells=report['channel_cells'],ramped_cells=report['ramped_cells'],breached_cells=report['breached_cells'],lifted_pits=report['lifted_pits'],
            highest_above_base_m=float((z.astype(float)-base).max()),mean_above_base_m=float((z.astype(float)-base)[~fixed].mean())))
        del z,stages,base,noise,distance,geometry
    a_,b_=rows[-2],rows[-1];per_cell_s=(b_['seconds']-a_['seconds'])/(b_['cells']-a_['cells']);per_cell_b=(b_['peak_process_bytes']-a_['peak_process_bytes'])/(b_['cells']-a_['cells'])
    projection=dict(cells=full,seconds=b_['seconds']+per_cell_s*(full-b_['cells']),peak_process_bytes=b_['peak_process_bytes']+per_cell_b*(full-b_['cells']),bytes_per_cell=per_cell_b,seconds_per_million_cells=per_cell_s*1e6,
        note='Straight line through the two largest sizes. The first size includes compilation. Peak memory is a running maximum, so each size is an upper reading. Not a measurement of the real frame.')
    (a.out/'REPORT.json').write_text(json.dumps(dict(passed=all(r['fixed_exact'] and r['drains'] for r in rows),rows=rows,projection_to_inland_frame=projection,settings=settings,
        analytical_input=True,real_terrain_attempt=False,scientific_acceptance=False,production_adoption=False),indent=2,allow_nan=False)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
