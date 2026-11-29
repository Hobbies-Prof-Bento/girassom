#!/usr/bin/env python3
"""
Gera a placa (KiCad 7+) do Girassom a partir da netlist abaixo, roteia sozinha (roteador em
grade, 2 camadas) e salva girassom.kicad_pcb.

Uso:  python3 pcb/gerar_pcb.py        (precisa do modulo 'pcbnew' do KiCad 7 ou superior)

As posicoes dos botoes, LEDs do anel, encoder, buzzer e furos vem de comum/geometria.py, a mesma
fonte usada pela caixa impressa: por isso a placa e a caixa sempre coincidem.

Coordenadas "mecanicas": origem no centro, X para a direita, Y para cima (vista de cima, lado dos
componentes). No KiCad: x = 84 + X, y = 60 - Y.
"""
import heapq, math, os, sys
import pcbnew

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "comum"))
import geometria as G

SAIDA = os.path.join(AQUI, "girassom.kicad_pcb")
OX, OY = 50.0, 50.0                 # deslocamento da placa na folha do KiCad
BW, BH = G.PLACA
TW, CLR = 0.4, 0.2                  # largura de trilha e isolacao
VIA_D, VIA_DR = 0.6, 0.3
GR = 0.635                          # passo da grade do roteador
GX0, GY0 = (BW / 2 - 17.78) % GR, (BH / 2 - 12.7) % GR   # grade alinhada com os pinos do ESP32

def P(x, y): return (BW / 2 + x, BH / 2 - y)    # mecanica -> placa

# tipos de pad: (forma, tamanho x, tamanho y, furo x, furo y)
PADS = {
    "r":   ("c", 1.6, 1.6, 0.8, 0.8),       # resistor, diodo, capacitor
    "rq":  ("q", 1.6, 1.6, 0.8, 0.8),
    "led": ("c", 1.7, 1.7, 0.9, 0.9),
    "ledq": ("q", 1.7, 1.7, 0.9, 0.9),
    "sw":  ("c", 2.3, 2.3, 1.3, 1.3),       # chave tactil 12x12
    "enc": ("c", 2.0, 2.0, 1.0, 1.0),
    "encq": ("q", 2.0, 2.0, 1.0, 1.0),
    "garra": ("o", 3.8, 2.4, 2.8, 1.5),     # garras do encoder (rasgo ao longo de X)
    "esp": ("o", 1.7, 4.4, 1.0, 3.6),       # pino do ESP32: rasgo ao longo de Y -> aceita fileiras de 22,9 a 27,9 mm
    "buz": ("o", 2.9, 1.8, 1.9, 0.9),       # buzzer: aceita pernas a 6,5 ou 7,6 mm
    "to92": ("c", 1.4, 1.4, 0.75, 0.75),
    "to92q": ("q", 1.4, 1.4, 0.75, 0.75),
    "jst": ("c", 1.8, 1.8, 1.0, 1.0),
    "jstq": ("q", 1.8, 1.8, 1.0, 1.0),
}

comps = {}
def comp(ref, valor, pads, baixo=False):
    """pads: lista de (numero, X, Y mecanicos absolutos, tipo, net)"""
    comps[ref] = dict(valor=valor, pads=pads, baixo=baixo)

# ---------------- ESP32 DevKit 30 pinos, POR BAIXO da placa (componentes virados para baixo) ----------------
FILA_EN = ["EN", "VP", "VN", "D34", "D35", "D32", "D33", "D25", "D26", "D27", "D14", "D12", "D13", "GND", "VIN"]
FILA_23 = ["D23", "D22", "TX0", "RX0", "D21", "D19", "D18", "D5", "TX2", "RX2", "D4", "D2", "D15", "GND", "3V3"]
U1_NET = {"VP": "VSENSE", "D34": "ENC_A", "D35": "ENC_B", "D32": "BTN1", "D33": "BTN2", "D25": "BUZ_G", "D26": "LB1_A",
          "D27": "BTN3", "D14": "BTN4", "D13": "ENC_SW", "GND": "GND", "VIN": "+5V", "3V3": "+3V3",
          "D23": "LA1_A", "D22": "LA2_A", "D21": "LA3_A", "D19": "LA4_A", "D18": "LA5_A", "D5": "LA6_A", "TX2": "LA7_A", "RX2": "LA8_A",
          "D4": "LB2_A", "D2": "LB3_A", "D15": "LB4_A"}
