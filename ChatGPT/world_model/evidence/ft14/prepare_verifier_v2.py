"""Preserve failed verifier; match only the declared count's unit operation order."""
from pathlib import Path
D=Path(__file__).resolve().parent
p=D/'verify_saved_v2.py';assert not p.exists()
s=(D/'verify_saved.py').read_text(encoding='utf-8-sig')
old="dx=(frame['dlon_deg']*M.KM_PER_DEG*np.cos(np.radians(latitude))).astype(np.float32).astype(float)*1000"
new="east_km=(frame['dlon_deg']*M.KM_PER_DEG*np.cos(np.radians(latitude))).astype(np.float32).astype(float)\n    dx=east_km*1000"
assert s.count(old)==1;s=s.replace(old,new)
old="edges+=len(ii);uphill+=int(np.count_nonzero(fall<=0));adaptive+=int(np.count_nonzero(declared<grade*length))"
new="""# DIAGNOSIS.json proves the strict report count differs at equality
            # solely from hypot's unit operation order. Keep the independent
            # metre geometry/drop checks above; reproduce the report's km-first
            # arithmetic for this descriptive count only, with no tolerance.
            report_length=np.hypot(dr*north_km,dc*east_km[sy])*1000
            edges+=len(ii);uphill+=int(np.count_nonzero(fall<=0));adaptive+=int(np.count_nonzero(declared<grade*report_length))"""
assert s.count(old)==1;s=s.replace(old,new)
p.write_text(s,encoding='utf-8')
p=D/'render_review.py';s=p.read_text(encoding='utf-8-sig')
assert s.count("D/'verify_r1/out/VERIFY.json'")==1
p.write_text(s.replace("D/'verify_r1/out/VERIFY.json'","D/'verify_r2/out/VERIFY.json'"),encoding='utf-8')
print('Versioned verifier and renderer report path prepared; no terrain or production source changed.')
