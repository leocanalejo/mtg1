"""
Plano de planta baja - Casa familiar (~270 m2)

Casa rectangular de 24 x 11.5 m con un pequeno escalon trasero
en el sector de la suite (para encajar el dormitorio principal de
3.5 x 3.5 sin reducir la profundidad del living).

La zona de dormitorios queda separada del area social por una
"puerta de privacidad" en un vestibulo conector.

Convencion de coordenadas (en metros):
- Origen (0, 0) = esquina FRENTE-IZQUIERDA de la casa
- X crece hacia la derecha
- Y crece hacia el fondo del lote
- Frente (calle): Y = 0
- Fondo (jardin): Y = 11.5
"""

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D

# ---------------------------------------------------------------------------
# AMBIENTES:  (nombre, x, y, w, h, medida_texto, color)
# ---------------------------------------------------------------------------
ambientes = [
    # =========================  ZONA SOCIAL  =========================
    # Living-Comedor (vista al lateral izq y al fondo)
    ("Living - Comedor",        0.0, 5.5, 10.0, 6.0, "10 x 6 m",   "#FFE6B3"),
    # Cocina pegada al comedor (sector derecho del L/C)
    ("Cocina",                  4.0, 1.5,  6.0, 4.0, "6 x 4 m",    "#FFD1A1"),
    # Despensa pegada a la cocina (acceso desde cocina)
    ("Despensa",                8.5, 0.0,  1.5, 1.5, "1.5 x 1.5",  "#F0C27B"),
    # Bano de visitas (sin ducha) en zona social
    ("Bano visitas",            4.0, 0.0,  1.5, 1.5, "1.5 x 1.5",  "#D6E4F0"),
    # Hall - recibidor con escalera al 2do piso
    ("Hall",                    0.0, 0.0,  3.0, 5.5, "3 x 5.5 m",  "#F5F5DC"),
    # Pasillo de servicio en la zona social (conecta hall, bano, despensa)
    ("Pasillo social",          3.0, 0.0,  1.0, 5.5, "1 x 5.5",    "#EDEDED"),
    # Vestibulo entre cocina y bano visitas (acceso a despensa y bano)
    ("Antecamara servicio",     5.5, 0.0,  3.0, 1.5, "3 x 1.5",    "#EDEDED"),

    # =========================  TRANSICION  =========================
    # Lavadero (entre zona social y zona noche, doble acceso)
    ("Lavadero",               10.0, 0.0,  2.0, 1.5, "2 x 1.5",    "#C7E0C0"),
    # Vestibulo de privacidad (puerta separadora)
    ("Vestibulo privacidad",   10.0, 1.5,  2.0, 4.0, "2 x 4 m",    "#EDEDED"),

    # =========================  ZONA NOCHE  =========================
    # Cuatro dormitorios al frente
    ("Dormitorio 1",           12.0, 0.0,  3.0, 3.5, "3 x 3.5",    "#E8D5F2"),
    ("Dormitorio 2",           15.0, 0.0,  3.0, 3.5, "3 x 3.5",    "#E8D5F2"),
    ("Dormitorio 3",           18.0, 0.0,  3.0, 3.5, "3 x 3.5",    "#E8D5F2"),
    ("Dormitorio 4",           21.0, 0.0,  3.0, 3.5, "3 x 3.5",    "#E8D5F2"),

    # Pasillo central horizontal (sirve los 4 dormitorios y el bano comun)
    ("Pasillo dormitorios",    12.0, 3.5, 12.0, 1.5, "12 x 1.5",   "#EDEDED"),

    # Bano comun (3x3) y placard al frente del pasillo a la suite
    ("Bano comun",             12.0, 5.0,  3.0, 3.0, "3 x 3 m",    "#D6E4F0"),
    ("Placard / linen",        15.0, 5.0,  1.5, 3.0, "1.5 x 3",    "#F0E6D2"),

    # Family / sala intima en zona privada (sirve tambien como pasillo a la suite)
    ("Family / Sala intima",   16.5, 5.0,  7.5, 3.0, "7.5 x 3 m",  "#FFF2CC"),

    # =========================  SUITE PRINCIPAL  =========================
    # Bano privado, vestidor y dormitorio principal en linea (al fondo)
    ("Bano suite",             12.0, 8.0,  3.0, 3.0, "3 x 3 m",    "#D6E4F0"),
    ("Vestidor",               15.0, 8.0,  3.0, 3.0, "3 x 3 m",    "#F0E6D2"),
    ("Antecamara suite",       18.0, 8.0,  2.5, 3.5, "2.5 x 3.5",   "#EDEDED"),
    ("Dormitorio principal",   20.5, 8.0,  3.5, 3.5, "3.5 x 3.5",  "#F2D6E0"),
]

