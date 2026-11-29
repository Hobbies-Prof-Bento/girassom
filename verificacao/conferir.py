#!/usr/bin/env python3
"""Conferencia de encaixe do Girassom.

Exporta cada peca (e os componentes eletronicos como volumes) JA NA POSICAO de montagem e calcula,
par a par, o volume de interferencia e a menor folga. Roda quatro situacoes:
  versao PCB e versao com fios, cada uma com os botoes soltos e com os botoes apertados ate o fim.

Uso:  python3 verificacao/conferir.py            (precisa: openscad, trimesh, manifold3d, numpy)
Saida: verificacao/relatorio_encaixe.md   (falha com codigo 1 se houver interferencia)
"""
import os, subprocess, sys, itertools, math
import numpy as np, trimesh, manifold3d as m3

AQUI = os.path.dirname(os.path.abspath(__file__))
SCAD = os.path.join(AQUI, "..", "cad", "girassom.scad")
CACHE = os.environ.get("GIRASSOM_CACHE", "/tmp/pos")
# acrilico de 2 mm:  GIRASSOM_ACRILICO=2 GIRASSOM_CACHE=/tmp/pos2 python3 verificacao/conferir.py
ACRILICO = os.environ.get("GIRASSOM_ACRILICO", "3")
EXTRA = ["-D", f"ACR_ESP={ACRILICO}", "-D", f"DISCO_ESP={ACRILICO}"]
SUFIXO = "" if ACRILICO == "3" else f"_acrilico_{ACRILICO}mm"
TOL_VOL = 0.05      # mm3: abaixo disso e erro numerico de faces encostadas
BUSCA = 3.0         # mm: procura folgas ate esta distancia

COMUNS = ["tampa", "base", "botao0", "botao1", "botao2", "botao3", "miolo0", "miolo1", "miolo2", "miolo3", "disco0", "disco1", "disco2", "disco3", "giratorio", "acrilico", "anel_luz",
          "tampa_bateria", "trava_stepdown", "trava_usb", "comp_base"]
VERSOES = {"PCB": COMUNS + ["placa", "comp_tampa_pcb"],
           "fios": COMUNS + ["chassi", "suporte_esp32", "comp_tampa_fios"]}
MOVEIS = ["botao0", "botao1", "botao2", "botao3", "miolo0", "miolo1", "miolo2", "miolo3", "disco0", "disco1", "disco2", "disco3", "giratorio", "comp_tampa_pcb", "comp_tampa_fios"]
IMPRESSAS = ["tampa", "base", "botao0", "miolo0", "giratorio", "anel_luz", "tampa_bateria", "trava_stepdown", "trava_usb", "chassi", "suporte_esp32"]
NOME = {"comp_tampa_pcb": "componentes da tampa", "comp_tampa_fios": "componentes da tampa", "comp_base": "componentes da base",
        "placa": "PCB", "botao0": "aro do botão 1", "botao1": "aro do botão 2", "botao2": "aro do botão 3", "botao3": "aro do botão 4",
        "miolo0": "miolo do botão 1", "miolo1": "miolo do botão 2", "miolo2": "miolo do botão 3", "miolo3": "miolo do botão 4",
        "disco0": "disco de acrílico 1", "disco1": "disco de acrílico 2", "disco2": "disco de acrílico 3", "disco3": "disco de acrílico 4",
        "giratorio": "giratório", "acrilico": "acrílico", "anel_luz": "anel de luz", "tampa_bateria": "tampa da bateria",
        "trava_stepdown": "trava do step-down", "trava_usb": "trava do USB", "suporte_esp32": "suporte do ESP32"}
