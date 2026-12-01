# -*- coding: utf-8 -*-
"""Genera el icono cuadrado de la app (icon.svg) y sus PNG a partir de logo.svg.

Se lanza a mano solo cuando cambia el logo: los ficheros que escribe se suben al repo
y publicar.sh los despliega junto a index.html. Hace falta Google Chrome (lo usa sin
ventana para pasar el SVG a PNG); no hay más dependencias.

    python3 iconos.py
"""
import xml.etree.ElementTree as ET
import subprocess
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
MORADO, BLANCO = "#3a1b6e", "#ffffff"
TAMANOS = {"icon-180.png": 180, "icon-192.png": 192, "icon-512.png": 512}

SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)
logo = ET.parse(RAIZ / "logo.svg").getroot()
# Las dos copias de la figura (blanca sobre morado y morada sobre blanco) tal cual
# están en el logo; aquí solo cambia el fondo, que pasa a ocupar todo el cuadrado.
def figura(clip):
    g = next(e for e in logo.iter(f"{{{SVG_NS}}}g") if e.get("clip-path") == f"url(#{clip})")
    return "".join(ET.tostring(h, encoding="unicode") for h in g)
figuras = [figura("lg-m"), figura("lg-w")]
assert all("<text" in f for f in figuras), "logo.svg ha cambiado de estructura: revisa iconos.py"

# El logo mide 100x160; en el icono la figura ocupa el 80 % del alto, centrada.
# Coordenadas del logo dentro del cuadrado de 512: escala 2.6, desplazado (126, 48).
# La franja blanca sigue la misma diagonal (x = 60 + 8·y/160), alargada hasta los bordes.
diag = lambda y: 60 + 8 * y / 160
lado_m = f"M-60 -30H{diag(-30):.2f}L{diag(200):.2f} 200H-60Z"
lado_w = f"M{diag(-30):.2f} -30H170V200H{diag(200):.2f}Z"
icono = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">
  <defs>
    <clipPath id="ic-m"><path d="{lado_m}"/></clipPath>
    <clipPath id="ic-w"><path d="{lado_w}"/></clipPath>
  </defs>
  <g transform="translate(126 48) scale(2.6)">
    <path d="{lado_m}" fill="{MORADO}"/>
    <path d="{lado_w}" fill="{BLANCO}"/>
    <g clip-path="url(#ic-m)">{figuras[0]}</g>
    <g clip-path="url(#ic-w)">{figuras[1]}</g>
  </g>
</svg>
'''
(RAIZ / "icon.svg").write_text(icono, encoding="utf-8")
print("icon.svg escrito")

with tempfile.TemporaryDirectory() as d:
    for nombre, px in TAMANOS.items():
        html = Path(d) / "icono.html"
        # El SVG va dentro de la página: Chrome no deja cargar ficheros de otra carpeta.
        html.write_text(
            '<!doctype html><html><head><style>html,body{margin:0;background:' + MORADO +
            '}svg{display:block;width:100vw;height:100vh}</style></head><body>'
            + icono + '</body></html>', encoding="utf-8")
        salida = RAIZ / nombre
        subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars",
                        f"--window-size={px},{px}",
                        "--default-background-color=00000000",
                        f"--screenshot={salida}", html.as_uri()],
                       check=True, capture_output=True)
        print(f"{nombre} escrito ({px}x{px})")
