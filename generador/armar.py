"""Arma index.html: plantilla + fuentes incrustadas. Revisa que no falte ningun glifo."""
import base64, io, json, re
from pathlib import Path
from fontTools.ttLib import TTFont

AQUI = Path(__file__).parent
DEST = Path.home() / 'Documents' / 'Videos CX' / 'claude-wrapped-2026'
DEST.mkdir(exist_ok=True)

html = (AQUI / 'plantilla.html').read_text(encoding='utf8')
html = html.replace("(h%3==2||h==7)", "(h%3==2)")
fj = json.loads((AQUI / 'fuentes.json').read_text())

# glifos: todo caracter visible de la plantilla (sin estilos) debe estar en la fuente
cmap = set(TTFont(io.BytesIO(base64.b64decode(fj['fuentes']['texto']))).getBestCmap())
sin_css = re.sub(r'<style>.*?</style>', '', html, flags=re.S)
faltan = sorted({ch for ch in sin_css if ord(ch) > 126 and ord(ch) not in cmap})
print('glifos que faltan:', faltan or 'ninguno')

for k, v in fj['fuentes'].items():
    html = html.replace('{{' + k + '}}', v)
html = html.replace('{{formato}}', fj['formato'])
assert '{{' not in html, 'quedo un marcador sin reemplazar'
(DEST / 'index.html').write_text(html, encoding='utf8', newline='\n')
print('escrito', DEST / 'index.html', len(html) // 1024, 'KB')