GPIO = {"VP": 36, "VN": 39, "D34": 34, "D35": 35, "D32": 32, "D33": 33, "D25": 25, "D26": 26, "D27": 27, "D14": 14, "D12": 12, "D13": 13,
        "D23": 23, "D22": 22, "D21": 21, "D19": 19, "D18": 18, "D5": 5, "TX2": 17, "RX2": 16, "D4": 4, "D2": 2, "D15": 15}
u1 = []
for i, n in enumerate(FILA_EN): u1.append((str(i + 1), -17.78 + 2.54 * i, 12.7, "esp", U1_NET.get(n)))
for i, n in enumerate(FILA_23): u1.append((str(16 + i), -17.78 + 2.54 * i, -12.7, "esp", U1_NET.get(n)))
comp("U1", "ESP32 DevKit 30p (POR BAIXO, em barras femea)", u1, baixo=True)

# ---------------- botoes: chave + 2 LEDs 5 mm + 2 resistores ----------------
R_LED_BOTAO = ["150", "150", "150", "47"]   # vermelho, amarelo, verde (comum, 2 V), azul (3 V)
for i, (bx, by) in enumerate(G.BOTOES):
    n = i + 1
    comp(f"SW{n}", "Chave tactil 12x12x7.3", [("1", bx - 6.25, by + 2.5, "sw", "+3V3"), ("2", bx + 6.25, by - 2.5, "sw", f"BTN{n}"),
                                             ("3", bx + 6.25, by + 2.5, "sw", None), ("4", bx - 6.25, by - 2.5, "sw", None)])
    # v0.4: dois LEDs por botao (LBn em cima, LCn embaixo), no mesmo pino do ESP32, cada um com o seu resistor
    val = R_LED_BOTAO[i]
    for (pre, (dx, dy), rref, rx) in (("LB", G.LEDS_BOTAO[0], f"R{n}", bx - 10.16), ("LC", G.LEDS_BOTAO[1], f"R{18 + n}", bx + 10.16)):
        lx, ly = bx + dx, by + dy
        comp(f"{pre}{n}", "LED 5mm", [("1", lx - 1.27, ly, "ledq", f"LB{n}_A"), ("2", lx + 1.27, ly, "led", f"{pre}{n}_K")])
        comp(rref, val + "R", [("1", rx, by + 3.81, "rq", f"{pre}{n}_K"), ("2", rx, by - 3.81, "r", "GND")])

# ---------------- anel: 8 LEDs 3 mm + resistores ----------------
XR = [48.0, 52.0, 56.0, 60.0]
for k, a in enumerate(G.ANG_ANEL):
    n = k + 1
    ar = math.radians(a); cx, cy = G.R_ANEL * math.cos(ar), G.R_ANEL * math.sin(ar)
    tx, ty = -math.sin(ar), math.cos(ar)
    comp(f"LA{n}", "LED 3mm", [("1", cx + 1.27 * tx, cy + 1.27 * ty, "ledq", f"LA{n}_A"), ("2", cx - 1.27 * tx, cy - 1.27 * ty, "led", f"LA{n}_K")])
    x = XR[k] if k < 4 else -XR[7 - k]
    comp(f"R{4 + n}", "220R", [("1", x, 3.81, "rq", f"LA{n}_K"), ("2", x, -3.81, "r", "GND")])

