"""Private answer keys and shuffled, two-order reviewer packets."""
import argparse
import hashlib
import json
from pathlib import Path
import secrets

KINDS = ('identical', 'blur', 'defect', 'real')


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def generate(candidate, role, parent, proposed, folder, private):
    from PIL import Image, ImageFilter, ImageOps
    if folder.resolve() in private.resolve().parents or private.exists():
        raise ValueError('Use a fresh private key outside the packet')
    with Image.open(parent) as source, Image.open(proposed) as other:
        clean, new = source.convert('RGB'), other.convert('RGB')
    if clean.size != new.size or min(clean.size) < 16:
        raise ValueError('Use matching crops of at least 16 pixels')
    w, h = clean.size
    damaged = clean.copy()
    box = (w//3, h//3, 2*w//3, 2*h//3)
    damaged.paste(ImageOps.invert(clean.crop(box)), box)
    variants = [clean, clean.filter(ImageFilter.GaussianBlur(4)), damaged, new]
    if any(v.tobytes() == clean.tobytes() for v in variants[1:3]):
        raise ValueError('Indistinguishable control')
    folder.mkdir()
    pairs = [(kind, reverse) for kind in KINDS for reverse in (False, True)]
    secrets.SystemRandom().shuffle(pairs)
    key = dict(candidate=candidate, role=role, batch=secrets.token_hex(16), pairs={})
    for i, (kind, reverse) in enumerate(pairs):
        a, b = clean, variants[KINDS.index(kind)]
        panel = Image.new('RGB', (2*w+8, h), 'white')
        panel.paste(b if reverse else a)
        panel.paste(a if reverse else b, (w+8, 0))
        path = folder / f'{i}.png'
        panel.save(path)
        key['pairs'][path.name] = [kind, reverse, digest(path)]
    with private.open('x') as f:
        json.dump(key, f, indent=2)


def evaluate(key, answers, candidate, role):
    if key['candidate'] != candidate or key['role'] != role or not key['batch']:
        raise ValueError('Wrong review batch')
    pairs = key['pairs']
    if (set(pairs) != set(answers) or len(pairs) != 8 or
            {(k, r) for k, r, _ in pairs.values()} != {(k, r) for k in KINDS for r in (True, False)}):
        raise ValueError('Both orders of all four pairs required')
    scores = {kind: [] for kind in KINDS}
    for name, (kind, reverse, identity) in pairs.items():
        answer = answers[name]
        if answer['sha256'] != identity:
            raise ValueError('Wrong sheet identity')
        label = answer['choice']
        if label in ('left', 'right'):
            label = 'better' if (label == 'left') == reverse else 'worse'
        elif label not in ('same', 'cannot_tell'):
            raise ValueError('Unknown choice')
        scores[kind].append(label)
    if any(scores[k] != [expected]*2 for k, expected in
           [('identical','same'), ('blur','worse'), ('defect','worse')]):
        return 'fail', 'discarded'
    a, b = scores['real']
    return 'pass', a if a == b else 'no verdict'


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('candidate')
    p.add_argument('role', choices=['visual', 'goal'])
    for arg in ('parent', 'proposed', 'folder', 'private'):
        p.add_argument(arg, type=Path)
    generate(**vars(p.parse_args()))
