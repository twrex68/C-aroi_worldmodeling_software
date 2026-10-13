"""Versioned source fix for dry banks/islands overwritten by tile-edge rules."""
import ast
from prepare_carrand_region143_context_v3 import ROOT


def main():
    directory = ROOT/'ChatGPT/model_update_review_20261009/terrain_candidates_v2'
    text = (directory/'l3_mountain_lem_v47_saral.py').read_text(encoding='utf-8')
    changes = [
        ('import saral_driver_controls_v1 as SARAL', 'import saral_driver_controls_v2 as SARAL', 1),
        ("    if not ot.any():\n        ot[0, 0] = True",
         "    if not ot.any():\n        ot[0, 0] = True\n"
         "    ot = SARAL.keep_dry_outlets(ot, job.get('saral_controls'))\n"
         "    if not ot.any():\n        raise ValueError('No eligible tile outlet after dry-control protection')", 1),
        ('        ot_c &= ~own_c | np.isin(cls_t[rnn], (0, 1, 2))',
         "        ot_c &= ~own_c | np.isin(cls_t[rnn], (0, 1, 2))\n"
         "        ot_c = SARAL.keep_dry_outlets(ot_c, job.get('saral_controls'), rows=rnn)", 2),
        ('        ot_c &= ~own_c | np.isin(cls_t[:, inn], (0, 1, 2))',
         "        ot_c &= ~own_c | np.isin(cls_t[:, inn], (0, 1, 2))\n"
         "        ot_c = SARAL.keep_dry_outlets(ot_c, job.get('saral_controls'), cols=inn)", 2)]
    for old, new, count in changes:
        assert text.count(old) == count, old
        text = text.replace(old, new)
    ast.parse(text)
    with (directory/'l3_mountain_lem_v48_saral.py').open('x', encoding='utf-8') as f:
        f.write(text)
    print('Created v48 candidate; v47 unchanged.')


if __name__ == '__main__':
    main()