# ---------------- encoder ----------------
comp("ENC1", "Encoder EC11 eixo 20mm", [("A", -7.5, 2.5, "encq", "ENC_A"), ("C", -7.5, 0.0, "enc", "GND"), ("B", -7.5, -2.5, "enc", "ENC_B"),
                                        ("S1", 7.0, -2.5, "enc", "+3V3"), ("S2", 7.0, 2.5, "enc", "ENC_SW"),
                                        ("MP", 0.0, 5.6, "garra", None), ("MP", 0.0, -5.6, "garra", None)])
comp("R13", "10k", [("1", -64.0, 3.81, "rq", "+3V3"), ("2", -64.0, -3.81, "r", "ENC_A")])
comp("R14", "10k", [("1", -68.0, 3.81, "rq", "+3V3"), ("2", -68.0, -3.81, "r", "ENC_B")])

# ---------------- medicao da bateria ----------------
comp("R15", "100k", [("1", 64.0, 3.81, "rq", "VBAT"), ("2", 64.0, -3.81, "r", "VSENSE")])
comp("R16", "22k", [("1", 68.0, 3.81, "rq", "VSENSE"), ("2", 68.0, -3.81, "r", "GND")])
comp("C1", "100nF", [("1", 72.0, 2.54, "rq", "VSENSE"), ("2", 72.0, -2.54, "r", "GND")])

# ---------------- buzzer ----------------
bzx, bzy = G.BUZZER
comp("BZ1", "Buzzer passivo 12mm", [("1", bzx - 3.525, bzy, "buz", "BUZ_P"), ("2", bzx + 3.525, bzy, "buz", "BUZ_C")])
comp("Q1", "NPN S8050/2N2222 (E B C)", [("1", -20.54, 48.0, "to92q", "GND"), ("2", -18.0, 48.0, "to92", "BUZ_B"), ("3", -15.46, 48.0, "to92", "BUZ_C")])
comp("R17", "1k", [("1", -30.0, 54.0, "rq", "BUZ_G"), ("2", -22.38, 54.0, "r", "BUZ_B")])
comp("R18", "100R", [("1", 12.0, 47.0, "rq", "+5V"), ("2", 19.62, 47.0, "r", "BUZ_P")])
comp("D1", "1N4148", [("1", 12.0, 54.5, "rq", "BUZ_P"), ("2", 19.62, 54.5, "r", "BUZ_C")])

# ---------------- alimentacao ----------------
comp("C2", "100uF 10V", [("1", 18.73, -52.0, "rq", "+5V"), ("2", 21.27, -52.0, "r", "GND")])
comp("J1", "JST-XH 3p (POR BAIXO): 5V GND VBAT", [("1", -2.5, -53.0, "jstq", "+5V"), ("2", 0.0, -53.0, "jst", "GND"), ("3", 2.5, -53.0, "jst", "VBAT")], baixo=True)

FUROS = [P(*t) for t in G.TORRES]       # M3, iguais as torres da tampa
FURO_KEEP = 3.6

# ----------------------------------------------------------------------------------------
# Roteador em grade (Dijkstra), 2 camadas, movimentos ortogonais, vias com custo
# ----------------------------------------------------------------------------------------
NX, NY = int((BW - GX0) / GR) + 1, int((BH - GY0) / GR) + 1
def cell_xy(i, j): return GX0 + i * GR, GY0 + j * GR
def xy_cell(x, y): return int(round((x - GX0) / GR)), int(round((y - GY0) / GR))

pads = []      # (x, y, [circulos (dx,dy,r)], net, ref, num)
for ref, c in comps.items():
    for (num, mx, my, tipo, net) in c["pads"]:
        forma, sx, sy, fx, fy = PADS[tipo]
        x, y = P(mx, my)
        if forma == "c": circ = [(0, 0, sx / 2 + 0.03)]
        elif forma == "q": circ = [(0, 0, sx / 2 * 1.42 + 0.03)]
        else:
            r = min(sx, sy) / 2 + 0.05; comp_ = max(sx, sy) / 2 - min(sx, sy) / 2; n = max(2, int(2 * comp_ / 0.4) + 1)
            circ = [((-comp_ + 2 * comp_ * k / (n - 1)) if sx > sy else 0, (-comp_ + 2 * comp_ * k / (n - 1)) if sy >= sx else 0, r) for k in range(n)]
        pads.append((x, y, circ, net, ref, num))

