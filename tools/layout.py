"""Place named OBJ props in winter.sdf using the editable list in layout.json."""
import json
import math
from pathlib import Path
from xml.etree import ElementTree as ET

root = Path(__file__).resolve().parents[1]
world = root / 'worlds' / 'winter.sdf'
rows = json.loads((world.parent / 'layout.json').read_text())
tree = ET.parse(world)
link = tree.find('.//model[@name="snow"]/link')
assets = {p.stem: p.relative_to(root / 'models').as_posix()
          for p in (root / 'models').glob('*/*.obj')}
for visual in link.findall('visual'):
    if visual.get('name').startswith('prop_'):
        link.remove(visual)
for i, (name, x, y, z, scale, yaw) in enumerate(rows):
    if name not in assets or not all(map(math.isfinite, [x, y, z, scale, yaw])) or scale <= 0:
        raise ValueError(f'Check layout row {i + 1} for {name}')
    visual = ET.SubElement(link, 'visual', name=f'prop_{i:03d}')
    ET.SubElement(visual, 'pose').text = f'{x} {y} {z} 0 0 {yaw}'
    mesh = ET.SubElement(ET.SubElement(visual, 'geometry'), 'mesh')
    ET.SubElement(mesh, 'uri').text = 'model://' + assets[name]
    ET.SubElement(mesh, 'scale').text = f'{scale} {scale} {scale}'
ET.indent(tree, space='  ')
world.write_text(ET.tostring(tree.getroot(), encoding='unicode') + '\n')
print(f'Placed {len(rows)} props in {world.name}')
