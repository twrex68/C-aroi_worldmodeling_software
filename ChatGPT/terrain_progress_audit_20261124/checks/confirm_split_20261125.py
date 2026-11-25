"""Record the author's confirmation of the 60/40 plateau split. Run once from obligations/. Text replacement keeps both files' bytes otherwise."""
import io

PAIRS = {
    'REGISTRY.json': [
        ('60% dissected (reading of \\"604%\\", to confirm)', '60% dissected'),
        ('The figure was typed \\"604%\\". Read as 60%; held as a candidate until the author confirms it.',
         'The figure was typed \\"604%\\" and read as 60%. Confirmed by the author on 25 November (\\"Yes, 60/40\\").'),
        ('The share is read as 60% dissected and 40% guarded.', '60% dissect and 40% are guarded.'),
    ],
    'REGISTRY.csv': [
        ('60% dissected (reading of ""604%"", to confirm)', '60% dissected'),
        ('The figure was typed ""604%"". Read as 60%; held as a candidate until the author confirms it.',
         'The figure was typed ""604%"" and read as 60%. Confirmed by the author on 25 November (""Yes, 60/40"").'),
        ('The share is read as 60% dissected and 40% guarded.', '60% dissect and 40% are guarded.'),
    ],
    'records/AUTHOR_ANSWERS_2026-11-23.md': [
        ('**Reading, one figure to confirm.**', '**Reading.**'),
        ('It is read as 60% dissected and 40% guarded. The figure is held as a candidate until the author confirms it.',
         'It was read as 60% dissected and 40% guarded, and the author confirmed that: "Yes, 60/40".'),
    ],
}
for p, pairs in PAIRS.items():
    s = io.open(p, encoding='utf-8', newline='').read()
    for a, b in pairs:
        assert s.count(a) == 1, (p, a, s.count(a))
        s = s.replace(a, b)
    io.open(p, 'w', encoding='utf-8', newline='').write(s)
print('ok')