occ = [[[None] * NY for _ in range(NX)] for _ in range(2)]
BLOQ = "#"
for L in range(2):
    for i in range(NX):
        for j in range(NY):
            x, y = cell_xy(i, j)
            # borda (com os cantos arredondados)
            dx = max(0, G.R_PLACA - x, x - (BW - G.R_PLACA)); dy = max(0, G.R_PLACA - y, y - (BH - G.R_PLACA))
            if x < 0.9 or y < 0.9 or x > BW - 0.9 or y > BH - 0.9 or math.hypot(dx, dy) > G.R_PLACA - 0.9:
                occ[L][i][j] = BLOQ
            for fx, fy in FUROS:
                if math.hypot(x - fx, y - fy) < FURO_KEEP: occ[L][i][j] = BLOQ

pad_cells_trilha, pad_cells_via = {}, {}
for (px, py, circ, net, ref, num) in pads:
    for (cdx, cdy, r) in circ:
        for rr_, dic in ((r + CLR + TW / 2, pad_cells_trilha), (r + CLR + VIA_D / 2, pad_cells_via)):
            i0, j0 = xy_cell(px + cdx - rr_, py + cdy - rr_); i1, j1 = xy_cell(px + cdx + rr_, py + cdy + rr_)
            for i in range(max(0, i0 - 1), min(NX, i1 + 2)):
                for j in range(max(0, j0 - 1), min(NY, j1 + 2)):
                    x, y = cell_xy(i, j)
                    if math.hypot(x - px - cdx, y - py - cdy) < rr_:
                        dic.setdefault((i, j), set()).add(net if net else f"__{ref}{num}__")

def livre_trilha(L, i, j, net):
    o = occ[L][i][j]
    if o is not None and o != net: return False
    s = pad_cells_trilha.get((i, j))
    if s and (s - {net}): return False
    return True

def livre_via(i, j, net):
    s = pad_cells_via.get((i, j))
    if s and (s - {net}): return False
    for L in range(2):
        for di, dj in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = i + di, j + dj
            if not (0 <= a < NX and 0 <= b < NY): return False
            o = occ[L][a][b]
            if o is not None and o != net: return False
    return True

nets = {}
for p in pads:
    if p[3]: nets.setdefault(p[3], []).append(p)

trilhas, vias = [], []

def rotear_net(net, plist):
    alvos = [xy_cell(p[0], p[1]) for p in plist]
    arvore = set()
    for L in range(2): arvore.add((L,) + alvos[0]); occ[L][alvos[0][0]][alvos[0][1]] = net
    restantes = list(range(1, len(plist)))
    while restantes:
        objetivo = {}
        for k in restantes:
            for L in range(2): objetivo[(L,) + alvos[k]] = k
        dist = {s: 0 for s in arvore}; prev = {}
        h = [(0, s) for s in arvore]; heapq.heapify(h)
        achou = None
        while h:
            d, s = heapq.heappop(h)
            if dist.get(s, 1e18) < d: continue
            if s in objetivo and s not in arvore: achou = s; break
            L, i, j = s
            viz = []
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a, b = i + di, j + dj
                if 0 <= a < NX and 0 <= b < NY and (livre_trilha(L, a, b, net) or (L, a, b) in objetivo):
                    viz.append(((L, a, b), 1 if L == 1 else 1.15))    # leve preferencia pela camada de baixo
            if livre_via(i, j, net): viz.append(((1 - L, i, j), 14))
            for t, c in viz:
                nd = d + c
                if nd < dist.get(t, 1e18): dist[t] = nd; prev[t] = s; heapq.heappush(h, (nd, t))
        if achou is None: raise RuntimeError(f"Nao consegui rotear a net {net}")
        k = objetivo[achou]
        caminho = [achou]
        while caminho[-1] in prev and caminho[-1] not in arvore: caminho.append(prev[caminho[-1]])
        caminho.reverse()
        for a, b in zip(caminho, caminho[1:]):
            if a[0] != b[0]:
                x, y = cell_xy(a[1], a[2]); vias.append((x, y, net))
                for L in range(2):
                    for di, dj in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                        if occ[L][a[1] + di][a[2] + dj] is None: occ[L][a[1] + di][a[2] + dj] = net
            else:
                x1, y1 = cell_xy(a[1], a[2]); x2, y2 = cell_xy(b[1], b[2])
                trilhas.append((a[0], x1, y1, x2, y2, net))
        for s in caminho: occ[s[0]][s[1]][s[2]] = net; arvore.add(s)
        for L in range(2): arvore.add((L,) + alvos[k]); occ[L][alvos[k][0]][alvos[k][1]] = net
        restantes.remove(k)
    for p, a in zip(plist, alvos):      # tocos do centro do pad ate a celula da grade
        x, y = cell_xy(*a)
        if abs(x - p[0]) > 1e-6 or abs(y - p[1]) > 1e-6: trilhas.append((0, p[0], p[1], x, y, net)); trilhas.append((1, p[0], p[1], x, y, net))

