#!/usr/bin/env python3
"""Figuras em corte (2D, coloridas e com legendas) feitas a partir das pecas ja na posicao de montagem.
Uso: python3 docs/manual/figuras_corte.py   (precisa das pecas exportadas por verificacao/conferir.py em /tmp/pos)"""
import os, math, sys
import numpy as np, trimesh
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch
from matplotlib.path import Path
AQUI = os.path.dirname(os.path.abspath(__file__))
CACHE = os.environ.get("GIRASSOM_CACHE", "/tmp/pos")
IMG = os.path.join(AQUI, "..", "..", "imagens", "manual")
COR = {"tampa": "#F4A7B9", "base": "#7FB7E6", "botao1": "#F6C445", "miolo1": "#F3EFD9", "disco1": "#CFEFFF", "giratorio": "#FFD23F", "acrilico": "#DFF3FF", "anel_luz": "#4A4A4A",
       "placa": "#1E7F3C", "chassi": "#7CC4B6", "comp_tampa_pcb": "#C0392B", "comp_tampa_fios": "#C0392B", "suporte_esp32": "#6B7280",
       "tampa_bateria": "#6B7280", "comp_base": "#2E86C1"}

DZ = 12.0   # v0.4.4: a base cresceu 12 mm e a tampa subiu junto; as figuras da tampa usam as cotas da caixa antiga (62 mm)
def corte(ax, nome, origem, direcao, ap=0, dz=None):
    """corta a peca por um plano vertical que passa em 'origem' e contem 'direcao' (XY); desenha (s, z)"""
    m = trimesh.load(os.path.join(CACHE, f"a{ap}", nome + ".stl"))
    if dz is None: dz = 0.0 if nome in ("base", "tampa_bateria", "comp_base") else DZ
    if dz: m.apply_translation([0, 0, -dz])
    d = np.array([direcao[0], direcao[1], 0.0]); d /= np.linalg.norm(d); n = np.array([-d[1], d[0], 0.0])
    sec = m.section(plane_origin=[origem[0], origem[1], 0], plane_normal=n)
    if sec is None: return
    verts, codes = [], []
    for ent in sec.entities:
        pts = sec.vertices[ent.points]
        s = (pts - np.array([origem[0], origem[1], 0])) @ d; z = pts[:, 2]
        for i, (a, b) in enumerate(zip(s, z)): verts.append((a, b)); codes.append(Path.MOVETO if i == 0 else Path.LINETO)
        codes[-1] = Path.CLOSEPOLY
    ax.add_patch(PathPatch(Path(verts, codes), fc=COR[nome], ec="#222222", lw=0.6, fill=True))   # regra par-impar: furos ficam vazados

