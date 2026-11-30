#!/usr/bin/env python3
"""Desenhos em SVG dos manuais do Girassom: mapas da base, da tampa e do chassi, ligacoes eletricas."""
import math
from manual_lib import *

VERM, PRETO, LARANJA, AZUL, VERDE, ROXO, CINZA = "#DC2626", "#111827", "#EA580C", "#2563EB", "#16A34A", "#7C3AED", "#9CA3AF"
LATAO, ACO = "#D4A017", "#374151"

def svg(vb, corpo, fundo="#fff"):
    return (f'<svg viewBox="{vb[0]} {vb[1]} {vb[2]} {vb[3]}" xmlns="http://www.w3.org/2000/svg" font-family="Inter,Arial,sans-serif">'
            f'<rect x="{vb[0]}" y="{vb[1]}" width="{vb[2]}" height="{vb[3]}" fill="{fundo}"/>{corpo}</svg>')

# ================================================================== MAPA DA BASE
def mapa_base(numeros=True, insertos=False, colunas=False):
    e = ""
    if insertos:
        for i, t in enumerate(BAT_TORRES + STEP_TORRES + USB_TORRES): e += ponto(t[0], -t[1], LATAO, 2.6)
    if colunas:
        for c in COLUNAS: e += ponto(c[0], -c[1], ACO, 2.6)
    if numeros:
        for n, (x, y) in [(1, (0, 39)), (2, (-53.4, 39)), (3, (-41.2, 46)), (4, (-53.4, 8)), (5, (-66, -43)), (6, (78, -34)), (7, (103, -34)), (11, (-40, -4)),
                          (8, (40, -46)), (9, (-20, -30)), (9, (10, -30)), (9, (60, -8)), (9, (-80, -5)), (10, (48, 65.5)), (10, (-90.5, 0))]:
            e += mb(x, -y, n)
    return mapa(BASE_CAM, extra=e)

def mapa_base_insertos():
    e = ""
    for i, t in enumerate(BAT_TORRES): e += mb(t[0], -t[1], "A", LARANJA, 4.2)
    for t in STEP_TORRES: e += mb(t[0], -t[1], "B", AZUL, 4.2)
    for t in USB_TORRES: e += mb(t[0], -t[1], "C", VERDE, 4.2)
    return mapa(BASE_CAM, extra=e)

# ================================================================== MAPA DA TAMPA (vista por dentro, de cabeca para baixo)
def tp(x, y): return (x, y)        # tampa virada: o Y do modelo aponta para baixo no desenho
def mapa_tampa(modo="geral"):
    e = ""
    if modo == "geral":
        nomes = ["botão 1", "botão 2", "botão 3", "botão 4"]
        for i, b in enumerate(BOTOES): e += rot(b[0], b[1] + 1.3, nomes[i], 3.8, "#7F1D3F")
        for n, (x, y) in [(1, (BOTOES[0][0], BOTOES[0][1] - 9)), (2, (BOTOES[1][0] + 22.7, BOTOES[1][1])), (3, TORRES[2]), (4, (COLUNAS[1][0], COLUNAS[1][1])), (5, (-29, -29)),
                          (6, (0, 0)), (7, (0, 62)), (8, (32.5 * math.cos(math.radians(22.5)), -32.5 * math.sin(math.radians(22.5))))]:
            e += mb(x, y, n)
    elif modo == "insertos":
        for t in TORRES: e += mb(t[0], t[1], "A", LARANJA, 4.2)
        for c in COLUNAS: e += mb(c[0], c[1], "B", AZUL, 4.2)
    elif modo == "parafusos":
        ordem = sorted(range(len(TORRES)), key=lambda i: math.atan2(TORRES[i][1], TORRES[i][0]))          # em volta da tampa
        cruz = [0, 4, 2, 6, 1, 5, 3, 7]                                                                  # aperto em cruz
        for k, pos in enumerate(cruz): t = TORRES[ordem[pos]]; e += mb(t[0], t[1], k + 1, PRETO, 4.2)
    return mapa(TAMPA_CAM, espelho="y", extra=e)

# ================================================================== ENERGIA: esquema em blocos
def energia(versao):
    c = ""
    c += caixa(4, 10, 34, 28, "BATERIA", "#2563EB", tam=4, sub="2 × 18650 em série")
    c += caixa(48, 10, 26, 28, "BMS 2S", "#15803D", tam=4, sub="20 A, balanceado")
    c += caixa(86, 13, 26, 18, "FUSÍVEL", "#F59E0B", "#111", 3.4, sub="vidro 1 A")
    c += caixa(122, 13, 26, 18, "CHAVE", "#1F2937", tam=3.4, sub="liga/desliga")
    c += caixa(158, 8, 40, 32, "STEP-DOWN", "#1E40AF", tam=4, sub="ajustado em 5,0 V")
    c += caixa(34, 64, 46, 22, "CARREGADOR", "#B91C1C", tam=3.8, sub="step-up USB-C · 8,4 V")
    dest = ("CONECTOR J1", "na placa de circuito") if versao == "A" else ("CABO DE 3 FIOS", "vai até a tampa")
    c += caixa(146, 66, 56, 24, dest[0], "#065F46", tam=3.8, sub=dest[1])
    c += fio([(38, 18), (48, 18)], VERM) + fio([(38, 32), (48, 32)], PRETO)
    c += rot(43, 15.5, "B+", 2.8, VERM) + rot(43, 37, "B−", 2.8, PRETO)
    c += fio([(74, 22), (86, 22)], VERM) + fio([(112, 22), (122, 22)], VERM) + fio([(148, 22), (158, 22)], VERM)
    c += rot(77, 19.5, "P+", 2.8, VERM, "start") + rot(153, 19.5, "IN+", 2.6, VERM)
    c += fio([(74, 35), (158, 35)], PRETO) + rot(77, 40, "P−", 2.8, PRETO, "start") + rot(153, 40, "IN−", 2.6, PRETO)
    c += fio([(50, 64), (50, 50), (80, 50), (80, 22)], VERM, 1.1) + fio([(64, 64), (64, 56), (83.5, 56), (83.5, 35)], PRETO, 1.1)
    c += ponto(80, 22, VERM, 1.3) + ponto(83.5, 35, PRETO, 1.3)
    c += fio([(166, 40), (166, 66)], VERM) + fio([(178, 40), (178, 66)], PRETO)
    c += rot(163.5, 55, "5 V", 3, VERM, "end") + rot(180.5, 55, "GND", 3, PRETO, "start")
    c += fio([(153, 22), (153, 3), (201, 3), (201, 60), (192, 60), (192, 66)], LARANJA, 1.1) + ponto(153, 22, LARANJA, 1.3)
    c += rot(197, 55, "BAT", 3, LARANJA, "end")
    c += rot(4, 100, "O carregador liga em P+ e P− do BMS, ANTES da chave: assim carrega com o brinquedo desligado.", 3.1, "#374151", "start", 500)
    c += rot(4, 106, "O fio BAT (medição da bateria) sai DEPOIS da chave.", 3.1, "#374151", "start", 500)
    y = 116
    for i, (cor, t) in enumerate([(VERM, "positivo"), (PRETO, "negativo / GND"), (LARANJA, "medição da bateria")]):
        c += fio([(4 + i * 62, y), (16 + i * 62, y)], cor, 1.6) + rot(19 + i * 62, y + 1.2, t, 3.2, "#111", "start", 500)
    return svg((0, 0, 206, 122), c)

