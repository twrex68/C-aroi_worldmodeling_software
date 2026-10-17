"""Conservative post-growth name census after the exact v5 queue exits.

No terrain arrays are opened. The result helps assemble fit inputs; it is not
an exact use-before-definition proof or numerical fit qualification.
"""
import builtins
import datetime
import hashlib
import json
import os
from pathlib import Path
import symtable

from carrand_postgrowth_text_packet_v1 import (
    EXPECTED_ADAPTED_SHA256, EXPECTED_HELPERS,
    EXPECTED_HELPERS_SHA256, EXPECTED_SOURCE_SHA256, FIRST, LAST,
    NONLOCAL_LINE, digest, packet,
)
from carrand_process_identity_v2 import process_identity


ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = ROOT / 'ChatGPT/world_model/evidence'
CHAIN = EVIDENCE / 'carrand_continuation_chain_v5'
DRIVER = ROOT / 'ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_mountain_lem_v48_saral.py'
PLAN = EVIDENCE / 'carrand_whole_fit_source_plan_v3.json'
OUTPUT = EVIDENCE / 'carrand_postgrowth_symbol_inventory_v2.json'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def file_ref(path):
    raw = path.read_bytes()
    return dict(path=path.relative_to(ROOT).as_posix(), bytes=len(raw),
                sha256=hashlib.sha256(raw).hexdigest())


def completed_controller():
    launch_path = EVIDENCE / 'carrand_continuation_chain_v5_launch.json'
    launch = read(launch_path)
    assert launch['schema'] == 'carrand-controller-launch-v5'
    assert launch['controller_pid'] == 65868
    assert launch['creation_filetime'] == 134366820238465270
    assert not (CHAIN / 'STOPPED.json').exists()
    complete_path = CHAIN / 'COMPLETE.json'
    complete = read(complete_path)
    assert complete['passed'] and complete['completed_jobs'] == 1082
    assert complete['all_requested_raw_growth_complete']
    last_path = CHAIN / 'JOB_1082_RESULT.json'
    last = read(last_path)
    assert last['passed'] and last['task']['region'] == 12
    assert last['task']['step'] == last['task']['total'] == 300
    identity = process_identity(launch['controller_pid'])
    assert not (identity.get('present')
                and identity.get('creation_filetime') == launch['creation_filetime']
                and identity.get('live')), identity
    return dict(launch=file_ref(launch_path), complete=file_ref(complete_path),
                final_result=file_ref(last_path), exited_controller=identity)


def exact_source_text(source, plan):
    source = source.replace('\r\n', '\n').replace('\r', '\n')
    assert digest(source) == EXPECTED_SOURCE_SHA256
    assert plan['source_packet']['original_source_text_sha256'] == EXPECTED_SOURCE_SHA256
    lines = source.splitlines()
    assert len(lines) >= LAST
    block = []
    for line_no in range(FIRST, LAST + 1):
        line = lines[line_no - 1]
        assert not line.strip() or line.startswith('    ')
        if line_no == NONLOCAL_LINE:
            assert line.strip() == 'nonlocal n_sec'
            line = line.replace('nonlocal n_sec', 'global n_sec', 1)
        block.append(line[4:] if line.strip() else '')
    adapted = '\n'.join(block) + '\n'
    assert digest(adapted) == EXPECTED_ADAPTED_SHA256
    helpers = []
    rows = plan['source_packet']['transitive_driver_helpers']
    assert tuple(row['name'] for row in rows) == EXPECTED_HELPERS
    for row in sorted(rows, key=lambda item: item['start_line']):
        lo, hi = row['start_line'], row['end_line']
        assert lines[lo - 1].startswith('def ' + row['name'] + '(')
        helpers.append('\n'.join(lines[lo - 1:hi]))
    helper_text = '\n\n'.join(helpers) + '\n'
    assert digest(helper_text) == EXPECTED_HELPERS_SHA256
    return helper_text, adapted


def symbols(source):
    root = symtable.symtable(source, '<Carrand source-only inventory>', 'exec')
    top_referenced = {symbol.get_name() for symbol in root.get_symbols()
                      if symbol.is_referenced()}
    top_bound = {symbol.get_name() for symbol in root.get_symbols()
                 if symbol.is_assigned() or symbol.is_imported()
                 or symbol.is_namespace()}
    nested_global = set()
    scope_rows = []

    def visit(table, lineage):
        for child in table.get_children():
            child_lineage = lineage + (child.get_name(),)
            names = {symbol.get_name() for symbol in child.get_symbols()
                     if symbol.is_global()
                     and (symbol.is_referenced() or symbol.is_assigned())}
            nested_global.update(names)
            scope_rows.append(dict(scope='/'.join(child_lineage),
                                   line=child.get_lineno(), global_names=sorted(names)))
            visit(child, child_lineage)

    visit(root, ())
    candidate = (top_referenced | nested_global) - set(dir(builtins)) - set(EXPECTED_HELPERS)
    return dict(conservative_candidates=sorted(candidate),
                unbound_at_module_scope=sorted(candidate - top_bound),
                also_bound_at_module_scope=sorted(candidate & top_bound),
                nested_global_names=sorted(nested_global),
                scope_rows=scope_rows)


def main():
    controller = completed_controller()
    assert not OUTPUT.exists()
    source = DRIVER.read_text(encoding='utf-8-sig')
    plan = read(PLAN)
    assert plan['passed'] and plan['metadata_only']
    assert plan['inputs']['driver'] == file_ref(DRIVER)
    compiled = packet(source, plan)
    assert compiled['adapted_text_sha256'] == EXPECTED_ADAPTED_SHA256
    assert compiled['helpers_text_sha256'] == EXPECTED_HELPERS_SHA256
    helpers, adapted = exact_source_text(source, plan)
    found = symbols(helpers + '\n' + adapted)
    report = dict(schema='carrand-postgrowth-symbol-inventory-v2', passed=True,
                  written_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  source_only=True, inputs=dict(driver=file_ref(DRIVER),
                      source_plan=file_ref(PLAN), extractor=file_ref(Path(__file__).with_name(
                          'carrand_postgrowth_text_packet_v1.py')),
                      controller=controller),
                  original_source_text_sha256=EXPECTED_SOURCE_SHA256,
                  adapted_text_sha256=EXPECTED_ADAPTED_SHA256,
                  helpers_text_sha256=EXPECTED_HELPERS_SHA256,
                  compiled_without_execution=True,
                  numerical_execution_performed=False,
                  complete_input_numerical_qualification=False,
                  whole_fits_complete=False, **found,
                  scope='Conservative symbol-table name census over the exact extracted source. Module assignments are not ordered; candidate names include temporaries. Do not use this list as an admitted input manifest or terrain result.')
    with OUTPUT.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
        stream.flush()
        os.fsync(stream.fileno())
    print(dict(output=OUTPUT.relative_to(ROOT).as_posix(),
               candidates=len(found['conservative_candidates'])))


if __name__ == '__main__':
    main()
