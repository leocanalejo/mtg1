"""
Plano de planta baja - Casa familiar (~240 m2)

CONTORNO:
- Bloque principal frontal: 24 x 8 m
- Extension trasera izquierda (Living-Comedor): 10 x 3.5 m
- Extension trasera derecha (Dormitorio principal): 3.5 x 3.5 m
- Total cubierto = 239.25 m2  (~240 m2)
- Entre las dos extensiones queda un PATIO INTERNO trasero (jardin)
  de 10.5 x 3.5 m, dentro del lote pero fuera de la casa.

CONVENCION DE COORDENADAS (en metros):
- Origen (0, 0) = esquina FRENTE-IZQUIERDA de la casa
- X crece hacia la derecha
- Y crece hacia el fondo del lote
- Frente (calle):  Y = 0
- Fondo del lote:  Y = 11.5

CAMBIOS RESPECTO A VERSIONES ANTERIORES:
- Sin "sala intima": el espacio trasero centro es PATIO INTERNO (jardin),
  no es casa.
- Sin "antecamara servicio" (era inaccesible).
- Bano de visitas dentro del hall, con puerta accesible desde el hall
  (no bloqueada por la escalera).
- Despensa pegada a la cocina con acceso directo desde la cocina.
- Escalera centrada en el hall (free-standing, sin pegarse a paredes).
- Suite con un PASILLO PRIVADO de la suite que distribuye a vestidor,
  bano suite y dormitorio principal sin pasar por la zona comun.
"""

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon
from matplotlib.lines import Line2D

# ---------------------------------------------------------------------------
# CONTORNO DE LA CASA  (poligono cerrado, sentido antihorario)
# ---------------------------------------------------------------------------
casa_poly = [
    (0.0,  0.0),   # esquina FRENTE-IZQ
    (24.0, 0.0),   # esquina FRENTE-DER
    (24.0, 8.0),   # lateral der hasta donde empieza la suite
    (24.0, 11.5),  # esquina FONDO-DER (suite)
    (20.5, 11.5),  # fin de la suite
    (20.5, 8.0),   # baja al patio interno
    (10.0, 8.0),   # cruza el patio interno
    (10.0, 11.5),  # sube al fondo del L/C
    (0.0,  11.5),  # esquina FONDO-IZQ (L/C)
    (0.0,  0.0),
]

# ---------------------------------------------------------------------------
# AMBIENTES:  (nombre, x, y, w, h, medida_texto, color)
# ---------------------------------------------------------------------------
ambientes = [
    # =========================  ZONA SOCIAL  =========================
    # Hall - recibidor con escalera centrada
    ("Hall",                    0.0, 0.0,  4.0, 5.5, "4 x 5.5 m",  "#F5F5DC"),
    # Bano visitas dentro del hall (1.5 x 1.5, sin ducha)
    ("Bano visitas",            2.5, 4.0,  1.5, 1.5, "1.5 x 1.5",  "#D6E4F0"),
    # Cocina
    ("Cocina",                  4.0, 0.0,  6.0, 5.5, "6 x 5.5 m",  "#FFD1A1"),
    # Despensa pegada a la cocina (acceso directo desde cocina)
    ("Despensa",                8.5, 4.0,  1.5, 1.5, "1.5 x 1.5",  "#F0C27B"),
    # Living - Comedor (10 x 6 con vista al lateral izq y al fondo)
    ("Living - Comedor",        0.0, 5.5, 10.0, 6.0, "10 x 6 m",   "#FFE6B3"),

    # =========================  TRANSICION  =========================
    # Lavadero (doble acceso: exterior por el frente, interior por la cocina)
    ("Lavadero",               10.0, 0.0,  2.0, 1.5, "2 x 1.5",    "#C7E0C0"),
    # Vestibulo de privacidad: separa zona social de zona noche
    ("Vestibulo privacidad",   10.0, 1.5,  2.0, 6.5, "2 x 6.5",    "#EDEDED"),

    # =========================  ZONA NOCHE  =========================
    # Cuatro dormitorios al frente
    ("Dormitorio 1",           12.0, 0.0,  3.0, 3.5, "3 x 3.5",    "#E8D5F2"),
    ("Dormitorio 2",           15.0, 0.0,  3.0, 3.5, "3 x 3.5",    "#E8D5F2"),
    ("Dormitorio 3",           18.0, 0.0,  3.0, 3.5, "3 x 3.5",    "#E8D5F2"),
    ("Dormitorio 4",           21.0, 0.0,  3.0, 3.5, "3 x 3.5",    "#E8D5F2"),

    # Pasillo central de los dormitorios
    ("Pasillo dormitorios",    12.0, 3.5, 12.0, 1.5, "12 x 1.5",   "#EDEDED"),

    # Bano comun (acceso publico desde el pasillo dorm)
    ("Bano comun",             12.0, 5.0,  3.0, 3.0, "3 x 3 m",    "#D6E4F0"),

    # =========================  SUITE PRINCIPAL  =========================
    # Bano suite (interior de la suite, accedido por el vestidor)
    ("Bano suite",             15.0, 5.0,  3.0, 3.0, "3 x 3 m",    "#D6E4F0"),
    # Vestidor (entre el bano suite y el pasillo privado de la suite)
    ("Vestidor",               18.0, 5.0,  3.0, 3.0, "3 x 3 m",    "#F0E6D2"),
    # Pasillo privado de la suite (foyer de la suite)
    ("Pasillo suite",          21.0, 5.0,  3.0, 3.0, "3 x 3 m",    "#EDEDED"),
    # Dormitorio principal (extension trasera derecha)
    ("Dormitorio principal",   20.5, 8.0,  3.5, 3.5, "3.5 x 3.5",  "#F2D6E0"),
]

