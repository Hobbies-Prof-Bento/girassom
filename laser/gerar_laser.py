#!/usr/bin/env python3
"""Gera os arquivos de corte a laser (SVG + DXF) do Girassom.

  anel_acrilico : acrilico FUNDIDO de 2 ou 3 mm, leitoso (opalino). E o difusor do anel de 8 luzes.
                  O arquivo traz 2 aneis (um de reserva) e um quadrado de teste de 20 mm para conferir a escala.
  discos_botoes : 5 discos de 36 mm (4 botoes + 1 reserva), acrilico de 2 ou 3 mm. Sao a face de cada botao.
                  Os simbolos (circulo, estrela, triangulo, quadrado) estao em AZUL: gravar/marcar, nao cortar.
  A espessura (2 ou 3 mm) nao muda o desenho: muda so a peca impressa que apoia o acrilico
  (miolo_2mm / miolo_3mm e anel_luz_2mm / anel_luz_3mm).

Cores (padrao LightBurn/RDWorks):  VERMELHO = CORTAR.   AZUL = MARCAR (so o texto de identificacao, fora das pecas).
No DXF: camadas CORTAR e MARCAR.  Unidades: mm.  Ordem: furo de dentro antes do contorno de fora.

Uso: python3 laser/gerar_laser.py     (precisa de ezdxf)
"""
import os, sys, math
import ezdxf
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "comum"))
import geometria as G

ACR_RI, ACR_RE = 24.5, 40.0        # iguais a ACR_RI / ACR_RE em cad/girassom.scad
KERF = 0.15                        # largura do corte do seu laser; o desenho ja compensa metade para cada lado
W, H = 200.0, 100.0

def main():
    centros = [(50.0, 50.0), (140.0, 50.0)]
    re, ri = ACR_RE + KERF / 2, ACR_RI - KERF / 2
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">',
           f'<!-- Girassom v{G.VERSAO} - anel de acrilico leitoso 2 ou 3 mm. Vermelho = cortar. Azul = marcar. mm -->',
           '<g id="MARCAR" fill="none" stroke="#0000FF" stroke-width="0.1">',
           f'<text x="95" y="8" font-family="sans-serif" font-size="4" text-anchor="middle" fill="#0000FF" stroke="none">Girassom v{G.VERSAO} - acrilico leitoso 2 ou 3 mm - externo {2*ACR_RE:g} / interno {2*ACR_RI:g}</text>',
           '</g>', '<g id="CORTAR" fill="none" stroke="#FF0000" stroke-width="0.1">']
    for cx, cy in centros:
        svg.append(f'<circle cx="{cx}" cy="{cy}" r="{ri:.3f}"/>')
    for cx, cy in centros:
        svg.append(f'<circle cx="{cx}" cy="{cy}" r="{re:.3f}"/>')
    svg.append('<rect x="85" y="80" width="20" height="20" transform="translate(0,-2)"/>')
    svg += ['</g>', '</svg>']
    open(os.path.join(AQUI, "anel_acrilico.svg"), "w").write("\n".join(svg))

    doc = ezdxf.new("R2010"); doc.units = ezdxf.units.MM
    doc.layers.add("CORTAR", color=1); doc.layers.add("MARCAR", color=5)
    msp = doc.modelspace()
    for cx, cy in centros:
        msp.add_circle((cx, H - cy), ri, dxfattribs={"layer": "CORTAR"})
    for cx, cy in centros:
        msp.add_circle((cx, H - cy), re, dxfattribs={"layer": "CORTAR"})
    msp.add_lwpolyline([(85, 2), (105, 2), (105, 22), (85, 22)], close=True, dxfattribs={"layer": "CORTAR"})
    msp.add_text(f"Girassom v{G.VERSAO} acrilico leitoso 2 ou 3 mm", dxfattribs={"layer": "MARCAR", "height": 4}).set_placement((40, 93))
    doc.saveas(os.path.join(AQUI, "anel_acrilico.dxf"))
    print("ok: anel_acrilico.svg / .dxf")
    discos()