# folgas de projeto que o relatorio destaca: (peca A, peca B, folga minima aceitavel em mm)
FOLGAS_CHAVE = [("botao0", "tampa", 0.30), ("miolo0", "tampa", 0.30), ("botao0", "miolo0", 0.0), ("disco0", "botao0", 0.10), ("disco0", "miolo0", 0.10),
                ("miolo0", "comp_tampa_pcb", 0.0), ("miolo0", "comp_tampa_fios", 0.0), ("giratorio", "tampa", 0.40), ("giratorio", "anel_luz", 0.15),
                ("acrilico", "tampa", 0.0), ("anel_luz", "tampa", 0.0), ("placa", "tampa", 0.0), ("chassi", "tampa", 0.0),
                ("placa", "base", 1.0), ("chassi", "base", 1.0), ("comp_tampa_pcb", "base", 1.0), ("comp_tampa_fios", "base", 1.0),
                ("comp_tampa_pcb", "tampa_bateria", 1.0), ("comp_tampa_fios", "tampa_bateria", 1.0),
                ("comp_tampa_pcb", "comp_base", 1.0), ("comp_tampa_fios", "comp_base", 1.0), ("suporte_esp32", "base", 1.0),
                ("suporte_esp32", "tampa_bateria", 1.0), ("suporte_esp32", "comp_base", 1.0)]

def exporta(nome, aperto):
    d = os.path.join(CACHE, f"a{aperto}"); os.makedirs(d, exist_ok=True)
    f = os.path.join(d, nome + ".stl")
    if not os.path.exists(f) or os.path.getmtime(f) < os.path.getmtime(SCAD):
        subprocess.run(["openscad", "-q", *EXTRA, "-D", 'parte="nada"', "-D", f'posicionada="{nome}"', "-D", f"aperto={aperto}",
                        "--export-format", "binstl", "-o", f, SCAD], check=True)
    return f

_cache = {}
def carrega(nome, aperto):
    if nome not in MOVEIS: aperto = 0
    k = (nome, aperto)
    if k not in _cache:
        tm = trimesh.load(exporta(nome, aperto), process=True)
        tm.merge_vertices()
        man = m3.Manifold(m3.Mesh(vert_properties=np.asarray(tm.vertices, dtype=np.float32), tri_verts=np.asarray(tm.faces, dtype=np.uint32)))
        _cache[k] = (tm, man)
    return _cache[k]