# ---------------------------------------------------------------------------
# ESCALERA: en el medio del hall, free-standing
# Hall = 4 x 5.5; escalera = 1 x 4 -> deja 1.5 m a izq y der, 0.75 m arriba/abajo
# ---------------------------------------------------------------------------
escalera_x, escalera_y, escalera_w, escalera_h = 1.5, 0.75, 1.0, 4.0
peldano_count = 12

# ---------------------------------------------------------------------------
# ABERTURAS:  (tipo, x1, y1, x2, y2)
#   tipo: 'puerta_ext'  - puerta exterior
#         'puerta'      - puerta interior
#         'puerta_priv' - puerta de privacidad social/noche
#         'ventana'     - ventana
#         'ventanal'    - ventanal panoramico
# ---------------------------------------------------------------------------
aberturas = [
    # ============== PUERTAS EXTERIORES ==============
    ("puerta_ext",  1.0,  0.0,  2.0,  0.0),     # entrada principal (Hall)
    ("puerta_ext", 10.5,  0.0, 11.5,  0.0),     # acceso exterior al lavadero
    ("puerta_ext",  4.0, 11.5,  6.0, 11.5),     # salida living al jardin
    ("puerta_ext", 21.5, 11.5, 23.0, 11.5),     # salida dorm principal al jardin

    # ============== VENTANALES PANORAMICOS DEL L/C ==============
    ("ventanal",    0.0,  6.0,  0.0, 11.0),     # lateral izquierdo (vista)
    ("ventanal",    0.5, 11.5,  3.5, 11.5),     # fondo izquierda
    ("ventanal",    6.5, 11.5,  9.5, 11.5),     # fondo derecha

    # ============== VENTANAS DEL HALL ==============
    ("ventana",     0.0,  1.5,  0.0,  3.5),     # hall lateral izq
    ("ventana",     2.7,  0.0,  3.7,  0.0),     # luz natural al hall (frente)

    # ============== VENTANAS DE LA COCINA ==============
    ("ventana",     5.0,  0.0,  7.5,  0.0),     # cocina al frente

    # ============== VENTANA LAVADERO ==============
    ("ventana",    12.0,  0.5, 12.0,  1.3),

    # ============== VENTANAS DORMITORIOS (FRENTE) ==============
    ("ventana",   12.5,  0.0, 14.5, 0.0),
    ("ventana",   15.5,  0.0, 17.5, 0.0),
    ("ventana",   18.5,  0.0, 20.5, 0.0),
    ("ventana",   21.5,  0.0, 23.5, 0.0),

    # ============== VENTANAS HACIA EL PATIO INTERNO ==============
    ("ventana",   12.5,  8.0, 14.5, 8.0),       # bano comun -> patio
    ("ventana",   15.5,  8.0, 17.5, 8.0),       # bano suite -> patio
    ("ventana",   18.5,  8.0, 20.5, 8.0),       # vestidor   -> patio
    ("ventana",   10.5,  8.0, 12.0, 8.0),       # vestibulo privacidad -> patio

    # ============== VENTANAS DORM PRINCIPAL (FONDO + LATERAL DER) ==============
    ("ventana",   20.5,  9.0, 20.5,11.0),       # lateral izq (al patio interno)
    ("ventana",   24.0,  8.5, 24.0,11.0),       # lateral der (al jardin)
    ("ventana",   24.0,  1.0, 24.0, 3.0),       # dorm 4 lateral derecho

    # ============== PUERTAS INTERIORES ==============
    # Hall - Bano visitas (puerta SUR del bano, accesible por el lado este del hall)
    ("puerta",    2.7,  4.0,  3.5,  4.0),
    # Hall - Cocina (paso a la cocina por el este del hall)
    ("puerta",    4.0,  1.5,  4.0,  3.0),
    # Hall - Living-Comedor (paso amplio)
    ("puerta",    1.5,  5.5,  3.5,  5.5),
    # Cocina - Living-Comedor (paso amplio, comedor pegado a la cocina)
    ("puerta",    5.0,  5.5,  8.0,  5.5),
    # Cocina - Despensa (puerta SUR de la despensa)
    ("puerta",    8.7,  4.0,  9.5,  4.0),
    # Cocina - Lavadero
    ("puerta",   10.0,  0.4, 10.0,  1.2),
    # Cocina - Vestibulo privacidad (acceso de servicio)
    ("puerta",   10.0,  2.5, 10.0,  3.3),
    # Living-Comedor - Vestibulo privacidad (acceso principal a la zona noche)
    ("puerta",   10.0,  6.0, 10.0,  6.8),

    # PUERTA DE PRIVACIDAD: vestibulo <-> pasillo dormitorios
    ("puerta_priv", 12.0,  4.0, 12.0,  4.8),

    # Puertas de los 4 dormitorios al pasillo dorm
    ("puerta",   13.0,  3.5, 13.8,  3.5),
    ("puerta",   16.0,  3.5, 16.8,  3.5),
    ("puerta",   19.0,  3.5, 19.8,  3.5),
    ("puerta",   22.0,  3.5, 22.8,  3.5),

    # Puerta bano comun (desde el pasillo dorm)
    ("puerta",   13.5,  5.0, 14.3,  5.0),

    # ===== Suite (entrada unica desde pasillo dorm al pasillo suite) =====
    # Pasillo dorm -> Pasillo suite (entrada de la suite)
    ("puerta",   22.0,  5.0, 22.8,  5.0),
    # Pasillo suite -> Dormitorio principal
    ("puerta",   22.0,  8.0, 22.8,  8.0),
    # Pasillo suite -> Vestidor
    ("puerta",   21.0,  6.0, 21.0,  6.8),
    # Vestidor -> Bano suite
    ("puerta",   18.0,  6.0, 18.0,  6.8),
]

