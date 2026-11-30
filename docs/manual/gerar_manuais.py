#!/usr/bin/env python3
"""Gera os dois manuais de montagem do Girassom em HTML:
   html/manual_A_placa.html (placa de circuito)  e  html/manual_B_fios.html (fios soldados).
   Cada arquivo e completo (imagens embutidas) e tem botao de imprimir / salvar em PDF.
   Uso: python3 gerar_manuais.py      (as figuras 3D sao feitas antes por renderizar_cenas.py)"""
import os, sys, base64, re, math
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from manual_lib import *
import manual_desenhos as D
import renderizar_cenas as RC

VERSAO = G.VERSAO
SAIDA = os.path.join(AQUI, "html")
CORB = ["#DC2626", "#D97706", "#16A34A", "#2563EB"]            # cores dos botoes 1 a 4
NOMEB = ["vermelho", "amarelo", "verde", "azul"]
SIMB = ["círculo", "estrela", "triângulo", "quadrado"]

def prepara_imagens():
    """recorta e converte as figuras 3D (PNG de renderizar_cenas.py) e as figuras de imagens/manual para html/img"""
    import glob, json
    from PIL import Image, ImageChops
    orig = os.environ.get("GIRASSOM_IMG", "/tmp/m2/img"); dest = os.path.join(SAIDA, "img"); os.makedirs(dest, exist_ok=True)
    cortes = {}
    for f in sorted(glob.glob(os.path.join(orig, "*.png"))):
        n = os.path.basename(f)[:-4]; im = Image.open(f).convert("RGB")
        dif = ImageChops.difference(im, Image.new("RGB", im.size, im.getpixel((2, 2)))).convert("L").point(lambda p: 255 if p > 10 else 0)
        bb = dif.getbbox() or (0, 0, *im.size); mg = 45
        x0, y0, x1, y1 = max(0, bb[0] - mg), max(0, bb[1] - mg), min(im.width, bb[2] + mg), min(im.height, bb[3] + mg)
        if (x1 - x0) < 1.25 * (y1 - y0):                                   # nao deixa a figura mais alta que 4:5
            falta = int(1.25 * (y1 - y0) - (x1 - x0)); x0 = max(0, x0 - falta // 2); x1 = min(im.width, x1 + falta // 2)
        cortes[n] = [x0, y0, x1 - x0, y1 - y0]
        im = im.crop((x0, y0, x1, y1)); im.thumbnail((640, 480) if n.startswith("p_") else (1200, 1200)); im.save(os.path.join(dest, n + ".jpg"), quality=82, optimize=True)
    for f in glob.glob(os.path.join(AQUI, "..", "..", "imagens", "manual", "pcb_*.png")) + glob.glob(os.path.join(AQUI, "..", "..", "imagens", "manual", "corte_*.png")):
        im = Image.open(f).convert("RGB"); im.thumbnail((1500, 1500)); im.save(os.path.join(dest, os.path.basename(f)[:-4] + ".jpg"), quality=86, optimize=True)
    for f in glob.glob(os.path.join(AQUI, "..", "..", "imagens", "fotos", "*.jpg")):   # fotos reais dos componentes
        im = Image.open(f).convert("RGB"); im.thumbnail((480, 480)); im.save(os.path.join(dest, "foto_" + os.path.basename(f)), quality=84, optimize=True)
    json.dump(cortes, open(os.path.join(dest, "cortes.json"), "w"))
    return cortes
CORTES = {}
def R(nome, marcas=(), alt="", leg=None):
    cam = RC.C[nome]; x0, y0, w, h = CORTES.get(nome, (0, 0, cam[7], cam[8]))
    r = max(w, h) / 38
    sv = "".join(bolinha(*(mm[1] if len(mm[1]) == 2 else projeta(mm[1], cam)), mm[0], r, mm[2] if len(mm) > 2 else "#111827") for mm in marcas)
    cap = f"<figcaption>{leg}</figcaption>" if leg else ""
    return (f'<figure class="fig"><div class="quadro" style="aspect-ratio:{w}/{h};--r:{w / h:.3f}"><img src="img/{nome}.jpg" alt="{esc(alt)}" loading="lazy">'
            f'<svg viewBox="{x0} {y0} {w} {h}" aria-hidden="true">{sv}</svg></div>{cap}</figure>')
def I(nome, alt="", leg=None): return fig_img(nome + ".jpg", alt, leg)
def S(svg, leg=None, classe=""): return fig_svg(svg, leg, classe)
def marcas_botoes(sobe):
    return [(i + 1, tv(b[0], b[1], ZT - sobe), CORB[i]) for i, b in enumerate(BOTOES)]

# fotos reais em imagens/fotos/<chave>.jpg; a chave e escolhida pelo comeco do nome do componente
FOTOS = {"ESP32": "esp32", "Step-down": "stepdown", "Pack 2S": "bateria", "Carregador step-up": "carregador", "BMS": "bms", "Fusível": "fusivel",
         "Chave gangorra": "chave_geral", "Chave táctil": "chave_tatil", "LED 5 mm": "led5", "LED 3 mm": "led3", "Encoder": "encoder", "Buzzer": "buzzer",
         "Transistor": "bc337", "Diodo": "diodo", "Capacitor eletrolítico": "cap_eletrolitico", "Capacitor cerâmico": "cap_ceramico", "Inserto": "inserto"}
def com_foto(nome):
    for k, arq in FOTOS.items():
        if nome.startswith(k) and os.path.exists(os.path.join(AQUI, "..", "..", "imagens", "fotos", arq + ".jpg")):
            return f"<img class='comp-foto' src='img/foto_{arq}.jpg' alt='foto: {esc(k)}' loading='lazy'>{nome}"
    return nome
def tabela(cab, linhas, classe=""):
    h = "<div class='tabela-rolagem'><table class='tb %s'><thead><tr>%s</tr></thead><tbody>" % (classe, "".join(f"<th>{c}</th>" for c in cab))
    for l in linhas: h += "<tr>" + "".join(f"<td>{c}</td>" for c in l) + "</tr>"
    return h + "</tbody></table></div>"

def legenda(itens, cor="#111827"):
    return "<ol class='legenda'>" + "".join(f"<li><span class='num' style='background:{c if c else cor}'>{n}</span><span>{t}</span></li>" for n, t, *r in [(*i, None)[:3] if len(i) == 2 else i for i in itens] for c in [r[0] if r else None]) + "</ol>"

class Manual:
    def __init__(self, v):
        self.v = v; self.secs = []; self.n = 0
    def sec(self, ident, titulo, intro=""):
        self.secs.append({"id": ident, "titulo": titulo, "intro": intro, "itens": []})
    def passo(self, titulo, figs=(), precisa=(), faca=(), confira=(), alerta=None, dica=None, num=True, extra="", largo=None):
        if num: self.n += 1
        self.secs[-1]["itens"].append(dict(tipo="passo", n=self.n if num else None, titulo=titulo, figs=list(figs), precisa=precisa, faca=faca, confira=confira, alerta=alerta, dica=dica, extra=extra, largo=any("mapa-largo" in f for f in figs) if largo is None else largo))
    def bloco(self, titulo, corpo):
        self.secs[-1]["itens"].append(dict(tipo="bloco", titulo=titulo, corpo=corpo))

    # ---------------------------------------------------------------- HTML
    def html_passo(self, p):
        if p["tipo"] == "bloco":
            return f"<section class='bloco'><h3>{p['titulo']}</h3>{p['corpo']}</section>"
        num = f"<span class='pnum'>{p['n']}</span>" if p["n"] else "<span class='pnum info'>i</span>"
        pid = f"p{p['n']}" if p["n"] else ""
        feito = (f"<label class='feito'><input type='checkbox' data-passo='{self.v}-{p['n']}'> feito</label>" if p["n"] else "")
        t = f"<header class='ptit'>{num}<h3>{p['titulo']}</h3>{feito}</header>"
        figs = "".join(p["figs"])
        txt = ""
        if p["extra"].startswith("<ol class='legenda'"): txt += "<div>" + p["extra"] + "</div>"
        if p["precisa"]:
            txt += "<div class='precisa'><h4>Você precisa de</h4><ul>" + "".join(f"<li><b>{q}</b> {i}</li>" if q else f"<li>{i}</li>" for q, i in p["precisa"]) + "</ul></div>"
        if p["faca"]:
            txt += "<div class='faca'><h4>Faça</h4><ol>" + "".join(f"<li>{x}</li>" for x in p["faca"]) + "</ol></div>"
        if p["confira"]:
            txt += "<div class='confira'><h4>Confira antes de seguir</h4><ul>" + "".join(f"<li>{x}</li>" for x in p["confira"]) + "</ul></div>"
        if not p["extra"].startswith("<ol class='legenda'"): txt += p["extra"]
        if p["alerta"]: txt += f"<p class='alerta'><b>Atenção.</b> {p['alerta']}</p>"
        if p["dica"]: txt += f"<p class='dica'><b>Dica.</b> {p['dica']}</p>"
        cls = "passo" + ("" if figs else " semfig") + (" largo" if p["largo"] else "")
        return f"<article class='{cls}' id='{pid}'>{t}<div class='pcorpo'><div class='pfigs'>{figs}</div><div class='ptxt'>{txt}</div></div></article>"

    def corpo(self, outro_nome):
        nome = "placa de circuito" if self.v == "A" else "fios soldados"
        nav = "".join(f"<a href='#{s['id']}'>{s['titulo']}</a>" for s in self.secs)
        capa = (f"<header class='capa'><div class='capa-txt'><p class='sobre'>Manual de montagem · versão {self.v} · modelo v{VERSAO}</p>"
                f"<h1>Girassom</h1><p class='sub'>Brinquedo de luzes e sons, montado com <b>{nome}</b></p>"
                f"<p class='resumo'>{self.n} passos, uma figura por passo. A peça <span class='chip-novo'>laranja</span> é sempre a que entra naquele passo; o que já foi montado aparece em cinza.</p>"
                f"<p class='outro'>A outra versão está no arquivo <code>{outro_nome}</code>. A caixa, os botões e a base são iguais nas duas.</p></div>"
                f"<div class='capa-fig'><img src='img/capa.jpg' alt='O brinquedo pronto: caixa com quatro botões redondos, um botão giratório no centro e um anel de luzes'></div></header>")
        corpo = ""
        for s in self.secs:
            corpo += f"<section class='secao' id='{s['id']}'><header class='stit'><h2>{s['titulo']}</h2>" + (f"<p>{s['intro']}</p>" if s["intro"] else "") + "</header>"
            corpo += "".join(self.html_passo(p) for p in s["itens"]) + "</section>"
        rod = f"<footer class='rodape'>Girassom v{VERSAO} · manual {self.v} ({nome}) · projeto caseiro, não certificado: use sempre com um adulto por perto.</footer>"
        return nav, capa + corpo + rod

CSS = open(os.path.join(AQUI, "manual.css")).read() if os.path.exists(os.path.join(AQUI, "manual.css")) else ""
JS = """
(function(){
  var cs=document.querySelectorAll('input[data-passo]'), tot=cs.length, out=document.getElementById('prog');
  function conta(){var n=0;cs.forEach(function(c){if(c.checked)n++;}); if(out) out.textContent=n+' de '+tot+' passos feitos';}
  cs.forEach(function(c){
    try{ if(localStorage.getItem('girassom-'+c.dataset.passo)==='1'){c.checked=true;c.closest('.passo').classList.add('ok');} }catch(e){}
    c.addEventListener('change',function(){ c.closest('.passo').classList.toggle('ok',c.checked);
      try{ localStorage.setItem('girassom-'+c.dataset.passo,c.checked?'1':'0'); }catch(e){} conta(); });
  });
  conta();
  var b=document.getElementById('btn-imprimir'); if(b) b.addEventListener('click',function(){window.print();});
})();
"""

def embute(h):
    def troca(m):
        f = os.path.join(SAIDA, m.group(1))
        return 'src="data:image/jpeg;base64,' + base64.b64encode(open(f, "rb").read()).decode() + '"'
    return re.sub(r'src=["\'](img/[^"\']+)["\']', troca, h)

def escreve(m, arquivo, outro):
    nav, corpo = m.corpo(outro)
    nome = "Placa" if m.v == "A" else "Fios"
    fontes = '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">'
    barra = lambda botao: (f"<nav class='barra'><div class='barra-in'><span class='marca'>Girassom · {m.v}</span><div class='links'>{nav}</div>"
                           f"<span id='prog' class='prog'></span>{botao}</div></nav>")
    # arquivo completo (abre direto no navegador, com botao de imprimir)
    pagina = (f"<!doctype html><html lang='pt-BR'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'>"
              f"<title>Girassom: manual {m.v}</title>{fontes}<style>{CSS}</style></head><body class='v{m.v}'>"
              + barra("<button id='btn-imprimir' type='button'>Imprimir / salvar PDF</button>") + f"<main>{corpo}</main><script>{JS}</script></body></html>")
    open(os.path.join(SAIDA, arquivo), "w").write(embute(pagina))
    # versao para publicar como pagina (sem botao de imprimir, sem <html>)
    frag = (f"<title>Girassom Manual {nome}</title><meta name='claude:viewport-fit-sides' content='cover'>{fontes}<style>{CSS}</style>"
            f"<div class='v{m.v} raiz'>" + barra("") + f"<main>{corpo}</main></div><script>{JS}</script>")
    open(os.path.join(SAIDA, "_pagina_" + arquivo), "w").write(embute(frag))
    print("ok", arquivo, m.n, "passos", round(os.path.getsize(os.path.join(SAIDA, arquivo)) / 1e6, 1), "MB")

# =====================================================================================================================
#                                                    CONTEUDO
# =====================================================================================================================
def monta(v):
    A = v == "A"; m = Manual(v)
    placa = "placa" if A else "chassi"
    sufixo = "A" if A else "B"

    # ------------------------------------------------------------------ 1. ANTES DE COMECAR
    m.sec("comecar", "Antes de começar", "Leia esta parte inteira uma vez. Ela mostra como o brinquedo é por dentro, o nome de cada peça e o que separar.")
    m.passo("Como é por dentro", [I("corte_caixa", "Corte da caixa inteira mostrando a tampa, a placa presa na tampa e a base com a bateria")], num=False,
            faca=["A caixa tem duas metades: a <b>tampa</b> (rosa nas figuras) e a <b>base</b> (azul).",
                  f"Tudo o que a criança toca fica preso na <b>tampa</b>: os 4 botões, o giratório, o anel de luz e {'a placa de circuito' if A else 'o chassi com os fios'}.",
                  "Na <b>base</b> ficam só a energia: bateria, proteção, chave liga/desliga, regulador de 5 V e a entrada de carga.",
                  "As duas metades se falam por um cabo de 3 fios e fecham com 6 parafusos por baixo."],
            dica="Por isso a montagem tem duas frentes independentes (tampa e base) que só se encontram no final.")
    m.passo("Como cada botão acende", [I("corte_botao_pcb" if A else "corte_botao_fios", "Corte de um botão: aro, disco de acrílico, miolo, dois LEDs e a chave"), I("p_botao_montado", "Botão montado: aro colorido com o disco de acrílico branco no meio")], num=False,
            faca=["Cada botão tem três peças soltas, sem cola: o <b>aro</b> impresso (dá a cor), o <b>disco de acrílico</b> leitoso (por onde a luz sai) e o <b>miolo</b> branco (apoia o disco e aperta a chave).",
                  "Embaixo de cada botão há <b>dois LEDs de 5 mm</b>, um de cada lado da chave. Eles iluminam o disco por baixo.",
                  "O aro tem um ombro mais largo que o furo da tampa: o botão não sai por fora, só abrindo a caixa.",
                  "Dois rasgos no aro e no miolo encaixam em duas nervuras da guia: o botão só entra de um jeito e não gira."])
    m.passo("Como o anel de luz funciona", [I("corte_giratorio", "Corte do centro: giratório no eixo do encoder, anel de acrílico encostado na tampa e anel de luz preto por baixo")], num=False,
            faca=["Em volta do giratório há 8 janelas na tampa. Por trás delas fica um <b>anel de acrílico leitoso</b>, cortado a laser, que espalha a luz.",
                  "Por trás do acrílico vai o <b>anel de luz</b> impresso em cor escura: ele tem um túnel para cada LED, para a luz de um não vazar no vizinho.",
                  f"{'A placa' if A else 'O chassi'}, ao ser parafusad{'a' if A else 'o'}, aperta o anel de luz, que aperta o acrílico contra a tampa. Nada fica solto.",
                  "O giratório encaixa no eixo do encoder e tem uma aba por dentro: também não sai por fora."])
    pecas = [("p_tampa", "Tampa", "1", "placa1_tampa"), ("p_base", "Base", "1", "placa2_base"), ("p_botao", "Aro do botão", "4", "placa3_aros_botoes"),
             ("p_miolo", "Miolo do botão", "4", "placa3_miolos_3mm ou _2mm"), ("p_giratorio", "Giratório", "1", "placa4"), ("p_anel", "Anel de luz", "1", "placa4 (3 mm ou 2 mm)"),
             ("p_tampa_bat", "Tampa da bateria", "1", "placa4"), ("p_trava_step", "Trava do step-down", "1", "placa4"), ("p_trava_usb", "Trava do carregador", "1", "placa4")]
    if not A: pecas += [("p_chassi", "Chassi", "1", "placa5_versao_fios"), ("p_suporte", "Suporte do ESP32", "1", "placa5_versao_fios")]
    gal = "<div class='galeria'>" + "".join(f"<figure><img src='img/{a}.jpg' alt='{n}' loading='lazy'><figcaption><b>{q}× {n}</b><br><span>{p}</span></figcaption></figure>" for a, n, q, p in pecas) + "</div>"
    gal += "<div class='galeria'>" + "".join(f"<figure><img src='img/{a}.jpg' alt='{n}' loading='lazy'><figcaption><b>{q}× {n}</b><br><span>{p}</span></figcaption></figure>" for a, n, q, p in
                                              [("p_disco", "Disco de acrílico", "4", "laser: discos_botoes"), ("p_acrilico", "Anel de acrílico", "1", "laser: anel_acrilico")]) + "</div>"
    m.bloco("As peças que você vai fabricar", "<p>Impressas em 3D (os nomes abaixo são os usados no manual inteiro) e, na última linha, as duas cortadas a laser.</p>" + gal +
            ("" if A else "<p class='nota'>O chassi e o suporte do ESP32 só existem nesta versão (fios). Eles ocupam o lugar da placa de circuito.</p>"))

    comp = [("ESP32 DevKit de 30 pinos", "1", "o que você já tem"), ("Chave táctil 12 × 12 mm, altura total 7,3 mm", "4", "uma por botão"),
            ("LED 5 mm difuso: 2 vermelhos, 2 amarelos, 2 verdes, 2 azuis", "8", "dois por botão, da cor do botão (ou 8 brancos)"),
            ("LED 3 mm difuso, amarelo ou branco quente", "8", "anel de luz"), ("Encoder rotativo EC11 vertical, com botão, eixo em D de 20 mm", "1", "o giratório"),
            ("Buzzer <b>passivo</b> de 12 mm", "1", "o som"), ("Transistor NPN BC337", "1", "aciona o buzzer (S8050 também serve)"), ("Diodo 1N4148", "1", "protege o transistor"),
            ("Resistor 150 Ω", "6", "LEDs vermelhos, amarelos e verdes comuns"), ("Resistor 47 Ω", "2", "LEDs azuis (e brancos ou verde puro, se usar)"),
            ("Resistor 220 Ω", "8", "LEDs do anel"), ("Resistor 10 kΩ", "2", "encoder"), ("Resistor 100 kΩ e 22 kΩ", "1 + 1", "medir a bateria"),
            ("Resistor 1 kΩ e 100 Ω", "1 + 1", "buzzer"), ("Capacitor cerâmico 100 nF", "1", "medição da bateria"), ("Capacitor eletrolítico 100 µF, 16 a 35 V (até 11 mm de altura)", "1", "estabiliza os 5 V")]
    if A: comp += [("Barra de pinos fêmea 1 × 15", "2", "soquete do ESP32"), ("Conector JST-XH de 3 vias, macho e fêmea com fios", "1", "cabo da base (J1)"),
                   ("Placa de circuito 168 × 120 mm", "1", f"fabricar com <code>pcb/girassom_gerbers_v0.4.0.zip</code>")]
    else: comp += [("Conector de 3 vias com fios (JST-XH ou similar)", "1", "para separar tampa e base"), ("Fio flexível fino (26 AWG) em várias cores", "≈ 4 m", "ligações"),
                   ("Termo-retrátil fino (1,5 e 2,5 mm)", "≈ 1 m", "cobrir toda emenda"), ("Fita isolante ou Kapton", "", "isolar o ESP32")]
    energia = [("Pack 2S de 18650 (duas células em série, 7,4 V) soldado a ponto", "1", "células de notebook servem; meça antes: diferença de até 0,05 V entre elas"),
               ("BMS 2S 20 A com balanceamento, placa de cerca de 48 × 20 mm", "1", "proteção e balanceamento do pack"),
               ("Carregador step-up 2S USB-C (entrada 5 V, saída 8,4 V, 1 A), placa de 38 × 18 mm", "1", "um TP4056 <b>não</b> serve: ele carrega só uma célula"),
               ("Step-down LM2596 (módulo HW-411), cerca de 43 × 21 mm", "1", "ajustado para 5,0 V"),
               ("Fusível de vidro 1 A 5 × 20 mm + porta-fusível de meio de fio", "1", "logo depois do BMS; tenha um de reserva"), ("Chave gangorra KCD1-101 (furo 19 × 13 mm)", "1", "liga/desliga")]
    paraf = [("Inserto de latão M3 para plástico (furo de 4,2 mm)", "22" if A else "24", "14 na tampa, 8 na base" + ("" if A else ", 2 no chassi")),
             ("Parafuso M3 × 16 Allen", "6", "fecha a caixa, por baixo"), ("Parafuso M3 × 8", "8" if A else "10", ("prende a placa" if A else "8 prendem o chassi, 2 o suporte do ESP32")),
             ("Parafuso M3 × 6", "8", "4 na tampa da bateria, 2 em cada trava")]
    comp = [(com_foto(a), *r) for a, *r in comp]; energia = [(com_foto(a), *r) for a, *r in energia]
    m.bloco("Componentes eletrônicos", tabela(["Componente", "Qtd.", "Para quê"], comp))
    m.bloco("Energia", tabela(["Componente", "Qtd.", "Observação"], energia))
    m.bloco("Parafusos e insertos", tabela(["Item", "Qtd.", "Onde"], paraf))
    m.bloco("Acrílico e ferramentas",
            "<ul class='lista'><li><b>Acrílico:</b> um pedaço de 100 × 100 mm para o anel e outro de 200 × 50 mm para os 4 discos. Pode ser de <b>2 mm ou de 3 mm</b>; veja a parte do laser para escolher as peças impressas que combinam.</li>"
            "<li><b>Ferramentas:</b> ferro de solda e estanho, alicate de corte, chave Allen de 2,5 mm, multímetro, paquímetro, lixa 220 e 400, pinça.</li>"
            "<li><b>Para apoiar a tampa:</b> dois calços iguais com 2 cm ou mais de altura (dois livros, dois blocos de madeira).</li>"
            "<li><b>Consumíveis:</b> espuma ou EVA para calçar a bateria, abraçadeiras pequenas, esmalte para travar o ajuste do step-down.</li></ul>")
    medir = [("ESP32 DevKit", "30 pinos (15 de cada lado), placa de 51,5 × 28,3 mm" + (", fileiras a 25,4 mm (a placa aceita de 23 a 28 mm)" if A else ""), "ESP_*"),
             ("Chave táctil", "corpo 12 × 12 mm; do pé até a ponta do pino: 7,3 mm", "CHAVE_ALT"), ("LED grande", "5,0 mm de corpo, 5,9 mm na aba", "LED_G_D"),
             ("LED pequeno", "3,0 mm de corpo, 3,9 mm na aba", "LED_P_D"), ("Encoder", "eixo de 6 mm em D; a ponta fica a 26,5 mm da face de cima da placa (são os 20 mm do eixo contados a partir da base da rosca, mais o corpo); bucha de 7 mm", "ENC_EIXO_H"),
             ("Buzzer", "12 mm de diâmetro, 9,5 mm de altura", "BUZ_D, BUZ_H"), ("Step-down", "43,5 × 21,5 × 14 mm", "STEP"), ("Carregador", "38 × 18 mm (medido), conector USB-C no meio da borda curta", "CARREG, USB_EIXO"), ("BMS", "até 48,4 × 20,1 mm (medida do anúncio, confira)", "BMS_L, BMS_Y"), ("Porta-fusível", "até 11,5 mm de diâmetro", "FUS"),
             ("Pack de bateria", "até 80 × 42 × 22 mm", "BAT"), ("Acrílico", "espessura real medida (2 mm costuma ter 1,8 a 2,2; 3 mm, 2,6 a 3,2)", "DISCO_ESP, ACR_ESP")]
    m.bloco("Meça os seus componentes antes de imprimir as peças grandes",
            "<p>O modelo foi desenhado para medidas típicas. Meça os seus com o paquímetro. Se algum for diferente, mude o parâmetro no topo de <code>cad/girassom.scad</code>, rode <code>bash cad/exportar.sh</code> e depois <code>python3 verificacao/conferir.py</code>, que acusa se alguma peça passou a bater em outra.</p>"
            + tabela(["Componente", "Medida que o modelo espera", "Parâmetro"], [(a, b, f"<code>{c}</code>") for a, b, c in medir]))

    # ------------------------------------------------------------------ 2. PECA DE TESTE
    m.sec("teste", "Peça de teste", "Uma impressão pequena que confere todos os encaixes antes de gastar 13 horas na tampa e na base. Se você já imprimiu a placa de teste da versão anterior, ela continua valendo para os passos da chave, dos LEDs e do inserto: imprima só um aro e um miolo novos e corte um disco.")
    m.passo("Imprima e separe as peças de teste", [R("t_pecas", alt="As quatro peças de teste sobre a mesa")],
            precisa=[("1×", "<code>cad/3mf/placa0_teste.3mf</code> (cerca de 1 h 30)"), ("1×", "disco de acrílico cortado (parte do laser)"), ("1×", "chave táctil, 2 LEDs de 5 mm, 1 LED de 3 mm, 1 inserto, 2 parafusos M3 × 8")],
            faca=["Imprima a placa de teste. Ela traz: um <b>canto da tampa</b> com a guia de um botão, um <b>canto do chassi</b> com os furos da chave e dos LEDs, um <b>aro</b> e um <b>miolo</b>.",
                  "Tire rebarbas e fios da impressão com a unha ou um estilete."],
            dica="O canto do chassi é usado no teste nas duas versões. Na versão com placa de circuito ele só faz o papel da placa durante o teste.")
    m.passo("Teste 1: o botão na guia", [R("t_botao", [(1, (810, 715)), (2, (810, 560)), (3, (810, 340))], alt="Aro, disco e miolo entrando na guia do canto da tampa")],
            faca=["Deite o canto da tampa com o lado de dentro para cima.", "Solte o <b>aro</b> (1) dentro da guia, com a parte estreita para baixo. Gire até os dois rasgos acharem as nervuras: ele desce sozinho.",
                  "Ponha o <b>disco</b> (2) dentro do aro, com o entalhe no dentinho do aro.", "Ponha o <b>miolo</b> (3) por cima, com o tubo para baixo, abraçando o disco."],
            confira=["O aro sobe e desce na guia <b>só com o próprio peso</b>, sem raspar.", "O aro <b>não gira</b> e <b>não passa</b> pelo furo da tampa.", "O disco fica preso entre o aro e o miolo, sem chacoalhar."])
    m.passo("Teste 2: como deve ficar", [R("t_botao_dentro", alt="Botão completo dentro da guia, visto por dentro da tampa")],
            faca=["Olhe de lado: a aba do miolo fica rente ou um pouco abaixo da borda da guia.", "Vire o conjunto segurando o miolo: por fora, o aro fica 4 mm acima da tampa e o disco aparece no meio."],
            confira=["Folga em volta do aro, vista por fora: uniforme, menos de meio milímetro."])
    m.passo("Teste 3: a chave no chassi", [R("t_chave", alt="Chave táctil entrando por cima no canto do chassi")],
            faca=["Encaixe a chave táctil nos 4 furos do canto do chassi, pelo lado <b>liso</b>.", "Empurre até o corpo encostar no plástico."],
            confira=["As 4 pernas entram sem entortar.", "O corpo da chave encosta inteiro, sem ficar torto."])
    m.passo("Teste 4: os LEDs", [R("t_led", alt="LEDs entrando por baixo no canto do chassi")],
            faca=["Vire o canto do chassi. Empurre os dois LEDs de 5 mm e o de 3 mm por este lado, até a aba encostar no rebaixo."],
            confira=["Entram com uma pressão leve do dedo e não caem ao virar.", "A cabeça de cada LED sai do outro lado."])
    m.passo("Teste 5: o inserto", [],
            faca=["Com o ferro de solda a cerca de 220 °C, apoie um inserto de latão em um dos postes do canto da tampa.", "Empurre devagar e reto até ficar rente. Espere esfriar.", "Rosqueie um parafuso M3 com a mão."],
            confira=["O inserto não gira nem sai ao apertar o parafuso.", "Não subiu plástico derretido por dentro da rosca."])
    m.passo("Teste 6: o clique e a luz", [R("t_clique", alt="Canto do chassi com a chave sendo parafusado sobre o canto da tampa com o botão")],
            faca=["Com o botão na guia e a chave no canto do chassi, ponha o chassi por cima, com a chave virada para o botão.", "Prenda com 2 parafusos M3 × 8 nos postes (ou segure firme com os dedos).",
                  "Aperte o botão por fora.", "Para ver a luz: encoste as pernas de um LED em uma pilha de 3 V (perna longa no +) e segure atrás do disco, a 1 cm."],
            confira=["O botão desce pouco (meio milímetro), faz <b>clique</b> e volta sozinho.", "Solto, o botão <b>não</b> fica apertando a chave.", "O disco acende por igual, sem um ponto forte no meio."])
    m.bloco("Se algum teste falhar",
            tabela(["O que aconteceu", "O que mudar em <code>cad/girassom.scad</code>"],
                   [("Aro raspa ou prende na guia", "aumente <code>FOLGA</code> de 0,25 para 0,35"), ("Aro balança muito", "diminua <code>FOLGA</code> para 0,15"),
                    ("Disco não entra no aro", "o laser cortou largo: reduza o disco em 0,2 mm no arquivo do laser, ou lixe a borda"),
                    ("Disco chacoalha ou o miolo não assenta", "você usou o miolo da espessura errada (2 mm ou 3 mm), ou ajuste <code>DISCO_ESP</code> para a espessura medida"),
                    ("Chave não entra ou fica torta", "meça as pernas e ajuste <code>CHAVE_PX</code> e <code>CHAVE_PY</code>"), ("LED frouxo ou apertado", "ajuste <code>LED_FOLGA</code> (padrão 0,3)"),
                    ("Inserto frouxo ou racha o poste", "ajuste <code>D_INSERTO</code> (padrão 4,2)"), ("Não faz clique, ou já fica apertado", "meça a altura real da chave e ajuste <code>CHAVE_ALT</code> (padrão 7,3)"),
                    ("Aparecem dois pontos de luz no disco", "use acrílico leitoso, ou lixe o transparente dos dois lados com lixa 400")])
            + "<p>Depois de mudar, rode <code>bash cad/exportar.sh</code> e imprima a peça de teste de novo. Só então imprima a tampa e a base.</p>")

    # ------------------------------------------------------------------ 3. IMPRIMIR
    m.sec("imprimir", "Imprimir", "Os arquivos em <code>cad/3mf/</code> já trazem cada peça na posição certa na mesa de 256 × 256 mm. Abra no Bambu Studio, escolha o filamento e fatie. Não gire as peças.")
    linhas = [("<code>placa1_tampa</code>", "tampa (de cabeça para baixo)", "PETG, cor clara", "0,2 mm · 4 paredes · 20% giroide", "≈ 6 h"),
              ("<code>placa2_base</code>", "base", "PETG, qualquer cor", "igual à tampa", "≈ 8 h 30"),
              ("<code>placa3_aros_botoes</code>", "4 aros", "PETG na cor de cada botão (pode trocar de cor por peça)", "0,16 mm · 3 paredes · 100%", "≈ 1 h"),
              ("<code>placa3_miolos_3mm</code> <b>ou</b> <code>_2mm</code>", "4 miolos", "PETG <b>branco</b> (reflete a luz)", "0,16 mm · 3 paredes · 100%", "≈ 1 h"),
              ("<code>placa4_pecas_acrilico_3mm</code> <b>ou</b> <code>_2mm</code>", "giratório, anel de luz, tampa da bateria, 2 travas", "PETG; anel de luz em cor <b>escura</b>", "0,2 mm · 4 paredes · 40%", "≈ 3 h")]
    if not A: linhas.append(("<code>placa5_versao_fios</code>", "chassi e suporte do ESP32", "PETG", "0,2 mm · 4 paredes · 20%", "≈ 3 h"))
    m.bloco("As placas de impressão", tabela(["Arquivo", "Peças", "Material", "Ajustes", "Tempo"], linhas) +
            "<p class='nota'>Os tempos são estimativas pelo volume, não saíram do fatiador. Nenhuma peça precisa de suporte.</p>"
            "<ul class='lista'><li><b>2 mm ou 3 mm?</b> Escolha o arquivo de miolos pela espessura do acrílico dos <b>discos</b>, e o arquivo da placa 4 pela espessura do acrílico do <b>anel</b>. Podem ser diferentes entre si.</li>"
            "<li><b>Material:</b> PETG de marca conhecida, sem brilho (glitter) e sem carga de fibra ou metal. Os botões vão à boca.</li>"
            "<li><b>Depois de imprimir:</b> lixe todas as bordas de fora (lixa 220 e depois 400) e tire fios e rebarbas. Confira se nenhuma camada está descolando.</li>"
            + ("" if A else "<li><b>Chassi:</b> confira se todos os furinhos abriram; se não, passe uma agulha ou uma broca de 1 mm.</li>") + "</ul>")

    # ------------------------------------------------------------------ 4. INSERTOS
    m.sec("insertos", "Insertos de latão", "São as roscas de metal onde os parafusos prendem. Entram a quente, com o ferro de solda a cerca de 220 °C.")
    m.passo("Insertos da tampa: 14", [S(D.mapa_tampa("insertos"), "Tampa vista por dentro, de cabeça para baixo.")],
            precisa=[("14×", "inserto M3"), ("", "ferro de solda")],
            faca=["Deite a tampa com o lado de dentro para cima.", "<span class='ml' style='background:#EA580C'>A</span> 8 nas <b>torres da placa</b> (duas ao lado de cada botão).",
                  "<span class='ml' style='background:#2563EB'>B</span> 6 nas <b>colunas de fechamento</b> (na borda).", "Apoie o inserto no furo, encoste o ferro e empurre devagar, reto, até ficar rente."],
            confira=["Um parafuso M3 entra com a mão em todos os 14."])
    m.passo("Insertos da base: 8", [S(D.mapa_base_insertos(), "Base vista de cima.")],
            precisa=[("8×", "inserto M3")],
            faca=["<span class='ml' style='background:#EA580C'>A</span> 4 em volta do compartimento da bateria.", "<span class='ml' style='background:#2563EB'>B</span> 2 ao lado da bandeja do step-down.",
                  "<span class='ml' style='background:#16A34A'>C</span> 2 ao lado dos trilhos do carregador."],
            confira=["Um parafuso M3 entra com a mão em todos os 8."])
    if not A:
        m.passo("Insertos do chassi: 2", [R("c_insertos", alt="Chassi de cabeça para baixo, com os dois insertos dourados em cima dos dois postes do centro")], precisa=[("2×", "inserto M3"), ("1×", "ferro de solda (ponta limpa)")],
                faca=["Vire o chassi com o lado dos nomes <b>B1 a B4</b> e dos números <b>1 a 8</b> em relevo para cima.",
                      "No meio do chassi, dentro do círculo dos furos numerados de 1 a 8, há só <b>dois postes redondos e altos, com um furo no topo</b>, na linha que vai do número 1 ao número 5, a 39 mm um do outro. Os dois pininhos finos e maciços perto do 6 e do 7 não são postes.",
                      "Apoie um inserto no furo de cada poste e empurre com o ferro de solda até ficar rente ao topo do poste. Eles seguram o suporte do ESP32."],
                confira=["Os dois insertos estão retos e rentes ao topo do poste."])

    # ------------------------------------------------------------------ 5. LASER
    m.sec("laser", "Cortar o acrílico", "Duas coisas saem do laser: o anel de luz e os discos dos botões. Os desenhos servem para 2 mm e para 3 mm; o que muda é a peça impressa que acompanha.")
    m.passo("Cortar o anel e os discos", [S(D.laser_desenho(), classe="mapa-largo", leg="Os dois arquivos do laser, com uma peça de reserva em cada.")],
            precisa=[("", "<code>laser/anel_acrilico.svg</code> (ou .dxf)"), ("", "<code>laser/discos_botoes.svg</code> (ou .dxf)"), ("", "acrílico <b>fundido</b> (cast), 2 mm ou 3 mm")],
            faca=["Linhas <b style='color:#DC2626'>vermelhas</b>: cortar. Linhas <b style='color:#2563EB'>azuis</b>: só gravar (os símbolos).", "Corte primeiro os furos de dentro e os símbolos, depois os contornos.",
                  "Grave os símbolos no lado que vai ficar <b>para dentro</b> do botão: por fora o disco fica liso e fácil de limpar.", "Tire a película, lave com água e sabão e seque."],
            confira=["Anel: 80 mm por fora, 49 mm por dentro.", "Discos: 36 mm, com um entalhe pequeno embaixo do símbolo."],
            alerta="Não corte policarbonato nem PVC no laser: soltam gases tóxicos. Confirme que a chapa é acrílico (PMMA).")
    m.bloco("Qual acrílico usar em cada lugar",
            tabela(["Peça", "Melhor escolha", "Também serve", "Peça impressa que acompanha"],
                   [("Anel de luz", "branco leitoso de 3 mm", "leitoso de 2 mm; transparente lixado dos dois lados", "<code>anel_luz_3mm</code> ou <code>anel_luz_2mm</code>"),
                    ("Discos dos botões", "branco leitoso (a cor vem dos LEDs) ou leitoso da cor do botão", "transparente de 2 mm lixado com lixa 400 dos dois lados, para ficar fosco", "<code>botao_miolo_3mm</code> ou <code>botao_miolo_2mm</code>")])
            + "<p>Transparente sem lixar deixa ver os dois LEDs como dois pontos. Fosco ou leitoso, o disco acende por inteiro. Se um disco colorido escurecer demais a luz, use LEDs brancos nesse botão (com resistor de 47 Ω).</p>")

    # ------------------------------------------------------------------ 6. ELETRONICA
    if A:
        m.sec("eletronica", "Soldar a placa", f"Mande fabricar a placa com o arquivo <code>pcb/girassom_gerbers_v0.4.0.zip</code> (2 camadas, 1,6 mm, 168 × 120 mm). Solde dos componentes mais baixos para os mais altos. Tudo o que a criança vê fica no lado de <b>cima</b>; só o ESP32 e o conector J1 ficam no lado de <b>baixo</b>.")
        m.passo("Resistores", [I("pcb_1_resistores", "Placa vista de cima com as posições dos resistores destacadas")],
                precisa=[("6×", "150 Ω: R1, R2, R3, R19, R20, R21"), ("2×", "47 Ω: R4 e R22 (botão azul)"), ("8×", "220 Ω: R5 a R12"), ("2×", "10 kΩ: R13, R14"), ("1× + 1×", "100 kΩ em R15, 22 kΩ em R16"), ("1× + 1×", "1 kΩ em R17, 100 Ω em R18")],
                faca=["Confira cada valor com o multímetro antes de soldar.", "Deitados e encostados na placa. Solde por baixo e corte as pernas rente.",
                      "Cada botão tem dois resistores, um para cada LED: R1 e R19 no botão 1, R2 e R20 no 2, R3 e R21 no 3, R4 e R22 no 4."],
                confira=["Nenhum componente dentro do círculo tracejado do centro: ali apoia o anel de luz."],
                dica="Se trocar a cor de algum botão: LED vermelho, amarelo ou verde comum usa 150 Ω; azul, branco ou verde puro usa 47 Ω.")
        m.passo("Diodo, transistor e capacitores", [I("pcb_2_diversos", "Posição do diodo D1, transistor Q1 e capacitores C1 e C2"), S(D.transistor())],
                precisa=[("1×", "diodo 1N4148 (D1)"), ("1×", "transistor BC337 (Q1)"), ("1×", "100 nF (C1)"), ("1×", "100 µF (C2)")],
                faca=["D1: a faixa preta do diodo para o lado da faixa desenhada na placa.", "Q1 (BC337): face lisa para o lado <b>contrário</b> do lado reto do desenho da placa. Assim as pernas C, B e E caem nos furos certos.", "C2: perna longa no furo marcado com +. Deite o capacitor se ele tiver mais de 11 mm."],
                alerta="O desenho da placa foi feito para o S8050 (E B C). O BC337 tem a ordem contrária, por isso entra girado. Se usar um S8050, a face lisa fica para o lado reto do desenho.")
        m.passo("As 4 chaves", [I("pcb_3_chaves", "Posição das quatro chaves tácteis")], precisa=[("4×", "chave táctil 12 × 12 × 7,3")],
                faca=["Encaixe cada chave até o fundo: as 4 pernas fazem um clique na placa.", "Solde as 4 pernas."],
                confira=["Todas bem encostadas e retas. A altura da chave define o curso do botão."])
        m.passo("LEDs dos botões: 2 por botão", [I("pcb_4_leds_botoes", "Posição dos oito LEDs de 5 mm, dois por botão"), S(D.led_polaridade())],
                precisa=[("8×", "LED 5 mm difuso, 2 de cada cor"), ("", "um palito de 1 mm")],
                faca=["Em cada botão há dois LEDs: LB (acima da chave) e LC (abaixo). LB1 e LC1 vermelhos, LB2 e LC2 amarelos, LB3 e LC3 verdes, LB4 e LC4 azuis.",
                      "Perna <b>longa</b> no furo <b>quadrado</b>.", "Deixe o LED 1 mm acima da placa (ponha o palito por baixo enquanto solda) e bem em pé."],
                confira=["Os 8 LEDs estão retos e na mesma altura."], dica="LED invertido não estraga, só não acende. Dá para testar cada um depois, com o programa gravado.")
        m.passo("LEDs do anel", [I("pcb_5_leds_anel", "Posição dos oito LEDs de 3 mm em círculo")], precisa=[("8×", "LED 3 mm difuso"), ("1×", "peça anel de luz, como gabarito")],
                faca=["Ponha os 8 LEDs, perna longa no furo quadrado, sem soldar.", "Encaixe o anel de luz impresso por cima: cada LED entra no seu túnel.", "Vire tudo, solde, e tire o anel de luz."],
                confira=["O anel de luz entra e sai sem forçar nenhum LED."])
        m.passo("Encoder e buzzer", [I("pcb_6_encoder_buzzer", "Posição do encoder no centro e do buzzer")], precisa=[("1×", "encoder EC11"), ("1×", "buzzer passivo")],
                faca=["Encoder: 5 pinos e 2 garras. Encoste bem na placa e solde tudo, inclusive as garras.", "Buzzer: o + do buzzer no furo marcado com +.", "Tire o adesivo do buzzer só no final."])
        m.passo("Por baixo: soquete do ESP32 e conector", [I("pcb_7_esp32", "Placa vista por baixo com a posição do ESP32 e do conector J1")],
                precisa=[("2×", "barra de pinos fêmea 1 × 15"), ("1×", "conector JST-XH de 3 pinos (J1)"), ("1×", "ESP32, só para alinhar")],
                faca=["Vire a placa. Encaixe as duas barras fêmea nos pinos do ESP32.", "Ponha o conjunto na placa por <b>baixo</b>, com o ESP32 de <b>costas para a placa</b> (os componentes dele ficam virados para você) e a antena para o lado escrito <b>antena</b>.",
                      "Solde as barras pelo lado de cima da placa. Solde o J1.", "Tire o ESP32 do soquete e guarde: ele volta na montagem da tampa."],
                confira=["Os furos do ESP32 são alongados: servem para fileiras de 23 a 28 mm.", "Olhando o ESP32 encaixado: pinos EN e D23 do lado da antena; VIN e 3V3 do lado do USB."],
                alerta="Antes de mandar fabricar a placa, confirme que o seu ESP32 tem 30 pinos (15 de cada lado).")
    else:
        m.sec("eletronica", "Soldar no chassi", "O chassi impresso faz o papel da placa: segura cada componente no lugar exato. Os fios ligam tudo por baixo. Faça um grupo de fios por vez, na ordem dos passos, e marque cada um como feito.")
        m.passo("Chaves, encoder e buzzer entram por cima", [R("c_cima", alt="Chassi visto de cima com as quatro chaves, o encoder e o buzzer entrando")],
                precisa=[("4×", "chave táctil"), ("1×", "encoder EC11"), ("1×", "buzzer passivo")],
                faca=["O lado de <b>cima</b> do chassi é o liso (o lado de baixo tem B1 a B4 e os números em relevo).", "Encaixe as 4 chaves, o encoder no centro e o buzzer, até encostarem.",
                      "Buzzer: o + para o lado marcado no mapa do passo seguinte.", "Vire o chassi e dobre de leve duas pernas de cada peça para fora, para não caírem."],
                confira=["As chaves estão encostadas e retas: a altura delas define o curso do botão."])
        m.passo("LEDs entram por baixo", [R("c_leds", alt="Chassi de cabeça para baixo com os LEDs entrando"), S(D.led_polaridade())],
                precisa=[("8×", "LED 5 mm, 2 de cada cor"), ("8×", "LED 3 mm")],
                faca=["Com o chassi de cabeça para baixo, empurre cada LED até a aba encostar no rebaixo.", "Em cada botão vão dois LEDs da mesma cor: B1 vermelho, B2 amarelo, B3 verde, B4 azul.",
                      "Vire cada LED para que a perna <b>longa</b> fique no ponto <b>vermelho</b> do mapa do próximo passo.", "Uma gota pequena de cola quente na aba de cada LED, longe das pernas."],
                confira=["Olhando por cima, as 16 cabeças de LED aparecem na mesma altura."])
        m.passo("Conheça o lado da solda", [I("corte_botao_fios", "Corte de um botão na versão com fios"), S(D.mapa_solda("vazio"), classe="mapa-largo", leg="Chassi visto por baixo. Pontos vermelhos: perna longa (+) dos LEDs e + do buzzer.")], num=False,
                faca=["Todos os mapas a seguir mostram o chassi <b>de cabeça para baixo</b>, como ele fica na sua mesa enquanto você solda, com o texto em relevo legível.",
                      "Virado assim, o botão 1 fica no canto de cima à <b>direita</b> e o buzzer em cima, no meio.", "As pernas ficam em pequenos rebaixos: sobra cerca de 2 mm de perna para soldar o fio.",
                      "Corte cada fio 3 cm mais comprido que o caminho. Descasque 3 mm, estanhe a ponta, solde, e cubra com termo-retrátil quando for emenda."])
        m.passo("Prove o ESP32 no lugar (sem soldar)", [R("c_esp", alt="ESP32 e suporte sendo parafusados no chassi de cabeça para baixo")],
                precisa=[("1×", "ESP32 DevKit"), ("1×", "suporte do ESP32"), ("2×", "parafuso M3 × 8")],
                faca=["Deite o ESP32 no centro, com os <b>componentes virados para o chassi</b>, os pinos para cima, a antena para a <b>direita</b> e o USB para a <b>esquerda</b>.",
                      "Ponha o suporte por cima (os pinos passam pelos dois rasgos) e aperte os 2 parafusos só um pouco.",
                      "Repare: o ESP32 fica <b>em cima das pernas do giratório</b>. Depois de parafusado, não dá mais para soldar ali.",
                      "Tire o suporte e o ESP32 de novo. Por isso o próximo passo são os fios do giratório, e só depois o ESP32 entra de vez."],
                confira=["O ESP32 encosta nos dois pininhos da ponta da antena e no apoio redondo do lado do USB, e não balança quando o suporte está apertado."])
        m.passo("Fios do giratório (com o ESP32 fora)", [S(D.mapa_solda("giratorio"), classe="mapa-largo", leg="Só o centro do chassi, ampliado. O ESP32 aparece transparente: ele ainda está fora.")],
                precisa=[("5×", "fio de 12 cm"), ("2×", "resistor 10 kΩ"), ("", "fita crepe para etiquetar")],
                faca=["Solde um fio em cada uma das 5 pernas do encoder, nas cores da tabela, e leve cada um para fora da área do ESP32, deitado no chassi.",
                      "Solde os dois resistores de 10 kΩ: um entre a perna A e o fio vermelho, outro entre a perna B e o fio vermelho.", "Cubra as 5 soldas com fita isolante ou Kapton.",
                      "As outras pontas ficam <b>soltas</b> por enquanto: elas vão nos pinos do ESP32 nos próximos passos."],
                extra=tabela(["Perna do encoder", "Cor sugerida", "Vai para"], [("A", "azul", "pino D34 (e 10 kΩ até 3V3)"), ("B", "verde", "pino D35 (e 10 kΩ até 3V3)"), ("C (a do meio, do lado de 3 pernas)", "preto", "GND"), ("S1 (lado de 2 pernas)", "vermelho", "3V3"), ("S2 (lado de 2 pernas)", "roxo", "pino D13")]),
                alerta="Nenhuma solda do encoder pode passar de 3 mm de altura: o ESP32 fica logo acima.")
        m.passo("ESP32 no lugar e 3 fios do giratório", [R("c_esp", alt="ESP32 e suporte sendo parafusados no chassi de cabeça para baixo")],
                precisa=[("1×", "ESP32 DevKit"), ("1×", "suporte do ESP32"), ("2×", "parafuso M3 × 8"), ("", "fita isolante")],
                faca=["Cole uma tira de fita isolante sobre a blindagem metálica do ESP32.", "Deite o ESP32 como na prova: componentes para o chassi, antena para a <b>direita</b>, USB para a <b>esquerda</b>. Os fios do giratório saem por baixo dele, sem cruzar por cima.",
                      "Ponha o suporte e aperte bem os 2 parafusos.", "Solde 3 das pontas soltas do giratório: <b>azul no D34</b>, <b>verde no D35</b>, <b>roxo no D13</b> (veja o mapa do passo anterior).",
                      "O vermelho e o preto do giratório ficam para os dois próximos passos."],
                confira=["Nenhum fio do encoder ficou esmagado embaixo do ESP32.", "O ESP32 não balança.", "Lendo os pinos: EN, VP, VN... na fileira de <b>baixo</b>; D23, D22... na fileira de <b>cima</b>."],
                dica="Se você imprimiu o chassi antes da v0.4.3 (sem o apoio do lado do USB) e o ESP32 balança, um calço de EVA ou uma gota de cola quente entre o conector USB e o chassi resolve.")
        m.passo("Fio vermelho: 3V3", [S(D.mapa_solda("3v3"), classe="mapa-largo")], precisa=[("", "fio vermelho")],
                faca=["Um fio vermelho sai do pino <b>3V3</b> e passa pelas 4 chaves, sempre na perna marcada no mapa.", "No mesmo pino 3V3 solde também a ponta solta do <b>fio vermelho do giratório</b> (o que tem os dois resistores de 10 kΩ). No mapa ele não aparece: está embaixo do ESP32."],
                dica="Cada chave tem 4 pernas, ligadas duas a duas por dentro. Use sempre as duas da <b>diagonal</b> mostrada: uma para o 3V3, a outra para o sinal.")
        m.passo("Fio preto: GND e resistores dos LEDs", [S(D.mapa_solda("gnd"), classe="mapa-largo")], precisa=[("6×", "resistor 150 Ω"), ("2×", "resistor 47 Ω (botão azul)"), ("8×", "resistor 220 Ω (anel)"), ("", "fio preto ou fio nu")],
                faca=["Solde um resistor na perna <b>curta</b> de cada LED: 150 Ω nos botões 1, 2 e 3; 47 Ω no botão 4; 220 Ω nos 8 do anel.", "Junte a outra ponta de todos os resistores com um fio preto que dá a volta, como no mapa.",
                      "Ligue esse fio preto aos dois pinos <b>GND</b> do ESP32.", "No pino GND da fileira de baixo (ao lado do VIN) solde também a ponta solta do <b>fio preto do giratório</b>. No mapa ele não aparece: está embaixo do ESP32."],
                confira=["Cada LED tem o <b>seu</b> resistor. Dois LEDs nunca dividem um resistor."])
        m.passo("Sinal dos 4 botões", [S(D.mapa_solda("botoes"), classe="mapa-largo")], precisa=[("4×", "fio")],
                faca=["Da perna de sinal de cada chave (a da diagonal oposta à do fio vermelho) sai um fio até o ESP32."],
                extra=tabela(["Botão", "Pino do ESP32"], [("B1 vermelho", "D32"), ("B2 amarelo", "D33"), ("B3 verde", "D27"), ("B4 azul", "D14")]))
        m.passo("LEDs dos botões", [S(D.mapa_solda("leds_botoes"), classe="mapa-largo")], precisa=[("4×", "fio")],
                faca=["Em cada botão, una as pernas <b>longas</b> dos dois LEDs com um fio.", "Desse fio sai um só fio até o pino do ESP32."],
                extra=tabela(["LEDs do botão", "Pino do ESP32"], [("B1 vermelho", "D26"), ("B2 amarelo", "D4"), ("B3 verde", "D2"), ("B4 azul", "D15")]))
        m.passo("LEDs do anel", [S(D.mapa_solda("anel"), classe="mapa-largo")], precisa=[("8×", "fio")],
                faca=["Da perna <b>longa</b> de cada LED do anel sai um fio até o ESP32. Os números 1 a 8 estão em relevo no chassi."],
                extra=tabela(["LED do anel", "1", "2", "3", "4", "5", "6", "7", "8"], [("Pino do ESP32", "D23", "D22", "D21", "D19", "D18", "D5", "TX2", "RX2")]),
                dica="TX2 e RX2 são os pinos GPIO17 e GPIO16.")
        m.passo("Buzzer e transistor", [S(D.buzzer_zoom(), classe="mapa-largo", leg="As peças pequenas do som, ampliadas. Os números batem com a lista ao lado."), S(D.mapa_solda("buzzer"), classe="mapa-largo", leg="Onde ficam os pinos VIN, D25 e GND no ESP32.")],
                precisa=[("1×", "buzzer (tem + e − marcados)"), ("1×", "transistor BC337 (pecinha preta de 3 pernas)"), ("1×", "diodo 1N4148 (pecinha de vidro laranja com uma faixa preta numa ponta)"), ("1×", "resistor 1 kΩ"), ("1×", "resistor 100 Ω")],
                faca=["<b>1</b> Perna <b>+</b> do buzzer: solde o resistor de 100 Ω e, na outra ponta dele, o fio até o pino <b>VIN</b> (5 V).",
                      "<b>2</b> Perna <b>−</b> do buzzer: fio até a perna <b>C</b> do transistor. Com a face lisa virada para você e as pernas para baixo, a ordem é C, B, E da esquerda para a direita.",
                      "<b>3</b> Perna <b>B</b> (meio): resistor de 1 kΩ e, depois dele, o fio até o pino <b>D25</b>.",
                      "<b>4</b> Perna <b>E</b>: no fio preto (GND).",
                      "<b>5</b> <b>Diodo</b>: uma perna dele em cada perna do buzzer, encostado no buzzer. A ponta com a <b>faixa preta</b> vai na perna <b>+</b>; a ponta sem faixa vai na perna <b>−</b>. Ele protege o transistor. Se ficar ao contrário, o som não funciona.",
                      "Envolva o transistor em termo-retrátil e prenda com uma gota de cola quente."])
        m.passo("Cabo de energia e medidor da bateria", [S(D.energia_zoom(), classe="mapa-largo", leg="Só a fileira de pinos que começa em VIN, ampliada. Os números batem com a lista ao lado.")],
                precisa=[("1×", "conector de 3 vias com fios (vermelho 5 V, preto GND, laranja BAT), 15 cm"), ("1×", "resistor 100 kΩ"), ("1×", "resistor 22 kΩ"), ("1×", "capacitor cerâmico 100 nF"), ("1×", "capacitor 100 µF (opcional)"), ("", "um pedaço de fio preto")],
                faca=["<b>Vermelho</b> do cabo (5 V) no pino <b>VIN</b>.",
                      "<b>Preto</b> do cabo (GND) num pedaço de fio preto que vai até o pino <b>GND</b>, ao lado do VIN. Nesse fio preto vão ser soldadas também as pernas do item 4.",
                      "<b>Laranja</b> do cabo (BAT): solde na ponta de um resistor de <b>100 kΩ</b>. A outra perna do resistor vai no pino <b>VP</b> (o penúltimo da fileira).",
                      "No mesmo pino VP solde mais duas pernas: uma do resistor de <b>22 kΩ</b> e uma do capacitor de <b>100 nF</b>. As outras pernas dos dois vão no fio preto.",
                      "Opcional: capacitor de 100 µF deitado, perna <b>+</b> no VIN e perna <b>−</b> (lado da faixa clara) no GND.",
                      "Cubra as emendas com termo-retrátil e deixe o conector na ponta do cabo."],
                confira=["Com o multímetro em resistência, entre a ponta do fio laranja e o pino GND: cerca de 122 kΩ (100 + 22)."],
                dica="Para que servem os dois resistores: o ESP32 aguenta no máximo 3,3 V num pino, e a bateria chega a 8,4 V. O de 100 kΩ e o de 22 kΩ dividem a tensão (8,4 V viram 1,5 V) para o programa medir a carga com segurança. O 100 nF só tira o ruído.",
                alerta="O fio BAT leva a tensão da bateria (até 8,4 V). Ele só pode chegar ao ESP32 passando pelo resistor de 100 kΩ.")
        todas = [("3V3", "perna de 3V3 das 4 chaves; S1 do encoder; os dois 10 kΩ"), ("GND (os dois)", "resistores de todos os LEDs; C do encoder; emissor do transistor; 22 kΩ; 100 nF; fio GND do cabo"),
                 ("VIN", "fio de 5 V do cabo; 100 Ω do buzzer"), ("VP (GPIO36)", "100 kΩ do fio BAT; 22 kΩ; 100 nF"), ("D32, D33, D27, D14", "sinal dos botões 1, 2, 3, 4"),
                 ("D26, D4, D2, D15", "LEDs dos botões 1, 2, 3, 4"), ("D23, D22, D21, D19, D18, D5, TX2, RX2", "LEDs 1 a 8 do anel"), ("D34, D35", "encoder A e B"), ("D13", "encoder S2"), ("D25", "1 kΩ da base do transistor")]
        m.passo("Conferência final dos fios", [S(D.mapa_solda("tudo"), classe="mapa-largo", leg="Pinos usados em destaque. EN, VN, TX0, RX0 e D12 ficam livres.")],
                faca=["Com o multímetro em continuidade (bip), confira cada linha da tabela.", "Confira que <b>não</b> há continuidade entre 3V3 e GND, nem entre VIN e GND.", "Olhe cada solda: nenhum fio desfiado encostando no pino vizinho.", "Prenda os feixes de fios nos rasgos do chassi com abraçadeiras pequenas."],
                extra=tabela(["Pino do ESP32", "Ligado a"], todas))

    # ------------------------------------------------------------------ 7. GRAVAR
    m.sec("gravar", "Gravar o programa", "Dá para gravar e testar a eletrônica na bancada, só com o cabo USB, antes de montar qualquer coisa na caixa.")
    m.passo("Gravar pelo Arduino IDE", [],
            precisa=[("1×", "cabo USB de dados para o ESP32"), ("", "Arduino IDE com o pacote esp32 instalado")],
            faca=["Abra <code>firmware/arduino/girassom/girassom.ino</code>.", "Em Ferramentas, Placa, escolha <b>DOIT ESP32 DEVKIT V1</b> e a porta do cabo.", "Clique em Carregar. Se parar em “Connecting...”, segure o botão BOOT do ESP32 até começar."
                  + (" Na versão A o ESP32 pode ser gravado fora da placa." if A else "")],
            confira=["Ao terminar, o brinquedo toca uma melodia curta e acende o anel."],
            dica="O programa foi testado em simulador, não em um ESP32 de verdade. Se a compilação acusar algum erro, me mande a mensagem.")
    m.passo("Teste de bancada", [],
            faca=[("Encaixe o ESP32 no soquete da placa, " if A else "Com o chassi ainda na mesa, ") + "ligue o cabo USB no computador.", "Aperte cada chave com o dedo: os dois LEDs daquele botão acendem e toca uma nota.",
                  "Gire o encoder: a luz anda pelo anel nos dois sentidos. Aperte o encoder: ele responde."],
            confira=["Os 8 LEDs dos botões e os 8 do anel acendem.", "Há som.", "Se a luz andar no sentido contrário do giro, troque <code>ENC_SENTIDO</code> para −1 no topo do programa."],
            dica="LED que não acende quase sempre está invertido. " + ("Dessolde, vire e solde de novo." if A else "Troque as duas pernas de lugar."))

    # ------------------------------------------------------------------ 8. ENERGIA
    m.sec("energia", "Energia na base", "Tudo o que é bateria fica na base, atrás de uma tampa interna parafusada. Trabalhe com a chave desligada e confira a polaridade com o multímetro a cada etapa.")
    m.passo("Como a energia é ligada", [S(D.energia(v), classe="mapa-largo")], num=False,
            faca=["Caminho: bateria, BMS, fusível, chave, step-down, " + ("conector J1 da placa." if A else "cabo de 3 fios até a tampa."), "O carregador USB-C liga direto na saída do BMS, antes da chave.", "O terceiro fio (BAT) deixa o programa medir a bateria e avisar quando está fraca."])
    m.passo("Onde cada coisa mora na base", [S(D.mapa_base(), "Base vista de cima. Atrás fica a bateria; a entrada USB sai pela lateral direita.")], num=False,
            extra=legenda([(1, "compartimento da bateria"), (2, "bolso do BMS e das emendas"), (3, "passagem dos fios da bateria para o BMS"), (4, "saída dos fios do bolso"), (5, "bandeja do step-down"),
                           (6, "trilhos do carregador USB-C"), (7, "furo da entrada USB, na parede"), (8, "rebaixo da chave liga/desliga (ela entra por fora)"), (9, "pentes que guiam os fios pelo fundo"), (10, "colunas de fechamento (são 6)"), (11, "berço do porta-fusível")]))
    m.passo("Ajustar o step-down para 5,0 V", [S(D.stepdown(), classe="mapa-largo")], precisa=[("1×", "step-down"), ("1×", "multímetro"), ("", "bateria ou fonte de 7 a 9 V")],
            faca=["Na bancada, ligue só a <b>entrada</b> (IN+ e IN−) na bateria.", "Meça a saída (OUT+ e OUT−) e gire o parafusinho do ajuste até ler <b>5,00 V</b>.", "Pingue uma gota de esmalte no parafusinho para ele não sair do lugar."],
            alerta="Faça isto antes de ligar qualquer coisa na saída. Mais de 5,5 V queima o ESP32.")
    m.passo("Chave liga/desliga", [R("b_chave", alt="Base de cabeça para baixo com a chave entrando pelo fundo")], precisa=[("1×", "chave KCD1"), ("2×", "fio vermelho de 12 cm")],
            faca=["Vire a base de cabeça para baixo.", "Empurre a chave por <b>fora</b>, no rebaixo do fundo, até as garras fazerem clique.", "Desvire a base. Por dentro, solde um fio em cada terminal e cubra com termo-retrátil."],
            confira=["A tecla fica abaixo do fundo da caixa: não encosta na mesa.", "O lado marcado LIGA no fundo corresponde à posição ligada (confira com o multímetro)."])
    m.passo("Step-down", [R("b_step", alt="Step-down entrando na bandeja com a trava por cima")], precisa=[("1×", "step-down já ajustado"), ("1×", "trava do step-down"), ("2×", "parafuso M3 × 6")],
            faca=["Solde antes os 4 fios no step-down: 2 na entrada, 2 na saída, com 12 cm cada.", "Deite o step-down na bandeja, com a <b>entrada (IN) para o lado do centro</b> da caixa e a saída para a parede.", "Ponha a trava por cima e aperte os 2 parafusos."],
            confira=["O step-down não se mexe."])
    m.passo("Carregador USB-C", [R("b_usb", alt="Carregador USB-C entrando nos trilhos com a trava por cima")], precisa=[("1×", "carregador step-up 2S USB-C"), ("1×", "trava do carregador"), ("2×", "parafuso M3 × 6")],
            faca=["Solde antes 2 fios na saída do carregador (B+ e B−, ou OUT+ e OUT−), com 20 cm.", "Deslize o carregador nos trilhos até o conector USB encostar no furo da parede.", "Ponha a trava por cima e aperte os 2 parafusos."],
            confira=["Um cabo USB-C entra e sai por fora sem empurrar o carregador para dentro."],
            alerta="<b>Imprimiu a base da v0.4.1?</b> Ela foi feita para uma placa de 25 mm e o carregador real tem 38 mm. Corte com o alicate de corte, rente ao fundo, a paredinha de trás do berço (a que tem um rasgo no meio, a uns 28 mm da parede do USB) e lixe. A placa apoia nos trilhos e a ponta que sobra fica no ar; a trava e as torres continuam as mesmas.")
    m.passo("Bateria e BMS", [R("b_bat", alt="Pack de bateria e BMS entrando nos compartimentos")], precisa=[("1×", "pack 2S"), ("1×", "BMS 2S 20 A"), ("1×", "porta-fusível com fusível de 1 A"), ("2×", "abraçadeira pequena"), ("", "espuma ou EVA")],
            faca=["Ligue o BMS no pack antes: B− no negativo, B+ no positivo e o fio do meio (BM) na emenda entre as duas células.", "Bateria no compartimento grande, calçada com espuma para não chacoalhar.", "BMS deitado no bolso ao lado, que é mais comprido que a bateria. Os fios da bateria passam pelo rasgo entre os dois.",
                  "Emende um fio do porta-fusível no P+ do BMS e cubra com termo-retrátil. Deite o porta-fusível no berço na frente do bolso e prenda com as 2 abraçadeiras."],
            alerta="Nunca solde direto na célula de lítio. Use pack pronto, soldado a ponto. Sem cola quente perto da bateria.")
    m.passo("Ligar os fios da base", [S(D.base_fios(v), classe="mapa-largo", leg="Caminho sugerido dos fios, passando pelos pentes do fundo.")],
            extra=legenda([(1, "bateria ao BMS: B+, BM (meio do pack) e B−"), (2, "saída do BMS: P+ e P−"), (3, "par vermelho e preto do carregador, emendado em P+ e P−"), (4, "P+ passa pelo fusível e vai a um terminal da chave"),
                           (5, "do outro terminal da chave ao IN+ do step-down; P− vai direto ao IN−"), (6, "OUT+ (5 V) e OUT− (GND) do step-down até o cabo"), (7, "cabo de 3 fios: 5 V, GND e BAT. O fio BAT (laranja) sai do terminal da chave que vai ao step-down")]),
            faca=["Faça as emendas na ordem dos números, com a chave <b>desligada</b>.", "Termo-retrátil em toda emenda. Deite os fios nos pentes do fundo.", ("Na ponta do cabo vai o conector fêmea do J1. Ordem dos fios igual à escrita na placa ao lado do J1." if A else "Na ponta do cabo vai o par do conector de 3 vias que você soldou no chassi. Mesma ordem: 5 V, GND, BAT.")],
            confira=["Chave desligada: 0 V no cabo.", "Chave ligada: <b>5,0 V</b> entre 5 V e GND; entre BAT e GND, a tensão da bateria (6,5 a 8,4 V).", "Com o USB-C ligado, a luz do carregador indica carga, mesmo com a chave desligada."],
            alerta="Confira a polaridade do cabo com o multímetro antes de ligá-lo na tampa. Invertido, queima o ESP32.")
    m.passo("Tampa da bateria", [R("b_tampa_bat", alt="Tampa da bateria descendo sobre o compartimento com quatro parafusos")], precisa=[("1×", "tampa da bateria"), ("4×", "parafuso M3 × 6")],
            faca=["Confira que os fios saem pelo rasgo e nenhum fica esmagado.", "Feche com a tampa da bateria e os 4 parafusos."],
            confira=["A bateria não se mexe ao sacudir a base."],
            alerta="Esta tampa é a segunda barreira entre a criança e a bateria. Nunca deixe sem ela.")

    # ------------------------------------------------------------------ 9. TAMPA
    m.sec("tampa", "Montar a tampa", "A tampa é montada de cabeça para baixo, apoiada em dois calços, uma peça de cada vez. A ordem dos passos é a ordem em que as peças entram.")
    m.passo("Apoiar a tampa", [R("l_apoio", alt="Tampa de cabeça para baixo apoiada em um calço que passa entre os botões"), S(D.mapa_tampa("geral"), "A tampa vista por dentro, de cabeça para baixo.")],
            precisa=[("1×", "tampa com os 14 insertos"), ("2×", "calço de 2 cm ou mais")],
            faca=["Ponha os dois calços lado a lado e deite a tampa por cima, de cabeça para baixo. Os calços apoiam a parte lisa, entre as duas fileiras de botões, um de cada lado do centro.",
                  "Os furos dos botões e do giratório precisam ficar <b>livres por baixo</b>: os botões descem 4 mm e o giratório 13 mm abaixo da tampa.", "Vire a tampa de forma que o duto do som (os furinhos) fique para o <b>seu</b> lado."],
            extra=legenda([(1, "furo do botão"), (2, "guia do botão, com duas nervuras"), (3, "torre da placa (são 8)"), (4, "coluna de fechamento (são 6)"), (5, "aro que recebe o acrílico e o anel de luz"), (6, "furo do giratório"), (7, "duto do som"), (8, "janela de luz (são 8)")]),
            dica="De cabeça para baixo, o botão 1 (vermelho) fica no canto perto de você, à esquerda.")
    m.passo("Os 4 aros", [R("l_botoes", marcas_botoes(48), alt="Quatro aros entrando nas guias da tampa")], precisa=[("4×", "aro do botão")],
            faca=["Solte cada aro na sua guia, com a parte estreita para baixo.", "Gire até os dois rasgos acharem as nervuras: o aro desce sozinho.",
                  "Cores: <b style='color:#DC2626'>1 vermelho</b>, <b style='color:#B45309'>2 amarelo</b>, <b style='color:#16A34A'>3 verde</b>, <b style='color:#2563EB'>4 azul</b>."],
            confira=["Cada aro sobe e desce livre quando você empurra por baixo."])
    m.passo("Os 4 discos de acrílico", [R("l_discos", marcas_botoes(44), alt="Quatro discos de acrílico entrando nos aros")], precisa=[("4×", "disco de acrílico")],
            faca=["Ponha um disco dentro de cada aro, com o lado <b>gravado para cima</b> (para dentro do brinquedo).", "O entalhe do disco encaixa no dentinho do aro. Assim o símbolo fica em pé.",
                  "Símbolos: 1 círculo, 2 estrela, 3 triângulo, 4 quadrado."],
            confira=["Cada disco assenta inteiro no fundo do aro e não gira."])
    m.passo("Os 4 miolos", [R("l_miolos", marcas_botoes(44), alt="Quatro miolos brancos entrando por cima dos discos")], precisa=[("4×", "miolo (o de 2 mm ou o de 3 mm, igual ao acrílico dos discos)")],
            faca=["Ponha um miolo sobre cada disco, com o tubo para baixo.", "Os rasgos do miolo acham as mesmas duas nervuras da guia.", "O pino do centro fica virado para cima: é ele que aperta a chave."],
            confira=["A aba do miolo apoia na borda do aro.", "Empurrando o botão por baixo, as três peças sobem juntas."])
    m.passo("O giratório", [R("l_gira", alt="Giratório entrando no furo do centro da tampa")], precisa=[("1×", "giratório")],
            faca=["Solte o giratório no furo do centro, com a parte de pegar para baixo.", "A aba larga fica para dentro e apoia na tampa."],
            confira=["Ele gira livre."],
            alerta="Antes de imprimir o giratório, meça o seu encoder com o paquímetro: da face de cima da placa (ou do chassi) até a ponta do eixo. O modelo espera <b>26,5 mm</b>. Se der outra medida, mude <code>ENC_EIXO_H</code> e exporte de novo: o giratório fica certo quando a ponta do eixo encosta no fundo do furo dele.")
    m.passo("O anel de acrílico", [R("l_acr", alt="Anel de acrílico entrando no aro em volta do giratório")], precisa=[("1×", "anel de acrílico, limpo e sem película")],
            faca=["Deite o anel de acrílico dentro do aro redondo, em volta do giratório.", "Ele encosta direto no teto da tampa e cobre as 8 janelas de luz."],
            confira=["O anel fica deitado por inteiro, sem ficar em cima da borda do aro.", "O giratório continua girando livre."],
            dica="É este anel que a criança vê por fora como as 8 luzes em volta do giratório. Marcas de dedo aparecem: segure pelas bordas.")
    m.passo("O anel de luz", [R("l_anel", alt="Anel de luz impresso entrando por cima do anel de acrílico"), R("l_anel_ok", alt="Anel de luz no lugar")], precisa=[("1×", "anel de luz (o de 2 mm ou o de 3 mm, igual ao acrílico do anel)")],
            faca=["Ponha o anel de luz por cima do acrílico, com os 8 túneis virados para cima.", "A aba do lado de fora encaixa no vão do aro: só entra em uma posição."],
            confira=["Cada túnel fica em cima de uma janela.", "O anel de luz fica um pouco acima do aro: é a placa que vai apertá-lo."])
    if A:
        m.passo("A placa", [R("l_placa_A", alt="Placa de circuito descendo sobre a tampa com os componentes para baixo")], precisa=[("1×", "placa soldada, sem o ESP32")],
                faca=["Vire a placa com os LEDs e as chaves para <b>baixo</b> e o buzzer para o seu lado.", "Desça devagar: o eixo do encoder entra no giratório e os 8 LEDs do anel entram nos túneis.",
                      "Gire o giratório por baixo até o eixo em D encaixar. A placa então assenta nas 8 torres."],
                confira=["A placa apoia nas 8 torres sem balançar.", "Por baixo, apertando cada botão, sente-se o clique."])
        m.passo("8 parafusos da placa", [R("l_paraf_A", alt="Oito parafusos prendendo a placa nas torres"), S(D.mapa_tampa("parafusos"), "Ordem de aperto, em cruz.")], precisa=[("8×", "parafuso M3 × 8")],
                faca=["Ponha os 8 parafusos sem apertar.", "Aperte em cruz, na ordem dos números, só até encostar. Não force."],
                confira=["Cada botão faz clique e volta.", "O giratório gira com os estalinhos do encoder e também aperta."])
        m.passo("ESP32 no soquete", [R("l_esp_A", alt="ESP32 sendo encaixado no soquete, no meio da placa")], precisa=[("1×", "ESP32 já gravado")],
                faca=["Encaixe o ESP32 nas duas barras fêmea, com os componentes virados para <b>cima</b> (para você).", "Antena para o lado escrito <b>antena</b> na placa.", "Aperte por igual até os pinos entrarem todos."],
                confira=["Nenhum pino ficou para fora nem torto.", "EN e D23 do lado da antena."])
    else:
        m.passo("O chassi", [R("l_placa_B", alt="Chassi com os componentes descendo sobre a tampa")], precisa=[("1×", "chassi com tudo soldado e o ESP32")],
                faca=["Segure o chassi com os fios para <b>cima</b> e o buzzer para o seu lado.", "Desça devagar: o eixo do encoder entra no giratório e os 8 LEDs do anel entram nos túneis.",
                      "Gire o giratório por baixo até o eixo em D encaixar. O chassi então assenta nas 8 torres."],
                confira=["O chassi apoia nas 8 torres sem balançar.", "Nenhum fio ficou preso entre o chassi e uma torre."])
        m.passo("8 parafusos do chassi", [R("l_paraf_B", alt="Oito parafusos prendendo o chassi nas torres"), S(D.mapa_tampa("parafusos"), "Ordem de aperto, em cruz.")], precisa=[("8×", "parafuso M3 × 8")],
                faca=["Ponha os 8 parafusos sem apertar.", "Aperte em cruz, na ordem dos números, só até encostar. Não force."],
                confira=["Cada botão faz clique e volta.", "O giratório gira com os estalinhos do encoder e também aperta."])
    m.passo("Teste da tampa pronta", [R("l_pronta_" + sufixo, alt="Tampa completa, vista por dentro")],
            faca=["Com os 8 parafusos apertados, nada mais cai: pode virar a tampa de frente.", "Ligue o cabo USB no ESP32 e teste os 4 botões, o giratório e o anel, agora pelo lado de fora."],
            confira=["Os 4 discos acendem por igual, cada um na sua cor.", "As 8 janelas do anel acendem uma por vez, sem vazar para a vizinha.", "Puxando cada botão e o giratório com força, nenhum sai."])

    # ------------------------------------------------------------------ 10. FECHAR
    m.sec("fechar", "Fechar a caixa")
    m.passo("Ligar o cabo e encaixar", [R("f_fechar_" + sufixo, alt="Tampa descendo sobre a base")],
            faca=["Com a chave <b>desligada</b>, ligue o cabo de 3 fios da base " + ("no conector J1 da placa." if A else "no conector do chassi."),
                  "Desça a tampa sobre a base: a bateria fica do mesmo lado do duto do som (atrás), a entrada USB na lateral direita.", "As bordas têm um encaixe macho e fêmea. Aperte em volta até fechar por igual."],
            confira=["Nenhum fio esmagado na divisão.", "Ligue a chave: o brinquedo toca a melodia de início."])
    m.passo("6 parafusos por baixo", [R("f_paraf", alt="Caixa de cabeça para baixo com seis parafusos entrando pelo fundo")], precisa=[("6×", "parafuso M3 × 16 Allen"), ("1×", "chave Allen de 2,5 mm de braço longo (os furos têm 32 mm de fundo)")],
            faca=["Vire a caixa sobre um pano macio.", "Ponha os 6 parafusos nos furos do fundo e aperte em cruz, sem forçar."],
            confira=["As cabeças ficam 32 mm para dentro dos furos, fora do alcance dos dedos.", "A divisão entre tampa e base fechou por igual em toda a volta."])

    # ------------------------------------------------------------------ 11. TESTAR E BRINCAR
    m.sec("usar", "Testar e brincar")
    m.bloco("Testes de segurança, antes de entregar",
            tabela(["Teste", "Como fazer", "Passa se"],
                   [("Queda", "10 quedas de 1 m sobre piso duro", "nada solta, nada trinca"), ("Tração", "puxar cada botão e o giratório com 9 kg (balança de mala) por 10 s", "nenhum sai"),
                    ("Som", "aplicativo de decibelímetro a 25 cm, no volume mais alto", "menos de 70 dB; se passar, baixe o volume no menu dos pais"), ("Temperatura", "30 minutos de uso e uma carga completa", "caixa fria ao toque")])
            + "<p class='alerta'><b>Atenção.</b> É um projeto caseiro, não um brinquedo certificado. Use sempre com um adulto por perto. Carregue desligado e longe da criança. Repita os testes depois de qualquer queda forte.</p>")
    m.bloco("As 8 fases",
            tabela(["Fase", "Nome", "Idade", "Como é"],
                   [("1", "Toca e Brilha", "10 meses +", "tudo responde com luz e som, sem regra"), ("2", "Cadê a Luz?", "18 meses +", "apertar o botão que está aceso"), ("3", "Pianinho", "2 anos +", "a luz mostra a próxima nota de 3 músicas"),
                    ("4", "Genius", "3 anos +", "memória: repetir a sequência que cresce"), ("5", "Pega-Luz", "4 anos +", "reflexo: apertar antes de apagar, 3 vidas"), ("6", "Roleta", "4 anos +", "parar a luz que gira em cima do alvo"),
                    ("7", "Contar", "4 anos +", "apertar tantas vezes quantas luzes acesas"), ("8", "Cofre", "5 anos +", "achar o segredo girando, pelo som e pela luz")])
            + "<p>Sai de fábrica na fase 1, travada. Dorme sozinho depois de 3 minutos parado; qualquer botão acorda.</p>")
    m.bloco("Menu dos pais",
            "<p><b>Para entrar:</b> segure o giratório apertado e, junto, os botões 1 (vermelho) e 4 (azul) por 2 segundos.</p>"
            + tabela(["Comando", "O que faz"], [("Girar", "escolhe a fase, de 1 a 8 (a luz do anel mostra o número)"), ("Botão 1", "liga ou desliga a trava de fase"), ("Botão 3 e botão 4", "volume mais baixo e mais alto (3 níveis)"), ("Apertar o giratório", "sai e grava; o brinquedo dá um bip para cada número da fase")])
            + "<p>Com a trava desligada, a criança maior troca de jogo sozinha segurando só o giratório por 2 segundos.</p>")
    m.bloco("Se algo der errado",
            tabela(["Sintoma", "Causa provável"],
                   [("Um botão não volta", "chave não encostada n" + ("a placa" if A else "o chassi") + ", ou rebarba na guia"), ("Um botão não faz clique", "chave mais baixa que 7,3 mm: ajuste <code>CHAVE_ALT</code> e reimprima só os miolos"),
                    ("Só um dos dois LEDs do botão acende", "o LED apagado está invertido"), ("Nenhum LED de um botão acende", "resistor errado ou " + ("solda fria" if A else "fio do pino solto")),
                    ("Disco com dois pontos de luz", "acrílico transparente sem lixar: lixe com lixa 400 ou troque por leitoso"), ("Luz de uma janela do anel vaza para a vizinha", "anel de luz impresso em cor clara, ou fora de posição"),
                    ("Giro invertido", "<code>ENC_SENTIDO = -1</code> no programa"), ("Giro pula de dois em dois", "<code>ENC_PASSOS = 2</code> no programa"), ("Sem som", "transistor invertido, ou buzzer ativo no lugar de passivo"),
                    ("Reinicia ao tocar", "step-down fora de 5,0 V ou bateria fraca"), ("Não liga na bateria, mas liga no USB", "fusível, chave ou polaridade do cabo de 3 fios")]))
    return m

if __name__ == "__main__":
    os.makedirs(SAIDA, exist_ok=True)
    import json
    if os.path.isdir(os.environ.get("GIRASSOM_IMG", "/tmp/m2/img")): CORTES.update(prepara_imagens())
    else: CORTES.update(json.load(open(os.path.join(SAIDA, "img", "cortes.json"))))
    escreve(monta("A"), "manual_A_placa.html", "manual_B_fios.html")
    escreve(monta("B"), "manual_B_fios.html", "manual_A_placa.html")
