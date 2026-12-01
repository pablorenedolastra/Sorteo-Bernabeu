# -*- coding: utf-8 -*-
import random, json, itertools, os
from collections import Counter, defaultdict

# id, comp, ronda, fecha_txt, sortkey, rival, nivel, hora, nota, seats, bloque
M = [
 ("L1","LIGA","J1","Mié 26 ago 2026","2026-08-26","Real Sociedad",2,"21:00","Estreno en casa (jornada aplazada)",2,"LIGA"),
 ("L3","LIGA","J3","Dom 30 ago 2026","2026-08-30","Málaga CF",3,"17:00","⚠️ Solo 1 entrada disponible",1,"LIGA"),
 ("L5","LIGA","J5","12/13 sep 2026","2026-09-12","Rayo Vallecano",3,"TBD","",2,"LIGA"),
 ("C1","CHAMPIONS","Fase liga · J1","Mar 8 sep 2026","2026-09-08","Inter de Milán",2,"21:00","",2,"EURO"),
 ("L8","LIGA","J8","10/11 oct 2026","2026-10-10","Villarreal CF",2,"TBD","",2,"LIGA"),
 ("L9","LIGA","J9","17/18 oct 2026","2026-10-17","Sevilla FC",2,"TBD","",2,"LIGA"),
 ("C2","CHAMPIONS","Fase liga · J3","Mié 21 oct 2026","2026-10-21","RB Leipzig",2,"21:00","",2,"EURO"),
 ("L13","LIGA","J13","21/22 nov 2026","2026-11-21","RC Celta de Vigo",3,"TBD","",2,"LIGA"),
 ("C3","CHAMPIONS","Fase liga · J5","Mar 24 nov 2026","2026-11-24","PSV Eindhoven",3,"21:00","",2,"EURO"),
 ("L14","LIGA","J14","28/29 nov 2026","2026-11-28","Deportivo Alavés",3,"TBD","",2,"LIGA"),
 ("L16","LIGA","J16","12/13 dic 2026","2026-12-12","CA Osasuna",3,"TBD","",2,"LIGA"),
 ("L18","LIGA","J18","2/3 ene 2027","2027-01-02","Getafe CF",3,"TBD","",2,"LIGA"),
 ("L19","LIGA","J19","9/10 ene 2027","2027-01-09","Levante UD",3,"TBD","",2,"LIGA"),
 ("K1","COPA","Cuartos de final","Mié 13 ene 2027","2027-01-13","Rival por determinar",2,"TBD","Teórico · solo si se juega en el Bernabéu",2,"EURO"),
 ("C4","CHAMPIONS","Fase liga · J7","Mar 19 ene 2027","2027-01-19","LASK",3,"21:00","",2,"EURO"),
 ("L21","LIGA","J21","23/24 ene 2027","2027-01-23","Real Betis",2,"TBD","",2,"LIGA"),
 ("L24","LIGA","J24","13/14 feb 2027","2027-02-13","Athletic Club",2,"TBD","",2,"LIGA"),
 ("C5","CHAMPIONS","Play-off (vuelta)","23/24 feb 2027","2027-02-23","Rival por determinar",2,"21:00","Condicional · solo si el Madrid acaba 9º-24º",2,"EURO"),
 ("L26","LIGA","J26","27/28 feb 2027","2027-02-27","Valencia CF",2,"TBD","",2,"LIGA"),
 ("K2","COPA","Semifinal (vuelta)","Mié 3 mar 2027","2027-03-03","Rival por determinar",1,"TBD","Teórico",2,"EURO"),
 ("L28","LIGA","J28","13/14 mar 2027","2027-03-13","RCD Espanyol",3,"TBD","",2,"LIGA"),
 ("C6","CHAMPIONS","Octavos (vuelta)","16/17 mar 2027","2027-03-16","Rival por determinar",2,"21:00","Teórico",2,"EURO"),
 ("L30","LIGA","J30","3/4 abr 2027","2027-04-03","Atlético de Madrid",1,"TBD","DERBI 🔥",2,"LIGA"),
 ("C7","CHAMPIONS","Cuartos (una de las 2)","6/7 o 13/14 abr 2027","2027-04-13","Rival por determinar",2,"21:00","Teórico",2,"EURO"),
 ("L33","LIGA","J33","20/22 abr 2027","2027-04-20","Elche CF",3,"TBD","",2,"LIGA"),
 ("C8","CHAMPIONS","Semifinal (una de las 2)","27/28 abr o 4/5 may 2027","2027-05-04","Rival por determinar",2,"21:00","Teórico",2,"EURO"),
 ("L35","LIGA","J35","8/9 may 2027","2027-05-08","FC Barcelona",1,"TBD","EL CLÁSICO 🔥",2,"LIGA"),
 ("L36","LIGA","J36","15/16 may 2027","2027-05-15","Racing de Santander",3,"TBD","",2,"LIGA"),
 ("L38","LIGA","J38","29/30 may 2027","2027-05-29","RC Deportivo",3,"TBD","Última jornada",2,"LIGA"),
]
M.sort(key=lambda x: x[4])
BY = {m[0]: m for m in M}

