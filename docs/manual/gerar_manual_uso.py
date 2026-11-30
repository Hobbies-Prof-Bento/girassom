#!/usr/bin/env python3
"""Gera o MANUAL DE USO do Girassom (para quem cuida da crianca, nao para quem monta):
   html/manual_uso.html (abre direto no navegador, com botao de imprimir) e html/_pagina_manual_uso.html (para publicar).
   O PDF sai com:  node gerar_pdf_uso.js
   Os desenhos sao SVG feitos aqui, a partir das posicoes de comum/geometria.py.
   O comportamento descrito (sons, luzes, menu, bateria) segue firmware/src/main.cpp: mudou o firmware, confira este texto."""
import os, sys, math
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import gerar_manuais as GM
from manual_lib import G, esc, bolinha

VERSAO = G.VERSAO
SAIDA = GM.SAIDA
CORB = GM.CORB                                   # cores dos botoes 1 a 4
CLARO = ["#FCA5A5", "#FCD34D", "#86EFAC", "#93C5FD"]
NOMEB = GM.NOMEB
SIMB = GM.SIMB

# =====================================================================================================================
#                                                    DESENHOS (mm, vista de cima, origem no centro, y para longe da crianca)
# =====================================================================================================================
LARG, PROF, RAIO = 200.0, 150.0, 28.0

def _simbolo(i, x, y, cor):
    if i == 0: return f'<circle cx="{x}" cy="{y}" r="7" fill="none" stroke="{cor}" stroke-width="2"/>'
    if i == 1:
        p = []
        for k in range(10):
            r = 8 if k % 2 == 0 else 3.4; a = math.radians(-90 + 36 * k); p.append(f"{x + r * math.cos(a):.2f},{y + r * math.sin(a):.2f}")
        return f'<polygon points="{" ".join(p)}" fill="none" stroke="{cor}" stroke-width="1.8" stroke-linejoin="round"/>'
    if i == 2: return f'<polygon points="{x},{y - 7.5} {x + 7.5},{y + 5.5} {x - 7.5},{y + 5.5}" fill="none" stroke="{cor}" stroke-width="2" stroke-linejoin="round"/>'
    return f'<rect x="{x - 6}" y="{y - 6}" width="12" height="12" fill="none" stroke="{cor}" stroke-width="2"/>'

def _arco(r0, r1, a0, a1):
    """setor de coroa entre os angulos a0 e a1 (graus, sentido matematico), em coordenadas SVG (y para baixo)"""
    def P(r, a): return r * math.cos(math.radians(a)), -r * math.sin(math.radians(a))
    x0, y0 = P(r1, a0); x1, y1 = P(r1, a1); x2, y2 = P(r0, a1); x3, y3 = P(r0, a0)
    return f"M{x0:.2f},{y0:.2f} A{r1},{r1} 0 0 0 {x1:.2f},{y1:.2f} L{x2:.2f},{y2:.2f} A{r0},{r0} 0 0 1 {x3:.2f},{y3:.2f} Z"

def seta_giro(r=24.5, a0=200, a1=-20, cor="#111827", dupla=False):
    """seta curva em volta do giratorio (sentido horario de a0 para a1)"""
    def P(a): return r * math.cos(math.radians(a)), -r * math.sin(math.radians(a))
    x0, y0 = P(a0); x1, y1 = P(a1)
    d = f"M{x0:.2f},{y0:.2f} A{r},{r} 0 0 1 {x1:.2f},{y1:.2f}"
    def ponta(a, s):
        x, y = P(a); t = math.radians(a - 90 * s)          # tangente
        tx, ty = math.cos(t), -math.sin(t); nx, ny = -ty, tx
        return f'<polygon points="{x + tx * 4:.2f},{y + ty * 4:.2f} {x + nx * 2.8:.2f},{y + ny * 2.8:.2f} {x - nx * 2.8:.2f},{y - ny * 2.8:.2f}" fill="{cor}"/>'
    return f'<path d="{d}" fill="none" stroke="{cor}" stroke-width="1.6"/>' + ponta(a1, 1) + (ponta(a0, -1) if dupla else "")

def nota_musical(x, y, cor="#111827", t=9):
    return f'<text x="{x}" y="{y}" font-size="{t}" text-anchor="middle" fill="{cor}" font-family="Segoe UI Symbol,DejaVu Sans,Arial">♪</text>'

