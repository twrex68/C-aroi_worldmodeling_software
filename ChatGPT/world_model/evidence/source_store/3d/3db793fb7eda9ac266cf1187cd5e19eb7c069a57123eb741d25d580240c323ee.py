"""Correct the diagnosed missing held-pass binding; preserve the failed v1."""
import ast
from prepare_carrand_region143_context_v3 import ROOT,T


def derive(old,new,pairs):
    text=(ROOT/T/old).read_text(encoding='utf-8')
    for before,after in pairs:
        assert before in text,before
        text=text.replace(before,after)
    ast.parse(text)
    with (ROOT/T/new).open('x',encoding='utf-8') as f:f.write(text)


if __name__=='__main__':
    derive('run_carrand_remaining_preparation_v1.py','run_carrand_remaining_preparation_v2.py',[
        ("'global_groups','provenance_dependencies'", "'global_groups','held_passes','provenance_dependencies'"),
        ("key+'_v1.json'", "key+'_v2.json'")])
    derive('prepare_carrand_remaining_preparation_v1.py','prepare_carrand_remaining_preparation_v2.py',[
        ("('inherited_args','region_bindings','global_groups')", "('inherited_args','region_bindings','global_groups','held_passes')"),
        ('run_carrand_remaining_preparation_v1','run_carrand_remaining_preparation_v2'),
        ('prepare_carrand_remaining_preparation_v1.py','prepare_carrand_remaining_preparation_v2.py'),
        ('carrand_remaining_preparation_part_1_v1','carrand_remaining_preparation_part_1_v2'),
        ('carrand_remaining_preparation_part_2_v1','carrand_remaining_preparation_part_2_v2'),
        ("key+'_v1'", "key+'_v2'"),
        ("'verify_carrand_fit_region_preparation_v4.py'):", "'verify_carrand_fit_region_preparation_v4.py','repair_carrand_remaining_preparation_profile_v1.py'):")])
    print('Corrected builder and wrapper v2 created; numerical source and failed v1 unchanged.')