PEOPLE = ["Pablo", "Víctor", "Jorge", "Alberto"]

# --- BLOQUE 1: LaLiga se equilibra por niveles consigo misma ---
LIGA_Q = {1: {"Pablo":1,"Víctor":1,"Jorge":1,"Alberto":1},     # 4 asientos (Derbi + Clásico)
          2: {"Pablo":4,"Víctor":4,"Jorge":2,"Alberto":2},     # 12 asientos
          3: {"Pablo":7,"Víctor":7,"Jorge":3,"Alberto":4}}     # 21 asientos
# --- BLOQUE 2: Champions + Copa, por cuota total (los niveles aún no son fiables) ---
EURO_Q = {"Pablo":7,"Víctor":7,"Jorge":3,"Alberto":3}          # 20 asientos

# asignaciones fijadas a mano
FIXED = {"L3": ["Jorge"], "L1": ["Alberto","Víctor"]}

# grupos: (clave, lista de partidos, cuota)
GROUPS = []
for lv in (1,2,3):
    GROUPS.append((("LIGA",lv), [m for m in M if m[10]=="LIGA" and m[6]==lv], LIGA_Q[lv]))
GROUPS.append((("EURO",0), [m for m in M if m[10]=="EURO"], EURO_Q))

for key, ms, q in GROUPS:
    s = sum(m[9] for m in ms)
    assert s == sum(q.values()), (key, s, sum(q.values()))
    print(f"{key}: {len(ms)} partidos, {s} asientos, cuota {q}")

def build(rng):
    assign = {}
    for key, ms, q in GROUPS:
        pool = []
        for p in PEOPLE: pool += [p]*q[p]
        fixed = {m[0]: FIXED[m[0]] for m in ms if m[0] in FIXED}
        for mid, who in fixed.items():
            for p in who: pool.remove(p)
        free = [m for m in ms if m[0] not in fixed]
        for _ in range(500):
            rng.shuffle(free)
            pk = list(pool); tmp = dict(fixed); ok = True
            for m in free:
                need = m[9]
                cnt = Counter(pk)
                cands = [p for p in PEOPLE if cnt[p] > 0]
                if len(cands) < need: ok = False; break
                top = cands[:]; rng.shuffle(top)
                pick = sorted(top, key=lambda p: -cnt[p])[:need]
                for p in pick: pk.remove(p)
                tmp[m[0]] = pick
            if ok and not pk:
                assign.update(tmp); break
        else:
            return None
    return assign

QTOT = {"Pablo":19,"Víctor":19,"Jorge":9,"Alberto":10}
# Objetivo de parejas: es el reparto más variado posible dado que (a) Pablo y Víctor
# van a 19 de 29 partidos, así que coinciden por fuerza al menos 9 veces, (b) Alberto
# solo puede ir 2 veces con Víctor y (c) Alberto y Jorge deben coincidir al menos 2.
#
# Estos seis números NO son libres. Cada uno tiene un número fijo de partidos con pareja
# (Pablo 19, Víctor 19, Alberto 10, y Jorge 8 porque el Málaga va solo), y eso son cuatro
# ecuaciones: todo queda determinado por j = Pablo+Jorge y a = Pablo+Alberto.
#
#     Pablo+Víctor  = 19 - j - a          Víctor+Jorge   = a - 1
#     Alberto+Jorge =  9 - j - a          Alberto+Víctor = j + 1
#
# La última es la que aprieta: cada partido que Pablo gana con Jorge obliga a uno más de
# Alberto con Víctor, que es justo lo que Alberto pidió evitar. No hay manera de esquivarlo.
# Equilibrar del todo a Pablo (j = a) exigiría Alberto+Víctor = 4, el doble de su tope.
#
# Pablo pidió pasar de 6-y-1 a 5-y-2 (j=2, a=5, con Alberto+Víctor en 3). Eso NO se hace
# aquí: tocar PAIR_T reoptimiza el sorteo entero y movía 20 de los 29 partidos, incluidos
# el Derbi y el Clásico, a dos semanas de empezar la temporada. Se aplica abajo en POST
# como un intercambio de dos partidos. Si algún año se rehace el sorteo desde cero, mejor
# poner aquí directamente {..12, Jorge+Pablo 2, Alberto+Pablo 5, Jorge+Víctor 4,
# Alberto+Víctor 3, Alberto+Jorge 2} y subir a 3 el tope de la penalización en score().
PAIR_T = {("Pablo","Víctor"):12, ("Jorge","Pablo"):1, ("Alberto","Pablo"):6,
          ("Jorge","Víctor"):5, ("Alberto","Víctor"):2, ("Alberto","Jorge"):2}