# ---------------------------------------------------------------------------
# CONTORNO EXTERIOR (rectangulo + escalon trasero en la suite)
# El frente y los laterales son rectos. Atras hay un pequeno desfasaje:
# - Lado social (x = 0 a 12):  Y_max = 11.5
# - Lado noche (x = 12 a 24):  Y_max = 11.5  (toda la casa = 11.5 de fondo)
# Mantener todo a 11.5 simplifica la construccion.
# ---------------------------------------------------------------------------
contorno_x = [0, 24, 24,  0,  0]
contorno_y = [0,  0, 11.5, 11.5, 0]

# ---------------------------------------------------------------------------
# ESCALERA: hueco de 1 x 4 m dentro del Hall, sube hacia el norte (Y+)
# ---------------------------------------------------------------------------
escalera_x, escalera_y, escalera_w, escalera_h = 0.5, 0.75, 1.0, 4.0
peldano_count = 12

# ---------------------------------------------------------------------------
# ABERTURAS:  (tipo, x1, y1, x2, y2)
#   tipo: 'puerta_ext'  - puerta exterior
#         'puerta'      - puerta interior
#         'puerta_priv' - puerta entre zona social y zona noche
#         'ventana'     - ventana
#         'ventanal'    - ventanal panoramico
# ---------------------------------------------------------------------------
aberturas = [
    # ---- Puertas exteriores ----
    ("puerta_ext",  1.0, 0.0,  2.0, 0.0),   # entrada principal (Hall)
    ("puerta_ext", 10.5, 0.0, 11.5, 0.0),   # acceso exterior al lavadero
    ("puerta_ext",  4.0,11.5, 6.0, 11.5),   # salida living al jardin trasero

    # ---- Ventanales panoramicos del L/C (vista lateral izq + fondo) ----
    ("ventanal",    0.0, 6.0, 0.0, 11.0),   # lateral izquierdo
    ("ventanal",    0.5,11.5, 3.5,11.5),    # fondo izquierda
    ("ventanal",    6.5,11.5, 9.5,11.5),    # fondo derecha

    # ---- Ventanas frente: dormitorios ----
    ("ventana",   12.5, 0.0, 14.5, 0.0),
    ("ventana",   15.5, 0.0, 17.5, 0.0),
    ("ventana",   18.5, 0.0, 20.5, 0.0),
    ("ventana",   21.5, 0.0, 23.5, 0.0),

    # ---- Ventanas zona noche: laterales y fondo ----
    ("ventana",   24.0, 1.0,24.0, 3.0),     # Dorm 4 lateral derecho
    ("ventana",   24.0, 8.5,24.0,11.0),     # Dorm principal lateral derecho
    ("ventana",   21.0,11.5,23.5,11.5),     # Dorm principal al fondo
    ("ventana",   12.5,11.5,14.5,11.5),     # Bano suite al fondo
    ("ventana",   15.5,11.5,17.5,11.5),     # Vestidor al fondo

    # ---- Cocina: ventana al frente sobre antecamara ----
    ("ventana",    5.5, 1.5, 8.5, 1.5),     # ventana cocina al patio frontal/lateral

    # ---- Puertas interiores ----
    # Hall <-> Pasillo social
    ("puerta",    3.0, 4.5, 3.0, 5.3),
    # Pasillo social <-> Living-Comedor
    ("puerta",    1.0, 5.5, 1.8, 5.5),
    # Pasillo social <-> Bano visitas
    ("puerta",    4.0, 0.5, 4.0, 1.3),
    # Antecamara <-> Cocina (acceso a cocina desde social)
    ("puerta",    7.0, 1.5, 7.8, 1.5),
    # Antecamara <-> Despensa (puerta opcional desde antecamara)
    # En realidad la despensa se abre a la cocina, con puerta horizontal:
    ("puerta",    8.5, 1.5, 9.3, 1.5),
    # Cocina <-> Living-Comedor (paso amplio)
    ("puerta",    5.0, 5.5, 7.0, 5.5),

    # Lavadero <-> antecamara (acceso interior)
    ("puerta",   10.0, 0.4,10.0, 1.2),
    # Lavadero <-> vestibulo privacidad (otra opcion)  (omitida; se usa 1)

    # PUERTA DE PRIVACIDAD: vestibulo privacidad <-> living-comedor
    ("puerta_priv", 10.0, 4.0,10.0, 4.8),
    # Puerta vestibulo privacidad -> pasillo dormitorios
    ("puerta",   12.0, 4.0,12.0, 4.8),

    # Puertas de los 4 dormitorios al pasillo
    ("puerta",   13.0, 3.5,13.8, 3.5),
    ("puerta",   16.0, 3.5,16.8, 3.5),
    ("puerta",   19.0, 3.5,19.8, 3.5),
    ("puerta",   22.0, 3.5,22.8, 3.5),
    # Puerta bano comun
    ("puerta",   13.5, 5.0,14.3, 5.0),
    # Puertas suite
    ("puerta",   18.5, 8.0,19.3, 8.0),      # antecamara <- pasillo a suite
    ("puerta",   20.5, 9.0,20.5, 9.8),      # antecamara <-> dorm principal
    ("puerta",   17.0, 8.0,17.8, 8.0),      # antecamara <-> vestidor
    ("puerta",   14.0, 8.0,14.8, 8.0),      # pasillo a suite <-> bano suite (visto desde lado)
]

