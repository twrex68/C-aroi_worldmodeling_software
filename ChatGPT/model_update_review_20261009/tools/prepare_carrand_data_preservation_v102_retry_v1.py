"""Rebind the one source changed since inherited catalogue101 dependencies."""
from prepare_carrand_region143_context_v3 import P, T, read, ref
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


OLD = '64e88d316403b512519354ef9ef8baa1c5f083d445ec30fb6d5afaad6d3c1ded'
NEW = '6808fc4df0e402aea73d327fc2ac800d8594c5aac7d955373e528ee3ef9fe68c'
SOURCE = T + 'prepare_carrand_terminal_large_return_v5.py'
STEM = 'carrand_data_preservation_v102_retry_v1'


def main():
    base = read(P + 'carrand_data_preservation_v102.json')
    deps = read(base['inputs']['provenance_dependencies']['path'])
    rows = {row['path']: row for row in deps['sources']}
    assert rows[SOURCE]['sha256'] == OLD
    replacement = ref(SOURCE)
    assert replacement['sha256'] == NEW
    rows[SOURCE] = replacement
    rows[T + 'prepare_carrand_data_preservation_v102_retry_v1.py'] = ref(
        T + 'prepare_carrand_data_preservation_v102_retry_v1.py')
    deps['sources'] = [rows[key] for key in sorted(rows)]
    save(P + STEM + '_dependencies.json', deps)
    base['inputs']['provenance_dependencies'] = ref(P + STEM + '_dependencies.json')
    validate_policy(base)
    save(P + STEM + '.json', base)
    print(dict(profile=P + STEM + '.json', catalogue=102,
               source_rebound=SOURCE))


if __name__ == '__main__':
    main()