def score(a):
    s = 0.0
    pairs = Counter(); av = 0
    for m in M:
        w = a[m[0]]
        if len(w) == 2:
            pairs[tuple(sorted(w))] += 1
            if set(w) == {"Alberto","Víctor"}: av += 1
    # 1) Alberto prefiere Pablo/Jorge (el J1 con Víctor ya está fijado por Pablo)
    s += max(0, av-2)*70 + av*7
    # 2) parejas cerca del reparto más variado posible
    for k, v in PAIR_T.items():
        s += (pairs.get(k,0) - v)**2 * 6.0
    # 3) sin tres partidos seguidos
    seq = [set(a[m[0]]) for m in M]
    for i in range(len(seq)-2):
        for p in PEOPLE:
            if p in seq[i] and p in seq[i+1] and p in seq[i+2]: s += 9
    # 4) sin sequías largas
    for p in PEOPLE:
        idx = [i for i,x in enumerate(seq) if p in x]
        lim = 4 if p in ("Pablo","Víctor") else 7
        s += sum((b-aa-lim)**2 for aa,b in zip(idx, idx[1:]) if b-aa > lim)*1.5
    # 5) los teóricos (Copa + eliminatorias CH) repartidos en proporción
    teo = [m for m in M if "Teórico" in m[8] or "Condicional" in m[8]]
    c = Counter()
    for m in teo:
        for p in a[m[0]]: c[p]+=1
    for p, t in {"Pablo":4,"Víctor":4,"Jorge":2,"Alberto":2}.items():
        s += (c[p]-t)**2 * 2.0
    # 6) la semifinal de Copa no repite exactamente la pareja del Derbi ni la del Clásico
    if set(a["K2"]) in (set(a["L30"]), set(a["L35"])): s += 45
    return s

best, bs = None, 1e18
rng = random.Random(20262027)
for _ in range(9000):
    a = build(rng)
    if a is None: continue
    sc = score(a)
    if sc < bs: bs, best = sc, a
assign = best
print("\nMejor score:", round(bs,2))

