"""Check released STEP and STL files, in mm. Run from repository root."""
from itertools import combinations
from pathlib import Path
import json
import cadquery as cq
import trimesh
import body as B

parts = {}
for path in sorted(Path('exports/STEP').glob('noglass_*.step')):
    name = path.stem.removeprefix('noglass_')
    part = cq.importers.importStep(str(path)).val()
    mesh = trimesh.load_mesh(f'exports/STL/{path.stem}.stl')
    assert part.isValid() and len(part.Solids()) == 1, name
    assert mesh.is_volume and mesh.body_count == 1, name
    assert abs(mesh.volume / part.Volume() - 1) < .005, name
    parts[name] = part
    print(name, round(part.Volume(), 2), mesh.bounds.round(2))
case = parts['shell']
fit = json.loads(Path('documentation/macmini_fit.json').read_text())
parts['mac'] = (cq.Workplane('XY').box(fit['d'],fit['w'],fit['h'])
                .edges('|Z').fillet(fit['r'])
                .translate((fit['x0']+fit['d']/2,0,fit['z0']+fit['h']/2)).val())
for a,b in combinations(parts,2):
    clash = parts[a].intersect(parts[b]).Volume()
    print(a,b,clash)
    assert abs(clash)<.001, (a,b,clash)
# Cross both walls with a 1 mm tall gauge, leaving 1 mm at each end.
x0,x1 = (i*B.D for i in B.LOUVRE_X)
for z in B.LOUVRE_LEFT_Z:
    probe = cq.Solid.makeBox(x1-x0-2,200,1,cq.Vector(x0+1,-100,z*B.D-.5))
    assert case.intersect(probe).Volume() < .001, z
for x in (40,80,110):
    for z in (0,2.3,2.5):
        assert case.isInside((x,0,z+.01)) == (z<2.4)
print("Both grilles clear. Floor samples OK.")
