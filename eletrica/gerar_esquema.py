#!/usr/bin/env python3
"""Desenha o esquema eletrico do Girassom (SVG + PDF + PNG).  Uso: python3 eletrica/gerar_esquema.py  (matplotlib)"""
import os, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Circle, FancyBboxPatch
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "comum"))
import geometria as G

fig, ax = plt.subplots(figsize=(16.5, 11.7)); ax.set_xlim(0, 330); ax.set_ylim(0, 234); ax.axis("off"); ax.set_aspect("equal")
K = "#111827"; VM = "#DC2626"; AZ = "#2563EB"; VD = "#15803D"; LJ = "#EA580C"; CZ = "#6B7280"

def fio(pts, c=K, lw=1.1): ax.plot([p[0] for p in pts], [p[1] for p in pts], color=c, lw=lw, solid_capstyle="round")
def txt(x, y, s, t=7, c=K, ha="center", va="center", b=False, rot=0): ax.text(x, y, s, fontsize=t, color=c, ha=ha, va=va, fontweight="bold" if b else "normal", rotation=rot)
def no(x, y, c=K): ax.add_patch(Circle((x, y), 0.7, color=c))
def res(x, y, nome, val, horiz=True):      # resistor centrado em (x,y), 12 de comprimento
    if horiz: ax.add_patch(Rectangle((x - 5, y - 1.6), 10, 3.2, fc="white", ec=K, lw=1.1)); fio([(x - 7, y), (x - 5, y)]); fio([(x + 5, y), (x + 7, y)]); txt(x, y + 3.6, f"{nome} {val}", 6)
    else: ax.add_patch(Rectangle((x - 1.6, y - 5), 3.2, 10, fc="white", ec=K, lw=1.1)); fio([(x, y - 7), (x, y - 5)]); fio([(x, y + 5), (x, y + 7)]); txt(x + 2.6, y, f"{nome}\n{val}", 6, ha="left")
def led(x, y, nome, cor="#F59E0B"):         # anodo a esquerda
    ax.add_patch(Polygon([(x - 2.5, y + 2.6), (x - 2.5, y - 2.6), (x + 2.5, y)], fc=cor, ec=K, lw=1)); fio([(x + 2.5, y + 2.6), (x + 2.5, y - 2.6)]); fio([(x - 6, y), (x - 2.5, y)]); fio([(x + 2.5, y), (x + 6, y)])
    txt(x, y + 4.6, nome, 6)
def gnd(x, y): fio([(x, y), (x, y - 2)]); fio([(x - 2.5, y - 2), (x + 2.5, y - 2)], lw=1.4); fio([(x - 1.5, y - 3), (x + 1.5, y - 3)]); fio([(x - 0.6, y - 4), (x + 0.6, y - 4)])
def rotulo(x, y, s, c=AZ, ha="left"):       # etiqueta de net
    w = 2.0 * len(s) + 3; x0 = x if ha == "left" else x - w
    ax.add_patch(FancyBboxPatch((x0, y - 2), w, 4, boxstyle="round,pad=0.1,rounding_size=1", fc="#EFF6FF", ec=c, lw=0.9)); txt(x0 + w / 2, y, s, 6.2, c, b=True)
def chave(x, y):                            # contato NA de (x-6) a (x+6)
    fio([(x - 6, y), (x - 3, y)]); fio([(x + 3, y), (x + 6, y)]); fio([(x - 3, y), (x + 2.6, y + 2.6)]); no(x - 3, y); no(x + 3, y)