# ---------------------------------------------------------------------------
# DIBUJO
# ---------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(20, 10))

# Fondo verde (jardin alrededor de la casa)
ax.add_patch(Rectangle((-3, -3), 32, 17, facecolor="#E8F5E9",
                       edgecolor='none', zorder=0))

# Patio interno trasero (jardin entre L/C y dorm principal)
ax.add_patch(Rectangle((10, 8), 10.5, 3.5,
                       facecolor="#C8E6C9", edgecolor='#558B2F',
                       linewidth=1.0, linestyle=(0, (3, 3)), zorder=1))
ax.text(15.25, 9.75, "PATIO INTERNO\n(jardin trasero)",
        ha='center', va='center', fontsize=10, color='#33691E',
        weight='bold', zorder=2)

# Contorno exterior de la casa
ax.add_patch(Polygon(casa_poly, closed=True, fill=False,
                     edgecolor='black', linewidth=4, zorder=5))

# Ambientes
for nombre, x, y, w, h, medida, color in ambientes:
    ax.add_patch(Rectangle((x, y), w, h, facecolor=color, edgecolor='black',
                           linewidth=1.0, zorder=2))
    cx, cy = x + w / 2, y + h / 2
    txt = nombre + (f"\n({medida})" if medida else "")
    fs = 10 if min(w, h) >= 2.5 else (8 if min(w, h) >= 1.5 else 7)
    ax.text(cx, cy, txt, ha='center', va='center',
            fontsize=fs, weight='bold', zorder=4)