def comprimento(net):
    ps = nets[net]; xs = [p[0] for p in ps]; ys = [p[1] for p in ps]
    return (max(xs) - min(xs)) + (max(ys) - min(ys)) + (1000 if net == "GND" else 0) + (500 if net == "+3V3" else 0)

ordem = sorted(nets, key=comprimento)
for net in ordem:
    if len(nets[net]) > 1: rotear_net(net, nets[net])
print("roteadas:", len(ordem), "nets,", len(trilhas), "segmentos,", len(vias), "vias")

def junta(segs):
    out = []; por = {}
    for s in segs: por.setdefault((s[0], s[5]), []).append(s)
    for (L, net), lst in por.items():
        hs, vs = {}, {}
        for (_, x1, y1, x2, y2, _) in lst:
            if abs(y1 - y2) < 1e-9 and abs(x1 - x2) > 1e-9: hs.setdefault(round(y1, 4), []).append((min(x1, x2), max(x1, x2)))
            elif abs(x1 - x2) < 1e-9 and abs(y1 - y2) > 1e-9: vs.setdefault(round(x1, 4), []).append((min(y1, y2), max(y1, y2)))
            else: out.append((L, x1, y1, x2, y2, net))
        for y, iv in hs.items():
            iv.sort(); a, b = iv[0]
            for c, d in iv[1:]:
                if c <= b + 1e-6: b = max(b, d)
                else: out.append((L, a, y, b, y, net)); a, b = c, d
            out.append((L, a, y, b, y, net))
        for x, iv in vs.items():
            iv.sort(); a, b = iv[0]
            for c, d in iv[1:]:
                if c <= b + 1e-6: b = max(b, d)
                else: out.append((L, x, a, x, b, net)); a, b = c, d
            out.append((L, x, a, x, b, net))
    return out
trilhas = junta(trilhas)

# ----------------------------------------------------------------------------------------
# Monta a placa no KiCad
# ----------------------------------------------------------------------------------------
def V(x, y): return pcbnew.VECTOR2I(pcbnew.FromMM(OX + x), pcbnew.FromMM(OY + y))
def mm(v): return pcbnew.FromMM(v)

board = pcbnew.BOARD()
ds = board.GetDesignSettings()
ds.m_TrackMinWidth = mm(0.25); ds.m_MinClearance = mm(0.2); ds.m_ViasMinSize = mm(0.5); ds.m_MinThroughDrill = mm(0.3)
ds.SetCopperLayerCount(2)
netinfo = {}
for net in sorted(nets):
    ni = pcbnew.NETINFO_ITEM(board, net); board.Add(ni); netinfo[net] = ni

