from pathlib import Path
import base64,json
p=Path(__file__).parent
files=['software','engine','detail','palace','rooms','estate','park','effects','ornament','inside','street','notes','tour','layout']
encoded={f.stem:'data:image/jpeg;base64,'+base64.b64encode(f.read_bytes()).decode() for f in (p/'materialy').glob('*.jpg')}
html=(p/'shell.html').read_text()+'\n<script>\n'+(p/'three.min.js').read_text()+'\n</script>\n<script>\nconst maps='+json.dumps(encoded)+';\n'+'\n'.join((p/(s+'.js')).read_text() for s in files)+'\n</script><!--'+(p/'LICENCJA-Three.txt').read_text()+'--></body></html>'
(p.parent/'Krzyzowice-3.html').write_text(html)
