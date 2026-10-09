"""Integrate the retained draft, explicit corrections and completed pilot interpretation."""
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]

def main():
    out=BASE/'AUDIT_REPORT_v1.md'
    assert not out.exists(), 'Keep released versions; create a new version to revise.'
    draft=(BASE/'notes/report_draft_v1.md').read_text(encoding='utf-8')
    terrain=(BASE/'notes/05_terrain_integration_v1.md').read_text(encoding='utf-8')
    # A standalone section is maintained as public evidence/decision rationale.
    terrain=terrain.split('\n',1)[1].strip()
    changes={
      '(visual_audit_v1.md)':'(notes/visual_audit_v1.md)',
      '(pipeline_audit_v1.md)':'(notes/pipeline_audit_v1.md)',
      'Keep the accepted source heights.':'Keep the completed candidate heights.',
      'No new mountain evolution is part of this plan.':'No new mountain evolution is part of this plan. Verify that the 8K renderer samples the intended terrain sources and records its reduction method, rather than enlarging a preview or the coarse climate grid; retain native regional crops beside the world presentation.',
      'Late stages across all eleven sheets previously totalled 185.48 serial minutes.':'Recorded seam/E/F/integrity/QA/render calls across all eleven sheets totalled 185.48 serial minutes, excluding review-site selection and hill-cap checks.',
      'and any new F candidate passes final connectivity/protection checks.':'and any new F candidate receives the applicable final connectivity/protection checks, with inherited or authorized exceptions explicitly attributed and no new unexplained failures.',
      'with no adverse centerline step after the cuts.':'with no uphill centerline step after the cuts. A stronger independent check found 46.2–86.7% of path segments were flat; none was strictly downhill throughout.',
      'Retain its endpoint/connectivity instrumentation.':'Retain its explicit path and endpoint records, but require a viable graded bed or justified hydraulic treatment over flats. Touching water without uphill steps is insufficient to validate an active channel.',
      '`experiments/terrain_pilot_v1`: bounded physical continuation tests and limitations.':'`experiments/terrain_pilot_*`: versioned bounded physical continuation tests, numerical checks and limitations.',
      '{{TERRAIN_RESULTS}}':terrain,
    }
    for a,b in changes.items():
        assert a in draft,a
        draft=draft.replace(a,b)
    marker='The original reference folder mixes empirical maps'
    marine='The current-state manifest separately selects bathymetry bed v7 (`bathymetry_20260922_v7`) with recorded R56-1 visual acceptance; the experimental v8 ridge is not the selected bed. That is a provenance finding, not a fresh numerical marine audit. See [the marine scope note](notes/04_marine_scope_v1.md).\n\n'
    assert marker in draft
    draft=draft.replace(marker,marine+marker)
    assert '{{' not in draft
    out.write_text(draft,encoding='utf-8')
    print('REPORT',out,'WORDS',len(draft.split()))

if __name__=='__main__':main()
