import io
def patch(p, pairs):
    s = io.open(p, encoding='utf-8', newline='').read()
    for a, b in pairs:
        assert s.count(a) == 1, (p, a, s.count(a))
        s = s.replace(a, b)
    io.open(p, 'w', encoding='utf-8', newline='').write(s)
patch('terrain_progress_audit_20261124/REPORT.md', [
    ('| All other sheets | 174 | 0 | not counted | 30 known, 141 unverified | 0 |', '| All other sheets | 174 | 0 | 1 | 29 known; 142 expected in the base and unverified | 0 |'),
    ('| Registry: 14 rows added (9 current, 3 unclear, 2 of them general-rule pairs for the author), 7 rows corrected; 328 rows, 280 current |',
     '| Registry: 14 rows added (11 current, 3 unclear and put to the author), 6 rows corrected; 328 rows, 280 current |'),
    ('| World terrain | 5% | 4% | 3 to 7% | 141 rows on other sheets unverified;', '| World terrain | 5% | 4% | 3 to 7% | 142 rows on other sheets unverified;'),
])
patch('world_model/obligations/REGISTRY.json', [('14 rows added and 7 corrected after', '14 rows added and 6 corrected after')])
