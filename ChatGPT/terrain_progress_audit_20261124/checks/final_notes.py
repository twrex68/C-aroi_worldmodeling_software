import io
def patch(p, a, b):
    s = io.open(p, encoding='utf-8', newline='').read()
    assert s.count(a) == 1, (p, a)
    io.open(p, 'w', encoding='utf-8', newline='').write(s.replace(a, b))
patch('ChatGPT/terrain_progress_audit_20261124/REPORT.md', '| Real-raster checks | 13 pass, 118 s | fresh |',
      '| Real-raster checks | 13 pass, 118 s, on the gate as it was. After the gate rewrite four of them failed because they used the old declaration form; they were updated and those four plus one neighbour pass. The full 13 were not rerun after that edit | fresh |')
patch('ChatGPT/terrain_progress_audit_20261124/REPORT.md', 'The final run on the changed tree is `checks/suite_r3.json`.',
      'The final run on the changed tree also passes with 537 tests in 190 s (`checks/suite_r3.json`).')
patch('CEAROI_SESSION_SUMMARY_2026-11-24.md', '# Summary of the 23 and 24 November session',
      '# Summary of the 23 and 24 November session\n\n**Later the same day** the prescribed audit was run. It found the registry incomplete and the gate passable, repaired both as far as it reached, and produced the plan update and the prompt series. Its report is `ChatGPT/terrain_progress_audit_20261124/REPORT.md`; where its numbers differ from those below, the report holds.')
