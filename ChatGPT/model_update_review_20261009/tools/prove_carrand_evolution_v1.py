from pathlib import Path
from carrand_evolution_v1 import launch, PKG

if __name__ == '__main__':
    raise SystemExit(launch(__file__, PKG/'profiles/carrand_evolution_reference_v1.json'))