def linha(layer, x1, y1, x2, y2, w=0.15):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(V(x1, y1)); s.SetEnd(V(x2, y2)); s.SetLayer(layer); s.SetWidth(mm(w)); board.Add(s)
def circulo(x, y, r, layer, wd=0.15):
    c = pcbnew.PCB_SHAPE(board); c.SetShape(pcbnew.SHAPE_T_CIRCLE); c.SetCenter(V(x, y)); c.SetEnd(V(x + r, y))
    c.SetLayer(layer); c.SetWidth(mm(wd)); board.Add(c)
def retangulo(x, y, w, h, layer, wd=0.15):
    linha(layer, x - w/2, y - h/2, x + w/2, y - h/2, wd); linha(layer, x + w/2, y - h/2, x + w/2, y + h/2, wd)
    linha(layer, x + w/2, y + h/2, x - w/2, y + h/2, wd); linha(layer, x - w/2, y + h/2, x - w/2, y - h/2, wd)
def texto(layer, s, x, y, h=1.2, ang=0):
    t = pcbnew.PCB_TEXT(board); t.SetText(s); t.SetPosition(V(x, y)); t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(mm(h), mm(h))); t.SetTextThickness(mm(h * 0.15))
    if ang: t.SetTextAngleDegrees(ang)
    if layer == pcbnew.B_SilkS: t.SetMirrored(True)
    board.Add(t)

r = G.R_PLACA
for (x1, y1, x2, y2) in [(r, 0, BW - r, 0), (BW, r, BW, BH - r), (BW - r, BH, r, BH), (0, BH - r, 0, r)]: linha(pcbnew.Edge_Cuts, x1, y1, x2, y2, 0.1)
for (cx, cy, a0) in ((r, r, 180), (BW - r, r, 270), (BW - r, BH - r, 0), (r, BH - r, 90)):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1))
    s.SetCenter(V(cx, cy)); s.SetStart(V(cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))))
    s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(90, pcbnew.DEGREES_T)); board.Add(s)

def novo_fp(ref, valor, x, y):
    fp = pcbnew.FOOTPRINT(board); fp.SetReference(ref); fp.SetValue(valor)
    fp.SetFPID(pcbnew.LIB_ID("Girassom", ref.rstrip("0123456789")))
    fp.Reference().SetTextSize(pcbnew.VECTOR2I(mm(1.0), mm(1.0))); fp.Reference().SetTextThickness(mm(0.15))
    fp.Value().SetVisible(False)
    fp.SetPosition(V(x, y)); board.Add(fp)
    return fp

REF_POS = {}    # posicao do texto de referencia (placa), preenchido abaixo
for ref, c in comps.items():
    pts = [P(mx, my) for (_, mx, my, _, _) in c["pads"]]
    cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
    fp = novo_fp(ref, c["valor"], cx, cy)
    for (num, mx, my, tipo, net) in c["pads"]:
        forma, sx, sy, fx, fy = PADS[tipo]
        x, y = P(mx, my)
        p = pcbnew.PAD(fp); p.SetNumber(num); p.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
        p.SetShape({"c": pcbnew.PAD_SHAPE_CIRCLE, "q": pcbnew.PAD_SHAPE_RECT, "o": pcbnew.PAD_SHAPE_OVAL}[forma])
        p.SetSize(pcbnew.VECTOR2I(mm(sx), mm(sy)))
        if forma == "o": p.SetDrillShape(pcbnew.PAD_DRILL_SHAPE_OBLONG)
        p.SetDrillSize(pcbnew.VECTOR2I(mm(fx), mm(fy)))
        p.SetLayerSet(pcbnew.PAD.PTHMask())
        fp.Add(p); p.SetPos0(pcbnew.VECTOR2I(mm(x - cx), mm(y - cy))); p.SetPosition(V(x, y))
        if net: p.SetNet(netinfo[net])
    fp.Reference().SetVisible(False)