def cima(bot=None, anel=None, marcas=(), extra="", giro=False, giro_duplo=False, apertado=(), notas=(), titulo="", margem=8, sem_numeros=False):
    """vista de cima. bot: {i: 'aceso'|'fraco'} ; anel: {k: 'aceso'|'fraco'} (k de 0 a 7 = luz 1 a 8);
       marcas: [(n, x, y, cor)] em mm (y para cima); apertado: botoes com uma mao/seta 'segure'"""
    bot = bot or {}; anel = anel or {}
    m = margem; vb = (-LARG / 2 - m, -PROF / 2 - m, LARG + 2 * m, PROF + 2 * m)
    s = [f'<svg viewBox="{vb[0]} {vb[1]} {vb[2]} {vb[3]}" xmlns="http://www.w3.org/2000/svg" font-family="Inter,Arial,sans-serif" role="img" aria-label="{esc(titulo)}">',
         '<defs><filter id="brilho" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="3.2"/></filter></defs>',
         f'<rect x="{-LARG / 2}" y="{-PROF / 2}" width="{LARG}" height="{PROF}" rx="{RAIO}" fill="#F6C9D5" stroke="#B9798C" stroke-width="1"/>',
         f'<rect x="{-LARG / 2 + 5}" y="{-PROF / 2 + 5}" width="{LARG - 10}" height="{PROF - 10}" rx="{RAIO - 5}" fill="none" stroke="#E7A9BA" stroke-width="0.6"/>']
    # furinhos do som
    bx, by = G.BUZZER
    for dx in (-6, -3, 0, 3, 6):
        for dy in (-1.6, 1.6):
            if abs(dx) == 6 and dy > 0: continue
            s.append(f'<circle cx="{bx + dx}" cy="{-(by + dy)}" r="0.85" fill="#8C5A68"/>')
    # anel: 8 janelas
    for k, a in enumerate(G.ANG_ANEL):
        est = anel.get(k)
        if est:
            cor = "#FFC21A" if est == "aceso" else "#FFE08A"
            if est == "aceso": s.append(f'<path d="{_arco(28.5, 36.5, a - 17, a + 17)}" fill="#FFB800" opacity=".7" filter="url(#brilho)"/>')
            s.append(f'<path d="{_arco(29.5, 35.5, a - 15, a + 15)}" fill="{cor}" stroke="#9A6B00" stroke-width="0.5"/>')
        else:
            s.append(f'<path d="{_arco(29.5, 35.5, a - 15, a + 15)}" fill="#FFF6E0" stroke="#C99AA8" stroke-width="0.5"/>')
        if not sem_numeros:
            x, y = 41 * math.cos(math.radians(a)), -41 * math.sin(math.radians(a))
            s.append(f'<text x="{x:.1f}" y="{y + 1.6:.1f}" font-size="4.6" text-anchor="middle" fill="#7A4556" font-weight="700">{k + 1}</text>')
    # giratorio
    s.append('<circle cx="0" cy="0" r="18" fill="#F5C518" stroke="#A47E00" stroke-width="0.8"/>')
    for k in range(12):
        a = math.radians(15 + 30 * k); s.append(f'<circle cx="{17.2 * math.cos(a):.2f}" cy="{17.2 * math.sin(a):.2f}" r="1.6" fill="#E0AE00"/>')
    s.append('<circle cx="0" cy="0" r="13" fill="#FFD43B" stroke="#C99A00" stroke-width="0.5"/><circle cx="0" cy="-9" r="1.4" fill="#A47E00"/>')
    if giro: s.append(seta_giro(dupla=giro_duplo))
    # botoes
    for i, (x, y) in enumerate(G.BOTOES):
        y = -y; est = bot.get(i)
        if est == "aceso": s.append(f'<circle cx="{x}" cy="{y}" r="23" fill="{CORB[i]}" opacity=".55" filter="url(#brilho)"/>')
        s.append(f'<circle cx="{x}" cy="{y}" r="20" fill="{CORB[i]}" stroke="#1f2937" stroke-width="0.6"/>')
        fundo = {"aceso": CLARO[i], "fraco": "#FFFFFF"}.get(est, "#FBFBFB")
        s.append(f'<circle cx="{x}" cy="{y}" r="16.5" fill="{fundo}" stroke="#d1d5db" stroke-width="0.5"/>')
        if est == "fraco": s.append(f'<circle cx="{x}" cy="{y}" r="16.5" fill="{CLARO[i]}" opacity=".45"/>')
        s.append(_simbolo(i, x, y, "#ffffff" if est == "aceso" else "#C9CDD4"))
    for i in apertado:
        x, y = (0, 0) if i == "g" else (G.BOTOES[i][0], -G.BOTOES[i][1])
        r = 21 if i == "g" else 23.5
        s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#111827" stroke-width="1.6" stroke-dasharray="3 2"/>')
    for n in notas:
        s.append(nota_musical(*n))
    s.append(extra)
    for mk in marcas:
        n, x, y = mk[:3]; cor = mk[3] if len(mk) > 3 else "#111827"
        s.append(bolinha(x, -y, n, 4.8, cor))
    s.append("</svg>")
    return "".join(s)

def fundo_e_lado():
    """vista de baixo (virando o brinquedo para a frente) e lateral direita, lado a lado"""
    s = ['<svg viewBox="-112 -92 372 190" xmlns="http://www.w3.org/2000/svg" font-family="Inter,Arial,sans-serif" role="img" aria-label="Fundo com a chave liga/desliga e lateral direita com a entrada USB-C">']
    # fundo (y do modelo vira y do svg: o que era a frente fica longe)
    s.append(f'<rect x="-100" y="-75" width="200" height="150" rx="{RAIO}" fill="#F6C9D5" stroke="#B9798C" stroke-width="1"/>')
    s.append('<text x="0" y="-5" font-size="9" text-anchor="middle" fill="#B9798C" font-weight="800">GIRASSOM</text>')
    s.append('<text x="0" y="6" font-size="4.6" text-anchor="middle" fill="#B9798C">PETG · uso com supervisão</text>')
    for (x, y, *_r) in G.COLUNAS:
        s.append(f'<circle cx="{x}" cy="{y}" r="3.2" fill="#3b2a30"/><circle cx="{x}" cy="{y}" r="1.3" fill="#8C5A68"/>')
    cx, cy = 40.0, -46.0
    s.append(f'<rect x="{cx - 14}" y="{cy - 11}" width="28" height="22" rx="3" fill="#E9A3B6" stroke="#B9798C"/>')
    s.append(f'<rect x="{cx - 9.7}" y="{cy - 6.5}" width="19.4" height="13" rx="1.5" fill="#222"/>')
    s.append(f'<rect x="{cx - 9}" y="{cy - 5.8}" width="9" height="11.6" fill="#3a3a3a"/><rect x="{cx}" y="{cy - 5.8}" width="9" height="11.6" fill="#555"/>')
    s.append(f'<line x1="{cx - 4.5}" y1="{cy - 3}" x2="{cx - 4.5}" y2="{cy + 3}" stroke="#fff" stroke-width="1.2"/>')
    s.append(f'<circle cx="{cx + 4.5}" cy="{cy}" r="2.6" fill="none" stroke="#fff" stroke-width="1"/>')
    s.append(f'<text x="{cx}" y="{cy + 19}" font-size="7" text-anchor="middle" fill="#7A4556" font-weight="800">LIGA</text>')
    s.append(f'<rect x="99" y="{-34 - 4.8}" width="3" height="9.6" rx="1" fill="#333"/>')
    s.append('<text x="0" y="90" font-size="9" text-anchor="middle" fill="#5B6472" font-weight="700">FUNDO (brinquedo virado)</text>')
    # lateral direita: frente da caixa a esquerda do desenho
    ox = 185; H = 74
    s.append(f'<rect x="{ox - 75}" y="{-H / 2}" width="150" height="{H}" rx="6" fill="#EDB2C2" stroke="#B9798C" stroke-width="1"/>')
    s.append(f'<line x1="{ox - 75}" y1="{-H / 2 + 32}" x2="{ox + 75}" y2="{-H / 2 + 32}" stroke="#C98C9E" stroke-width="0.6"/>')
    ux, uy = ox - 34, H / 2 - 9
    s.append(f'<rect x="{ux - 4.8}" y="{uy - 1.95}" width="9.6" height="3.9" rx="1.6" fill="#222"/>')
    s.append(f'<rect x="{ux - 9}" y="{uy - 5}" width="18" height="10" rx="3" fill="none" stroke="#B9798C" stroke-width="0.6"/>')
    s.append(f'<text x="{ox}" y="{-H / 2 - 5}" font-size="7" text-anchor="middle" fill="#7A4556">em cima: botões e giratório</text>')
    s.append(f'<text x="{ox}" y="90" font-size="9" text-anchor="middle" fill="#5B6472" font-weight="700">LADO DIREITO</text>')
    s.append(f'<text x="{ox - 75}" y="{H / 2 + 8}" font-size="7" fill="#7A4556">frente</text><text x="{ox + 75}" y="{H / 2 + 8}" font-size="7" text-anchor="end" fill="#7A4556">atrás</text>')
    s.append(bolinha(cx, cy - 18, 1, 5.5) + bolinha(-48, 65.5 + 10, 2, 5.5) + bolinha(ux, uy - 14, 3, 5.5))
    s.append("</svg>")
    return "".join(s)