# ================================================================== ENERGIA: caminho dos fios na base
def base_fios(versao):
    def P(x, y): return (x, -y)
    e = ""
    # modulos
    e += f'<rect x="{-35}" y="{-58}" width="70" height="38" rx="9" fill="#6D9EEB" stroke="#1f2937" stroke-width="0.3"/>' + rot(0, -37.5, "BATERIA", 4, "#fff")
    e += f'<rect x="{-63.45}" y="{-58.4}" width="20.1" height="48.4" rx="1.5" fill="#34A853" stroke="#1f2937" stroke-width="0.3"/>' + rot(-53.4, -36, "BMS", 3.2, "#fff")
    e += f'<rect x="{-64}" y="{4 - 5.75}" width="48" height="11.5" rx="5" fill="#F59E0B" stroke="#1f2937" stroke-width="0.3"/>' + rot(-40, 5.2, "FUSÍVEL 1 A", 3.0, "#111")
    e += f'<rect x="{-87.75}" y="{43 - 10.75}" width="43.5" height="21.5" rx="1.5" fill="#F6B26B" stroke="#1f2937" stroke-width="0.3"/>' + rot(-66, 44.3, "STEP-DOWN", 3.2, "#111")
    e += rot(-50, 39.5, "IN", 2.4, "#111") + rot(-82, 39.5, "OUT", 2.4, "#111")
    e += f'<rect x="59" y="{34 - 9}" width="38" height="18" rx="1.5" fill="#E06666" stroke="#1f2937" stroke-width="0.3"/>' + rot(78, 35.3, "CARREGADOR USB-C", 3.2, "#fff")
    e += f'<rect x="{40 - 9.7}" y="{46 - 6.5}" width="19.4" height="13" rx="1.5" fill="#374151" stroke="#111" stroke-width="0.3"/>' + rot(40, 47.3, "CHAVE", 3.0, "#fff")
    # fios (sugestao de caminho)
    e += fio([P(-36, 44), P(-45.5, 44)], VERM, 1.2) + fio([P(-36, 34), P(-45.5, 34)], PRETO, 1.2)                                         # bateria -> BMS
    e += fio([P(-52, 10), P(-52, 9), P(60, 9), P(60, -8), P(56, -28), P(59, -31)], VERM, 1.1) + fio([P(-56, 10), P(-56, 6), P(57, 6), P(57, -10), P(54, -37), P(59, -37)], PRETO, 1.1)   # carregador
    e += fio([P(-50, 10), P(-66, 6), P(-66, -4), P(-64, -4)], VERM, 1.4) + fio([P(-16, -4), P(-10, -4), P(10, -27), P(33, -40)], VERM, 1.4)                                                    # P+ -> fusivel -> chave
    e += fio([P(47, -52), P(47, -62), P(-36, -62), P(-40, -40), P(-44.25, -40)], VERM, 1.4)                                                # chave -> IN+
    e += fio([P(-58, 10), P(-69, 7), P(-69, -14), P(-38, -24), P(-38, -46), P(-44.25, -46)], PRETO, 1.4)                                               # P- -> IN-
    e += fio([P(-87.75, -40), P(-93, -40), P(-93, -12), P(-80, -8), P(-70, -14), P(-30, -16)], VERM, 1.4)                                     # OUT+ -> cabo
    e += fio([P(-87.75, -46), P(-95.5, -46), P(-95.5, -10), P(-80, -3), P(-72, -11), P(-30, -13)], PRETO, 1.4)                                 # OUT- -> cabo
    e += fio([P(-36, -62), P(-36, -66), P(-26, -66), P(-26, -19)], LARANJA, 1.1)                                                           # BAT
    e += f'<rect x="-34" y="8.5" width="26" height="12" rx="2" fill="#065F46" stroke="#111" stroke-width="0.3"/>' + rot(-21, 13.2, "cabo de 3 fios", 2.5, "#fff") + rot(-21, 17.1, "vai para a tampa", 2.3, "#fff")
    for n, (x, y) in [(1, (-41, 39)), (2, (-54, 4)), (3, (0, 9)), (4, (-8, -9)), (5, (5, -62)), (6, (-93, -25)), (7, (-4, -14))]:
        e += mb(x, -y, n, PRETO, 3.6)
    return mapa(BASE_CAM, extra=e)

