#!/usr/bin/env python3
"""Figuras da placa com os componentes de cada passo destacados (a partir de pcb/componentes.json).
Uso: python3 docs/manual/figuras_pcb.py"""
import json, os, math, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "comum"))
import geometria as G
COMP = json.load(open(os.path.join(AQUI, "..", "..", "pcb", "componentes.json")))
IMG = os.path.join(AQUI, "..", "..", "imagens", "manual")
DEST = "#FF6B00"

def centro(ref):
    p = COMP[ref]["pads"]; return sum(a[1] for a in p) / len(p), sum(a[2] for a in p) / len(p)

def corpo(ax, ref, cor, esp=1):
    p = COMP[ref]["pads"]; cx, cy = centro(ref); k = ref.rstrip("0123456789")
    z = 5
    if k in ("R", "D"):
        (x1, y1), (x2, y2) = (p[0][1], p[0][2]), (p[1][1], p[1][2])
        ax.plot([x1, x2], [y1, y2], color=cor, lw=7, solid_capstyle="round", zorder=z)
    elif k == "C" and ref == "C2": ax.add_patch(Circle((cx, cy), 3.3, fc=cor, ec="#111", lw=0.8, zorder=z))
    elif k == "C": ax.plot([p[0][1], p[1][1]], [p[0][2], p[1][2]], color=cor, lw=6, solid_capstyle="round", zorder=z)
    elif k == "Q": ax.add_patch(Circle((cx, cy), 2.8, fc=cor, ec="#111", lw=0.8, zorder=z))
    elif k == "SW": bx, by = G.BOTOES[int(ref[2:]) - 1]; ax.add_patch(Rectangle((bx - 6, by - 6), 12, 12, fc=cor, ec="#111", lw=0.8, zorder=z)); ax.add_patch(Circle((bx, by), 3.5, fc="#FFF", ec="#111", lw=0.6, zorder=z + 1))
    elif k in ("LB", "LC"): ax.add_patch(Circle((cx, cy), 2.9, fc=cor, ec="#111", lw=0.8, zorder=z))
    elif k == "LA": ax.add_patch(Circle((cx, cy), 1.9, fc=cor, ec="#111", lw=0.8, zorder=z))
    elif k == "ENC": ax.add_patch(Rectangle((-6.2, -6.6), 12.4, 13.2, fc=cor, ec="#111", lw=0.8, zorder=z)); ax.add_patch(Circle((0, 0), 3, fc="#FFF", ec="#111", lw=0.6, zorder=z + 1))
    elif k == "BZ": ax.add_patch(Circle((cx, cy), 6, fc=cor, ec="#111", lw=0.8, zorder=z))
    elif k == "U": ax.add_patch(Rectangle((-26, -14.2), 52, 28.4, fc=cor, ec="#111", lw=0.8, alpha=0.85, zorder=z))
    elif k == "J": ax.add_patch(Rectangle((cx - 5, cy - 3), 10, 6, fc=cor, ec="#111", lw=0.8, zorder=z))

def figura(nome, destaque, rotulos, baixo=False, extra=None):
    fig, ax = plt.subplots(figsize=(11, 8)); ax.set_aspect("equal"); ax.axis("off")
    W, H = G.PLACA
    ax.add_patch(FancyBboxPatch((-W / 2 + 8, -H / 2 + 8), W - 16, H - 16, boxstyle="round,pad=8", fc="#1E7F3C" if not baixo else "#17693A", ec="#0B3D1E", lw=1.5))
    for t in G.TORRES: ax.add_patch(Circle(t, 1.6, fc="white", ec="#0B3D1E", lw=0.8))
    ax.add_patch(Circle((0, 0), 40, fc="none", ec="#7FD49A", lw=1, ls="--")); ax.add_patch(Circle((0, 0), 25, fc="none", ec="#7FD49A", lw=1, ls="--"))
    for ref, c in COMP.items():
        for (n, x, y, forma, sx, sy, net) in c["pads"]:
            ax.add_patch(Circle((x, y), min(sx, sy) / 2, fc="#E8C547", ec="none", zorder=2))
        if ref not in destaque and not baixo: corpo(ax, ref, "#3F9E5C") if ref[0] in "RDCQ" else None
    for ref in destaque:
        corpo(ax, ref, DEST)
    for (ref, s, dx, dy) in rotulos:
        cx, cy = centro(ref) if ref in COMP else (0, 0)
        ax.annotate(s, xy=(cx, cy), xytext=(cx + dx, cy + dy), fontsize=11, fontweight="bold", color="#111", ha="center", va="center", zorder=9,
                    bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=DEST, lw=1.2), arrowprops=dict(arrowstyle="-", color="white", lw=1.4))
    if extra: extra(ax)
    ax.set_xlim(-W / 2 - 3, W / 2 + 3); ax.set_ylim(-H / 2 - 3, H / 2 + 3)
    if baixo: ax.invert_xaxis(); ax.text(0, H / 2 - 5, "PLACA VISTA POR BAIXO", color="white", ha="center", fontsize=13, fontweight="bold", zorder=9)
    fig.savefig(os.path.join(IMG, nome), dpi=120, bbox_inches="tight", facecolor="white"); plt.close(fig)

RTODOS = [f"R{i}" for i in range(1, 23)]
figura("pcb_1_resistores.png", RTODOS,
       [("R1", "R1 150", -9, 0), ("R19", "R19 150", 10, 0), ("R2", "R2 150", -9, 0), ("R20", "R20 150", 10, 0), ("R3", "R3 150", -9, 0), ("R21", "R21 150", 10, 0),
        ("R4", "R4 47", -9, 0), ("R22", "R22 47", 10, 0), ("R6", "R5–R8  220", 4, 12), ("R11", "R9–R12  220", -4, 12),
        ("R13", "R13 R14\n10k", 0, -12), ("R15", "R15 100k\nR16 22k", 2, -13), ("R17", "R17 1k", -2, 5), ("R18", "R18 100", 16, -1)])
figura("pcb_2_diversos.png", ["D1", "Q1", "C1", "C2"], [("D1", "D1 1N4148\nfaixa →", 20, 0), ("Q1", "Q1 transistor", -4, -7), ("C1", "C1 100 nF", 0, -12), ("C2", "C2 100 µF\nperna longa no +", 24, 3)])
figura("pcb_3_chaves.png", ["SW1", "SW2", "SW3", "SW4"], [(f"SW{i}", f"SW{i}", 0, -11 if i < 3 else 11) for i in range(1, 5)])
figura("pcb_4_leds_botoes.png", [f"L{c}{i}" for c in "BC" for i in range(1, 5)], [("LB1", "2 vermelhos", 18, 5), ("LB2", "2 amarelos", -18, 5), ("LB3", "2 verdes", 18, 5), ("LB4", "2 azuis", -18, 5)])
figura("pcb_5_leds_anel.png", [f"LA{i}" for i in range(1, 9)], [(f"LA{i}", str(i), 9 * math.cos(math.radians(G.ANG_ANEL[i - 1])), 9 * math.sin(math.radians(G.ANG_ANEL[i - 1]))) for i in range(1, 9)])
figura("pcb_6_encoder_buzzer.png", ["ENC1", "BZ1"], [("ENC1", "encoder", 0, -13), ("BZ1", "buzzer  (+ à esquerda)", 34, 0)])
figura("pcb_7_esp32.png", ["U1", "J1"], [("U1", "ESP32 em 2 barras fêmea\nantena para este lado →", 0, 26), ("J1", "J1  JST-XH 3 pinos", -32, 0)], baixo=True)
print("ok figuras pcb")