def carregar():
    """lateral direita com o cabo USB-C chegando"""
    H = 74; s = ['<svg viewBox="-90 -55 250 112" xmlns="http://www.w3.org/2000/svg" font-family="Inter,Arial,sans-serif" role="img" aria-label="Cabo USB-C entrando na lateral direita do brinquedo">']
    s.append(f'<rect x="-75" y="{-H / 2}" width="150" height="{H}" rx="6" fill="#EDB2C2" stroke="#B9798C" stroke-width="1"/>')
    ux, uy = -34, H / 2 - 9
    s.append(f'<rect x="{ux - 4.8}" y="{uy - 1.95}" width="9.6" height="3.9" rx="1.6" fill="#222"/>')
    # cabo saindo para a direita por baixo
    s.append(f'<rect x="{ux - 6}" y="{uy + 2}" width="12" height="12" rx="2" fill="#4B5563"/>')
    s.append(f'<path d="M{ux},{uy + 14} C {ux},{uy + 30} 60,{uy + 18} 110,{uy + 10}" fill="none" stroke="#4B5563" stroke-width="3.2" stroke-linecap="round"/>')
    s.append(f'<rect x="110" y="{uy - 6}" width="34" height="26" rx="4" fill="#fff" stroke="#4B5563" stroke-width="1"/>')
    s.append(f'<text x="127" y="{uy + 6}" font-size="6" text-anchor="middle" fill="#111827" font-weight="800">5 V</text><text x="127" y="{uy + 14}" font-size="5" text-anchor="middle" fill="#5B6472">2 A ou mais</text>')
    s.append(f'<text x="0" y="-4" font-size="7" text-anchor="middle" fill="#7A4556" font-weight="700">chave DESLIGADA</text>')
    s.append(f'<text x="0" y="6" font-size="5" text-anchor="middle" fill="#7A4556">(carrega mesmo desligado)</text>')
    s.append("</svg>")
    return "".join(s)

def ordem(seq):
    """numeros da ordem em cima dos botoes (jogo da memoria)"""
    out = ""
    for n, i in enumerate(seq, 1):
        x, y = G.BOTOES[i]; out += bolinha(x + 15, -(y + 15), n, 4.6, "#111827")
    return out

def rotulo(x, y, t, anc="middle", tam=5.4, cor="#111827"):
    return f'<text x="{x}" y="{-y}" font-size="{tam}" text-anchor="{anc}" fill="{cor}" font-weight="700">{esc(t)}</text>'

def S(svg, leg=None): return GM.S(svg, leg)

# =====================================================================================================================
#                                                    PAGINA
# =====================================================================================================================
class ManualUso(GM.Manual):
    def __init__(self): super().__init__("U")
    def html_passo(self, p):
        h = super().html_passo(p)
        return h.replace("<h4>Faça</h4>", "<h4>Como é</h4>").replace("<h4>Confira antes de seguir</h4>", "<h4>Bom saber</h4>")
    def corpo(self, _outro=None):
        nav = "".join(f"<a href='#{s['id']}'>{s['titulo']}</a>" for s in self.secs)
        capa = (f"<header class='capa'><div class='capa-txt'><p class='sobre'>Manual de uso · modelo v{VERSAO}</p>"
                f"<h1>Girassom</h1><p class='sub'>Brinquedo de luzes e sons que cresce com a criança</p>"
                f"<p class='resumo'>Para quem cuida da criança: como ligar, carregar, escolher o jogo, limpar e o que fazer se algo der errado. "
                f"Não precisa abrir a caixa para nada disto.</p>"
                f"<p class='alerta'><b>Antes de tudo.</b> É um brinquedo feito em casa, não um brinquedo certificado. Use sempre com um adulto por perto, "
                f"e carregue a bateria com o brinquedo desligado e longe da criança.</p></div>"
                f"<div class='capa-fig'><img src='img/capa.jpg' alt='O Girassom: caixa rosa com quatro botões redondos coloridos, um botão giratório amarelo no centro e um anel de 8 luzes numeradas'></div></header>")
        corpo = ""
        for s in self.secs:
            corpo += f"<section class='secao' id='{s['id']}'><header class='stit'><h2>{s['titulo']}</h2>" + (f"<p>{s['intro']}</p>" if s["intro"] else "") + "</header>"
            corpo += "".join(self.html_passo(p) for p in s["itens"]) + "</section>"
        rod = (f"<footer class='rodape'>Girassom v{VERSAO} · manual de uso · projeto caseiro, não certificado: use sempre com um adulto por perto. "
               f"Guarde este manual junto com o brinquedo.</footer>")
        return nav, capa + corpo + rod