# Escalera (centrada en el hall, free-standing)
ax.add_patch(Rectangle((escalera_x, escalera_y), escalera_w, escalera_h,
                       facecolor="#BFA77A", edgecolor='black',
                       linewidth=1.2, zorder=3))
for i in range(1, peldano_count):
    py = escalera_y + i * escalera_h / peldano_count
    ax.plot([escalera_x, escalera_x + escalera_w], [py, py],
            color='black', linewidth=0.5, zorder=4)
ax.annotate("",
            xy=(escalera_x + escalera_w / 2, escalera_y + escalera_h - 0.2),
            xytext=(escalera_x + escalera_w / 2, escalera_y + 0.2),
            arrowprops=dict(arrowstyle='-|>', color='black', lw=1.5),
            zorder=5)
ax.text(escalera_x + escalera_w / 2, escalera_y + escalera_h / 2,
        "ESCALERA\n1 x 4 m\n(SUBE)\ncentrada",
        ha='center', va='center', fontsize=7,
        weight='bold', zorder=6,
        bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.7))

# Aberturas
for ab in aberturas:
    tipo, x1, y1, x2, y2 = ab
    if tipo == 'puerta_ext':
        ax.plot([x1, x2], [y1, y2], color='#1565C0', linewidth=6, zorder=7)
    elif tipo == 'puerta':
        ax.plot([x1, x2], [y1, y2], color='#7E57C2', linewidth=3.5, zorder=7,
                solid_capstyle='butt')
    elif tipo == 'puerta_priv':
        ax.plot([x1, x2], [y1, y2], color='#C62828', linewidth=6, zorder=7)
    elif tipo == 'ventana':
        ax.plot([x1, x2], [y1, y2], color='#0277BD', linewidth=4, zorder=7)
    elif tipo == 'ventanal':
        ax.plot([x1, x2], [y1, y2], color='#0277BD', linewidth=6, zorder=7)
        if x1 == x2:
            ax.plot([x1 - 0.12, x2 - 0.12], [y1, y2],
                    color='#0277BD', linewidth=2, zorder=7)
        else:
            ax.plot([x1, x2], [y1 - 0.12, y2 - 0.12],
                    color='#0277BD', linewidth=2, zorder=7)

# Etiqueta puerta de privacidad
ax.text(12.5, 4.4, "Puerta\nde\nprivacidad",
        fontsize=7.5, color='#C62828', va='center', ha='left', weight='bold',
        zorder=8)

# Indicaciones de orientacion / vistas
ax.text(-1.5, 8.0, "VISTA\n(LATERAL\nIZQUIERDO)", ha='center', va='center',
        fontsize=10, color='#2E7D32', weight='bold', rotation=90,
        bbox=dict(boxstyle="round,pad=0.3", fc="#FFF59D", ec="#2E7D32"))
ax.text(5.0, 12.5, "VISTA AL JARDIN (FONDO)", ha='center', va='center',
        fontsize=11, color='#2E7D32', weight='bold',
        bbox=dict(boxstyle="round,pad=0.3", fc="#FFF59D", ec="#2E7D32"))
ax.text(12.0, -1.5,
        "FRENTE (CALLE)   |   Entrada principal por el hall   |   Acceso exterior al lavadero",
        ha='center', va='center', fontsize=10, color='#5D4037', weight='bold',
        bbox=dict(boxstyle="round,pad=0.3", fc="#FFE0B2", ec="#5D4037"))

# Linea divisoria visual entre zona social y zona noche
ax.plot([12, 12], [0, 8.0], color='red', linewidth=1.2,
        linestyle=(0, (6, 4)), zorder=6, alpha=0.5)
ax.text(5.5, 12.05, "ZONA SOCIAL", ha='center', fontsize=11, color='#C62828',
        weight='bold')
ax.text(18.0, 12.05, "ZONA PRIVADA - DORMITORIOS", ha='center', fontsize=11,
        color='#C62828', weight='bold')

# Cotas generales
def cota(x1, y1, x2, y2, texto, offset=0.3):
    color = '#37474F'
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle='<->', color=color, lw=1.2), zorder=8)
    midx, midy = (x1 + x2) / 2, (y1 + y2) / 2
    if y1 == y2:
        ax.text(midx, midy - offset, texto, ha='center', va='top',
                fontsize=10, color=color, weight='bold')
    else:
        ax.text(midx - offset, midy, texto, ha='right', va='center',
                fontsize=10, color=color, weight='bold', rotation=90)