def main():
    L = []; erros = 0
    L.append(f"# Relatório de encaixe — Girassom (acrílico de {ACRILICO} mm)\n")
    L.append("Gerado por `verificacao/conferir.py` a partir de `cad/girassom.scad`. Cada peça é exportada já na posição de montagem; "
             "os componentes eletrônicos entram como volumes com as medidas marcadas como suposição no modelo.\n")
    # ---- 1. pecas
    L.append("## 1. Peças impressas\n")
    L.append("| Peça | Sólido fechado | Corpos | Volume (cm³) | Tamanho X × Y × Z (mm) | Cabe na P1S (256³) |\n|---|---|---|---|---|---|")
    for n in IMPRESSAS:
        tm, man = carrega(n, 0)
        ok = man.status() == m3.Error.NoError and not man.is_empty()
        corpos = len(man.decompose())
        e = tm.bounds[1] - tm.bounds[0]
        cabe = all(x <= 250 for x in e)
        if not ok or corpos != 1 or not cabe: erros += 1
        L.append(f"| {NOME.get(n, n) if n not in ('botao0', 'miolo0') else {'botao0': 'aro do botão (×4)', 'miolo0': 'miolo do botão (×4)'}[n]} | {'sim' if ok else '**NÃO**'} | {corpos} | {man.volume() / 1000:.1f} | {e[0]:.1f} × {e[1]:.1f} × {e[2]:.1f} | {'sim' if cabe else '**NÃO**'} |")
    # ---- 2. interferencias
    L.append("\n## 2. Interferência entre todas as peças (par a par)\n")
    L.append("Volume em comum entre cada par de sólidos. Faces que apenas encostam dão zero. Qualquer valor acima de "
             f"{TOL_VOL} mm³ é erro.\n")
    L.append("| Versão | Botões | Pares conferidos | Pares com interferência | Maior interferência |\n|---|---|---|---|---|")
    detalhes = []; folgas = {}
    for ver, lista in VERSOES.items():
        for ap in (0, 1):
            ruins = []; maior = 0.0; npar = 0
            for a, b in itertools.combinations(lista, 2):
                ta, ma = carrega(a, ap); tb, mb = carrega(b, ap)
                # caixas envolventes afastadas mais que BUSCA: nem precisa calcular
                if np.any(ta.bounds[0] - BUSCA > tb.bounds[1]) or np.any(tb.bounds[0] - BUSCA > ta.bounds[1]): npar += 1; continue
                npar += 1
                v = (ma ^ mb).volume()
                g = ma.min_gap(mb, BUSCA) if v <= TOL_VOL else 0.0
                folgas[(ver, ap, a, b)] = (v, g)
                if v > TOL_VOL: ruins.append((a, b, v)); maior = max(maior, v)
            erros += len(ruins)
            L.append(f"| {ver} | {'apertados' if ap else 'soltos'} | {npar} | {len(ruins) if ruins else '0'} | {maior:.2f} mm³ |")
            for a, b, v in ruins: detalhes.append(f"- **{ver}, botões {'apertados' if ap else 'soltos'}:** {NOME.get(a, a)} × {NOME.get(b, b)} = {v:.2f} mm³")
    if detalhes: L.append("\n**Interferências encontradas:**\n" + "\n".join(detalhes))
    # ---- 3. folgas
    L.append("\n## 3. Folgas que importam\n")
    L.append("Menor distância entre as duas peças (0 = encostadas de propósito). A pior das quatro situações.\n")
    L.append("| Par | Menor folga (mm) | Mínimo aceito | Situação |\n|---|---|---|---|")
    for a, b, minimo in FOLGAS_CHAVE:
        cands = [(g, ver, ap) for (ver, ap, x, y), (v, g) in folgas.items() if {x, y} == {a, b}]
        if not cands: continue
        g, ver, ap = min(cands)
        ok = g >= minimo - 1e-3
        if not ok: erros += 1
        gs = f"{g:.2f}" if g < BUSCA - 1e-6 else f"> {BUSCA:.0f}"
        L.append(f"| {NOME.get(a, a) if a != 'botao0' else 'botão'} ↔ {NOME.get(b, b)} | {gs} | {minimo:.2f} | {'ok' if ok else '**APERTADO**'} ({ver}, {'apertado' if ap else 'solto'}) |")
    # ---- 4. todas as folgas pequenas (para olhar)
    L.append("\n## 4. Todos os pares a menos de 0,5 mm um do outro (botões soltos)\n")
    L.append("Serve para achar encostos não planejados. “0,00” são apoios de projeto (peça parafusada, componente assentado).\n")
    L.append("| Versão | Par | Folga (mm) |\n|---|---|---|")
    for (ver, ap, a, b), (v, g) in sorted(folgas.items(), key=lambda kv: (kv[0][0], kv[1][1])):
        if ap == 0 and g < 0.5: L.append(f"| {ver} | {NOME.get(a, a)} ↔ {NOME.get(b, b)} | {g:.2f} |")
    # ---- 5. pecas soltas x cilindro de engasgo
    L.append("\n## 5. Peças que a criança toca × cilindro de teste de peças pequenas (Ø 31,7 mm)\n")
    L.append("| Peça | Menor diâmetro que a contém (mm) | Passa no cilindro? | Como fica presa |\n|---|---|---|---|")
    for n, preso in (("botao0", "saia de 46 mm por dentro de um furo de 40,8 mm"), ("giratorio", "aba de 44 mm por dentro de um furo de 37 mm"),
                     ("disco0", "disco de 36 mm atrás de uma janela de 32 mm no aro; só sai abrindo a caixa")):
        tm, _ = carrega(n, 0); c = tm.bounds.mean(axis=0)
        d = 2 * np.max(np.linalg.norm(tm.vertices[:, :2] - c[:2], axis=1))
        if d <= 31.7: erros += 1
        L.append(f"| {NOME.get(n, n) if n != 'botao0' else 'botão'} | {d:.1f} | {'**SIM**' if d <= 31.7 else 'não'} | {preso} |")
    L.append(f"\n**Resultado: {'APROVADO, nenhuma interferência' if erros == 0 else str(erros) + ' PROBLEMA(S)'}.**\n")
    L.append("Limite desta conferência: ela garante que o que está no modelo não se atravessa. Fios, solda e variação de "
             "componentes reais não estão no modelo; por isso imprima as peças de teste antes das grandes.\n")
    open(os.path.join(AQUI, f"relatorio_encaixe{SUFIXO}.md"), "w").write("\n".join(L))
    print("\n".join(L))
    return 1 if erros else 0

if __name__ == "__main__":
    sys.exit(main())