for i, (x, y) in enumerate(FUROS):
    fp = novo_fp(f"H{i+1}", "M3", x, y); fp.Reference().SetVisible(False)
    p = pcbnew.PAD(fp); p.SetNumber(""); p.SetAttribute(pcbnew.PAD_ATTRIB_NPTH); p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    p.SetSize(pcbnew.VECTOR2I(mm(3.2), mm(3.2))); p.SetDrillSize(pcbnew.VECTOR2I(mm(3.2), mm(3.2)))
    p.SetLayerSet(pcbnew.PAD.UnplatedHoleMask()); fp.Add(p); p.SetPos0(pcbnew.VECTOR2I(0, 0)); p.SetPosition(V(x, y))

for (L, x1, y1, x2, y2, net) in trilhas:
    t = pcbnew.PCB_TRACK(board); t.SetStart(V(x1, y1)); t.SetEnd(V(x2, y2)); t.SetWidth(mm(TW))
    t.SetLayer(pcbnew.F_Cu if L == 0 else pcbnew.B_Cu); t.SetNet(netinfo[net]); board.Add(t)
for (x, y, net) in vias:
    v = pcbnew.PCB_VIA(board); v.SetPosition(V(x, y)); v.SetWidth(mm(VIA_D)); v.SetDrill(mm(VIA_DR))
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(netinfo[net]); board.Add(v)

# ----------------------------------------------------------------------------------------
# Serigrafia: desenhos que ajudam a montar
# ----------------------------------------------------------------------------------------
S, SB = pcbnew.F_SilkS, pcbnew.B_SilkS
def T(s, mx, my, h=1.0, ang=0, layer=S): x, y = P(mx, my); texto(layer, s, x, y, h, ang)
COR = ["VERMELHO", "AMARELO", "VERDE", "AZUL"]
for i, (bx, by) in enumerate(G.BOTOES):
    n = i + 1; x, y = P(bx, by)
    retangulo(x, y, 12.4, 12.4, S)
    for (dx, dy) in G.LEDS_BOTAO:
        lx, ly = P(bx + dx, by + dy); circulo(lx, ly, 2.9, S); T("+", bx - 4.6, by + dy, 1.3)
    T(f"BOTAO {n}  SW{n}", bx, by + 14.6, 1.0); T(f"LB{n} LC{n} {COR[i]}", bx, by - 14.6, 1.0)
    for (rref, rx, tx) in ((f"R{n}", bx - 10.16, bx - 12.6), (f"R{18 + n}", bx + 10.16, bx + 12.6)):
        T(f"{rref} {R_LED_BOTAO[i]}", tx, by, 0.9, 90)
        rx1, ry1 = P(rx, by + 3.81); rx2, ry2 = P(rx, by - 3.81); linha(S, rx1, ry1 + 1.1, rx2, ry2 - 1.1, 0.3)
for k, a in enumerate(G.ANG_ANEL):
    n = k + 1; ar = math.radians(a)
    x, y = P(G.R_ANEL * math.cos(ar), G.R_ANEL * math.sin(ar)); circulo(x, y, 1.75, S)
    T(str(n), 37.6 * math.cos(ar), 37.6 * math.sin(ar), 1.3)
    tx, ty = -math.sin(ar), math.cos(ar)
    T("+", G.R_ANEL * math.cos(ar) + 3.1 * tx, G.R_ANEL * math.sin(ar) + 3.1 * ty, 0.9)
    xr = XR[k] if k < 4 else -XR[7 - k]
    T(f"R{4+n}", xr, 6.0, 0.8, 90); a1 = P(xr, 3.81); a2 = P(xr, -3.81); linha(S, a1[0], a1[1] + 1.1, a2[0], a2[1] - 1.1, 0.3)
cx0, cy0 = P(0, 0)
circulo(cx0, cy0, 25.0, S, 0.12); circulo(cx0, cy0, 40.0, S, 0.12)      # onde o anel de luz apoia
retangulo(cx0, cy0, 12.4, 13.2, S); T("ENC1", 0, 8.6, 0.9)
T("ANEL DE LUZ: so os LEDs 1 a 8 aqui dentro", 0, -41.6, 0.9)
for (ref, xr, lab) in (("R13", -64.0, "10k"), ("R14", -68.0, "10k"), ("R15", 64.0, "100k"), ("R16", 68.0, "22k")):
    T(f"{ref} {lab}", xr, 7.4, 0.8, 90); a1 = P(xr, 3.81); a2 = P(xr, -3.81); linha(S, a1[0], a1[1] + 1.1, a2[0], a2[1] - 1.1, 0.3)