# ---------------------------------------------------------------------------
# DIBUJO
# ---------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(20, 10))

# Fondo verde (jardin)
ax.add_patch(Rectangle((-3, -3), 32, 17, facecolor="#E8F5E9",
                       edgecolor='none', zorder=0))

# Contorno exterior
ax.plot(contorno_x, contorno_y, color='black', linewidth=4, zorder=5)

# Ambientes
for nombre, x, y, w, h, medida, color in ambientes:
    ax.add_patch(Rectangle((x, y), w, h, facecolor=color, edgecolor='black',
                           linewidth=1.0, zorder=2))
    cx, cy = x + w / 2, y + h / 2
    txt = nombre + (f"\n({medida})" if medida else "")
    fs = 10 if min(w, h) >= 2.5 else (8 if min(w, h) >= 1.5 else 7)
    ax.text(cx, cy, txt, ha='center', va='center',
            fontsize=fs, weight='bold', zorder=4)

# Escalera
ax.add_patch(Rectangle((escalera_x, escalera_y), escalera_w, escalera_h,
                       facecolor="#BFA77A", edgecolor='black',
                       linewidth=1.0, zorder=3))
for i in range(1, peldano_count):
    py = escalera_y + i * escalera_h / peldano_count
    ax.plot([escalera_x, escalera_x + escalera_w], [py, py],
            color='black', linewidth=0.5, zorder=4)
ax.annotate("",
            xy=(escalera_x + escalera_w / 2, escalera_y + escalera_h - 0.2),
            xytext=(escalera_x + escalera_w / 2, escalera_y + 0.2),
            arrowprops=dict(arrowstyle='-|>', color='black', lw=1.5),
            zorder=5)
ax.text(escalera_x + escalera_w / 2 + 0.05, escalera_y + escalera_h / 2,
        "ESCALERA\n1 x 4 m\n(SUBE)", ha='center', va='center', fontsize=7,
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
ax.text(10.4, 4.4, "Puerta\nde\nprivacidad",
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
ax.plot([12, 12], [0, 11.5], color='red', linewidth=1.2,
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

cota(0, -0.8,  24, -0.8, "24 m")
cota(-0.8, 0, -0.8, 11.5, "11.5 m")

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
ax.set_title("PLANO PLANTA BAJA - Casa Familiar  (~270 m2)\n"
             "Esquema preliminar a escala  -  Medidas en metros",
             fontsize=15, weight='bold', pad=15)

# Ficha lateral
ax.text(25.0, 0.2,
        "RESUMEN POR AMBIENTE\n"
        "----------------------------\n"
        "Living - Comedor: 10.0 x 6.0 m\n"
        "Cocina:                6.0 x 4.0 m\n"
        "Despensa:           1.5 x 1.5 m\n"
        "Bano visitas:       1.5 x 1.5 m\n"
        "Lavadero:            2.0 x 1.5 m\n"
        "Hall + escalera: 3.0 x 5.5 m\n"
        "----------------------------\n"
        "Dorm 1 / 2 / 3 / 4: 3.0 x 3.5\n"
        "Bano comun:        3.0 x 3.0 m\n"
        "Dorm principal:   3.5 x 3.5 m\n"
        "Vestidor:              3.0 x 3.0 m\n"
        "Bano suite:          3.0 x 3.0 m\n"
        "----------------------------\n"
        "NOTAS:\n"
        "* Casa rectangular 24 x 11.5 m.\n"
        "* L/C con vista al lateral izq.\n"
        "  y al fondo (ventanales grandes).\n"
        "* Cocina pegada al sector comedor\n"
        "  del L/C (lado derecho).\n"
        "* Despensa con acceso desde la\n"
        "  cocina; bano visitas en zona\n"
        "  social.\n"
        "* Lavadero entre zonas con doble\n"
        "  acceso: interior y exterior.\n"
        "* Vestibulo con puerta de\n"
        "  privacidad separa zona social\n"
        "  de la zona de dormitorios.\n"
        "* Suite al fondo: bano + vestidor\n"
        "  + dorm principal con antecamara.\n"
        "* Hueco de escalera 1 x 4 m\n"
        "  reservado para el segundo piso.",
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
