from pathlib import Path
import base64
import json
from plans import compile_plans

p = Path(__file__).resolve().parent
files = [
    'software', 'engine', 'detail', 'palace', 'rooms', 'estate', 'park',
    'effects', 'ornament', 'inside', 'street', 'notes', 'survey', 'tour', 'layout',
]


def source(name):
    return (p / name).read_text(encoding='utf-8')


encoded = {
    f.stem: 'data:image/jpeg;base64,' + base64.b64encode(f.read_bytes()).decode('ascii')
    for f in sorted((p / 'materialy').glob('*.jpg'))
}
html = '\n'.join([
    source('shell.html'),
    '<script>', source('three.min.js'), '</script>',
    '<script>', 'const maps=' + json.dumps(encoded) + ';',
    "const planData=location.search==='?nid' ? " + compile_plans() + " : null;",
    *(source(name + '.js') for name in files),
    '</script><!--' + source('LICENCJA-Three.txt') + '--></body></html>',
])
(p.parent / 'Krzyzowice-3.html').write_text(html, encoding='utf-8', newline='\n')