# Cambios pedidos a mano DESPUÉS del sorteo. No se re-optimiza nada, para no descolocar el
# resto del calendario. Hay dos tipos y conviene no confundirlos:
#
#   - Sustitución directa: alguien entra en el sitio de otro. Altera la cuota a propósito.
#     Es el caso del Villarreal.
#   - Intercambio: dos personas se cambian el sitio entre dos partidos del mismo bloque y
#     del mismo nivel. Al ser del mismo nivel no mueve ninguna cuota ni ningún total, solo
#     con quién va cada uno. Es el caso de Osasuna/Levante.
#
# El intercambio Osasuna/Levante es el reequilibrio que pidió Pablo entre Alberto y Jorge
# (ver la nota de PAIR_T). Alberto y Jorge se cambian el sitio, y con ese único movimiento
# se mueven los cuatro objetivos a la vez: Pablo+Alberto 6->5, Pablo+Jorge 1->2,
# Jorge+Víctor 6->5 y Alberto+Víctor 2->3. De los seis intercambios posibles se eligió este
# porque es el que mejor deja las reglas blandas: baja de 10 a 9 las rachas de tres
# partidos seguidos y elimina la única sequía larga que quedaba.
#
# El intercambio Leipzig/LASK es el nivelado del bloque EURO tras el sorteo de la fase liga
# (27 ago 2026). Con los rivales ya conocidos, C1-C4 dejaron de ser nivel 2 provisional:
# Inter y Leipzig son nivel 2 de verdad, PSV y LASK bajan a nivel 3. El reparto que salió del
# sorteo cuadraba en cuota (C1-C4 daba Pablo 3, Víctor 3, Jorge 1, Alberto 1, justo 1/3-1/3-1/6-1/6
# de los 8 asientos garantizados) pero no dentro de los niveles: Pablo se llevaba Inter Y Leipzig,
# los dos partidazos, y el único partido garantizado de Jorge era el LASK, el peor rival de los
# cuatro. Jorge y Pablo se cambian el sitio y los cuatro asientos de nivel 2 quedan a uno por
# cabeza, igual que se hace en Liga con el Derbi y el Clásico.
#
# Es un intercambio, no una sustitución: no mueve EURO_Q (7-7-3-3), no mueve el reparto de los
# teóricos (4-4-2-2) y tampoco mueve la matriz de parejas, porque Pablo+Víctor pierde el Leipzig
# pero gana el LASK y Jorge+Víctor al revés. La Liga no se toca en absoluto: los niveles de
# Champions no entran en GROUPS, así que reetiquetarlos no rebaraja nada.
#
# Sobre el nivelado se aplicó después un segundo intercambio pedido por Pablo: Alberto y Jorge
# se cambian el sitio entre Inter y Leipzig, así que Jorge va al Inter y Alberto al Leipzig.
# Los dos partidos son del mismo bloque Y del mismo nivel, de modo que no mueve cuotas, ni
# totales, ni el nivelado (los cuatro asientos de nivel 2 siguen a uno por cabeza). Lo único
# que mueve son las parejas, y ahí hay que ser honestos:
#
#     Alberto+Pablo 5->4    Jorge+Pablo 2->3    Jorge+Víctor 5->4    Alberto+Víctor 3->4
#
# ROMPE EL TOPE DE ALBERTO CON VÍCTOR, que era 2 y ya se había subido a 3. Ahora son 4, el
# doble del original, y es justo lo que Alberto había pedido evitar. Se aplica a peticion
# expresa de Pablo, avisado del efecto. Es la tensión que describe el comentario de PAIR_T:
# cada partido que Pablo gana con Jorge obliga a uno más de Alberto con Víctor. La ventaja es
# que Pablo queda casi equilibrado entre los dos, 3 con Jorge y 4 con Alberto.
#
# Intercambio Derbi/Clásico (1 dic 2026, pedido por Pablo): Jorge se va al Clásico y Pablo al
# Derbi. Mismo bloque (LIGA) y mismo nivel (1), así que no mueve ninguna cuota ni ningún total:
# los dos partidazos de Liga siguen a uno por cabeza. Lo que mueve son las parejas:
#
#     Pablo+Víctor 11->10    Jorge+Víctor 4->5    Alberto+Jorge 2->1    Alberto+Pablo 4->5
#
# Y rompe la regla 6 de score(): la semifinal de Copa (K2, Alberto + Pablo) repite ahora
# exactamente la pareja del Derbi. Es una penalización blanda sobre un partido teórico; si
# llega a jugarse en el Bernabéu, se arregla con un intercambio dentro del bloque EURO.
POST = {"L8":  ["Víctor", "Jorge"],     # Villarreal: entra Jorge en lugar de Pablo
        "L16": ["Pablo", "Jorge"],      # Osasuna: Jorge entra por Alberto ...
        "L19": ["Alberto", "Víctor"],   # Levante: ... y Alberto ocupa el sitio de Jorge
        "C4":  ["Víctor", "Pablo"],     # LASK: Pablo entra por Jorge (nivelado) ...
        "C2":  ["Víctor", "Alberto"],   # Leipzig: ... Jorge salía aquí, y Alberto ocupa su sitio ...
        "C1":  ["Jorge", "Pablo"],      # Inter: ... y Jorge se va al Inter, de donde sale Alberto
        "L35": ["Jorge", "Víctor"],     # Clásico: Jorge entra por Pablo ...
        "L30": ["Alberto", "Pablo"]}    # Derbi: ... y Pablo ocupa el sitio de Jorge
for mid, who in POST.items():
    if assign[mid] != who:
        print(f"  cambio manual {mid}: {' + '.join(assign[mid])} -> {' + '.join(who)}")
        assign[mid] = who

# ---- informe ----
tot = Counter(); liga = defaultdict(Counter); euro = Counter(); pairs = Counter()
for m in M:
    for p in assign[m[0]]:
        tot[p] += 1
        if m[10] == "LIGA": liga[p][m[6]] += 1
        else: euro[p] += 1
    if len(assign[m[0]]) == 2: pairs[tuple(sorted(assign[m[0]]))] += 1
