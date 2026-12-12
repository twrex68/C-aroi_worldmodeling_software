"""Fixed 12 December milestone list. Only author records confer acceptance."""
from pathlib import Path
import json
import html

MILESTONES = (
    'measurement step',
    'batched launcher shows the stop-rule rate',
    'read-only drainage checker passes on the existing built area',
    'regional guidance surface for one basin',
    'P12 receiving chain',
    'P14 transfer',
    'one mountain window against one outside method (plan days 6 to 8)',
    'coast-to-basin strip',
)


def render(data):
    receipt = Path(__file__).resolve().parents[1]/'evidence/rr46/final_r1/out/VERIFIED.json'
    report = json.loads(receipt.read_text())
    if report['status'] != 'PASS':
        raise ValueError('No verified construction census')
    built = report['dry_area_km2']
    accepted = data.get('author_area', {})
    area = accepted.get('km2', 0)
    if accepted and (not accepted.get('words') or not 0 <= area <= built):
        raise ValueError('Invalid author area record')
    result = [f'<h2>LP dry ground</h2><div class="tiles"><div class="tile"><b>{built:,.2f} km²</b>'
              '<span>built and passing deterministic checks (not accepted)</span></div>'
              f'<div class="tile"><b>{area:,.2f} km²</b><span>accepted by the author</span></div></div>',
              '<p>Verified rr46 footprint. Only explicit LP area decisions count toward acceptance.</p><ol>']
    for i, title in enumerate(MILESTONES, 1):
        record = data.get('milestones', {}).get(str(i), {})
        status = record.get('status', 'pending')
        if status not in ('pending', 'checks passed', 'failed'):
            raise ValueError('Invalid milestone status')
        if i >= 7:
            status += ' · author closed' if record.get('author_words') else ' · author closure required'
        result.append(f'<li>{html.escape(title)} · <strong>{status}</strong></li>')
    return ''.join(result) + '</ol>'
