"""Stress existing nearest-source workspace without generating terrain.

REUSE CHECK: plains v140, registered profile and owned_process_v3 already own
the distance kernel, geometry and resource containment. Save metadata only.
"""
from pathlib import Path
import argparse,ctypes,hashlib,json,time,traceback
import numpy as np
import scipy
import l3_plains_stage_v140 as P

R=Path(__file__).resolve().parents[4]
B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
a.out.mkdir(exist_ok=False)

def identity(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()

class MemoryStatus(ctypes.Structure):
    _fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(name,ctypes.c_ulonglong) for name in
        ('total_phys','avail_phys','total_page','avail_page','total_virtual','avail_virtual','extended')]

try:
    mem=MemoryStatus();mem.length=ctypes.sizeof(mem)
    assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem))
    assert mem.avail_phys>=16*1024**3,'Less than 16 GiB host memory available'
    profile_path=B/'rss12/prepare_r1/out/PROFILE.json'
    profile=json.loads(profile_path.read_text());frame=profile['metric_frame'];shape=(frame['H'],frame['W']);n=int(np.prod(shape))
    assert n==11864181 and profile['raw_interface_complete']
    started=time.perf_counter()
    geometry,metric=P.district_latlon_geometry(frame,shape)
    east,north,chart=P.district_metric_chart(frame)
    pitch=float(min(np.min(np.hypot(metric['gyy'],metric['gxy'])),np.min(np.hypot(metric['gyx'],metric['gxx']))))*1000.
    chart_shape=(int(np.ceil((north.max()-north.min())/pitch+2.))+3,int(np.ceil((east.max()-east.min())/pitch+2.))+3)
    del east,north
    chart_cells=int(np.prod(chart_shape));octaves=[]
    for k in range(6):
        scale=max(2.,4000./pitch/2**k)
        lattice=tuple(int(np.ceil(size/scale))+3 for size in chart_shape)
        zoom=tuple(int(round(size*scale)) for size in lattice)
        octaves.append(dict(octave=k,scale_cells=scale,lattice_shape=lattice,zoom_shape=zoom,
            lattice_bytes=int(np.prod(lattice))*8,zoom_bytes=int(np.prod(zoom))*8))
    preparation_seconds=time.perf_counter()-started
    ballast=np.empty(n*256,np.uint8);ballast.fill(90)
    source=np.ones(shape,bool)
    begin=time.perf_counter();distance,(yy,xx)=P.district_nearest_metric(source,geometry)
    kernel_seconds=time.perf_counter()-begin
    maximum=0.
    for start in range(0,n,65536):
        ids=np.arange(start,min(start+65536,n));y,x=np.divmod(ids,shape[1])
        assert np.array_equal(yy.ravel()[ids],y) and np.array_equal(xx.ravel()[ids],x)
        maximum=max(maximum,float(np.max(distance.ravel()[ids])))
    assert maximum<=1e-5 and np.all(ballast[::4096]==90)
    report=dict(schema='full-frame-native-workspace-witness-v1',passed=True,cells=n,source_cells=n,
        source_population='all cells, maximum cardinality',caller_stress_reserve_bytes=ballast.nbytes,
        distance_output_bytes=distance.nbytes+yy.nbytes+xx.nbytes,all_self_neighbors_exact=True,
        maximum_self_distance_m=maximum,preparation_seconds=preparation_seconds,kernel_seconds=kernel_seconds,
        worker_seconds=time.perf_counter()-started,chart_shape=chart_shape,chart_cells=chart_cells,
        chart_pitch_m=pitch,chart=chart,noise_octaves=octaves,numpy_version=np.__version__,scipy_version=scipy.__version__,
        host_total_memory_bytes=mem.total_phys,host_available_memory_bytes=mem.avail_phys,
        full_carver_measured=False,formal_complete_memory_bound=False,terrain_generated=False,layouts=0,
        source_profile_sha256=identity(profile_path),
        code={path.relative_to(R).as_posix():identity(path) for path in (Path(__file__).resolve(),Path(P.__file__))},
        limitations=['All-source queries are self-neighbors, not worst-case search time for every sparse arrangement.',
            'Caller ballast is a declared stress reserve, not a complete live carver execution.',
            'Native flood arrays and transient allocations require separate source-level accounting.'])
    (a.out/'WORKSPACE.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k not in ('code','noise_octaves','limitations')},indent=2))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
    raise