T("C1", 72.0, 4.8, 0.8); T("100n", 72.0, -4.8, 0.8)
bx_, by_ = P(*G.BUZZER); circulo(bx_, by_, 6.1, S); circulo(bx_, by_, 7.7, S, 0.1); T("+", bzx - 3.5, bzy + 2.6, 1.2); T("BZ1", bzx, bzy - 3.0, 0.9)
T("Q1  E B C", -18.0, 45.4, 0.9); T("R17 1k", -26.2, 56.2, 0.9); T("R18 100R", 15.8, 44.9, 0.9); T("D1 |<", 15.8, 56.6, 0.9)
for (xa, ya) in ((-30.0, 54.0), (12.0, 47.0), (12.0, 54.5)): a1 = P(xa, ya); linha(S, a1[0] + 1.1, a1[1], a1[0] + 6.52, a1[1], 0.3)
T("C2 +", 15.6, -52.0, 1.0); c2 = P(20.0, -52.0); circulo(c2[0], c2[1], 3.3, S)
T("J1 por baixo", 0, -50.2, 0.9); T("5V GND BAT", 0, -56.0, 0.9)
T(f"GIRASSOM PCB v{G.VERSAO}", 0, 42.8, 1.1)
# lado de baixo: ESP32 e J1
ex, ey = P(0, 0); retangulo(ex, ey, 52, 28.5, SB, 0.12)
T("ESP32 DevKit 30 pinos AQUI (lado de baixo)", 0, 5.0, 1.1, layer=SB); T("antena", -21.5, 0, 1.0, 90, layer=SB); T("USB", 22.5, 0, 1.0, 90, layer=SB)
T("solde as barras femea ja encaixadas no ESP32", 0, -5.0, 0.9, layer=SB)
for i, n in enumerate(FILA_EN): T(n, -17.78 + 2.54 * i, 17.4, 0.8, 90, layer=SB)
for i, n in enumerate(FILA_23): T(n, -17.78 + 2.54 * i, -17.4, 0.8, 90, layer=SB)
jx, jy = P(0, -53); retangulo(jx, jy, 10, 6, SB)
T("5V", -2.5, -57.6, 0.9, layer=SB); T("GND", 0.4, -48.6, 0.9, layer=SB); T("BAT", 3.4, -57.6, 0.9, layer=SB)
T(f"GIRASSOM PCB v{G.VERSAO}  {G.DATA}  lado de baixo", 0, 44.0, 1.1, layer=SB)

pcbnew.SaveBoard(SAIDA, board)
print("salvo:", SAIDA)
pcbnew.WriteDRCReport(pcbnew.LoadBoard(SAIDA), os.path.join(AQUI, "drc_relatorio.txt"), pcbnew.EDA_UNITS_MILLIMETRES, True)

# tabela de pinos para a documentacao e o firmware
with open(os.path.join(AQUI, "pinos.md"), "w") as f:
    f.write("| Pino do DevKit | GPIO | Ligado em |\n|---|---|---|\n")
    for n in FILA_EN + FILA_23:
        if n in U1_NET: f.write(f"| {n} | {GPIO.get(n, '')} | {U1_NET[n]} |\n")

# posicoes dos componentes para as figuras do manual
import json
with open(os.path.join(AQUI, "componentes.json"), "w") as f:
    json.dump({ref: {"valor": c["valor"], "baixo": c["baixo"], "pads": [[n, x, y, PADS[t][0], PADS[t][1], PADS[t][2], net] for (n, x, y, t, net) in c["pads"]]} for ref, c in comps.items()}, f, indent=1)