# ================================================================== LED, transistor, step-down
def led_polaridade():
    c = '<path d="M 60,20 a 16,16 0 0 1 32,0 v 26 h -32 z" fill="#FCA5A5" stroke="#991B1B" stroke-width="0.8"/>'
    c += '<path d="M 56,46 h 40 v 5 h -36 l -4,-2 z" fill="#FCA5A5" stroke="#991B1B" stroke-width="0.8"/>'
    c += fio([(68, 51), (68, 108)], "#6B7280", 1.6) + fio([(84, 51), (84, 92)], "#6B7280", 1.6)
    c += rot(62, 116, "perna LONGA = +", 7, VERM, "middle", 700) + rot(90, 99, "perna curta = −", 6, PRETO, "start", 600)
    c += rot(52, 44, "lado reto", 5, "#374151", "end", 500) + rot(52, 50, "da aba = −", 5, "#374151", "end", 500)
    c += '<rect x="150" y="30" width="14" height="14" fill="#E8C547" stroke="#111" stroke-width="0.5"/><circle cx="157" cy="37" r="3" fill="#fff"/>'
    c += '<circle cx="157" cy="66" r="7" fill="#E8C547" stroke="#111" stroke-width="0.5"/><circle cx="157" cy="66" r="3" fill="#fff"/>'
    c += rot(170, 39.5, "furo QUADRADO = +", 6.4, VERM, "start", 700) + rot(170, 68.5, "furo redondo = −", 6, PRETO, "start", 600)
    c += rot(150, 20, "na placa de circuito:", 5.4, "#374151", "start")
    return svg((0, 0, 250, 122), c)

def transistor():
    c = '<path d="M 70,48 a 30,30 0 0 1 60,0 z" fill="#111827"/>' + rot(100, 36, "BC337", 6, "#fff") + rot(100, 44.5, "face lisa para você", 4.4, "#fff", peso=500)
    for i, (x, n) in enumerate(((84, "C"), (100, "B"), (116, "E"))):
        c += fio([(x, 48), (x, 86)], "#6B7280", 1.8) + rot(x, 99, n, 9, VERDE, peso=800)
    c += rot(100, 112, "Coletor · Base · Emissor", 5.4, "#374151", peso=500)
    c += rot(100, 121, "S8050: ordem contrária (E B C)", 5, LARANJA)
    return svg((20, 14, 160, 112), c)

def stepdown():
    c = caixa(10, 52, 44, 28, "7 a 8,4 V", "#374151", sub="bateria ou fonte")
    c += f'<rect x="80" y="40" width="96" height="52" rx="3" fill="#1E40AF" stroke="#111" stroke-width="0.4"/>' + rot(128, 70, "STEP-DOWN", 6, "#fff")
    c += rot(86, 52, "IN+", 3.4, "#fff", "start") + rot(86, 86, "IN−", 3.4, "#fff", "start") + rot(170, 52, "OUT+", 3.4, "#fff", "end") + rot(170, 86, "OUT−", 3.4, "#fff", "end")
    c += '<rect x="146" y="44" width="10" height="10" fill="#93C5FD" stroke="#111" stroke-width="0.4"/><circle cx="151" cy="49" r="3" fill="#FDE68A" stroke="#111" stroke-width="0.4"/>'
    c += fio([(54, 60), (68, 60), (68, 50), (80, 50)], VERM, 1.4) + fio([(54, 74), (68, 74), (68, 84), (80, 84)], PRETO, 1.4)
    c += f'<rect x="196" y="6" width="44" height="60" rx="4" fill="#F59E0B" stroke="#111" stroke-width="0.4"/><rect x="200" y="12" width="36" height="16" rx="1.5" fill="#ECFCCB" stroke="#111" stroke-width="0.3"/>'
    c += rot(218, 24, "5.00 V", 6.5, "#111", peso=800) + rot(218, 40, "multímetro", 3.4, "#111") + rot(218, 46, "em V contínuo", 3.2, "#111", peso=500)
    c += fio([(176, 50), (188, 50), (188, 58), (206, 58), (206, 66)], VERM, 1.2) + fio([(176, 84), (230, 84), (230, 66)], PRETO, 1.2)
    c += fio([(151, 44), (120, 20)], ROXO, 1.0) + rot(118, 16, "gire este parafusinho até ler 5,00 V", 4, ROXO, "end", 700)
    c += rot(118, 22, "(costuma ser no sentido anti-horário para baixar)", 3, ROXO, "end", 500)
    return svg((0, 0, 250, 100), c)

def laser_desenho():
    c = ""
    for cx in (55, 150):
        c += f'<circle cx="{cx}" cy="52" r="40" fill="#F3F4F6" stroke="{VERM}" stroke-width="0.6"/><circle cx="{cx}" cy="52" r="24.5" fill="#fff" stroke="{VERM}" stroke-width="0.6"/>'
    c += rot(55, 54, "anel", 5, "#374151") + rot(150, 54, "reserva", 5, "#374151") + rot(55, 97.5, "Ø 80 por fora · Ø 49 por dentro", 3.4, "#374151", peso=500)
    nomes = ["1", "2", "3", "4", "reserva"]
    for i in range(5):
        cx = 24 + i * 43; cy = 132
        c += f'<circle cx="{cx}" cy="{cy}" r="18" fill="#F3F4F6" stroke="{VERM}" stroke-width="0.6"/><rect x="{cx - 1}" y="{cy + 17.2}" width="2" height="1.6" fill="#fff" stroke="{VERM}" stroke-width="0.4"/>'
        if i == 0: c += f'<circle cx="{cx}" cy="{cy}" r="7.5" fill="none" stroke="{AZUL}" stroke-width="0.6"/>'
        if i == 1: c += '<polygon points="' + " ".join(f"{cx + (9 if k % 2 == 0 else 3.57) * math.cos(math.radians(90 + k * 36)):.2f},{cy - (9 if k % 2 == 0 else 3.57) * math.sin(math.radians(90 + k * 36)):.2f}" for k in range(10)) + f'" fill="none" stroke="{AZUL}" stroke-width="0.6"/>'
        if i == 2: c += '<polygon points="' + " ".join(f"{cx + 9.5 * math.cos(math.radians(90 + k * 120)):.2f},{cy + 1.5 - 9.5 * math.sin(math.radians(90 + k * 120)):.2f}" for k in range(3)) + f'" fill="none" stroke="{AZUL}" stroke-width="0.6"/>'
        if i == 3: c += f'<rect x="{cx - 6.75}" y="{cy - 6.75}" width="13.5" height="13.5" fill="none" stroke="{AZUL}" stroke-width="0.6"/>'
        c += rot(cx, cy + 27, ("botão " if i < 4 else "") + nomes[i], 3.4, "#374151", peso=500)
    c += rot(110, 108, "5 discos de Ø 36 com um entalhe embaixo do símbolo", 3.4, "#374151", peso=500)
    c += fio([(8, 170), (22, 170)], VERM, 1.2) + rot(25, 171.2, "VERMELHO = cortar", 3.4, "#111", "start") + fio([(98, 170), (112, 170)], AZUL, 1.2) + rot(115, 171.2, "AZUL = gravar (só marcar)", 3.4, "#111", "start")
    return svg((0, 0, 220, 178), c)

