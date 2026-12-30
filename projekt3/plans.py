"""Compile the two NID floor plans and the school room register for offline use."""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def point(uv):
    # Face the palace from the courtyard. Keep north down on the plan.
    return [round(20.54 - uv[0], 3), uv[1]]


def ring(points):
    return [point(p) for p in points]


def compile_plans():
    with (ROOT / 'sale.csv').open(encoding='utf-8-sig', newline='') as stream:
        register = {r['id_w_planie']: r for r in csv.DictReader(stream)}
    floors = []
    for index, name in enumerate(('ground', 'first')):
        src = ROOT / 'plany' / f'palace_{name}_corrected.json'
        data = json.loads(src.read_text(encoding='utf-8'))
        walls, rooms, openings = [], [], []
        for key in ('wall_polygons', 'partition_polygons', 'cubicle_polygons'):
            for poly in data[key]:
                if poly['holes']:
                    raise ValueError(f'Unsupported wall void in {src}')
                walls.append(ring(poly['exterior']))
        for room in data['rooms']:
            code = room['code']
            row = register[code]
            if not re.fullmatch(r'[A-Za-z0-9-]+', code):
                raise ValueError(f'Unexpected plan identifier {code!r}')
            rooms.append(dict(code=code, isolated=code in {'WC-0A', 'WC-0B', 'WC-0C'}, area=room['area_m2'], text=row['ustalenie'],
                              confidence=row['pewnosc'], source=row['podstawa'],
                              spawn=point(room['spawn_uv']), outline=ring(room['polygon_uv'])))
        for op in data['openings']:
            entry = op['label'].split()[0] if op['kind'] == 'exterior_entrance' else ''
            window = op['kind'] == 'window' or entry in ('E4', 'E5')
            # Only relative opening heights survive the old vertical datum.
            base = data['levels_z'][f'z_floor_{index}']['value']
            sill = round(op['z_bottom'] - base, 3) if window else 0
            head = round(op['z_top'] - base, 3)
            if entry in ('E4', 'E5'):
                sill, head = .9, 2.35
            openings.append(dict(id=op['id'], entry=entry, window=window,
                                 center=point(op['center_uv']), side=op['axis'] == 'v',
                                 width=op['width_m'], sill=sill, head=head,
                                 outline=ring(op['gap_polygon_uv'])))
        floors.append(dict(walls=walls, rooms=rooms, openings=openings))
    return json.dumps(floors, separators=(',', ':')).replace('<', r'\u003c')


if __name__ == '__main__':
    print(compile_plans())
