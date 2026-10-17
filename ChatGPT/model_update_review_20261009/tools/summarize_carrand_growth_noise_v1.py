"""Summarize completed bounded original-noise generation and verification."""
from prepare_carrand_region143_context_v3 import E,read,ref,passed
from prepare_carrand_region143_noise_v2 import NAMES
from carrand_durable_metadata_v1 import save
controls={};seconds=0.;peak=0
for stem in ['carrand_growth_noise_'+n+'_v1' for n in NAMES]+['carrand_growth_noise_verified_v1']:
    r,rr=passed(stem);controls[stem]=dict(receipt=rr,control=r['result']['control']);seconds+=r['seconds'];peak=max(peak,r['accounting']['reported_peak_job_memory_bytes'])
d=read(controls['carrand_growth_noise_verified_v1']['control']['path'])
save(E+'carrand_growth_noise_summary_v1.json',dict(passed=True,controls=controls,noise_array_pairs=d['noise_array_pairs'],noise_numeric_checks=d['noise_numeric_checks'],noise_payload_bytes=d['noise_payload_bytes'],context_cells=d['context_cells'],total_numeric_seconds=seconds,peak_memory_bytes=peak,inventory=ref(E+'carrand_saved_noise_inventory_v2.json'),noise_operands_complete=True,preparation_inputs_complete=False,full_driver_prepared=False,new_erosion_admitted=False))
print(dict(pairs=d['noise_array_pairs'],checks=d['noise_numeric_checks'],seconds=seconds,peak=peak))