cota(0,    -0.8,  24,   -0.8,  "24 m")
cota(-0.8,  0,   -0.8,  11.5,  "11.5 m")

# Norte
ax.annotate("N", xy=(27.5, 12.5), ha='center', va='center', fontsize=12,
            weight='bold')
ax.annotate("", xy=(27.5, 12.2), xytext=(27.5, 11.0),
            arrowprops=dict(arrowstyle='-|>', color='black', lw=2))
ax.text(27.5, 10.5, "(orientativo)", ha='center', va='center', fontsize=7)

# Leyenda
leyenda = [
    Line2D([0], [0], color='#1565C0', lw=6, label='Puerta exterior'),
    Line2D([0], [0], color='#7E57C2', lw=4, label='Puerta interior'),
    Line2D([0], [0], color='#C62828', lw=6, label='Puerta de privacidad'),
    Line2D([0], [0], color='#0277BD', lw=4, label='Ventana'),
    Line2D([0], [0], color='#0277BD', lw=6, label='Ventanal panoramico'),
    Line2D([0], [0], color='red', lw=1.5, linestyle=(0, (6, 4)),
           label='Limite social / privada'),
]
ax.legend(handles=leyenda, loc='lower center',
          bbox_to_anchor=(0.5, -0.10), ncol=6, fontsize=9, frameon=True)

# Titulo
ax.set_title("PLANO PLANTA BAJA - Casa Familiar  (~240 m2)\n"
             "Esquema preliminar a escala  -  Medidas en metros",
             fontsize=15, weight='bold', pad=15)

# Ficha lateral
ax.text(25.0, 0.0,
        "RESUMEN POR AMBIENTE\n"
        "----------------------------\n"
        "Living - Comedor: 10.0 x 6.0 m\n"
        "Cocina:                6.0 x 5.5 m\n"
        "Despensa:           1.5 x 1.5 m\n"
        "Bano visitas:       1.5 x 1.5 m\n"
        "Lavadero:            2.0 x 1.5 m\n"
        "Hall:                    4.0 x 5.5 m\n"
        "----------------------------\n"
        "Dorm 1 / 2 / 3 / 4: 3.0 x 3.5\n"
        "Bano comun:        3.0 x 3.0 m\n"
        "Dorm principal:   3.5 x 3.5 m\n"
        "Vestidor:              3.0 x 3.0 m\n"
        "Bano suite:          3.0 x 3.0 m\n"
        "----------------------------\n"
        "ARREGLOS DE ESTA VERSION:\n"
        "* Sin 'sala intima': el espacio\n"
        "  trasero centro es PATIO INTERNO.\n"
        "* Sin 'antecamara servicio'\n"
        "  (era inaccesible).\n"
        "* Bano visitas dentro del hall,\n"
        "  con puerta sobre el flanco\n"
        "  este (no bloqueada por la\n"
        "  escalera).\n"
        "* Despensa pegada a la cocina\n"
        "  con acceso directo desde la\n"
        "  cocina.\n"
        "* Escalera 1 x 4 m centrada\n"
        "  en el hall (free-standing,\n"
        "  no apoyada en paredes).\n"
        "----------------------------\n"
        "SUITE:\n"
        "* Entra desde el pasillo dorm\n"
        "  al PASILLO SUITE (foyer\n"
        "  privado de la suite).\n"
        "* Desde ahi se accede a:\n"
        "    - Dormitorio principal\n"
        "    - Vestidor\n"
        "    - Bano suite (via vestidor)\n"
        "* La suite no comparte acceso\n"
        "  con los dormitorios comunes.",
        fontsize=8, va='bottom', ha='left',
        bbox=dict(boxstyle="round,pad=0.4", fc="#FFFDE7", ec="#9E9E9E"))

ax.set_xlim(-3, 33)
ax.set_ylim(-3, 14)
ax.set_aspect('equal')
ax.grid(True, linestyle=':', alpha=0.35)
ax.set_xlabel("metros (X)", fontsize=9)
ax.set_ylabel("metros (Y)", fontsize=9)

plt.tight_layout()
plt.savefig("/workspace/plano_planta_baja.png", dpi=170, bbox_inches='tight',
            facecolor='white')
print("OK: plano_planta_baja.png generado")