D_DISCO = 36.0                     # igual a D_DISCO em cad/girassom.scad
def simbolo(n, t=15.0):
    """Mesmos simbolos do projeto: lista de pontos (poligono fechado) ou None para circulo."""
    if n == 0: return None
    if n == 1: return [((t / 2 + 1.5 if i % 2 == 0 else t / 4.2) * math.cos(math.radians(90 + i * 36)), (t / 2 + 1.5 if i % 2 == 0 else t / 4.2) * math.sin(math.radians(90 + i * 36))) for i in range(10)]
    if n == 2: return [((t / 2 + 2) * math.cos(math.radians(90 + 120 * i)), (t / 2 + 2) * math.sin(math.radians(90 + 120 * i)) - 1.5) for i in range(3)]
    q = (t - 1.5) / 2; return [(-q, -q), (q, -q), (q, q), (-q, q)]

def discos():
    Wd, Hd = 220.0, 62.0
    cx = [24.0, 67.0, 110.0, 153.0, 196.0]; cy = 36.0; r = D_DISCO / 2 + KERF / 2
    nomes = ["1 circulo", "2 estrela", "3 triangulo", "4 quadrado", "reserva"]
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wd}mm" height="{Hd}mm" viewBox="0 0 {Wd} {Hd}">',
           f'<!-- Girassom v{G.VERSAO} - discos dos botoes, acrilico 2 ou 3 mm. Vermelho = cortar. Azul = gravar. mm -->',
           '<g id="MARCAR" fill="none" stroke="#0000FF" stroke-width="0.1">',
           f'<text x="110" y="7" font-family="sans-serif" font-size="4" text-anchor="middle" fill="#0000FF" stroke="none">Girassom v{G.VERSAO} - discos dos botoes {D_DISCO:g} mm - acrilico 2 ou 3 mm - AZUL = gravar, VERMELHO = cortar</text>']
    for i in range(4):
        p = simbolo(i)
        if p is None: svg.append(f'<circle cx="{cx[i]}" cy="{cy}" r="7.5"/>')
        else: svg.append('<polygon points="' + " ".join(f"{cx[i] + x:.3f},{cy - y:.3f}" for x, y in p) + '"/>')
    svg += ['</g>', '<g id="CORTAR" fill="none" stroke="#FF0000" stroke-width="0.1">']
    # contorno: circulo com um entalhe de 2 x 0,8 mm embaixo do simbolo (encaixa no dente do aro; o simbolo nao gira)
    yn = math.sqrt(r * r - 1.0); fundo = D_DISCO / 2 - 0.8
    for x in cx:
        svg.append(f'<path d="M {x + 1:.3f},{cy + yn:.3f} L {x + 1:.3f},{cy + fundo:.3f} L {x - 1:.3f},{cy + fundo:.3f} L {x - 1:.3f},{cy + yn:.3f} A {r:.3f} {r:.3f} 0 1 1 {x + 1:.3f},{cy + yn:.3f} Z"/>')
    svg += ['</g>', '</svg>']
    open(os.path.join(AQUI, "discos_botoes.svg"), "w").write("\n".join(svg))
    doc = ezdxf.new("R2010"); doc.units = ezdxf.units.MM
    doc.layers.add("CORTAR", color=1); doc.layers.add("MARCAR", color=5)
    msp = doc.modelspace()
    for i in range(4):
        p = simbolo(i)
        if p is None: msp.add_circle((cx[i], Hd - cy), 7.5, dxfattribs={"layer": "MARCAR"})
        else: msp.add_lwpolyline([(cx[i] + x, Hd - cy + y) for x, y in p], close=True, dxfattribs={"layer": "MARCAR"})
    a0 = math.degrees(math.asin(1.0 / r))
    for x in cx:
        pts = [(x - 1, Hd - cy - fundo), (x + 1, Hd - cy - fundo)]
        n = 360
        for k in range(n + 1):
            a = math.radians(270 + a0 + (360 - 2 * a0) * k / n); pts.append((x + r * math.cos(a), Hd - cy + r * math.sin(a)))
        msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": "CORTAR"})
    msp.add_text(f"Girassom v{G.VERSAO} discos dos botoes 36 mm", dxfattribs={"layer": "MARCAR", "height": 4}).set_placement((40, Hd - 8))
    doc.saveas(os.path.join(AQUI, "discos_botoes.dxf"))
    print("ok: discos_botoes.svg / .dxf")

if __name__ == "__main__":
    main()