CSS_USO = """
.vU{ --ver:#B45309; }
.vU .feito{display:none}
.vU .pnum{background:var(--sol)}
.som{display:inline-block;background:#F4EEDC;border-radius:6px;padding:0 .4em;font-weight:600}
.cartao{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:10px;margin-top:6px}
.cartao div{background:var(--sol-claro);border:1px solid #F0D892;border-radius:12px;padding:10px 12px}
.cartao b{display:block;font-size:15px;color:var(--sol-escuro);margin-bottom:2px}
@media print{
  .vU .passo:not(.semfig){break-after:auto}
  .vU .pcorpo{grid-template-columns:minmax(0,.95fr) minmax(0,1.05fr)!important;gap:5mm}
  .vU .ptxt,.vU .passo.largo .ptxt{columns:1}
  .vU .quadro.desenho svg{max-height:62mm}
  .vU .pfigs:has(.fig + .fig){grid-template-columns:1fr}
  .vU .capa{padding-top:14mm}
  .vU .capa .alerta{font-size:10.5pt}
  .vU .cartao{grid-template-columns:1fr 1fr;gap:2.5mm}
  .vU .cartao div{padding:2mm 3mm;font-size:9.5pt}
  .vU .passo.largo .pcorpo{grid-template-columns:1fr!important}
  .vU .passo.largo .quadro.desenho svg{max-height:70mm}
}
"""

def som(t): return f"<span class='som'>{t}</span>"