# ================================================================== VERSAO B: mapa de solda (chassi visto pelo lado da solda)
def Pb(p): return (-p[0], -p[1])                                   # chassi virado como uma pagina
def pernas():
    """posicao de cada perna, em coordenadas do modelo"""
    d = {}
    for i, (bx, by) in enumerate(BOTOES):
        n = i + 1
        d[f"SW{n}_3V3"] = (bx - 6.25, by + 2.5); d[f"SW{n}_S"] = (bx + 6.25, by - 2.5); d[f"SW{n}_x1"] = (bx + 6.25, by + 2.5); d[f"SW{n}_x2"] = (bx - 6.25, by - 2.5)
        for j, (dx, dy) in enumerate(G.LEDS_BOTAO):
            d[f"LB{n}{'ab'[j]}_A"] = (bx + dx - 1.27, by + dy); d[f"LB{n}{'ab'[j]}_K"] = (bx + dx + 1.27, by + dy)
    for k, a in enumerate(G.ANG_ANEL):
        ar = math.radians(a); cx, cy = G.R_ANEL * math.cos(ar), G.R_ANEL * math.sin(ar); tx, ty = -math.sin(ar), math.cos(ar)
        d[f"LA{k + 1}_A"] = (cx + 1.27 * tx, cy + 1.27 * ty); d[f"LA{k + 1}_K"] = (cx - 1.27 * tx, cy - 1.27 * ty)
    d.update({"ENC_A": (-7.5, 2.5), "ENC_C": (-7.5, 0.0), "ENC_B": (-7.5, -2.5), "ENC_S1": (7.0, -2.5), "ENC_S2": (7.0, 2.5)})
    d.update({"BZ_P": (BUZZER[0] - 3.525, BUZZER[1]), "BZ_N": (BUZZER[0] + 3.525, BUZZER[1])})
    return d
PERNA = pernas()

def chassi_fundo(destacar=(), mostrar_esp=True, nomes_pinos=(), esp_op=0.88):
    """fundo comum dos mapas de solda: chassi, pernas de todos os componentes, ESP32 com os pinos"""
    e = ""
    for i, (bx, by) in enumerate(BOTOES):
        x, y = Pb((bx, by)); e += f'<rect x="{x - 6}" y="{y - 6}" width="12" height="12" rx="1" fill="none" stroke="#6B7280" stroke-width="0.35" stroke-dasharray="1.2 0.8"/>'
        e += rot(x, y + 1.2, f"B{i + 1}", 3.4, "#4B5563")
    for k, v in PERNA.items():
        x, y = Pb(v); usado = not ("_x" in k)
        e += f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{0.95 if usado else 0.7}" fill="{("#EF4444" if (k[0] == "L" and k.endswith("_A")) or k == "BZ_P" else "#E8C547") if usado else "#D1D5DB"}" stroke="#374151" stroke-width="0.2"/>'
    for k in range(8):
        a = math.radians(G.ANG_ANEL[k]); x, y = Pb((38.6 * math.cos(a), 38.6 * math.sin(a))); e += rot(x, y + 1.0, str(k + 1), 2.8, "#4B5563")
    x, y = Pb(BUZZER); e += f'<circle cx="{x}" cy="{y}" r="6" fill="none" stroke="#6B7280" stroke-width="0.35" stroke-dasharray="1.2 0.8"/>' + rot(x, y - 7.5, "buzzer", 2.6, "#4B5563", peso=500)
    e += rot(0, -8.5, "giratório", 2.4, "#4B5563", peso=500) if not mostrar_esp else ""
    if mostrar_esp:
        e += f'<rect x="-25.75" y="-14.15" width="51.5" height="28.3" rx="1" fill="#1E3A8A" fill-opacity="{esp_op}" stroke="#111" stroke-width="0.3"/>'
        e += '<rect x="19" y="-9" width="6.5" height="18" fill="#93C5FD" fill-opacity="0.5"/>' + rot(22.3, 22.5, "antena", 2.6, "#1E3A8A") + rot(-22.3, 22.5, "USB", 2.6, "#1E3A8A")
        e += rot(-11, 9.6, "ESP32 visto por baixo", 2.2, "#fff", peso=600)
        for n, v in PIN.items():
            x, y = Pb(v); nome = n.rstrip("12") if n.startswith("GND") else n
            forte = n in nomes_pinos
            e += f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{1.05 if forte else 0.8}" fill="{"#FDE047" if forte else "#CBD5E1"}" stroke="#111" stroke-width="0.2"/>'
            ty = y + (2.4 if y > 0 else -2.0)
            e += f'<text x="{x:.2f}" y="{ty:.2f}" font-size="{2.7 if forte else 1.7}" fill="{"#111827" if forte else "#6B7280"}" font-weight="{800 if forte else 500}" text-anchor="{"end" if y > 0 else "start"}" transform="rotate(-90 {x:.2f} {ty:.2f})">{nome}</text>'
    return e

def halo(x, y, s, cor, tam=2.6):
    """texto com contorno branco, legivel em cima do desenho"""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{tam}" text-anchor="end" fill="{cor}" font-weight="800" stroke="#fff" stroke-width="0.9" paint-order="stroke">{esc(s)}</text>'

