#!/usr/bin/env python3
"""Biblioteca dos manuais HTML do Girassom: projecao das figuras 3D, mapas em SVG a partir de cortes do modelo,
desenhos eletricos em SVG e montagem da pagina. Usada por gerar_manuais.py."""
import os, re, math, html, json, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "comum"))
import geometria as G

# ------------------------------------------------------------------ medidas do modelo (iguais a cad/girassom.scad)
H, PAREDE, ZT, ZP, AP = 74.0, 3.0, 71.0, 57.0, 22.0   # v0.4.4: caixa 12 mm mais alta (so a base cresceu)
BAT_C = (0.0, 39.0); BAT = (80.0, 42.0, 22.0); BMS_L = 22.0; BMS_Y = 50.0
BAT_X0, BAT_X1, BAT_Y0, BAT_Y1 = -40.0, 40.0, 18.0, 60.0
BMS_X0 = BAT_X0 - 2.4 - BMS_L
BMS_Y0 = BAT_Y1 - BMS_Y
FUS = (48.0, 11.5); FUS_C = (-40.0, -4.0)
Z_BAT = 25.0
BAT_TORRES = [(45.5, 24.0), (45.5, 54.0), (BMS_X0 - 5.5, BMS_Y0 + 6), (BMS_X0 - 5.5, 54.0)]
STEP_C = (-66.0, -43.0); STEP = (43.5, 21.5, 14.0)
STEP_TORRES = [(-66.0, -43.0 + 21.5 / 2 + 5.5), (-66.0, -43.0 - 21.5 / 2 - 5.5)]
CARREG = (38.0, 18.0); CARREG_Y = -34.0; CARREG_X1 = 97.0; CARREG_X0 = CARREG_X1 - CARREG[0]
USB_TORRES = [(CARREG_X1 - 13, CARREG_Y + CARREG[1] / 2 + 6), (CARREG_X1 - 13, CARREG_Y - CARREG[1] / 2 - 6)]
CHAVE_C = (40.0, -46.0)
GUIAS_FIO = [(-20, -30), (10, -30), (60, -8), (-80, -5)]
COLUNAS = [(c[0], c[1]) for c in G.COLUNAS]
TORRES = G.TORRES; BOTOES = G.BOTOES; BUZZER = G.BUZZER

# ------------------------------------------------------------------ projecao (igual a camera do OpenSCAD, ortografica)
def projeta(p, cam):
    tx, ty, tz, rx, ry, rz, d, W, Hh = cam
    x, y, z = p[0] - tx, p[1] - ty, p[2] - tz
    a = math.radians(-rz); x, y = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
    a = math.radians(-ry); x, z = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)
    a = math.radians(90 - rx); y, z = y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)
    hh = d * math.tan(math.radians(22.5 / 2))
    return W / 2 + x / hh * Hh / 2, Hh / 2 - z / hh * Hh / 2

# pontos do modelo -> pontos do mundo em cada tipo de cena
def tv(x, y, z): return (x, -y, H - z + AP)            # tampa virada sobre os apoios
def tv0(x, y, z): return (x, -y, H - z)                # tampa virada sobre a mesa
def bv(x, y, z): return (x, -y, -z)                    # base de cabeca para baixo
def cb(x, y, z): return (-x, y, -(z - ZP))             # chassi virado como uma pagina

def esc(s): return html.escape(str(s), quote=True)

# ------------------------------------------------------------------ figuras
def bolinha(x, y, n, r=22, cor="#111827"):
    fs = r * (1.05 if len(str(n)) < 2 else 0.85)
    return (f'<g><circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{cor}" stroke="#fff" stroke-width="{r * 0.18:.1f}"/>'
            f'<text x="{x:.1f}" y="{y + fs * 0.36:.1f}" font-size="{fs:.1f}" text-anchor="middle" fill="#fff" font-weight="700" font-family="Inter,Arial,sans-serif">{esc(n)}</text></g>')

def fig_render(nome, cam, marcas=(), alt="", legenda=None, classe=""):
    """figura 3D com numeros por cima. marcas: (numero, ponto_do_mundo[, cor])"""
    W, Hh = cam[7], cam[8]
    sv = "".join(bolinha(*(m[1] if len(m[1]) == 2 else projeta(m[1], cam)), m[0], 30, m[2] if len(m) > 2 else "#111827") for m in marcas)
    cap = f'<figcaption>{legenda}</figcaption>' if legenda else ""
    return (f'<figure class="fig {classe}"><div class="quadro" style="aspect-ratio:{W}/{Hh}"><img src="img/{nome}.jpg" alt="{esc(alt)}" loading="lazy">'
            f'<svg viewBox="0 0 {W} {Hh}" aria-hidden="true">{sv}</svg></div>{cap}</figure>')