# =====================================================================================================================
#                                                    CONTEUDO (confira com firmware/src/main.cpp)
# =====================================================================================================================
def monta():
    m = ManualUso()
    B = lambda i: f"<b style='color:{CORB[i]}'>{i + 1} {NOMEB[i]}</b>"
    tab = GM.tabela

    # ------------------------------------------------------------------ 0. GUIA RAPIDO
    m.sec("rapido", "Guia rápido", "O essencial numa página. Os detalhes vêm depois.")
    m.bloco("Em 30 segundos", "<div class='cartao'>"
            "<div><b>Ligar</b>Vire o brinquedo e aperte a chave do fundo, marcada <strong>LIGA</strong>. Toca uma musiquinha que sobe e o anel acende em roda.</div>"
            "<div><b>Desligar</b>A mesma chave, do outro lado. Desligue sempre ao guardar.</div>"
            "<div><b>Dormiu?</b>Depois de 3 minutos parado ele toca uma musiquinha que desce e apaga. Aperte qualquer botão para acordar.</div>"
            "<div><b>Trocar de jogo</b>Segure o giratório apertado junto com o botão 1 (vermelho) e o 4 (azul) por 2 segundos. Gire para escolher e aperte o giratório para sair.</div>"
            "<div><b>Volume</b>No mesmo menu: botão 3 (verde) abaixa, botão 4 (azul) aumenta.</div>"
            "<div><b>Carregar</b>Cabo USB-C de celular na lateral direita, com a chave desligada, longe da criança. Cerca de 3 horas.</div>"
            "<div><b>Bateria fraca</b>O botão vermelho dá piscadinhas de vez em quando. Bateria no fim: 3 bips e ele desliga sozinho.</div>"
            "<div><b>Limpar</b>Pano úmido com sabão neutro, bem torcido. Nunca na água. Nada de álcool no acrílico.</div>"
            "</div>")

    # ------------------------------------------------------------------ 1. SEGURANCA
    m.sec("seguranca", "Segurança", "Leia esta parte inteira uma vez, antes da primeira brincadeira.")
    m.passo("Regras da casa", [], num=False,
            faca=["<b>Sempre com um adulto por perto.</b> É um projeto caseiro: não passou pelos ensaios do Inmetro.",
                  "<b>A partir de 10 meses</b>, e com essa idade só no jogo 1, no colo ou ao lado de um adulto.",
                  "<b>Não deixe no berço</b> nem na cama da criança. Ele é pesado (mais de meio quilo) e tem bateria dentro.",
                  "<b>Não abra a caixa.</b> Os 6 parafusos do fundo protegem a bateria. Só quem montou o brinquedo abre, e com a chave desligada.",
                  "<b>Nunca na água:</b> nada de banho, piscina, chuva ou lavar na torneira.",
                  "<b>Longe do calor:</b> não deixe no sol forte, no carro fechado ou perto de fogão e aquecedor. O plástico amolece e a bateria não gosta de calor."],
            alerta="<b>Pare de usar na hora</b> se a caixa trincar, se um botão ou o giratório ficar solto ou sair, se aparecer qualquer fio ou peça por dentro, "
                   "se esquentar, cheirar a queimado, estufar ou fizer chiado. Desligue a chave, tire da tomada, ponha num lugar alto e fora do alcance e chame quem montou.")
    m.passo("Bateria de lítio", [], num=False,
            faca=["Dentro há duas pilhas recarregáveis de lítio (18650), protegidas por uma placa de proteção e um fusível, atrás de uma tampa parafusada.",
                  "<b>Carregue com a chave desligada</b>, sobre uma mesa (não em sofá, cama ou tapete), longe da criança e com alguém em casa. Não deixe carregando a noite toda.",
                  "Use só carregador de celular de 5 V em bom estado e cabo USB-C sem emendas.",
                  "Depois de uma queda forte, ligue e observe uns minutos antes de entregar de novo: se esquentar ou falhar, aplique a regra do quadro vermelho acima.",
                  "No fim da vida do brinquedo, a bateria vai para um ponto de coleta de pilhas e baterias, nunca para o lixo comum."])
    m.passo("Conferência de cada semana", [], num=False,
            faca=["Puxe com força cada botão e o giratório: nenhum pode sair nem ficar frouxo.",
                  "Olhe a caixa em volta, principalmente os cantos e a emenda do meio: sem trinca, sem fresta aberta.",
                  "Vire o brinquedo: os 6 parafusos continuam lá no fundo dos furos.",
                  "Gire e aperte tudo: cada botão faz clique e volta sozinho."],
            confira=["Achou algum problema? Guarde o brinquedo fora do alcance até quem montou consertar."])

    # ------------------------------------------------------------------ 2. CONHECA
    bx = lambda i: G.BOTOES[i]
    marcas = [(1, -40, 60, CORB[0]), (2, 40, 60, CORB[1]), (3, -40, -60, CORB[2]), (4, 40, -60, CORB[3]),
              (5, -12, -21), (6, 47, 22), (7, 16, 62)]
    m.sec("conheca", "Conheça o Girassom", "Tudo o que a criança toca fica em cima. A chave e a entrada de carga ficam onde ela não alcança fácil.")
    m.passo("Em cima", [S(cima(marcas=marcas, titulo="Vista de cima com os 4 botões, o giratório, o anel de 8 luzes e os furinhos do som"), "Vista de cima, com os furinhos do som para longe da criança.")], num=False,
            extra=GM.legenda([(1, f"botão 1, <b>vermelho</b>, com um círculo", CORB[0]), (2, "botão 2, <b>amarelo</b>, com uma estrela", CORB[1]), (3, "botão 3, <b>verde</b>, com um triângulo", CORB[2]),
                              (4, "botão 4, <b>azul</b>, com um quadrado", CORB[3]), (5, "<b>giratório</b>: gira para os dois lados, com estalinhos, e também aperta como um botão"),
                              (6, "<b>anel de 8 luzes</b>, numeradas de 1 a 8 no sentido do relógio, começando em cima à direita"), (7, "<b>furinhos do som</b>")]),
            confira=["Cada botão tem uma nota: vermelho <b>dó</b>, amarelo <b>ré</b>, verde <b>mi</b>, azul <b>sol</b>.",
                     "O número do botão é o que os jogos e o menu usam. Os botões 1 e 2 ficam do lado dos furinhos do som."])
    m.passo("Embaixo e do lado", [S(fundo_e_lado())], num=False, largo=True,
            extra=GM.legenda([(1, "<b>chave liga/desliga</b>, rebaixada no fundo, com a palavra LIGA ao lado. O lado com o traço (<b>I</b>) liga; o lado com a bolinha (<b>O</b>) desliga."),
                              (2, "<b>6 parafusos</b> que fecham a caixa, bem no fundo dos furos. Não tire."),
                              (3, "<b>entrada USB-C</b> para carregar, na lateral direita, perto da frente e embaixo.")]),
            dica="Se a sua chave não tiver os símbolos I e O, ligue e veja qual lado toca a musiquinha. Vale marcar com um ponto de esmalte.")

    # ------------------------------------------------------------------ 3. LIGAR, DESLIGAR, DORMIR
    m.sec("ligar", "Ligar, desligar e dormir")
    ola = {k: "aceso" for k in range(8)}
    m.passo("Ligar", [S(cima(bot={i: "fraco" for i in range(4)}, anel=ola, notas=[(16, -55, "#111827", 9)], titulo="Ao ligar, o anel acende inteiro e os botões acendem juntos"), "Ao ligar: o anel acende em roda e os 4 botões acendem juntos.")], num=False,
            faca=["Vire o brinquedo com cuidado e aperte a chave do fundo para o lado <b>I</b>.",
                  f"Ele toca a musiquinha de início, {som('dó, mi, sol, dó')} subindo, as 8 luzes do anel acendem uma a uma e os 4 botões acendem juntos.",
                  "Depois tudo apaga e ele fica pronto, <b>no último jogo escolhido</b>. Ele lembra o jogo, o volume e a trava mesmo desligado."],
            confira=["Ligou e não tocou nada? Veja “Se algo der errado”, no fim."])
    m.passo("Desligar", [], num=False,
            faca=["Aperte a chave do fundo para o lado <b>O</b>. Desliga na hora, em qualquer jogo, sem estragar nada.",
                  "<b>Desligue sempre ao guardar.</b> Dormindo ele gasta pouquinho, mas gasta: esquecido ligado, a bateria acaba em alguns dias (estimativa)."])
    m.passo("Dormir e acordar", [S(cima(apertado=(0, 1, 2, 3, "g"), titulo="Qualquer botão ou o aperto do giratório acordam o brinquedo"), "Para acordar: aperte qualquer botão ou o giratório (só girar não acorda).")], num=False,
            faca=[f"Depois de <b>3 minutos</b> sem ninguém mexer, ele toca a musiquinha de tchau, {som('dó, sol, mi, dó')} descendo, e apaga tudo.",
                  "Para acordar, <b>aperte qualquer botão ou aperte o giratório</b>. Ele toca de novo a musiquinha de início e volta ao mesmo jogo, do começo.",
                  "Só girar o giratório não acorda."],
            dica="É de propósito: se a criança larga o brinquedo, ele se cala sozinho e economiza bateria.")

    # ------------------------------------------------------------------ 4. OS 8 JOGOS
    m.sec("jogos", "Os 8 jogos",
          "Cada jogo é para uma idade. O brinquedo sai de fábrica no jogo 1, com a trava ligada: só um adulto troca de jogo, pelo menu dos pais (próxima parte). "
          "Em todos os jogos, quando a criança vai bem, tem <b>festa</b>: uma musiquinha alegre com as luzes girando.")
    m.bloco("Qual jogo para qual idade", tab(["Jogo", "Nome", "Idade", "Em uma frase"],
            [("1", "Toca e Brilha", "10 meses +", "tudo responde com luz e som, sem regra"), ("2", "Cadê a Luz?", "18 meses +", "apertar o botão que está aceso"),
             ("3", "Pianinho", "2 anos +", "tocar 3 músicas seguindo a luz"), ("4", "Memória", "3 anos +", "repetir a sequência de luzes, que vai crescendo"),
             ("5", "Pega-Luz", "4 anos +", "apertar antes que a luz apague, com 3 vidas"), ("6", "Roleta", "4 anos +", "parar a luz que gira bem em cima do alvo"),
             ("7", "Contar", "4 anos +", "apertar tantas vezes quantas luzes acenderam"), ("8", "Cofre", "5 anos +", "achar o segredo girando, pelo som e pela luz")])
            + "<p class='nota'>As idades são um ponto de partida. Se a criança fica frustrada, volte um jogo; se ela enjoa, avance.</p>")
    m.passo("Jogo 1 · Toca e Brilha <small>(10 meses +)</small>",
            [S(cima(bot={1: "aceso"}, anel={2: "aceso", 3: "aceso"}, giro=True, giro_duplo=True, notas=[(bx(1)[0] - 27, -bx(1)[1] - 8, CORB[1], 10)], titulo="Botão amarelo aceso com duas luzes do anel"), "Apertou o amarelo: ele acende, toca ré e duas luzes do anel acendem juntas.")],
            num=False,
            faca=["<b>Botão:</b> acende na sua cor, toca a sua nota e duas luzes do anel acendem. Segurando, fica aceso um pouquinho mais.",
                  "<b>Girar:</b> uma luz anda pelo anel, para um lado ou para o outro, tocando uma escala.",
                  "<b>Apertar o giratório:</b> as 8 luzes dão uma volta com um arpejo.",
                  "Não tem certo nem errado. A cada 12 brincadeiras, festa."],
            confira=["Se a criança para, de vez em quando um botão acende fraquinho, sem som, para chamar a atenção. Depois de 2 minutos parado, nem isso."])
    m.passo("Jogo 2 · Cadê a Luz? <small>(18 meses +)</small>",
            [S(cima(bot={2: "aceso"}, anel={0: "aceso", 1: "aceso", 2: "aceso"}, titulo="Botão verde respirando e 3 luzes do anel contando os acertos"), "O verde “respira”. O anel já mostra 3 acertos.")], num=False,
            faca=["Um botão fica <b>respirando</b>: acende e apaga devagar.",
                  f"Apertou o certo: ele brilha forte, toca {som('mi, sol, dó')} e o anel ganha uma luz.",
                  f"Apertou outro: só um {som('bup')} neutro e o botão pisca fraquinho. Não tem bronca.",
                  "A cada 8 acertos, festa, e o anel recomeça."])
    m.passo("Jogo 3 · Pianinho <small>(2 anos +)</small>",
            [S(cima(bot={0: "aceso"}, anel={0: "fraco"}, giro=True, notas=[(bx(0)[0] + 27, -bx(0)[1] - 8, CORB[0], 10)], titulo="Botão vermelho aceso mostrando a próxima nota; luz 1 do anel indica a música 1"), "Música 1 (luz 1 do anel). A próxima nota é o vermelho.")], num=False,
            faca=["O botão aceso é a <b>próxima nota</b> da música. Apertando ele, acende o seguinte, e assim a criança toca a música inteira.",
                  "Qualquer botão toca a sua nota (vira um pianinho livre), mas a música só anda no botão aceso.",
                  "<b>Girar ou apertar o giratório</b> troca de música. A luz fraca do anel mostra qual: 1, 2 ou 3.",
                  "As 3 músicas: <b>1</b> Mary tinha um carneirinho, <b>2</b> Hot Cross Buns, <b>3</b> Au Clair de la Lune. No fim de cada uma, festa."])
    m.passo("Jogo 4 · Memória <small>(3 anos +)</small>",
            [S(cima(bot={1: "aceso"}, extra=ordem([1, 3, 0]), titulo="Sequência de 3 botões numerada"), "O brinquedo mostra a sequência (aqui amarelo, azul, vermelho) e a criança repete.")], num=False,
            faca=["O brinquedo acende uma sequência de botões, com as notas. A criança repete na mesma ordem.",
                  "Acertou tudo: a sequência ganha mais um botão. A partir de 5 e de 9 botões, fica mais rápido.",
                  "Errou, ou demorou mais de 6 segundos: som de erro, o botão certo acende e o anel mostra os pontos (uma luz por rodada vencida, com um bip cada). Depois recomeça do zero.",
                  "A cada 8 rodadas, festa. O giratório não conta neste jogo."])
    m.passo("Jogo 5 · Pega-Luz <small>(4 anos +)</small>",
            [S(cima(bot={3: "aceso"}, anel={0: "aceso", 1: "aceso", 2: "aceso", 3: "aceso"}, titulo="Botão azul aceso e 4 pontos no anel"), "Pega! O azul acendeu. O anel mostra 4 pontos.")], num=False,
            faca=[f"Dois bips {som('sol, sol')} avisam que vai começar.",
                  "Um botão acende sozinho, em hora inesperada. É preciso apertar <b>ele</b> antes que apague.",
                  "Pegou: ponto, e a luz seguinte fica acesa menos tempo.",
                  "Errou o botão ou deixou apagar: perde uma vida. São 3 vidas. No fim, o anel conta os pontos e o jogo recomeça."])
    m.passo("Jogo 6 · Roleta <small>(4 anos +)</small>",
            [S(cima(anel={5: "fraco", 2: "aceso"}, giro=True, extra=rotulo(-52, -40, "alvo", tam=5.4) + f'<line x1="-46" y1="38" x2="-33" y2="22" stroke="#111827" stroke-width="0.8"/>', titulo="Alvo fraco na luz 6 e luz forte correndo na luz 3"), "A luz forte corre em volta. O alvo é a luz fraquinha.")], num=False,
            faca=["Uma luz do anel fica <b>fraquinha</b>: é o alvo. Outra luz, forte, fica correndo em volta.",
                  "Quando a luz forte passa no alvo, os botões piscam e soa um bip.",
                  "Aperte <b>qualquer botão ou o giratório</b> bem nessa hora.",
                  "Acertou: o alvo pisca e a próxima volta fica mais rápida. Errou: um bup e a próxima fica mais lenta. A cada 5 acertos, festa."])
    m.passo("Jogo 7 · Contar <small>(4 anos +)</small>",
            [S(cima(anel={0: "aceso", 1: "aceso", 2: "aceso"}, apertado=("g",), extra=rotulo(0, -30, "pronto!", tam=5.6), titulo="Três luzes acesas no anel"), "3 luzes: aperte botões 3 vezes e depois o giratório.")], num=False,
            faca=["O anel acende de 1 a 8 luzes, uma por vez, com um bip cada. A criança conta.",
                  "Ela aperta os botões (qualquer um) o mesmo número de vezes.",
                  "Depois aperta o <b>giratório</b> para dizer “pronto!”.",
                  "Acertou: festa. Errou (ou passou do número): som de erro e o brinquedo conta de novo, devagar, mostrando. Sem resposta em 15 segundos, vem outro número."])
    m.passo("Jogo 8 · Cofre <small>(5 anos +)</small>",
            [S(cima(bot={0: "aceso"}, anel={k: "aceso" for k in range(5)}, giro=True, giro_duplo=True, titulo="Cinco luzes do anel acesas, botão vermelho aceso pelo primeiro segredo"), "Quanto mais perto do segredo, mais luzes. O vermelho já marca um segredo achado.")], num=False,
            faca=["Gire <b>devagar</b>, para um lado ou para o outro. Quanto mais perto do segredo, mais luzes do anel acendem e os bips ficam mais agudos e mais rápidos.",
                  f"Com as 8 luzes acesas e o bip mais agudo, <b>aperte o giratório</b>: {som('mi, sol, dó')}, um botão acende e vem um segredo novo.",
                  "Apertou fora do lugar: só um bup.",
                  "O cofre tem 3 segredos (acendem o vermelho, o amarelo e o verde). Abriu os 3: festa."])

    # ------------------------------------------------------------------ 5. MENU DOS PAIS
    m.sec("menu", "Menu dos pais", "Escolhe o jogo, o volume e se a criança pode trocar de jogo sozinha. Tudo fica gravado, mesmo desligado.")
    m.passo("Entrar no menu",
            [S(cima(apertado=(0, 3, "g"), extra=rotulo(-68, 14, "segure", tam=6.5) + rotulo(68, -14, "segure", tam=6.5) + rotulo(0, -52, "giratório: aperte e segure", tam=6.5), titulo="Segure o giratório apertado com os botões 1 e 4"), "Os três juntos, por 2 segundos.")], num=False,
            faca=["Com o brinquedo ligado, <b>aperte e segure o giratório</b>.",
                  "Sem soltar, aperte e segure também o <b>botão 1 (vermelho)</b> e o <b>botão 4 (azul)</b>. Ficam em cantos opostos: é difícil para a criança fazer sem querer.",
                  f"Depois de 2 segundos, dois bips {som('sol, sol')} e as luzes mudam. <b>Solte tudo.</b>"],
            dica="Fica mais fácil com o brinquedo na mesa: uma mão no giratório, a outra abrindo os dedos do vermelho até o azul. Ou peça ajuda para mais alguém.")
    m.passo("Dentro do menu",
            [S(cima(bot={0: "aceso", 2: "fraco", 3: "fraco"}, anel={1: "aceso"}, giro=True, giro_duplo=True,
                    marcas=[(1, 0, -52), (2, -40, 60, CORB[0]), (3, -40, -60, CORB[2]), (4, 40, -60, CORB[3])],
                    titulo="Menu: luz 2 do anel acesa (jogo 2), botão vermelho forte (trava ligada), verde e azul indicando o volume"), "Exemplo: jogo 2, trava ligada, volume médio.")], num=False,
            extra=GM.legenda([(1, "<b>Girar</b> escolhe o jogo. A única luz acesa no anel é o número do jogo (de 1 a 8), com um bip a cada troca."),
                              (2, "<b>Botão 1 (vermelho)</b> liga e desliga a trava. Vermelho <b>forte</b>: trava ligada. Vermelho <b>fraco</b>: trava desligada.", CORB[0]),
                              (3, "<b>Botão 3 (verde)</b> abaixa o volume.", CORB[2]),
                              (4, "<b>Botão 4 (azul)</b> aumenta o volume. Verde e azul brilham mais quanto mais alto o volume: são 3 níveis.", CORB[3])]),
            faca=["<b>Para sair e gravar</b>, aperte o giratório. Se ninguém mexer por 20 segundos, ele também sai e grava sozinho.",
                  "Ao sair, ele confirma o jogo com bips: <b>um bip para cada número</b> (jogo 3, três bips) enquanto o anel enche até ali."])
    m.passo("A trava", [], num=False,
            faca=["<b>Trava ligada</b> (como sai de fábrica): só o segredo dos três botões abre o menu. Melhor até uns 4 anos.",
                  "<b>Trava desligada:</b> basta segurar <b>só o giratório</b> por 2 segundos para abrir o menu. A criança maior troca de jogo sozinha.",
                  "Atenção: com a trava desligada, ela também consegue mudar o volume e religar a trava. Combine as regras com ela."])
    m.bloco("Volume", "<p>Os 3 níveis têm um teto fixo no programa, pensado para ouvido de criança. O brinquedo sai no nível do meio.</p>"
            "<p>Na dúvida, deixe no mais baixo: ele continua bem audível num quarto silencioso. Se for medir com um aplicativo de decibelímetro, a 25 cm, "
            "o volume mais alto deve ficar abaixo de 70 dB. Se passar, use o nível mais baixo e avise quem montou.</p>")

    # ------------------------------------------------------------------ 6. BATERIA E CARGA
    m.sec("carga", "Bateria e carga")
    m.passo("Como carregar", [S(carregar(), "Cabo USB-C na lateral direita. Use um carregador de celular de 5 V.")], num=False,
            precisa=[("1×", "cabo USB-C, o mesmo de celulares recentes"), ("1×", "carregador de tomada de 5 V e 2 A ou mais (10 W ou mais)")],
            faca=["Desligue a chave do fundo.",
                  "Ponha o brinquedo numa mesa, fora do alcance da criança, e ligue o cabo na entrada da <b>lateral direita</b>.",
                  "Ligue o carregador na tomada. Ele carrega mesmo com a chave desligada.",
                  "De vazia a cheia leva <b>cerca de 3 horas</b> (estimativa: depende das pilhas). A carga para sozinha quando enche, mas não deixe a noite toda.",
                  "Tire o cabo e guarde o cabo longe da criança."],
            confira=["Morno durante a carga é normal. <b>Quente</b> não é: tire da tomada e veja a regra do quadro vermelho em “Segurança”.",
                     "Carregador fraco (porta USB de computador, carregador antigo de 1 A) carrega bem mais devagar ou pode nem dar conta."])
    m.passo("Quando carregar", [S(cima(bot={0: "aceso"}, sem_numeros=True, extra=rotulo(-68, 14, "pisca", tam=6.5), titulo="Botão vermelho dando piscadinhas"), "Bateria fraca: piscadinhas rápidas no vermelho, de vez em quando.")], num=False,
            faca=["<b>Bateria fraca:</b> no meio da brincadeira, o botão <b>vermelho</b> dá uma piscadinha rápida de vez em quando. Ainda dá para brincar um pouco; carregue logo.",
                  f"<b>Bateria no fim:</b> três bips graves {som('dó, dó, dóóó')}, o vermelho pisca 3 vezes e o brinquedo dorme sozinho. Se acordar, ele volta a dormir em poucos segundos. Carregue.",
                  "Uma carga dura muitas horas de brincadeira (estimativa: mais de 10 horas)."],
            dica="Guardando por muito tempo: deixe com carga pela metade e dê uma carga a cada 2 ou 3 meses. Bateria de lítio esquecida vazia por meses pode estragar.")

    # ------------------------------------------------------------------ 7. LIMPEZA E CUIDADOS
    m.sec("limpeza", "Limpeza e cuidados")
    m.passo("Limpar", [], num=False,
            precisa=[("", "pano macio"), ("", "água com um pingo de sabão neutro"), ("", "cotonete")],
            faca=["Desligue a chave.",
                  "Umedeça o pano na água com sabão e <b>torça bem</b>: ele deve sair só úmido, sem pingar.",
                  "Passe na caixa, nos botões e no giratório. Nas frestas em volta dos botões, use o cotonete úmido.",
                  "Passe um pano úmido só com água para tirar o sabão e seque com um pano seco.",
                  "Deixe secar uns minutos antes de ligar de novo."],
            alerta="<b>Nunca</b> mergulhe, lave na torneira ou ponha na lava-louças. <b>Não use álcool, removedor nem limpa-vidros nos discos dos botões e no anel de luz</b>: são de acrílico, e álcool deixa o acrílico cheio de trincas finas. Na caixa (plástico PETG), um pano com álcool 70% bem torcido pode ser usado de vez em quando; borrifador direto, nunca.",
            dica="Foi para a boca? Depois da brincadeira, limpe como acima. Pano úmido com sabão neutro resolve.")
    m.passo("Guardar e transportar", [], num=False,
            faca=["Desligue a chave antes de guardar.",
                  "Guarde em lugar seco, fora do sol e longe de calor.",
                  "Não empilhe coisas pesadas em cima: os botões e o giratório não são para apoiar peso.",
                  "Viagem: na bagagem de mão, desligado. Bateria de lítio não vai na mala despachada."])

    # ------------------------------------------------------------------ 8. PROBLEMAS
    m.sec("problemas", "Se algo der errado")
    m.bloco("O que você mesmo pode resolver", tab(["O que acontece", "O que fazer"], [
        ("Não liga: sem som e sem luz", "Confira se a chave está no lado <b>I</b>. Se estiver, a bateria pode ter acabado: carregue 30 minutos e tente de novo."),
        ("Estava funcionando e apagou, quieto", "Dormiu (3 minutos parado). Aperte um botão ou o giratório. Girar não acorda."),
        ("Três bips graves e apagou", "Bateria no fim. Carregue."),
        ("O vermelho dá piscadinhas sozinho", "Bateria fraca. Carregue logo."),
        ("Toca a musiquinha de início sozinho, no meio do jogo", "Bateria muito fraca. Carregue. Se continuar com a bateria cheia, chame quem montou."),
        ("Está em outro jogo", "Abra o menu dos pais: a luz do anel mostra o jogo. Se isso se repete, a trava está desligada: ligue."),
        ("Os botões não fazem o que este manual diz", "Confira em que jogo ele está (menu dos pais). Cada jogo usa os botões de um jeito."),
        ("Som muito baixo ou muito alto", "Menu dos pais: botão 3 abaixa, botão 4 aumenta. O mais alto tem teto e não passa disso."),
        ("Sem som nenhum, mas as luzes funcionam", "Suba o volume no menu. Se continuar mudo, chame quem montou."),
        ("O menu não abre", "Aperte e segure o giratório <b>primeiro</b>; depois o vermelho e o azul. Os três juntos por 2 segundos, sem soltar."),
    ]))
    m.bloco("Chame quem montou", tab(["O que acontece", "Por quê"], [
        ("Um botão não acende, não faz clique ou não volta", "Pode ser um fio solto ou uma peça fora do lugar dentro da caixa. Não force."),
        ("Ao girar, a luz anda para o lado contrário ou pula", "Ajuste no programa."),
        ("Liga no cabo USB, mas não liga só na bateria", "Pode ser o fusível de proteção, que fica dentro da caixa."),
        ("Botão ou giratório frouxo, caixa trincada, fresta aberta", "Peça solta é risco de engasgo. Guarde fora do alcance até consertar."),
        ("Esquenta, cheira a queimado, estufa ou chia", "<b>Pare na hora:</b> desligue, tire da tomada e ponha longe da criança e de coisas que pegam fogo."),
    ]))

    # ------------------------------------------------------------------ 9. FICHA
    m.sec("ficha", "Ficha do brinquedo")
    m.bloco("Dados", tab(["Item", "Valor"], [
        ("Tamanho", "20 × 15 × 7,4 cm"), ("Peso", "mais de meio quilo (estimativa)"), ("Caixa", "plástico PETG impresso em 3D, cantos arredondados"),
        ("Botões", "4 botões de 4 cm com 2 luzes cada, e um giratório de 3,6 cm que também aperta"), ("Luzes", "anel com 8 luzes; brilho com teto fixo no programa"),
        ("Som", "3 níveis de volume com teto fixo; nada mais agudo que 1800 Hz"), ("Bateria", "2 pilhas de lítio 18650 em série (7,4 V), com placa de proteção e fusível"),
        ("Carga", "USB-C, 5 V; carregador de 2 A ou mais"), ("Desliga sozinho", "dorme depois de 3 minutos parado; desliga com a bateria no fim"),
        ("Idade", "a partir de 10 meses, sempre com um adulto por perto"), ("Certificação", "nenhuma: projeto caseiro"), ("Modelo", f"v{VERSAO}, programa v0.4.0")]))
    return m