def liga(a, b, cor, lw=0.9, via=()):
    pa = Pb(PERNA[a]) if a in PERNA else (Pb(PIN[a]) if a in PIN else a)
    pb_ = Pb(PERNA[b]) if b in PERNA else (Pb(PIN[b]) if b in PIN else b)
    return fio([pa, *via, pb_], cor, lw) + ponto(pa[0], pa[1], cor, 1.2) + ponto(pb_[0], pb_[1], cor, 1.2)

def res(p1, p2, valor, cor="#B45309"):
    """resistor desenhado no meio de um trecho de fio"""
    (x1, y1), (x2, y2) = p1, p2; mx, my = (x1 + x2) / 2, (y1 + y2) / 2; ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
    return (f'<g transform="translate({mx:.2f},{my:.2f}) rotate({ang:.1f})"><rect x="-3.2" y="-1.2" width="6.4" height="2.4" rx="1" fill="#FDE68A" stroke="{cor}" stroke-width="0.3"/></g>'
            + rot(mx, my - 2.2, valor, 2.1, cor))

def mapa_solda(grupo):
    pinos = {"3v3": ["3V3"], "gnd": ["GND1", "GND2"], "botoes": ["D32", "D33", "D27", "D14"], "leds_botoes": ["D26", "D4", "D2", "D15"],
             "anel": ["D23", "D22", "D21", "D19", "D18", "D5", "TX2", "RX2"], "giratorio": ["D34", "D35", "D13", "3V3", "GND1"], "buzzer": ["D25", "VIN", "GND1"],
             "energia": ["VIN", "GND1", "VP"], "tudo": [n for n in PIN if n not in ("EN", "VN", "TX0", "RX0", "D12")], "vazio": []}[grupo]
    e = chassi_fundo(nomes_pinos=pinos, mostrar_esp=grupo != "vazio", esp_op=0.3 if grupo == "giratorio" else 0.88)
    if grupo == "3v3":
        e += fio([Pb(PIN["3V3"]), Pb((24, 20)), Pb(PERNA["SW2_3V3"])], VERM, 1.1) + fio([Pb(PERNA["SW2_3V3"]), Pb((40, 62 - 4)), Pb((-40, 58)), Pb(PERNA["SW1_3V3"])], VERM, 1.1)
        e += fio([Pb(PERNA["SW1_3V3"]), Pb((-80, 20)), Pb((-80, -20)), Pb(PERNA["SW3_3V3"])], VERM, 1.1) + fio([Pb(PERNA["SW3_3V3"]), Pb((-40, -57)), Pb((40, -57)), Pb(PERNA["SW4_3V3"])], VERM, 1.1)
        for k in ("SW1_3V3", "SW2_3V3", "SW3_3V3", "SW4_3V3"): x, y = Pb(PERNA[k]); e += ponto(x, y, VERM, 1.4)
        x, y = Pb(PIN["3V3"]); e += ponto(x, y, VERM, 1.5)
        e += halo(x - 2.5, y + 5.5, "aqui também vai o fio", VERM) + halo(x - 2.5, y + 8.7, "vermelho do giratório", VERM)
    if grupo == "gnd":
        # cada LED: perna curta -> resistor -> fio preto comum
        for i, (bx, by) in enumerate(BOTOES):
            n = i + 1; sx = 1 if bx > 0 else -1
            for j in "ab":
                k = PERNA[f"LB{n}{j}_K"]; alvo = (k[0] + sx * 13, k[1])
                if sx < 0:   # a perna longa (vermelha) fica no caminho: sai primeiro para fora do botao e depois corre por cima dela
                    oy = 4.0 if k[1] > by else -4.0; dobra = (k[0], k[1] + oy); alvo = (k[0] + sx * 13, k[1] + oy)
                    e += fio([Pb(k), Pb(dobra), Pb(alvo)], PRETO, 0.8) + res(Pb((dobra[0] - 1.5, dobra[1])), Pb(alvo), "47" if n == 4 else "150")
                else:
                    e += fio([Pb(k), Pb(alvo)], PRETO, 0.8) + res(Pb(k), Pb(alvo), "47" if n == 4 else "150")
            ext = 13.5 if sx < 0 else 9.5
            e += fio([Pb((bx + sx * 14.3, by + ext)), Pb((bx + sx * 14.3, by - ext))], PRETO, 1.1)
        for k in range(8):
            a = math.radians(G.ANG_ANEL[k]); p = PERNA[f"LA{k + 1}_K"]; alvo = (48 * math.cos(a), 48 * math.sin(a))
            e += fio([Pb(p), Pb(alvo)], PRETO, 0.8) + res(Pb(p), Pb(alvo), "220")
        pts = [Pb((48 * math.cos(math.radians(t)), 48 * math.sin(math.radians(t)))) for t in range(-250, 71, 5)]
        e += fio(pts, PRETO, 1.1)
        e += fio([Pb((BOTOES[1][0] - 14.3 + 28.6, BOTOES[1][1] - 9.5)), Pb((82.3, 0)), Pb((BOTOES[3][0] + 14.3, BOTOES[3][1] + 9.5))], PRETO, 1.1)
        e += fio([Pb((-82.3, BOTOES[0][1] - 9.5)), Pb((-82.3, BOTOES[2][1] + 9.5))], PRETO, 1.1)
        e += fio([Pb((82.3, 0)), Pb((48, 0))], PRETO, 1.1) + fio([Pb((-82.3, 0)), Pb((-48, 0))], PRETO, 1.1)
        e += fio([Pb(PIN["GND2"]), Pb((15.24, 22)), Pb((30, 37.5))], PRETO, 1.1) 
        for n in ("GND1", "GND2"): x, y = Pb(PIN[n]); e += ponto(x, y, PRETO, 1.5)
        x, y = Pb(PIN["GND1"]); e += halo(x - 3, y + 10, "aqui também vai o fio", PRETO) + halo(x - 3, y + 13.2, "preto do giratório", PRETO)
    if grupo == "botoes":
        for n, pino, cor in ((1, "D32", VERM), (2, "D33", "#CA8A04"), (3, "D27", VERDE), (4, "D14", AZUL)):
            b = BOTOES[n - 1]; sy = 1 if b[1] > 0 else -1
            e += liga(f"SW{n}_S", pino, cor, 1.0, via=[Pb((b[0] * 0.5, sy * 24))])
    if grupo == "leds_botoes":
        for n, pino, cor in ((1, "D26", VERM), (2, "D4", "#CA8A04"), (3, "D2", VERDE), (4, "D15", AZUL)):
            a, b_ = PERNA[f"LB{n}a_A"], PERNA[f"LB{n}b_A"]; bx = BOTOES[n - 1][0]; sx = 1 if bx > 0 else -1
            e += fio([Pb(a), Pb((a[0] - sx * 9.5, a[1])), Pb((b_[0] - sx * 9.5, b_[1])), Pb(b_)], cor, 1.0)
            e += fio([Pb((a[0] - sx * 9.5, BOTOES[n - 1][1])), Pb(PIN[pino])], cor, 1.0)
            for p in (a, b_): x, y = Pb(p); e += ponto(x, y, cor, 1.2)
            x, y = Pb(PIN[pino]); e += ponto(x, y, cor, 1.3)
    if grupo == "anel":
        cores = [VERM, LARANJA, "#CA8A04", VERDE, "#0891B2", AZUL, ROXO, "#DB2777"]
        for k, pino in enumerate(["D23", "D22", "D21", "D19", "D18", "D5", "TX2", "RX2"]):
            e += liga(f"LA{k + 1}_A", pino, cores[k], 0.9)
    if grupo == "giratorio":
        e += liga("ENC_A", "D34", AZUL, 0.9, via=[Pb((-11, 6)), Pb((-11, -8))]) + liga("ENC_B", "D35", VERDE, 0.9, via=[Pb((-9.5, -6))])
        e += liga("ENC_S2", "D13", ROXO, 0.9, via=[Pb((10, 4)), Pb((11, -8))]) + liga("ENC_C", "GND1", PRETO, 0.9, via=[Pb((-13, 0)), Pb((-14, -8)), Pb((15, -9.5))])
        e += liga("ENC_S1", "3V3", VERM, 0.9, via=[Pb((9.5, 3)), Pb((19, 9))])
        # pull-ups
        e += fio([Pb((-11, 6)), Pb((-4, 9)), Pb((17.78, 9))], VERM, 0.7, True) + res(Pb((-9, 7)), Pb((-1, 9.3)), "10k")
        e += fio([Pb((-9.5, -6)), Pb((0, -7)), Pb((12, 4)), Pb((17.78, 9))], VERM, 0.7, True) + res(Pb((-6, -6.5)), Pb((2, -6)), "10k")
    if grupo == "buzzer":
        bp, bn = Pb(PERNA["BZ_P"]), Pb(PERNA["BZ_N"])
        q = Pb((-20, 40))
        e += f'<circle cx="{q[0]}" cy="{q[1]}" r="3.4" fill="#111827"/>' + rot(q[0], q[1] + 1, "Q1", 2.6, "#fff")
        e += fio([bp, Pb((10, 44)), Pb((22, 30)), Pb(PIN["VIN"])], VERM, 0.9) + res(Pb((10, 44)), Pb((22, 30)), "100")
        e += fio([bn, Pb((-12, 46)), (q[0] - 2.2, q[1] - 2.4)], AZUL, 0.9)
        e += fio([(q[0], q[1] + 3.4), Pb((-20, 30)), Pb((0.0, 20)), Pb(PIN["D25"])], ROXO, 0.9) + res(Pb((-20, 30)), Pb((0, 20)), "1k")
        e += fio([(q[0] + 2.2, q[1] - 2.4), Pb((-32, 44)), Pb((-34, 33.5))], PRETO, 0.9) + rot(Pb((-34, 33.5))[0] + 1.5, Pb((-34, 33.5))[1] + 3.2, "ao fio preto (GND)", 2.2, PRETO, "start")
        e += rot(q[0] - 6, q[1] - 5, "C", 2.2, AZUL) + rot(q[0], q[1] + 8, "B", 2.2, ROXO) + rot(q[0] + 7, q[1] - 4, "E", 2.2, PRETO)
        e += rot(bp[0] + 3, bp[1] + 0.8, "+", 3.2, VERM)
    if grupo == "energia":
        c0 = Pb((0, -56))
        e += f'<rect x="{c0[0] - 17}" y="{c0[1] - 4}" width="34" height="8" rx="2" fill="#065F46" stroke="#111" stroke-width="0.3"/>' + rot(c0[0], c0[1] + 1.1, "cabo que vem da base", 2.5, "#fff")
        e += fio([(c0[0] - 10, c0[1] - 4), Pb((17.78, -30)), Pb(PIN["VIN"])], VERM, 1.0) + rot(c0[0] - 14, c0[1] - 6, "5 V", 2.4, VERM)
        e += fio([(c0[0], c0[1] - 4), Pb((15.24, -24)), Pb(PIN["GND1"])], PRETO, 1.0) + rot(c0[0] + 0.5, c0[1] - 6, "GND", 2.4, PRETO)
        e += fio([(c0[0] + 10, c0[1] - 4), Pb((-15.24, -30)), Pb(PIN["VP"])], LARANJA, 1.0) + res(Pb((-12, -44)), Pb((-15, -32)), "100k", LARANJA) + rot(c0[0] + 14, c0[1] - 6, "BAT", 2.4, LARANJA)
        v = Pb((-15.24, -22)); g2 = Pb((0, -22))
        e += fio([v, g2, Pb((15.24, -22))], PRETO, 0.7, True) + res(v, g2, "22k") + rot(g2[0] + 6, g2[1] + 3.6, "e 100 nF em paralelo", 2.0, "#374151")
    return mapa(CHASSI_CAM, espelho="x", extra=e, vb=(-52, -34, 104, 68) if grupo == "giratorio" else (-90, -66, 180, 132))


