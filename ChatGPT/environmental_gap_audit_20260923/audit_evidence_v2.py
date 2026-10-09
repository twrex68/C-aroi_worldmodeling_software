"""Read-only evidence collection; never imports or executes a model producer.
Run through c1_tracked_run_v2. Outputs are confined to this audit directory.
"""
from pathlib import Path
from datetime import datetime, timezone
import json, hashlib, zipfile, math, collections, ast, sys
import numpy as np

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent
RF = PROJECT / 'v3_new_world/modeling/intermediates/rf1'
REG = PROJECT / 'v3_new_world/modeling/registry'
OUT = HERE / 'evidence_v2'

def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(4*1024*1024), b''): h.update(b)
    return h.hexdigest()

def rel(p): return p.relative_to(PROJECT).as_posix()
def save(n, obj): (OUT/n).write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding='utf-8')

def main():
    OUT.mkdir(exist_ok=False)
    inventory_path = REG/'FILE_INVENTORY_20260923_v9.json'
    registry_path = REG/'GENERATION_REGISTRY_20260923_v9.json'
    inv = json.loads(inventory_path.read_text(encoding='utf-8'))
    registry = json.loads(registry_path.read_text(encoding='utf-8'))
    sources = [inventory_path, registry_path]
    selected = {}
    checks = []
    freezes = ['climate_stage_freeze_20260922_v16.json', 'climate_stage_freeze_20260924_exp_p2c_f7.json']
    for fn in freezes:
        fp = RF/fn
        sources.append(fp)
        freeze = json.loads(fp.read_text(encoding='utf-8'))
        for e in freeze['entries']:
            p = PROJECT/e['path']
            actual = sha(p) if p.exists() else None
            checks.append(dict(freeze=fn, name=e['name'], path=e['path'], exists=p.exists(),
                               expected_sha256=e.get('sha256'), actual_sha256=actual,
                               matches=actual == e.get('sha256')))
            if p.suffix=='.npz': selected.setdefault(p, []).append(fn+':'+e['name'])
    extras = list(RF.glob('l8_routing_20260924_v16_p2d_*/*.npz'))
    extras += list((RF/'l8_water_balance_20260923_v2_p2c').glob('*.npz'))
    extras += list((RF/'l8_world_islands_20260923_v1').glob('*.npz'))
    for p in extras:
        if '_null_' not in str(p): selected.setdefault(p, []).append('current candidate L8 / islands pass1')
    headers=[]
    for p, uses in selected.items():
        fields={}
        with zipfile.ZipFile(p) as z:
            for n in z.namelist():
                if not n.endswith('.npy'): continue
                with z.open(n) as f:
                    v=np.lib.format.read_magic(f)
                    shape, order, dtype=(np.lib.format.read_array_header_1_0(f) if v==(1,0) else np.lib.format.read_array_header_2_0(f))
                fields[n[:-4]]=dict(shape=shape, dtype=str(dtype), fortran_order=order)
        axes={}
        with np.load(p, allow_pickle=False) as d:
            for k, h in fields.items():
                if k in ['lat','lon','lat_deg','lon_deg','times','time','t_days','days','phase_days','time_days'] and len(h['shape'])==1:
                    a=d[k]
                    if a.size and np.issubdtype(a.dtype,np.number):
                        axes[k]=dict(size=int(a.size),first=float(a[0]),last=float(a[-1]),
                                     median_step=float(np.median(np.diff(a))) if a.size>1 else None)
        headers.append(dict(path=rel(p),uses=uses,bytes=p.stat().st_size,fields=fields,axes=axes))
    save('array_headers.json', headers)
    save('freeze_checks.json', checks)

    # Independent arithmetic from currently adopted canon, not an ocean solve.
    G=6.67430e-11; R=10512.07e3; gravity=11.751; au=149597870700.
    mp=3.261*5.9722e24; mm=3.2096*7.342e22; ms=1.220*1.98847e30
    am=508748e3; astar=1.5205*au; solar_h=28.; year_ed=620.
    sid_h=1/(1/solar_h+1/(year_ed*24))
    moon_h=2*math.pi*math.sqrt(am**3/(G*(mp+mm)))/3600
    lunar_day_h=1/(1/sid_h-1/moon_h)
    em=G*mm*R**2/(gravity*am**3); es=G*ms*R**2/(gravity*astar**3)
    math_checks=dict(inputs=dict(radius_m=R,g_m_s2=gravity,moon_mass_kg=mm,moon_axis_m=am,
                                star_mass_kg=ms,star_axis_m=astar,solar_day_h=solar_h,year_Ed=year_ed),
        sidereal_day_h=sid_h,moon_sidereal_Ed=moon_h/24,
        moon_synodic_Ed=1/(24/moon_h-1/year_ed),lunar_day_h=lunar_day_h,
        principal_lunar_semidiurnal_period_h=lunar_day_h/2,
        solar_semidiurnal_period_h=solar_h/2,
        tide_potential_over_g_lunar_m=em,tide_potential_over_g_solar_m=es,
        solar_lunar_ratio=es/em,ideal_equatorial_spring_range_m=1.5*(em+es),
        ideal_equatorial_neap_range_m=1.5*(em-es),
        equilibrium_caveat='Rigid, ideal equilibrium geometry only; NOT local coastal amplitude/range or tide times.',
        spatial_km_equator=dict(stitch_1024=2*math.pi*R/1000/1024,
                               climate_1312=2*math.pi*R/1000/1312,
                               display_32768=2*math.pi*R/1000/32768,
                               display_93368=2*math.pi*R/1000/93368),
        phase_Ed=year_ed/16,phase_local_solar_days=year_ed*24/solar_h/16,
        year_to_Earth_year=year_ed/365.25,
        ocean_free_wave_speed_at_3834m_m_s=math.sqrt(gravity*3834))
    save('independent_arithmetic.json',math_checks)
    # Source coverage inventory: ASTs parsed without evaluating production code.
    code=[]
    for p in (PROJECT/'v3_new_world/modeling/scripts').glob('*.py'):
        s=p.read_text(encoding='utf-8-sig')
        try:
            tree=ast.parse(s); error=None
            defs=[n.name for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))]
        except SyntaxError as ex: error=str(ex); defs=[]
        code.append(dict(path=rel(p),sha256=sha(p),lines=len(s.splitlines()),parse_error=error,definitions=defs))
    save('current_script_inventory.json',code)
    summary=dict(created_utc=datetime.now(timezone.utc).isoformat(),registry_totals=registry['totals'],
       inventory_file_count=len(inv['files']),inventory_classes=dict(collections.Counter(e['cls'] for e in inv['files'])),
       source_index_is_registry_v9=True,checked_freeze_entries=len(checks),hash_mismatches=[c for c in checks if not c['matches']],
       header_files=len(headers),parsed_top_level_scripts=len(code),parse_errors=[c for c in code if c['parse_error']],
       scope='Project-wide indexed inventory; selected current array headers and freeze hashes; no full producer replay or every-array numerical scan.')
    save('summary.json',summary)
    save('PROVENANCE.json',dict(authority='User environmental audit request 2026-09-23; R73-1',
        command=sys.argv,producer=dict(path=rel(Path(__file__)),sha256=sha(Path(__file__))),
        input_indexes=[dict(path=rel(p),sha256=sha(p)) for p in sources],
        outputs=[dict(path=rel(p),sha256=sha(p)) for p in OUT.iterdir() if p.is_file()],
        note='ChatGPT is outside tracked wrapper output roots; explicit audit provenance supplied. No approved or experimental arrays changed.'))
    print(json.dumps(summary,ensure_ascii=False))
    print(json.dumps(math_checks,ensure_ascii=False))

if __name__=='__main__': main()