def fig_img(arquivo, alt="", legenda=None, classe=""):
    cap = f'<figcaption>{legenda}</figcaption>' if legenda else ""
    return f'<figure class="fig {classe}"><div class="quadro"><img src="img/{arquivo}" alt="{esc(alt)}" loading="lazy"></div>{cap}</figure>'

def fig_svg(svg, legenda=None, classe=""):
    cap = f'<figcaption>{legenda}</figcaption>' if legenda else ""
    return f'<figure class="fig {classe}"><div class="quadro desenho">{svg}</div>{cap}</figure>'

# ------------------------------------------------------------------ mapas a partir de cortes do modelo (SVG do OpenSCAD)
SEC = os.environ.get("GIRASSOM_SEC", os.path.join(AQUI, "cortes"))
def caminho(nome):
    s = open(os.path.join(SEC, nome + ".svg")).read()
    return " ".join(re.findall(r'<path d="([^"]+)"', s, re.S)[0].split())

def mapa(camadas, espelho="", extra="", vb=(-108, -84, 216, 168), fundo="#fff"):
    """camadas: [(arquivo, cor)] da mais baixa para a mais alta. espelho: '' | 'y' | 'x'"""
    t = {"": "", "y": ' transform="scale(1,-1)"', "x": ' transform="scale(-1,1)"'}[espelho]
    g = "".join(f'<path d="{caminho(a)}" fill="{c}" fill-rule="evenodd" stroke="#1f2937" stroke-width="0.25"/>' for a, c in camadas)
    return (f'<svg viewBox="{vb[0]} {vb[1]} {vb[2]} {vb[3]}" xmlns="http://www.w3.org/2000/svg" font-family="Inter,Arial,sans-serif">'
            f'<rect x="{vb[0]}" y="{vb[1]}" width="{vb[2]}" height="{vb[3]}" fill="{fundo}"/><g{t}>{g}</g>{extra}</svg>')

def mb(x, y, n, cor="#111827", r=4.6): return bolinha(x, y, n, r, cor)     # bolinha em mm (mapas)
def ponto(x, y, cor, r=2.2): return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{cor}" stroke="#fff" stroke-width="0.5"/>'
def rot(x, y, s, tam=3.6, cor="#111827", anc="middle", peso=600):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{tam}" text-anchor="{anc}" fill="{cor}" font-weight="{peso}">{esc(s)}</text>'
def fio(pts, cor, lw=1.4, tracejado=False):
    d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return f'<path d="{d}" fill="none" stroke="{cor}" stroke-width="{lw}" stroke-linecap="round" stroke-linejoin="round"{" stroke-dasharray=\"3 2\"" if tracejado else ""}/>'
def caixa(x, y, w, h, s, fundo, cor="#fff", tam=3.6, sub=None, raio=2):
    t = rot(x + w / 2, y + h / 2 + (tam * 0.35 if not sub else -0.3), s, tam, cor, peso=700)
    if sub: t += rot(x + w / 2, y + h / 2 + tam * 1.0, sub, tam * 0.72, cor, peso=500)
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{raio}" fill="{fundo}" stroke="#1f2937" stroke-width="0.3"/>{t}'

BASE_CAM = [("base_a", "#EEF4FB"), ("base_b", "#C9DDF2"), ("base_c", "#A6C6E8"), ("base_d", "#7FA9D8"), ("base_e", "#5C8AC2")]
TAMPA_CAM = [("tampa_f", "#FCE8EE"), ("tampa_a", "#F3B6C6"), ("tampa_c", "#E389A3"), ("tampa_e", "#C95F80")]
CHASSI_CAM = [("chassi_a", "#D9F0EA"), ("chassi_b", "#A9D6CB")]

# ------------------------------------------------------------------ ESP32 DevKit 30 pinos
FILA_EN = ["EN", "VP", "VN", "D34", "D35", "D32", "D33", "D25", "D26", "D27", "D14", "D12", "D13", "GND", "VIN"]
FILA_23 = ["D23", "D22", "TX0", "RX0", "D21", "D19", "D18", "D5", "TX2", "RX2", "D4", "D2", "D15", "GND", "3V3"]
def pinos_fios():
    """versao B: DevKit com os componentes virados para o chassi. Coordenadas do modelo (vista de cima do brinquedo)."""
    p = {}
    for i, n in enumerate(FILA_EN): p[n if n != "GND" else "GND1"] = (-17.78 + 2.54 * i, -12.7)
    for i, n in enumerate(FILA_23): p[n if n != "GND" else "GND2"] = (-17.78 + 2.54 * i, 12.7)
    return p
PIN = pinos_fios()