# ================================================================== VERSAO B: passo do cabo de energia (ampliado, fora de escala)
def energia_zoom():
    """fileira de baixo do ESP32 (visto por baixo, como no chassi) com o cabo, o medidor da bateria e o 100 uF"""
    P = 11.0; X0 = 12.0; YP = 17.0
    nomes = ["VIN", "GND", "D13", "D12", "D14", "D27", "D26", "D25", "D33", "D32", "D35", "D34", "VN", "VP", "EN"]
    X = {n: X0 + i * P for i, n in enumerate(nomes)}
    c = f'<rect x="2" y="-14" width="{X["EN"] + 36 - 2}" height="{YP + 4 + 14}" rx="3" fill="#1E3A8A"/>'
    c += rot(X["D25"] + 5, 2, "ESP32 visto pelo lado da solda: a fileira que começa em VIN", 3.4, "#fff", peso=600)
    for n, x in X.items():
        forte = n in ("VIN", "GND", "VP")
        c += f'<circle cx="{x}" cy="{YP}" r="{2.3 if forte else 1.6}" fill="{"#FDE047" if forte else "#CBD5E1"}" stroke="#111" stroke-width="0.35"/>'
        c += rot(x, YP - 4.2, n, 3.6 if forte else 2.6, "#FDE047" if forte else "#CBD5E1", peso=800 if forte else 500)
    def resistor(x1, y1, x2, y2, valor, cor_txt="#92400E", dx=0, dy=-3.4):
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2; ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
        return (fio([(x1, y1), (x2, y2)], "#6B7280", 0.7) + f'<g transform="translate({mx:.2f},{my:.2f}) rotate({ang:.1f})"><rect x="-6" y="-2.1" width="12" height="4.2" rx="1.8" fill="#FDE68A" stroke="#92400E" stroke-width="0.4"/>'
                f'<rect x="-3.6" y="-2.1" width="1" height="4.2" fill="#92400E"/><rect x="-1.4" y="-2.1" width="1" height="4.2" fill="#92400E"/><rect x="0.8" y="-2.1" width="1" height="4.2" fill="#92400E"/></g>'
                + rot(mx + dx, my + dy, valor, 3.6, cor_txt, peso=800))
    # cabo que vem da base
    cx0, cy0 = 70, 112
    c += f'<rect x="{cx0}" y="{cy0}" width="48" height="11" rx="2.5" fill="#065F46"/>' + rot(cx0 + 24, cy0 + 7.3, "cabo da base (3 fios)", 3.4, "#fff", peso=700)
    xr, xg, xb = cx0 + 8, cx0 + 24, cx0 + 40
    # 1: 5 V -> VIN
    c += fio([(xr, cy0), (xr, 86), (5, 86), (5, 30), (X["VIN"], YP + 2)], VERM, 1.6) + rot(xr - 2, 96, "5 V", 3.6, VERM, "end", 800)
    # 2: GND -> GND
    c += fio([(xg, cy0), (xg, 74)], PRETO, 1.6) + rot(xg + 2, 96, "GND", 3.6, PRETO, "start", 800)
    # barra preta (GND) que volta ao pino GND
    c += fio([(X["VP"] + 14, 74), (X["GND"] + 20, 74), (X["GND"] + 20, 30), (X["GND"], YP + 2)], PRETO, 1.6) + ponto(xg, 74, PRETO, 1.9)
    # 3: BAT -> 100k -> VP
    nx, ny = X["VP"], 36                                     # juncao no pino VP
    c += fio([(xb, cy0), (xb, 96), (X["D35"] - 4, 96), (X["D35"] - 4, ny)], LARANJA, 1.6) + rot(xb + 2, 104, "BAT (até 8,4 V)", 3.4, LARANJA, "start", 800)
    c += resistor(X["D35"] - 4, ny, nx, ny, "100 kΩ", dy=-3.6)
    c += fio([(nx, YP + 2), (nx, ny)], "#6B7280", 0.9)
    # 22k e 100 nF: do VP para a barra preta
    c += resistor(nx, ny, nx, 74, "22 kΩ", dx=-12, dy=1)
    xc = nx + 14
    c += fio([(nx, ny), (xc, ny), (xc, 52)], "#6B7280", 0.7) + fio([(xc, 60), (xc, 74)], "#6B7280", 0.7)
    c += f'<ellipse cx="{xc}" cy="56" rx="4.2" ry="3.6" fill="#F59E0B" stroke="#92400E" stroke-width="0.4"/>' + rot(xc + 6, 57.2, "100 nF", 3.6, "#92400E", "start", 800)
    c += ponto(nx, ny, "#111827", 1.6) + ponto(nx, 74, PRETO, 1.6) + ponto(xc, 74, PRETO, 1.6)
    # 100 uF opcional entre VIN e GND
    x1, x2 = X["VIN"], X["GND"]
    c += fio([(x1, YP + 2), (x1, 44)], "#6B7280", 0.7) + fio([(x2, YP + 2), (x2 + 0, 44)], "#6B7280", 0.7)
    c += f'<rect x="{x1 - 3}" y="44" width="{x2 - x1 + 6}" height="9" rx="3" fill="#1D4ED8" stroke="#111" stroke-width="0.4"/><rect x="{x2 - 1}" y="44" width="3" height="9" fill="#E5E7EB"/>'
    c += rot(x1 - 2.6, 49.8, "+", 3.4, "#fff", "start", 800) + rot(x2 + 0.5, 49.8, "−", 3.4, "#111", "middle", 800) + rot((x1 + x2) / 2 + 5, 60, "100 µF (opcional)", 3.0, "#1D4ED8", peso=700)
    # numeros que batem com o texto do passo
    for n, (x, y) in [(1, (14, 92)), (2, (xg - 5, 80)), (3, (X["D35"] - 11, ny - 7)), (4, (nx - 12, 62)), (5, (X["GND"] + 15, 48))]:
        c += bolinha(x, y, n, 3.4, "#111827")
    c += rot(X["EN"] + 36, 129, "desenho ampliado, fora de escala", 2.8, "#6B7280", "end", 500)
    return svg((0, -16, X["EN"] + 40, 148), c)

