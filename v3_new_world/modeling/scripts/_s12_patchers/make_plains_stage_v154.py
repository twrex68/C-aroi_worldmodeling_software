"""Add the bounded native-parent entry while preserving every v153 byte."""
from hashlib import sha256
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]


def build():
    original = (SCRIPTS / 'l3_plains_stage_v153.py').read_bytes()
    if sha256(original).hexdigest() != '9008eb637eea45f40c052a9fd6e17dafd47b21687151f8fe054252a558b53d58':
        raise ValueError('Changed v153 producer')
    source = original.decode('utf-8')
    start = source.index('def carve_reference_district_network_first_form(')
    end = source.index('    return result,stages,report\n', start) + len('    return result,stages,report\n')
    entry = source[start:end]
    doc = entry.index('    """')
    entry = entry[:doc] + '    """Build a bounded floors-follow component on its native float64 parent."""' + entry[entry.index('"""', doc+7)+3:]
    for old, new in (
        ('network_first_form(', 'network_first_native('),
        ('execution_scope=None, construction=None):', 'execution_scope=None, construction=None, pit_repair_parent_m):'),
        ("    if metric_frame is None:", """    parent = np.asarray(pit_repair_parent_m)
    if (parent.dtype != np.float64 or parent.shape != base.shape or base.dtype != np.float32
            or not np.isfinite(parent).all() or not np.array_equal(parent.astype(np.float32).view(np.uint32), base.view(np.uint32))):
        raise ValueError('Native parent must round bit-exactly to the float32 base')
    if execution_scope is not None:
        raise ValueError('Native repair is bounded-component only')
    if metric_frame is None:"""),
        ('from world_model import network_first\n', 'from world_model import network_first_v2\n'),
        ('network_first.construct(', 'network_first_v2.construct('),
        ('design_relief_m=design, **form)', 'design_relief_m=design, pit_repair_parent_m=parent, **form)'),
        ('np.array_equal(result[fixed],base[fixed])', 'np.array_equal(result[fixed].view(np.uint64), parent[fixed].view(np.uint64))'),
        ('rise = result.astype(float)-base', 'rise = result-parent'),
        ('not np.array_equal(result,base)', 'not np.array_equal(result,parent)'),
        ("method='network_first_trunks_forest_channels_hillslopes'", "method='network_first_native'"),
    ):
        if entry.count(old) != 1:
            raise ValueError('Unexpected v153 wrapper anchor: ' + old)
        entry = entry.replace(old, new)
    return original + b'\n\n' + entry.encode('utf-8')


if __name__ == '__main__':
    payload = build()
    with (SCRIPTS / 'l3_plains_stage_v154.py').open('xb') as out:
        out.write(payload)
