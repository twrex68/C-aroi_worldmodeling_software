"""Stage52-region working-grid orchestration without changing regional recipes."""
import ast,datetime
from prepare_carrand_region143_context_v3 import ROOT,T,E,ref
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import current,CHAIN
rows=[]
def emit(old,new,replacements):
    s=(ROOT/T/old).read_text(encoding='utf-8')
    for a,b in replacements:
        assert a in s,(old,a);s=s.replace(a,b)
    ast.parse(s)
    with (ROOT/T/new).open('xb') as f:f.write(s.encode('utf-8'))
    rows.append(dict(original=ref(T+old),adapted=ref(T+new),replacements=replacements))
emit('measure_carrand_texture_geometry_v1.py','measure_carrand_growth_working_geometry_v1.py',[
    ('all59','all52'),('len(rows)==59','len(rows)==52'),('CARRAND_TEXTURE_GEOMETRY_v1','CARRAND_GROWTH_WORKING_GEOMETRY_v1')])
emit('run_carrand_texture_fine_v1.py','run_carrand_growth_fine_v1.py',[
    ('the59','the52'),('all59','all52'),("{'rows_up':59}","{'rows_up':52}"),('len(rows)==59','len(rows)==52'),('CARRAND_TEXTURE_FINE_','CARRAND_GROWTH_FINE_')])
emit('prepare_carrand_texture_fine_v1.py','prepare_carrand_growth_fine_v1.py',[
    ('to59','to52'),('texture_working_growth_v1','growth_working_v1'),('carrand_texture_preparation_verified_v2','carrand_growth_native_verified_v1'),
    ('measure_carrand_texture_geometry_v1','measure_carrand_growth_working_geometry_v1'),('carrand_texture_geometry_v1','carrand_growth_working_geometry_v1'),
    ('run_carrand_texture_fine_v1','run_carrand_growth_fine_v1'),('carrand_texture_fine_','carrand_growth_fine_'),
    ('prepare_carrand_growth_fine_sources_v1','stage_carrand_growth_fine_v1'),('prepare_carrand_texture_fine_v1','prepare_carrand_growth_fine_v1')])
save(E+'carrand_growth_fine_adaptation_v1.json',dict(passed=True,sources=rows,scope='Only batch count, bound native preparation, hold tag and output paths changed. Original regional geometry, interpolation, dtype-rounding and verification workers retained. Geometry must demonstrate rows_up for all52 before the resampling batch is used.'))
s=current();save(CHAIN+'HOLD_growth_working_v1.json',dict(controller_pid=s['pid'],creation_filetime=s['creation_filetime'],requested_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),reason='Measure and verify original fine working grids for52 newly prepared computation contexts; serial bounded work after the current erosion step.'))
print(dict(staged=len(rows),controller=s))