# ================================================================== VERSAO B: passo do buzzer (ampliado, fora de escala)
def buzzer_zoom():
    """buzzer visto pelo lado das pernas, com o diodo entre as duas pernas, o transistor e os resistores"""
    c = ""
    bx, by = 60, 52                                     # centro do buzzer
    pp, pn = (bx - 14, by), (bx + 14, by)               # perna + e perna -
    c += f'<circle cx="{bx}" cy="{by}" r="26" fill="#1F2937"/>' + rot(bx, by - 17, "BUZZER", 4.4, "#fff", peso=800) + rot(bx, by - 12, "visto pelo lado das pernas", 2.8, "#D1D5DB", peso=500)
    c += f'<circle cx="{pp[0]}" cy="{pp[1]}" r="2.6" fill="#E5E7EB" stroke="#111" stroke-width="0.4"/><circle cx="{pn[0]}" cy="{pn[1]}" r="2.6" fill="#E5E7EB" stroke="#111" stroke-width="0.4"/>'
    c += rot(pp[0], pp[1] - 4.5, "+", 6, "#F87171", peso=900) + rot(pn[0], pn[1] - 4.5, "−", 6, "#E5E7EB", peso=900)
    # diodo: corpo de vidro laranja com faixa preta do lado +
    dy = by + 20
    c += fio([pp, (pp[0], dy)], "#9CA3AF", 0.9) + fio([pn, (pn[0], dy)], "#9CA3AF", 0.9)
    c += f'<rect x="{pp[0] + 5}" y="{dy - 3.2}" width="{pn[0] - pp[0] - 10}" height="6.4" rx="3" fill="#FDBA74" stroke="#9A3412" stroke-width="0.5"/>'
    c += f'<rect x="{pp[0] + 6.5}" y="{dy - 3.2}" width="3.2" height="6.4" fill="#111827"/>'
    c += fio([(pp[0], dy), (pp[0] + 5, dy)], "#9CA3AF", 0.9) + fio([(pn[0] - 5, dy), (pn[0], dy)], "#9CA3AF", 0.9)
    c += ponto(pp[0], dy, "#111827", 1.4) + ponto(pn[0], dy, "#111827", 1.4)
    c += rot(bx + 2, dy + 11, "diodo 1N4148: faixa PRETA no lado +", 3.6, "#9A3412", peso=800)
    # + do buzzer -> 100 ohm -> VIN
    x100 = 6
    c += fio([pp, (pp[0] - 8, pp[1] - 14), (x100 + 8, pp[1] - 14)], "#9CA3AF", 0.9)
    c += (f'<rect x="{x100 + 8 - 13}" y="{pp[1] - 14 - 2.2}" width="12" height="4.4" rx="1.8" fill="#FDE68A" stroke="#92400E" stroke-width="0.4"/>'
          + rot(x100 + 1, pp[1] - 19, "100 Ω", 3.6, "#92400E", peso=800))
    c += fio([(x100 - 5, pp[1] - 14), (x100 - 5, 6), (x100 + 50, 6)], VERM, 1.5) + rot(x100 + 52, 7.3, "fio até o pino VIN (5 V)", 3.6, VERM, "start", 800)
    # transistor BC337 (face lisa para voce): C B E
    tx, ty = 150, 40
    c += f'<path d="M {tx - 14},{ty} a 14,14 0 0 1 28,0 z" fill="#111827"/>' + rot(tx, ty - 5, "BC337", 3.8, "#fff", peso=800) + rot(tx, ty - 1.2, "face lisa", 2.4, "#D1D5DB", peso=500)
    pinos = {"C": tx - 8, "B": tx, "E": tx + 8}
    for n, x in pinos.items():
        c += fio([(x, ty), (x, ty + 16)], "#9CA3AF", 1.0) + f'<text x="{x}" y="{ty + 8}" font-size="5" text-anchor="middle" fill="{VERDE}" font-weight="900" stroke="#fff" stroke-width="1.2" paint-order="stroke">{n}</text>'
    # - do buzzer -> coletor
    c += fio([pn, (pn[0] + 10, pn[1]), (pn[0] + 10, ty + 30), (pinos["C"], ty + 30), (pinos["C"], ty + 16)], AZUL, 1.5)
    # base -> 1k -> D25
    c += fio([(pinos["B"], ty + 16), (pinos["B"], ty + 40)], "#9CA3AF", 0.9)
    c += f'<rect x="{pinos["B"] - 2.2}" y="{ty + 40}" width="4.4" height="12" rx="1.8" fill="#FDE68A" stroke="#92400E" stroke-width="0.4"/>' + rot(pinos["B"] - 4, ty + 48, "1 kΩ", 3.6, "#92400E", "end", 800)
    c += fio([(pinos["B"], ty + 52), (pinos["B"], ty + 62), (pinos["B"] + 6, ty + 62)], ROXO, 1.5) + rot(pinos["B"] + 8, ty + 63.3, "fio até o pino D25", 3.6, ROXO, "start", 800)
    # emissor -> GND
    c += fio([(pinos["E"], ty + 16), (pinos["E"], ty + 28), (pinos["E"] + 14, ty + 28)], PRETO, 1.5) + rot(pinos["E"] + 16, ty + 29.3, "fio preto (GND)", 3.6, PRETO, "start", 800)
    # numeros que batem com o texto
    for n, (x, y) in [(1, (x100 + 14, pp[1] - 23)), (2, (pn[0] + 16, pn[1] + 18)), (3, (pinos["B"] + 8, ty + 46)), (4, (pinos["E"] + 22, ty + 20)), (5, (bx - 30, dy + 4))]:
        c += bolinha(x, y, n, 3.4, "#111827")
    c += rot(205, 112, "desenho ampliado, fora de escala", 2.8, "#6B7280", "end", 500)
    return svg((-4, -2, 212, 112), c)