def escreve(m, arquivo="manual_uso.html"):
    nav, corpo = m.corpo()
    css = GM.CSS + CSS_USO
    fontes = '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">'
    barra = lambda botao: (f"<nav class='barra'><div class='barra-in'><span class='marca'>Girassom · uso</span><div class='links'>{nav}</div>{botao}</div></nav>")
    js = "(function(){var b=document.getElementById('btn-imprimir'); if(b) b.addEventListener('click',function(){window.print();});})();"
    pagina = (f"<!doctype html><html lang='pt-BR'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'>"
              f"<title>Girassom: manual de uso</title>{fontes}<style>{css}</style></head><body class='vU'>"
              + barra("<button id='btn-imprimir' type='button'>Imprimir / salvar PDF</button>") + f"<main>{corpo}</main><script>{js}</script></body></html>")
    open(os.path.join(SAIDA, arquivo), "w").write(GM.embute(pagina))
    frag = (f"<title>Girassom Manual de Uso</title><meta name='claude:viewport-fit-sides' content='cover'>{fontes}<style>{css}</style>"
            f"<div class='vU raiz'>" + barra("") + f"<main>{corpo}</main></div>")
    open(os.path.join(SAIDA, "_pagina_" + arquivo), "w").write(GM.embute(frag))
    print("ok", arquivo, round(os.path.getsize(os.path.join(SAIDA, arquivo)) / 1e6, 2), "MB")

if __name__ == "__main__":
    escreve(monta())
