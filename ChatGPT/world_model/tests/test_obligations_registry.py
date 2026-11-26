"""Registry of authored obligations: integrity of the record and the region check, on small fixtures.

These tests need no world rasters. The checks on the real LP rasters are in
world_model/obligations/check_on_lp_rasters.py and are run by hand with CEAROI_ROOT set.
"""
import csv
from collections import Counter
from functools import lru_cache
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

OBL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'obligations')
if OBL not in sys.path:
    sys.path.insert(0, OBL)
from registry_lib import RULES, SHAPE, UNCARRIED, Registry, native_from_latlon, parse_place, read_json  # noqa: E402

CARRIERS = UNCARRIED | RULES | {'VERIFIED_IN_BASE', 'VERIFIED_PARTLY', 'BASE_UNVERIFIED', 'CURRENT_TRACK'}
LOCATOR_TYPES = {'any_of', 'bbox', 'bboxes', 'npz_mask', 'npy_crop', 'partition_class', 'partition_lake', 'npz_label',
                 'label_boundary', 'instance', 'courses_json', 'points_npz', 'cells_npz'}
ROW_KEYS = {'obligation_id', 'source_id', 'date', 'source_file', 'source_line', 'sheets', 'place', 'decision', 'values',
            'author_verbatim', 'status', 'status_reason', 'carrier', 'carrier_evidence', 'locator'}


def row(oid, carrier, yxyx, status='CURRENT', sheets=('lp',)):
    return dict(obligation_id=oid, source_id=oid, date='2026-01-01', source_file='fixture', source_line=1, sheets=list(sheets),
                place='fixture', decision='fixture decision', values=[], author_verbatim='', status=status, status_reason='',
                carrier=carrier, carrier_evidence='', locator=dict(type='bbox', yxyx=yxyx) if yxyx else None)


class RecordIntegrity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = read_json(os.path.join(OBL, 'REGISTRY.json'))
        cls.rows = cls.doc['obligations']

    def test_rows_have_the_required_fields_and_unique_identifiers(self):
        ids = [r['obligation_id'] for r in self.rows]
        self.assertEqual(len(ids), len(set(ids)))
        for r in self.rows:
            self.assertFalse(ROW_KEYS - set(r), r['obligation_id'])
            self.assertIsInstance(r['sheets'], list)

    def test_current_rows_use_the_carrier_vocabulary(self):
        for r in self.rows:
            if r['status'] == 'CURRENT':
                self.assertIn(r['carrier'], CARRIERS, r['obligation_id'])

    def test_registry_summary_and_exact_author_passages(self):
        root = Path(OBL).parents[2]
        counts = self.doc['meta']['counts']
        self.assertEqual(counts['status'], Counter(r['status'] for r in self.rows))
        self.assertEqual(counts['carrier'], Counter(r['carrier'] for r in self.rows if r['carrier']))
        self.assertEqual(counts['with_machine_locator'], sum(bool(r['locator']) for r in self.rows))
        self.assertEqual(counts['current_by_sheet'], Counter(s for r in self.rows if r['status'] == 'CURRENT' for s in r['sheets']))

        @lru_cache(maxsize=None)
        def source(path):
            return (root / path).read_text(encoding='utf-8-sig')

        for row in self.rows:
            with self.subTest(row=row['obligation_id']):
                if row['author_verbatim']:
                    self.assertIn(row['author_verbatim'], source(row['source_file']))
                for passage in row.get('author_quote_sources', []):
                    lines = source(passage['source_file']).splitlines(keepends=True)
                    at = sum(map(len, lines[:passage['source_line'] - 1])) + passage['column'] - 1
                    self.assertTrue(''.join(lines).startswith(passage['text'], at))

    def test_locators_are_of_known_types_and_inside_the_sheet(self):
        for r in self.rows:
            pending = [r['locator']] if r['locator'] else []
            while pending:
                loc = pending.pop()
                self.assertIn(loc['type'], LOCATOR_TYPES, r['obligation_id'])
                if loc['type'] == 'any_of':
                    self.assertIsInstance(loc['locators'], list, r['obligation_id'])
                    self.assertTrue(loc['locators'], r['obligation_id'])
                    pending.extend(loc['locators'])
                boxes = [loc['yxyx']] if loc['type'] == 'bbox' else loc.get('yxyx_list', [])
                for y0, x0, y1, x1 in boxes:
                    self.assertTrue(0 <= y0 < y1 <= SHAPE[0] and 0 <= x0 < x1 <= SHAPE[1], r['obligation_id'])

    def test_csv_and_json_hold_the_same_rows(self):
        with open(os.path.join(OBL, 'REGISTRY.csv'), encoding='utf-8-sig', newline='') as f:
            table = list(csv.DictReader(f))
        source = {r['obligation_id']: r for r in self.rows}
        self.assertCountEqual([row['obligation_id'] for row in table], source.keys())
        for csv_row in table:
            row = source[csv_row['obligation_id']]
            projected = dict(row, sheets=' '.join(row['sheets']), values='; '.join(map(str, row['values'])),
                             has_locator=bool(row['locator']))
            with self.subTest(row=row['obligation_id']):
                for key, value in csv_row.items():
                    expected = projected[key]
                    self.assertEqual(value, '' if expected is None else str(expected), key)

    def test_no_em_dash_in_the_record(self):
        for name in ('REGISTRY.json', 'REGISTRY.csv', 'CROSSWALK.json'):
            with open(os.path.join(OBL, name), encoding='utf-8-sig') as f:
                self.assertNotIn(chr(0x2014), f.read(), name)

    def test_crosswalk_has_no_alias_claimed_twice(self):
        cw = read_json(os.path.join(OBL, 'CROSSWALK.json'))
        self.assertEqual(cw['problems'], [])
        for k, e in cw['names'].items():
            self.assertEqual(k, k.upper())
            self.assertIn(e['locator']['type'], LOCATOR_TYPES, k)


class RegionCheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.path = os.path.join(cls.tmp.name, 'REGISTRY.json')
        rows = [row('F-CARRIED', 'VERIFIED_IN_BASE', [100, 100, 200, 200]),
                row('F-STAGED', 'STAGED_CONTROL', [150, 150, 300, 300]),
                row('F-RULE', 'STANDING_RULE', [0, 0, 400, 400]),
                row('F-UNLOCATED', 'RULING_ONLY', None),
                row('F-SUPERSEDED', 'NOT_CARRIED', [100, 100, 200, 200], status='SUPERSEDED'),
                row('F-OTHER-SHEET', 'NOT_CARRIED', [100, 100, 200, 200], sheets=('kethara',))]
        with open(cls.path, 'w', encoding='utf-8') as f:
            json.dump(dict(meta={}, obligations=rows), f)
        cls.reg = Registry(cls.tmp.name, cls.path)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_carried_region_passes_and_lists_what_applies(self):
        r = self.reg.check(dict(bbox=[100, 100, 140, 140]))
        self.assertTrue(r['passed'])
        self.assertEqual({h['obligation_id']: h['flag'] for h in r['hits']}, {'F-CARRIED': 'ok', 'F-RULE': 'rule'})
        self.assertEqual(r['untested_without_locator'], 1)

    def test_uncarried_overlap_blocks_and_is_named(self):
        r = self.reg.check(dict(bbox=[190, 190, 210, 210]))
        self.assertFalse(r['passed'])
        self.assertEqual(r['blocking'], ['F-STAGED'])

    def test_one_shared_cell_is_enough_to_block(self):
        self.assertEqual(self.reg.check(dict(bbox=[299, 299, 500, 500]))['blocking'], ['F-STAGED'])
        self.assertTrue(self.reg.check(dict(bbox=[300, 300, 500, 500]))['passed'])

    def test_named_acceptance_clears_only_that_row(self):
        r = self.reg.check(dict(bbox=[190, 190, 210, 210]), accept={'F-STAGED'})
        self.assertTrue(r['passed'])
        self.assertEqual(r['hits'][0]['flag'], 'ACCEPTED')

    def test_superseded_and_other_sheet_rows_do_not_apply(self):
        ids = {h['obligation_id'] for h in self.reg.check(dict(bbox=[100, 100, 200, 200]))['hits']}
        self.assertNotIn('F-SUPERSEDED', ids)
        self.assertNotIn('F-OTHER-SHEET', ids)

    def test_region_needs_a_recognised_form(self):
        with self.assertRaises(ValueError):
            self.reg.check(dict(name='somewhere'))


class PlaceParsing(unittest.TestCase):
    def test_latitude_longitude_and_native_pixels_agree(self):
        y, x = native_from_latlon(61.15, 72.34)
        a, _ = parse_place(None, '61.15N 72.34E')
        b, _ = parse_place(None, '%d,%d' % (round(y), round(x)))
        self.assertEqual(a, b)

    def test_names_are_matched_without_regard_to_case_or_spacing(self):
        a, _ = parse_place(None, 'lp-e008')
        b, _ = parse_place(None, 'E008')
        self.assertEqual(a['locator'], b['locator'])
        self.assertEqual(parse_place(None, 'carrand   sea')[0], parse_place(None, 'Carrand Sea')[0])

    def test_unknown_place_and_point_off_the_sheet_are_errors(self):
        with self.assertRaises(KeyError):
            parse_place(None, 'Mordor')
        with self.assertRaises(KeyError):
            parse_place(None, '10N 10E')


if __name__ == '__main__':
    unittest.main()
