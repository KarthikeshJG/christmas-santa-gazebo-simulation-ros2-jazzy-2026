"""Run after sourcing ROS 2. No simulation window is needed."""
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

base = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(base / 'scripts'))
from panel import velocity

for key, expected in {
    'w': (4.6, 0, 0), 's': (-4.6, 0, 0),
    'a': (0, 0, 1.2), 'd': (0, 0, -1.2),
    'up': (0, 5, 0), 'down': (0, -5, 0), '': (0, 0, 0)
}.items():
    v = velocity({key})
    assert (v.linear.x, v.linear.z, v.angular.z) == expected and v.linear.y == 0
files = [base/'worlds/winter.sdf', *sorted(base.glob('models/gifts/gift*.sdf'))]
assert len(files) == 6
for path in files:
    for uri in ET.parse(path).iter('uri'):
        mesh = base/'models'/uri.text.removeprefix('model://')
        assert mesh.is_file(), mesh
for ext, prefix in [('obj','mtllib '), ('mtl','map_Kd ')]:
    for f in base.glob('models/*/*.'+ext):
        for line in f.open():
            if line.startswith(prefix):
                assert (f.parent/line.split()[-1]).is_file(), line
print('PASS   motion keys, hover, six SDF files, meshes, materials and textures')
