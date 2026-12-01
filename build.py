# -*- coding: utf-8 -*-
"""Genera index.html: la plantilla (plantilla.html) con los datos dentro.

La página es una app de una sola pantalla con tres pestañas (Inicio, Calendario y
Estadísticas). Todo lo que depende de la hora (cuál es el próximo partido, quién
tiene los abonos) se calcula en el navegador al abrirla, así que el partido de hoy
deja paso al siguiente 30 minutos antes del inicio sin esperar a ningún cron.

Aquí solo se cruzan el calendario y el reparto y se precalculan los totales.
"""
import json
import re
from urllib.parse import quote
from collections import Counter, defaultdict

PEOPLE = ["Pablo", "Víctor", "Jorge", "Alberto"]
SHARE = {"Pablo": "1/3", "Víctor": "1/3", "Jorge": "1/6", "Alberto": "1/6"}
SHAREV = {"Pablo": 1/3, "Víctor": 1/3, "Jorge": 1/6, "Alberto": 1/6}

# Las notas de los datos llevan algún emoji ("DERBI 🔥", "⚠️ Solo 1 entrada"). En la web
# no se pintan: el nivel y los avisos ya tienen su propio estilo.
EMOJI = re.compile("[☀-➿️\U0001f000-\U0001faff]")


def limpia(s):
    return re.sub(r"\s+", " ", EMOJI.sub("", s or "")).strip()


def partido(m):
    return {
        "id": m["id"], "comp": m["comp"], "ronda": m["ronda"], "fecha": m["fecha"],
        "sort": m["sort"], "hora": m["hora"], "rival": m["rival"], "nivel": m["nivel"],
        "nota": limpia(m.get("nota")), "aviso": limpia(m.get("aviso")),
        "estado": m.get("estado", ""), "seats": m["seats"], "bloque": m["bloque"],
        "who": m["asistentes"],
    }


def stats(D):
    tot = Counter(); liga = defaultdict(Counter); euro = defaultdict(Counter)
    pairs = Counter(); bycomp = Counter(); seats = Counter()
    for m in D:
        bycomp[m["comp"]] += 1
        seats[m["bloque"]] += m["seats"]
        for p in m["asistentes"]:
            tot[p] += 1
            (liga if m["bloque"] == "LIGA" else euro)[p][m["nivel"]] += 1
        if len(m["asistentes"]) == 2:
            pairs[tuple(sorted(m["asistentes"]))] += 1
    return tot, liga, euro, pairs, bycomp, seats


def resumen(D):
    tot, liga, euro, pairs, bycomp, seats = stats(D)
    T = sum(tot.values())
    return {
        "partidos": len(D), "entradas": T,
        "porComp": {c: bycomp[c] for c in ("LIGA", "CHAMPIONS", "COPA") if bycomp[c]},
        "personas": [{
            "nombre": p, "paga": SHARE[p], "total": tot[p],
            "pct": round(tot[p] / T * 100, 1), "objetivo": round(SHAREV[p] * 100, 1),
            "delta": round(tot[p] - SHAREV[p] * T, 1),
            "liga": [liga[p][lv] for lv in (1, 2, 3)],
            "euro": [euro[p][lv] for lv in (1, 2, 3)],
        } for p in PEOPLE],
        "parejas": {f"{a}|{b}": pairs.get(tuple(sorted((a, b))), 0)
                    for a in PEOPLE for b in PEOPLE if a != b},
    }


def historia(D):
    """Las notas de la temporada 2025/26, calculadas sobre sus datos."""
    tot, liga, euro, *_ = stats(D)
    T = sum(tot.values())
    pc = lambda p: f"{tot[p] / T * 100:.1f}%".replace(".", ",")
    n1 = {p: liga[p][1] + euro[p][1] for p in PEOPLE}
    nliga = sum(1 for m in D if m["bloque"] == "LIGA")
    return [
        ["Los que menos pagaban acabaron por encima de su cuota.",
         f"Pablo y Víctor cerraron en {pc('Pablo')} y {pc('Víctor')} frente al 33,3%; "
         f"Jorge y Alberto en {pc('Jorge')} y {pc('Alberto')} frente al 16,7%."],
        ["Los partidazos quedaron desiguales.",
         f"De los {sum(n1.values())} asientos de nivel 1, Pablo y Víctor se llevaron "
         f"{n1['Pablo']} cada uno y Jorge y Alberto {n1['Jorge']}. Es lo que corrige el "
         "sorteo de este año, con la cuota dentro de cada nivel."],
        ["Hubo deudas e intercambios sobre la marcha.",
         "Villarreal, Sevilla, Real Sociedad y Getafe. Están anotados en cada partido."],
        [f"{nliga} partidos de Liga y {len(D) - nliga} de Champions, {T} entradas.",
         "El 19 de agosto contra Osasuna solo hubo una entrada."],
    ]


# El calendario (mutable, lo actualiza el cron cada noche) y el reparto (congelado,
# la salida del sorteo) viven en ficheros separados. Aquí se vuelven a juntar para
# pintar la web. Ver la nota del final de sorteo.py sobre por qué están separados.
CAL = json.load(open("calendario.json", encoding="utf-8"))
REP = json.load(open("reparto.json", encoding="utf-8"))
# Solo se comprueba esta dirección: el calendario manda sobre qué partidos existen,
# así que una entrada sobrante en reparto.json se ignora sin más. Al revés no: un
# partido sin reparto saldría en la web sin nadie asignado, y eso sí es un error.
huerfanos = [m["id"] for m in CAL if m["id"] not in REP]
assert not huerfanos, f"partidos del calendario que no están en reparto.json: {huerfanos}"
D27 = sorted((dict(m, asistentes=REP[m["id"]]) for m in CAL), key=lambda m: m["sort"])
D26 = json.load(open("hist2526.json", encoding="utf-8"))

DATOS = {
    "personas": PEOPLE,
    "temporadas": {
        "2627": {"nombre": "2026/27", "actual": True,
                 "partidos": [partido(m) for m in D27], "resumen": resumen(D27)},
        "2526": {"nombre": "2025/26", "actual": False,
                 "partidos": [partido(m) for m in D26], "resumen": resumen(D26),
                 "historia": historia(D26)},
    },
}

plantilla = open("plantilla.html", encoding="utf-8").read()
assert plantilla.count("/*DATOS*/") == 1, "plantilla.html debe tener un único /*DATOS*/"
# "</" se escapa para que ningún texto de los datos pueda cerrar el <script>.
js = json.dumps(DATOS, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
# El logo (logo.svg, Jude con los brazos abiertos) va dentro de la página y como favicon:
# publicar.sh solo sube index.html, así que no puede ir en un fichero aparte.
logo = open("logo.svg", encoding="utf-8").read().strip()
favicon = quote(logo.replace("\n", " ").replace('"', "'"), safe=" :/=,.-'()")
assert plantilla.count("<!--LOGO-->") == 1 and plantilla.count("/*FAVICON*/") == 1
HTML = (plantilla.replace("/*DATOS*/", js).replace("<!--LOGO-->", logo)
        .replace("/*FAVICON*/", favicon))

open("index.html", "w", encoding="utf-8").write(HTML)
print("OK", len(HTML), "bytes")
for name, D in (("26/27", D27), ("25/26", D26)):
    t, *_ = stats(D)
    print(name, len(D), "partidos ·", sum(t.values()), "entradas ·", dict(t))