def legenda(ax, texto, xy, xytext, ha="left"):
    ax.annotate(texto, xy=xy, xytext=xytext, fontsize=10.5, ha=ha, va="center", fontweight="bold", color="#111827",
                arrowprops=dict(arrowstyle="-|>", color="#DC2626", lw=1.6, shrinkA=2, shrinkB=1), bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#DC2626", lw=1))
def cota(ax, x, z0, z1, texto, lado=1):
    ax.annotate("", xy=(x, z0), xytext=(x, z1), arrowprops=dict(arrowstyle="<->", color="#2563EB", lw=1.3))
    ax.text(x + 0.8 * lado, (z0 + z1) / 2, texto, fontsize=9, color="#2563EB", ha="left" if lado > 0 else "right", va="center", fontweight="bold")

def fig_botao(pcb):
    fig, ax = plt.subplots(figsize=(11, 7.6)); ax.set_aspect("equal"); ax.axis("off")
    o, d = (68, 42), (0, 1)                        # plano X=68: passa pela chave e pelo LED do botao 2
    lista = ["tampa", "botao1", "miolo1", "disco1", "placa" if pcb else "chassi", "comp_tampa_pcb" if pcb else "comp_tampa_fios"]
    for n in lista: corte(ax, n, o, d)
    ax.set_xlim(-46, 46); ax.set_ylim(34, 73)
    legenda(ax, "disco de acrílico:\na luz sai por aqui", (-6, 63.2), (-44, 71))
    legenda(ax, "miolo: apoia o disco\ne aperta a chave", (-17.4, 57.5), (-44, 62.5))
    legenda(ax, "aro impresso\n(qualquer cor)", (20.6, 65), (31, 71))
    legenda(ax, "chave táctil 12×12", (3.5, 46.5), (8, 40.3))
    legenda(ax, "2 LEDs de 5 mm,\num de cada lado", (9.5, 51) if pcb else (9.5, 49), (31, 47.5))
    ax.annotate("", xy=(-9.5, 51 if pcb else 49), xytext=(31, 47.5), arrowprops=dict(arrowstyle="-|>", color="#DC2626", lw=1.2, shrinkA=40, shrinkB=1))
    legenda(ax, "guia: o botão não gira\nnem entorta", (-24.2, 54), (-44, 54))
    legenda(ax, "ombro em cone:\nnão sai pelo furo", (21.6, 59.2), (31, 62.5))
    legenda(ax, "PCB" if pcb else "chassi impresso", (-36, 44.2 if pcb else 43.5), (-44, 40.3))
    cota(ax, 44.5, 45, 59, "14 mm", -1)
    cota(ax, -2.2, 45, 52.3, "7,3", -1)
    ax.text(0, 35.5, "Corte de um botão — versão " + ("A (PCB)" if pcb else "B (fios)") + ". Curso da chave: 0,5 mm. Folga do botão no furo: 0,4 mm.", ha="center", fontsize=10, color="#374151")
    fig.savefig(os.path.join(IMG, f"corte_botao_{'pcb' if pcb else 'fios'}.png"), dpi=140, bbox_inches="tight", facecolor="white"); plt.close(fig)

def fig_giratorio():
    fig, ax = plt.subplots(figsize=(11, 7.6)); ax.set_aspect("equal"); ax.axis("off")
    a = math.radians(22.5); o, d = (0, 0), (math.cos(a), math.sin(a))     # plano que passa pelas luzes 2 e 6
    for n in ["tampa", "giratorio", "acrilico", "anel_luz", "placa", "comp_tampa_pcb"]: corte(ax, n, o, d)
    ax.set_xlim(-56, 56); ax.set_ylim(22, 82)
    legenda(ax, "giratório", (-10, 70), (-54, 78))
    legenda(ax, "aba: não sai pelo furo", (20.5, 57.4), (24, 78))
    legenda(ax, "eixo em D do encoder", (0, 61), (-54, 72))
    legenda(ax, "janela da tampa", (32.5, 60.5), (30, 71))
    legenda(ax, "anel de acrílico leitoso", (-34, 57.5), (-54, 64.5))
    legenda(ax, "anel de luz: separa\ncada LED", (-39, 50), (-54, 55))
    legenda(ax, "LED 3 mm", (32.5, 48), (38, 53))
    legenda(ax, "batente do giratório", (21, 55.2), (30, 64.5))
    legenda(ax, "encoder EC11", (-5, 48), (-54, 41))
    legenda(ax, "ESP32 por baixo,\nem barras fêmea", (10, 31), (30, 36))
    legenda(ax, "PCB", (45, 44.2), (38, 42.5))
    ax.text(0, 23.5, "Corte pelo centro — versão A (PCB). O giratório pode ser puxado 0,6 mm e apertado 0,7 mm até encostar; a ponta do eixo encosta no fundo do furo.", ha="center", fontsize=10, color="#374151")
    fig.savefig(os.path.join(IMG, "corte_giratorio.png"), dpi=140, bbox_inches="tight", facecolor="white"); plt.close(fig)

def fig_caixa():
    fig, ax = plt.subplots(figsize=(12, 5.6)); ax.set_aspect("equal"); ax.axis("off")
    for n in ["base", "tampa", "botao1", "miolo1", "disco1", "giratorio", "acrilico", "anel_luz", "placa", "comp_tampa_pcb", "tampa_bateria", "comp_base"]: corte(ax, n, (0, 0), (0, 1), dz=0)
    ax.set_xlim(-80, 80); ax.set_ylim(-6, 80 + DZ)
    legenda(ax, "bateria fechada por\ntampa aparafusada", (39, 15), (52, -2))
    legenda(ax, "ESP32", (0, 31 + DZ), (-78, 22 + DZ))
    legenda(ax, "buzzer no duto de som", (51, 52 + DZ), (40, 76 + DZ))
    legenda(ax, "divisão base / tampa", (-74.5, 30 + DZ), (-78, 40 + DZ))
    fig.savefig(os.path.join(IMG, "corte_caixa.png"), dpi=140, bbox_inches="tight", facecolor="white"); plt.close(fig)

if __name__ == "__main__":
    fig_botao(True); fig_botao(False); fig_giratorio(); fig_caixa(); print("ok cortes")
