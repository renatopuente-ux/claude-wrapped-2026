"""Genera tres cortes estaticos y recortados de Archivo (OFL) y los deja en base64."""
import base64, io, json, sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset

SRC = Path(__file__).parent.parent / 'fuentes-wrapped' / 'Archivo-VF.ttf'
CARS = ''.join(chr(i) for i in range(0x20, 0x7F)) + 'áéíóúñüÁÉÍÓÚÑÜ¿¡«»·×–—…º°%→←↑↓’“”€'
CORTES = {'ancha': dict(wdth=125, wght=900), 'estrecha': dict(wdth=62, wght=800), 'texto': dict(wdth=100, wght=500), 'textob': dict(wdth=100, wght=800)}

try:
    import brotli  # noqa
    FLAVOR = 'woff2'
except Exception:
    FLAVOR = None

out = {}
for nombre, ejes in CORTES.items():
    f = TTFont(SRC)
    f = instancer.instantiateVariableFont(f, ejes)
    opt = subset.Options(); opt.layout_features = ['kern', 'liga']; opt.name_IDs = [1, 2]; opt.notdef_outline = True
    if FLAVOR:
        opt.flavor = FLAVOR
    s = subset.Subsetter(opt); s.populate(text=CARS); s.subset(f)
    if FLAVOR:
        f.flavor = FLAVOR
    b = io.BytesIO(); f.save(b)
    out[nombre] = base64.b64encode(b.getvalue()).decode()
    print(nombre, ejes, FLAVOR or 'ttf', len(b.getvalue()) // 1024, 'KB')
json.dump(dict(formato=FLAVOR or 'truetype', fuentes=out), open(Path(__file__).parent / 'fuentes.json', 'w'))
