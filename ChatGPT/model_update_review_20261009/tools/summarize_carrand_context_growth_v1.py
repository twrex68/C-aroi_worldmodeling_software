"""Bind post-saddle source state and complete active-context region mapping."""
import json
from prepare_carrand_region143_context_v3 import E,read,ref,passed
from carrand_durable_metadata_v1 import save

stems=('carrand_uncovered_postsaddle_v1','carrand_uncovered_postsaddle_v1_verified','carrand_context_growth_dependencies_v1','carrand_context_growth_dependencies_v1_verified')
jobs=[passed(stem) for stem in stems];docs=[read(j[0]['result']['control']['path']) for j in jobs]
post,pv,c,v=docs
assert all(d['passed'] and all(d['checks'].values()) for d in docs)
assert pv['inputs']['candidate']==jobs[0][0]['result']['control'] and v['inputs']['candidate']==jobs[2][0]['result']['control']
result=dict(passed=True,post_saddle=jobs[0][0]['result']['control'],post_saddle_verified=jobs[1][0]['result']['control'],
    candidate=jobs[2][0]['result']['control'],verification=jobs[3][0]['result']['control'],post_saddle_payload=post['payload'],payload=c['payload'],
    jobs=[dict(stem=stem,receipt=j[1],control=j[0]['result']['control']) for stem,j in zip(stems,jobs)],
    post_saddle_counts=post['counts'],dependency_counts=c['counts'],additional_initial_regions=c['additional_initial_regions'],required_passes=c['required_passes'],
    largest_source_regions=sorted(c['source_regions'],key=lambda r:r['source_buffer_cells'],reverse=True)[:5],
    independent_checks=len(pv['checks'])+len(v['checks']),total_successful_numeric_seconds=sum(j[0]['seconds'] for j in jobs),
    peak_memory_bytes=max(j[0]['accounting']['reported_peak_job_memory_bytes'] for j in jobs),
    new_erosion_admitted=False,actual_growth_component_closure=False,full_driver_prepared=False,whole_fits_complete=False,
    next='Resolve finite ordered fitting dependencies and prepare complete actual contexts for the52 conservatively identified initial regions. Source-region contact also reaches held passes21/22, outside the earlier refined height envelope; reconstruct/check their original effects if retained by actual closure. Preserve physical exclusions, global preparation operands, complete group statistics and existing owners before new erosion admission. Existing126 regions/4 unfinished terminal schedules continue independently.')
save(E+'carrand_context_growth_summary_v1.json',result)
print(json.dumps({k:v for k,v in result.items() if k not in ('jobs','largest_source_regions')},indent=2))
