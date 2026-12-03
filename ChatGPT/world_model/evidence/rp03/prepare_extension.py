"""Apply only the author's two approved hooks to a local licensed source copy."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = Path('F:/LP-terrain/ChatGPT/world_model/evidence/ph115/dependencies_r1/out/environment/Lib/site-packages')
SOURCE = BASE/'landlab/components/bedrock_landslider/bedrock_landslider.py'
EXPECTED = 'a6445669aa3fcec5ed8d71ba0c3fc7c8a68edfec9bc2179459dcb5dac3899f0e'


def identity(path):
    data = path.read_bytes()
    return dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())


def main():
    assert identity(SOURCE)['sha256'] == EXPECTED, 'Installed source mismatch; stop'
    text = SOURCE.read_text(encoding='utf-8')
    before = '''                critical_landslide_nodes = critical_landslide_nodes[
                    ~self.grid.node_is_boundary(critical_landslide_nodes)
                ]'''
    after = '''                allow_toe = self.grid.at_node["cearoi__interior_fixed_toe"]
                critical_landslide_nodes = critical_landslide_nodes[
                    (~self.grid.node_is_boundary(critical_landslide_nodes))
                    | allow_toe[critical_landslide_nodes]
                ]'''
    assert text.count(before) == 1
    text = text.replace(before, after)
    marker = '        volume_leaving = np.sum(flux_in)  # Qs_leaving # in m3 per timestep\n'
    assert text.count(marker) == 1
    text = text.replace(marker, marker+'        self.grid.at_node["cearoi__retained_landslide_solid"][:] = flux_in\n')
    target = HERE/'bedrock_landslider.py'
    assert not target.exists(), 'Preserve existing extension; do not overwrite'
    target.write_text(text, encoding='utf-8', newline='\n')
    license_path = BASE/'landlab-2.11.0.dist-info/licenses/LICENSE.md'
    (HERE/'LANDLAB-LICENSE.txt').write_bytes(license_path.read_bytes())
    receipt = dict(author_approved=True, base=str(SOURCE), base_identity=identity(SOURCE),
                   local_identity=identity(target), license_identity=identity(license_path),
                   changes=['interior fixed critical-receiver eligibility',
                            'actual retained per-node runout solid output'],
                   installed_environment_modified=False)
    (HERE/'EXTENSION.json').write_text(json.dumps(receipt, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
