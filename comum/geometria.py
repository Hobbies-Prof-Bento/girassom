#!/usr/bin/env python3
"""Fonte unica das POSICOES do Girassom (mm). Origem no centro da caixa, X para a direita,
Y para "cima" (longe da crianca), visto de cima. Tudo que precisa coincidir entre a caixa
impressa, a placa (PCB), o chassi impresso e o corte a laser sai daqui.

Uso:  python3 comum/geometria.py     -> regrava cad/posicoes.scad
"""
import math, os

VERSAO = "0.4.4"
DATA = "2026-11-22"

# ---- placa (PCB) / chassi impresso: mesmo contorno e mesmos furos ----
PLACA = (168.0, 120.0)
R_PLACA = 8.0

# ---- 4 botoes grandes ----
BOTOES = [(-68.0, 42.0), (68.0, 42.0), (-68.0, -42.0), (68.0, -42.0)]   # 1 2 / 3 4
COR_BOTAO = ["vermelho", "amarelo", "verde", "azul"]
SIMBOLO = ["circulo", "estrela", "triangulo", "quadrado"]
LED_BOTAO = (0.0, 9.5)          # LED 5 mm ao lado da chave, relativo ao centro do botao
LEDS_BOTAO = [(0.0, 9.5), (0.0, -9.5)]   # v0.4: dois LEDs por botao, um de cada lado da chave
ANG_CHAVETA = [0.0, 135.0]      # guias que impedem o botao de girar (simbolo sempre em pe)

# ---- giratorio (encoder EC11) + anel de 8 luzes ----
ENCODER = (0.0, 0.0)
N_ANEL = 8
R_ANEL = 32.5
ANG_ANEL = [67.5 - 45.0 * k for k in range(N_ANEL)]     # luz 1 em cima a direita, sentido horario
ANEL = [(R_ANEL * math.cos(math.radians(a)), R_ANEL * math.sin(math.radians(a))) for a in ANG_ANEL]

# ---- torres que seguram a placa (2 por botao, coladas na guia do botao) ----
def _torres():
    t = []
    for (bx, by) in BOTOES:
        sx, sy = (1 if bx > 0 else -1), (1 if by > 0 else -1)
        for a in (160.0, -70.0):
            dx, dy = 28.0 * math.cos(math.radians(a)), 28.0 * math.sin(math.radians(a))
            t.append((round(bx + sx * dx, 2), round(by + sy * dy, 2)))
    return t
TORRES = _torres()

# ---- parafusos que fecham a caixa: (x, y, direcao da parede) ----
COLUNAS = [(-48.0, 65.5, 0, 1), (48.0, 65.5, 0, 1), (-48.0, -65.5, 0, -1), (48.0, -65.5, 0, -1),
           (-90.5, 0.0, -1, 0), (90.5, 0.0, 1, 0)]

BUZZER = (0.0, 51.0)
ESP = (0.0, 0.0)                # DevKit com o comprimento ao longo de X, USB para +X

def escreve_scad(caminho):
    def v(l): return "[" + ", ".join("[" + ", ".join(f"{c:g}" for c in p) + "]" for p in l) + "]"
    with open(caminho, "w") as f:
        f.write("// GERADO por comum/geometria.py - nao edite a mao\n")
        f.write(f'VERSAO = "{VERSAO}";\n')
        f.write(f"PLACA = [{PLACA[0]:g}, {PLACA[1]:g}];\nR_PLACA = {R_PLACA:g};\n")
        f.write(f"BOTOES = {v(BOTOES)};\nLED_BOTAO = [{LED_BOTAO[0]:g}, {LED_BOTAO[1]:g}];\n")
        f.write(f"LEDS_BOTAO = {v(LEDS_BOTAO)};\n")
        f.write(f"ANG_CHAVETA = [{ANG_CHAVETA[0]:g}, {ANG_CHAVETA[1]:g}];\n")
        f.write(f"N_ANEL = {N_ANEL};\nR_ANEL = {R_ANEL:g};\nANG_ANEL = [{', '.join(f'{a:g}' for a in ANG_ANEL)}];\n")
        f.write(f"TORRES = {v(TORRES)};\nCOLUNAS = {v(COLUNAS)};\n")
        f.write(f"BUZZER = [{BUZZER[0]:g}, {BUZZER[1]:g}];\n")

if __name__ == "__main__":
    aqui = os.path.dirname(os.path.abspath(__file__))
    escreve_scad(os.path.join(aqui, "..", "cad", "posicoes.scad"))
    print("torres:", TORRES)