def bloco(x, y, w, h, titulo, sub=None, fc="#F3F4F6"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2,rounding_size=2", fc=fc, ec=K, lw=1.2)); txt(x + w / 2, y + h / 2 + (2 if sub else 0), titulo, 8, b=True)
    if sub: txt(x + w / 2, y + h / 2 - 3, sub, 6, CZ)
def quadro(x, y, w, h, titulo):
    ax.add_patch(Rectangle((x, y), w, h, fc="none", ec="#9CA3AF", lw=0.8, ls="--")); txt(x + 2, y + h - 3.5, titulo, 8.5, "#374151", ha="left", b=True)

txt(8, 228, f"GIRASSOM — esquema elétrico v{G.VERSAO}", 15, ha="left", b=True)
txt(8, 221, f"{G.DATA} · vale para a versão PCB e para a versão com fios · mesmos pinos do firmware", 8, CZ, ha="left")

# ---------------- U1 no centro
ux, uy, uw, uh = 140, 62, 50, 128
ax.add_patch(Rectangle((ux, uy), uw, uh, fc="#1E3A8A", ec=K, lw=1.4)); txt(ux + uw / 2, uy + uh + 4, "U1  ESP32 DevKit 30 pinos", 9, b=True)
txt(ux + uw / 2, uy + uh - 6, "antena", 6.5, "white"); txt(ux + uw / 2, uy + 4, "USB", 6.5, "white")
ESQ = ["EN", "VP", "VN", "D34", "D35", "D32", "D33", "D25", "D26", "D27", "D14", "D12", "D13", "GND", "VIN"]
DIR = ["D23", "D22", "TX0", "RX0", "D21", "D19", "D18", "D5", "TX2", "RX2", "D4", "D2", "D15", "GND", "3V3"]
NE = {"VP": "VSENSE", "D34": "ENC_A", "D35": "ENC_B", "D32": "BTN1", "D33": "BTN2", "D25": "BUZ", "D26": "LB1", "D27": "BTN3", "D14": "BTN4", "D13": "ENC_SW", "GND": "GND", "VIN": "+5V"}
ND = {"D23": "LA1", "D22": "LA2", "D21": "LA3", "D19": "LA4", "D18": "LA5", "D5": "LA6", "TX2": "LA7", "RX2": "LA8", "D4": "LB2", "D2": "LB3", "D15": "LB4", "GND": "GND", "3V3": "+3V3"}
for i in range(15):
    y = uy + uh - 14 - i * 7.6
    for lado, nomes, mapa in ((0, ESQ, NE), (1, DIR, ND)):
        n = nomes[i]; x = ux if lado == 0 else ux + uw
        txt(x + (2 if lado == 0 else -2), y, n, 6.5, "white", ha="left" if lado == 0 else "right")
        if n in mapa:
            c = VM if mapa[n] in ("+5V", "+3V3") else K if mapa[n] == "GND" else AZ
            if lado == 0: fio([(x - 8, y), (x, y)], c); rotulo(x - 8, y, mapa[n], c, ha="right")
            else: fio([(x, y), (x + 8, y)], c); rotulo(x + 8, y, mapa[n], c)
        else: txt(x + (-3 if lado == 0 else 3), y, "×", 7, CZ)

# ---------------- botoes
quadro(4, 150, 108, 62, "4 BOTÕES  (chave táctil 12×12, pulldown interno do ESP32)")
for i in range(4):
    y = 198 - i * 11
    rotulo(10, y, "+3V3", VM); fio([(22.5, y), (38, y)], VM); chave(44, y); txt(44, y + 5, f"SW{i+1}", 6); fio([(50, y), (66, y)]); rotulo(66, y, f"BTN{i+1}")
    txt(100, y, ["vermelho", "amarelo", "verde", "azul"][i], 6, CZ, ha="right")
# ---------------- LEDs dos botoes
quadro(4, 86, 108, 60, "LEDs DOS BOTÕES  (5 mm)")
cores = ["#EF4444", "#FACC15", "#22C55E", "#3B82F6"]
for i in range(4):
    y = 132 - i * 11
    rotulo(10, y, f"LB{i+1}"); fio([(20, y), (32, y)]); led(38, y, f"LB{i+1} LC{i+1}", cores[i]); res(55, y, f"R{i+1} R{19+i}", "150Ω" if i < 3 else "47Ω"); fio([(62, y), (72, y)]); gnd(72, y)
txt(108, 90, "cada linha vale ×2: dois LEDs em paralelo, cada um com o seu resistor · azul/branco/verde puro: 47 Ω · demais: 150 Ω", 4.6, CZ, ha="right")
# ---------------- encoder
quadro(4, 8, 108, 74, "GIRATÓRIO  (encoder EC11 com botão)")
ax.add_patch(Rectangle((50, 24), 22, 38, fc="#E5E7EB", ec=K, lw=1.2)); txt(61, 43, "ENC1", 8, b=True)
for (y, n) in ((56, "A"), (43, "C"), (30, "B")): txt(52, y, n, 6.5, ha="left"); fio([(40, y), (50, y)])
for (y, n) in ((52, "S2"), (34, "S1")): txt(70, y, n, 6.5, ha="right"); fio([(72, y), (82, y)])
rotulo(40, 56, "ENC_A", ha="right"); rotulo(40, 30, "ENC_B", ha="right"); fio([(40, 43), (36, 43)]); gnd(36, 43)
rotulo(82, 52, "ENC_SW"); rotulo(82, 34, "+3V3", VM)
res(18, 70, "R13", "10k"); res(18, 16, "R14", "10k")
fio([(25, 70), (30, 70), (30, 60)]); fio([(25, 16), (30, 16), (30, 26)]); txt(31, 63, "ENC_A", 5.5, AZ, ha="left"); txt(31, 23, "ENC_B", 5.5, AZ, ha="left")
fio([(11, 70), (8, 70), (8, 16), (11, 16)], VM); txt(9.5, 43, "+3V3", 6, VM, rot=90, ha="left")
# ---------------- anel
quadro(218, 118, 108, 94, "ANEL DE 8 LUZES  (LED 3 mm)")
for k in range(8):
    y = 200 - k * 9.6
    rotulo(224, y, f"LA{k+1}"); fio([(234, y), (246, y)]); led(252, y, f"LA{k+1}", "#FDE68A"); res(269, y, f"R{5+k}", "220Ω"); fio([(276, y), (286, y), (286, 200 - 7 * 9.6)])
gnd(286, 200 - 7 * 9.6)
txt(322, 160, "luz 1 em cima à direita,\nsentido horário", 6, CZ, ha="right")
# ---------------- buzzer
quadro(218, 58, 108, 56, "BUZZER  (passivo 12 mm)")
rotulo(224, 72, "BUZ"); fio([(231, 72), (236, 72)]); res(243, 72, "R17", "1k"); fio([(250, 72), (258, 72)])
ax.add_patch(Circle((262, 72), 5, fc="white", ec=K, lw=1.1)); fio([(258, 76), (258, 68)], lw=1.6); fio([(258, 73.5), (263, 77)]); fio([(258, 70.5), (263, 67)]); txt(269, 72, "Q1\nNPN", 6, ha="left")
fio([(263, 67), (263, 64)]); gnd(263, 64); fio([(263, 77), (263, 84)])
ax.add_patch(Circle((263, 90), 5.5, fc="#111827", ec=K)); txt(263, 90, "BZ1", 6, "white", b=True); txt(256, 95, "+", 8, VM)
fio([(263, 95.5), (263, 102)]); res(280, 102, "R18", "100Ω"); fio([(263, 102), (273, 102)]); fio([(287, 102), (296, 102)], VM); rotulo(296, 102, "+5V", VM)
# diodo em paralelo com o buzzer
fio([(263, 84), (246, 84), (246, 87)]); fio([(263, 102), (246, 102), (246, 93)]); ax.add_patch(Polygon([(243.4, 87), (248.6, 87), (246, 92)], fc="white", ec=K)); fio([(243.4, 92.4), (248.6, 92.4)]); txt(241.5, 90, "D1\n1N4148", 5.5, ha="right")
# ---------------- bateria (medicao) e alimentacao
quadro(218, 8, 108, 46, "MEDIÇÃO DA BATERIA")
rotulo(222, 40, "VBAT", LJ); fio([(232, 40), (238, 40)], LJ); res(245, 40, "R15", "100k"); fio([(252, 40), (262, 40)]); no(262, 40); rotulo(284, 40, "VSENSE"); fio([(262, 40), (284, 40)])
res(262, 30, "R16", "22k", horiz=False); gnd(262, 23); fio([(274, 40), (274, 36)]); no(274, 40); fio([(271.5, 36), (276.5, 36)], lw=1.5); fio([(271.5, 34.5), (276.5, 34.5)], lw=1.5); fio([(274, 34.5), (274, 28)]); gnd(274, 28); txt(278, 33, "C1\n100n", 5.5, ha="left")
txt(322, 14, "8,4 V na bateria → 1,51 V no pino", 6, CZ, ha="right")

quadro(118, 8, 94, 46, "ENERGIA  (na base)")
bloco(122, 30, 20, 14, "BATERIA", "2S 7,4 V", "#DBEAFE"); bloco(146, 30, 14, 14, "BMS", "2S", "#DCFCE7"); bloco(164, 33, 12, 8, "PTC", None, "#FEF3C7"); bloco(180, 33, 12, 8, "CHAVE", None, "#E5E7EB")
bloco(190, 12, 20, 12, "STEP-DOWN", "5,0 V", "#DBEAFE"); bloco(126, 12, 30, 12, "CARREGADOR", "USB-C 2S 8,4 V", "#FEE2E2")
fio([(142, 37), (146, 37)], VM); fio([(160, 37), (164, 37)], VM); fio([(176, 37), (180, 37)], VM); fio([(192, 37), (200, 37), (200, 24)], VM)
fio([(153, 30), (153, 24)], VM, 0.9); txt(159, 27, "P+ / P−", 5.5, CZ)
fio([(196, 37), (196, 46), (207, 46)], LJ, 0.9); txt(204, 48.5, "VBAT", 6, LJ, b=True); txt(204, 16, "→ +5V\n→ GND", 5.8, VM, ha="left") if False else None
txt(175, 18, "saída: +5V, GND\ne VBAT → J1", 6, CZ)
ax.add_patch(Rectangle((2, 2), 326, 230, fc="none", ec=K, lw=1))
for ext in ("svg", "pdf"): fig.savefig(os.path.join(AQUI, f"esquema_v{G.VERSAO}.{ext}"), bbox_inches="tight")
fig.savefig(os.path.join(AQUI, "..", "imagens", "esquema.png"), dpi=130, bbox_inches="tight")
print("ok esquema")