T = sum(tot.values())
print(f"\nTotal asientos: {T}")
for p in PEOPLE:
    print(f"{p:8} Liga: N1={liga[p][1]} N2={liga[p][2]} N3={liga[p][3]} (={sum(liga[p].values())})"
          f"  CH+Copa={euro[p]}  TOTAL={tot[p]:3} {tot[p]/T*100:5.1f}%")
print("\nParejas:", dict(pairs))
av = pairs.get(("Alberto","Víctor"), 0)
if av > 3:
    print(f"  ⚠️  Alberto + Víctor = {av}: por encima del tope de 3. Decisión consciente,"
          f" ver el comentario de POST (intercambio Inter/Leipzig).")

# --- nivelado del bloque EURO ---
# Los 8 asientos garantizados (C1-C4) van por cuota; dentro de ellos, los 4 de nivel 2 (los dos
# partidazos) van a uno por cabeza. Los teóricos siguen su propio objetivo 4-4-2-2.
def cnt(ms):
    c = Counter()
    for m in ms:
        for p in assign[m[0]]: c[p] += 1
    return {p: c[p] for p in PEOPLE}
GAR  = [m for m in M if m[10] == "EURO" and m[5] != "Rival por determinar"]
TEO  = [m for m in M if m[10] == "EURO" and m[5] == "Rival por determinar"]
CHK = [("EURO total          ", [m for m in M if m[10] == "EURO"], EURO_Q),
       ("Champions garantizada", GAR,                              {"Pablo":3,"Víctor":3,"Jorge":1,"Alberto":1}),
       ("  de ellos nivel 2   ", [m for m in GAR if m[6] == 2],     {"Pablo":1,"Víctor":1,"Jorge":1,"Alberto":1}),
       ("  de ellos nivel 3   ", [m for m in GAR if m[6] == 3],     {"Pablo":2,"Víctor":2,"Jorge":0,"Alberto":0}),
       ("Teóricos / condicion.", TEO,                               {"Pablo":4,"Víctor":4,"Jorge":2,"Alberto":2})]
print("\nNivelado del bloque EURO:")
for lbl, ms, obj in CHK:
    got = cnt(ms)
    ok = "OK " if got == obj else "!! "
    print(f"  {ok}{lbl}  {sum(m[9] for m in ms):2} asientos  {got}"
          + ("" if got == obj else f"  esperado {obj}"))
    assert got == obj, (lbl, got, obj)
print("\nCalendario:")
for m in M:
    print(f"{m[4]}  {m[10]:4} {m[1][:4]:4} {m[2][:24]:24} {m[5][:22]:22} N{m[6]}  {' + '.join(assign[m[0]])}")

# ---- salida ----
# El calendario y el reparto se guardan por separado a propósito. El calendario lo
# actualiza actualizar_calendario.py cada noche; el reparto es la salida de este
# sorteo, con POST ya aplicado, y no lo vuelve a tocar nada automático.
#
# Esto no es una manía de orden. Las fechas son una ENTRADA de este script: M.sort
# ordena por fecha y las reglas 3 y 4 de score() se evalúan sobre ese orden. Si un
# cron cambiara una fecha y volviera a lanzar sorteo.py, el reparto podría salir
# distinto: otro Derbi, otro Clásico, otras parejas. Por eso el fichero que toca el
# cron no contiene asistentes: no tiene forma de alterar el reparto.
with open("reparto.json", "w", encoding="utf-8") as f:
    json.dump({m[0]: assign[m[0]] for m in M}, f, ensure_ascii=False, indent=1)
print("\nreparto.json escrito")

# El calendario solo se crea si no existe. Si ya está, lleva encima el trabajo del
# cron (fechas confirmadas) y los api_team rellenados a mano, y machacarlo por
# relanzar el sorteo sería una pérdida silenciosa. Para rehacerlo, bórralo antes.
if os.path.exists("calendario.json"):
    print("calendario.json ya existe: no se toca."
          " Bórralo si de verdad quieres regenerarlo desde cero.")
else:
    with open("calendario.json", "w", encoding="utf-8") as f:
        json.dump([dict(id=m[0], comp=m[1], ronda=m[2], fecha=m[3], sort=m[4], rival=m[5],
                        nivel=m[6], hora=m[7], nota=m[8], seats=m[9], bloque=m[10],
                        estado="SCHEDULED", aviso="", api_team=None, api_stage=None)
                   for m in M], f, ensure_ascii=False, indent=1)
    print("calendario.json creado. Rellena api_team y api_stage con:"
          "\n  python3 actualizar_calendario.py --descubrir-ids")
