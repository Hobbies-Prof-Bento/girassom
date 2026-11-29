# Relatório de encaixe — Girassom (acrílico de 2 mm)

Gerado por `verificacao/conferir.py` a partir de `cad/girassom.scad`. Cada peça é exportada já na posição de montagem; os componentes eletrônicos entram como volumes com as medidas marcadas como suposição no modelo.

## 1. Peças impressas

| Peça | Sólido fechado | Corpos | Volume (cm³) | Tamanho X × Y × Z (mm) | Cabe na P1S (256³) |
|---|---|---|---|---|---|
| tampa | sim | 1 | 146.3 | 200.0 × 150.0 × 32.0 | sim |
| base | sim | 1 | 181.1 | 200.0 × 150.0 × 33.0 | sim |
| aro do botão (×4) | sim | 1 | 2.8 | 45.9 × 46.0 × 12.0 | sim |
| miolo do botão (×4) | sim | 1 | 2.6 | 45.9 × 46.0 × 10.0 | sim |
| giratório | sim | 1 | 18.8 | 44.0 × 44.0 × 18.6 | sim |
| anel de luz | sim | 1 | 14.5 | 83.2 × 80.0 × 12.0 | sim |
| tampa da bateria | sim | 1 | 14.4 | 128.0 × 46.8 × 4.0 | sim |
| trava do step-down | sim | 1 | 1.0 | 12.0 × 44.5 × 2.4 | sim |
| trava do USB | sim | 1 | 1.0 | 11.0 × 40.5 × 6.2 | sim |
| chassi | sim | 1 | 62.9 | 168.0 × 120.0 × 14.2 | sim |
| suporte do ESP32 | sim | 1 | 3.7 | 44.0 × 47.8 × 2.4 | sim |

## 2. Interferência entre todas as peças (par a par)

Volume em comum entre cada par de sólidos. Faces que apenas encostam dão zero. Qualquer valor acima de 0.05 mm³ é erro.

| Versão | Botões | Pares conferidos | Pares com interferência | Maior interferência |
|---|---|---|---|---|
| PCB | soltos | 253 | 0 | 0.00 mm³ |
| PCB | apertados | 253 | 0 | 0.00 mm³ |
| fios | soltos | 276 | 0 | 0.00 mm³ |
| fios | apertados | 276 | 0 | 0.00 mm³ |

## 3. Folgas que importam

Menor distância entre as duas peças (0 = encostadas de propósito). A pior das quatro situações.

| Par | Menor folga (mm) | Mínimo aceito | Situação |
|---|---|---|---|
| botão ↔ tampa | 0.40 | 0.30 | ok (PCB, solto) |
| miolo do botão 1 ↔ tampa | 0.40 | 0.30 | ok (PCB, solto) |
| botão ↔ miolo do botão 1 | 0.00 | 0.00 | ok (PCB, solto) |
| disco de acrílico 1 ↔ aro do botão 1 | 0.15 | 0.10 | ok (PCB, solto) |
| disco de acrílico 1 ↔ miolo do botão 1 | 0.15 | 0.10 | ok (PCB, solto) |
| miolo do botão 1 ↔ componentes da tampa | 0.00 | 0.00 | ok (PCB, apertado) |
| miolo do botão 1 ↔ componentes da tampa | 0.00 | 0.00 | ok (fios, apertado) |
| giratório ↔ tampa | 0.50 | 0.40 | ok (PCB, solto) |
| giratório ↔ anel de luz | 0.20 | 0.15 | ok (PCB, apertado) |
| acrílico ↔ tampa | 0.00 | 0.00 | ok (PCB, solto) |
| anel de luz ↔ tampa | 0.40 | 0.00 | ok (PCB, solto) |
| PCB ↔ tampa | 0.00 | 0.00 | ok (PCB, solto) |
| chassi ↔ tampa | 0.00 | 0.00 | ok (fios, solto) |
| chassi ↔ base | > 3 | 1.00 | ok (fios, solto) |
| componentes da tampa ↔ base | > 3 | 1.00 | ok (PCB, solto) |
| componentes da tampa ↔ base | 2.58 | 1.00 | ok (fios, solto) |
| componentes da tampa ↔ tampa da bateria | > 3 | 1.00 | ok (PCB, solto) |
| componentes da tampa ↔ tampa da bateria | 2.58 | 1.00 | ok (fios, solto) |
| componentes da tampa ↔ componentes da base | > 3 | 1.00 | ok (PCB, solto) |
| componentes da tampa ↔ componentes da base | > 3 | 1.00 | ok (fios, solto) |
| suporte do ESP32 ↔ base | > 3 | 1.00 | ok (fios, solto) |
| suporte do ESP32 ↔ tampa da bateria | 1.00 | 1.00 | ok (fios, solto) |
| suporte do ESP32 ↔ componentes da base | > 3 | 1.00 | ok (fios, solto) |

## 4. Todos os pares a menos de 0,5 mm um do outro (botões soltos)

Serve para achar encostos não planejados. “0,00” são apoios de projeto (peça parafusada, componente assentado).

| Versão | Par | Folga (mm) |
|---|---|---|
| PCB | tampa ↔ base | 0.00 |
| PCB | tampa ↔ acrílico | 0.00 |
| PCB | tampa ↔ PCB | 0.00 |
| PCB | base ↔ tampa da bateria | 0.00 |
| PCB | base ↔ trava do step-down | 0.00 |
| PCB | base ↔ componentes da base | 0.00 |
| PCB | aro do botão 1 ↔ miolo do botão 1 | 0.00 |
| PCB | aro do botão 2 ↔ miolo do botão 2 | 0.00 |
| PCB | aro do botão 3 ↔ miolo do botão 3 | 0.00 |
| PCB | aro do botão 4 ↔ miolo do botão 4 | 0.00 |
| PCB | giratório ↔ componentes da tampa | 0.00 |
| PCB | acrílico ↔ anel de luz | 0.00 |
| PCB | anel de luz ↔ PCB | 0.00 |
| PCB | PCB ↔ componentes da tampa | 0.00 |
| PCB | base ↔ trava do USB | 0.00 |
| PCB | aro do botão 1 ↔ disco de acrílico 1 | 0.15 |
| PCB | aro do botão 2 ↔ disco de acrílico 2 | 0.15 |
| PCB | aro do botão 3 ↔ disco de acrílico 3 | 0.15 |
| PCB | aro do botão 4 ↔ disco de acrílico 4 | 0.15 |
| PCB | miolo do botão 1 ↔ disco de acrílico 1 | 0.15 |
| PCB | miolo do botão 2 ↔ disco de acrílico 2 | 0.15 |
| PCB | miolo do botão 3 ↔ disco de acrílico 3 | 0.15 |
| PCB | miolo do botão 4 ↔ disco de acrílico 4 | 0.15 |
| PCB | miolo do botão 1 ↔ componentes da tampa | 0.20 |
| PCB | miolo do botão 2 ↔ componentes da tampa | 0.20 |
| PCB | miolo do botão 3 ↔ componentes da tampa | 0.20 |
| PCB | miolo do botão 4 ↔ componentes da tampa | 0.20 |
| PCB | trava do USB ↔ componentes da base | 0.20 |
| PCB | anel de luz ↔ componentes da tampa | 0.25 |
| PCB | tampa ↔ aro do botão 1 | 0.40 |
| PCB | tampa ↔ aro do botão 2 | 0.40 |
| PCB | tampa ↔ aro do botão 3 | 0.40 |
| PCB | tampa ↔ aro do botão 4 | 0.40 |
| PCB | tampa ↔ miolo do botão 2 | 0.40 |
| PCB | tampa ↔ miolo do botão 3 | 0.40 |
| PCB | tampa ↔ miolo do botão 4 | 0.40 |
| PCB | tampa ↔ miolo do botão 1 | 0.40 |
| PCB | tampa ↔ anel de luz | 0.40 |
| PCB | tampa da bateria ↔ componentes da base | 0.40 |
| PCB | tampa ↔ componentes da tampa | 0.49 |
| PCB | tampa ↔ giratório | 0.50 |
| fios | tampa ↔ base | 0.00 |
| fios | tampa ↔ acrílico | 0.00 |
| fios | tampa ↔ chassi | 0.00 |
| fios | base ↔ tampa da bateria | 0.00 |
| fios | base ↔ trava do step-down | 0.00 |
| fios | base ↔ componentes da base | 0.00 |
| fios | aro do botão 1 ↔ miolo do botão 1 | 0.00 |
| fios | aro do botão 2 ↔ miolo do botão 2 | 0.00 |
| fios | aro do botão 3 ↔ miolo do botão 3 | 0.00 |
| fios | aro do botão 4 ↔ miolo do botão 4 | 0.00 |
| fios | giratório ↔ componentes da tampa | 0.00 |
| fios | acrílico ↔ anel de luz | 0.00 |
| fios | anel de luz ↔ chassi | 0.00 |
| fios | chassi ↔ suporte do ESP32 | 0.00 |
| fios | chassi ↔ componentes da tampa | 0.00 |
| fios | suporte do ESP32 ↔ componentes da tampa | 0.00 |
| fios | base ↔ trava do USB | 0.00 |
| fios | aro do botão 1 ↔ disco de acrílico 1 | 0.15 |
| fios | aro do botão 2 ↔ disco de acrílico 2 | 0.15 |
| fios | aro do botão 3 ↔ disco de acrílico 3 | 0.15 |
| fios | aro do botão 4 ↔ disco de acrílico 4 | 0.15 |
| fios | miolo do botão 1 ↔ disco de acrílico 1 | 0.15 |
| fios | miolo do botão 2 ↔ disco de acrílico 2 | 0.15 |
| fios | miolo do botão 3 ↔ disco de acrílico 3 | 0.15 |
| fios | miolo do botão 4 ↔ disco de acrílico 4 | 0.15 |
| fios | miolo do botão 1 ↔ componentes da tampa | 0.20 |
| fios | miolo do botão 2 ↔ componentes da tampa | 0.20 |
| fios | miolo do botão 3 ↔ componentes da tampa | 0.20 |
| fios | miolo do botão 4 ↔ componentes da tampa | 0.20 |
| fios | trava do USB ↔ componentes da base | 0.20 |
| fios | tampa ↔ aro do botão 1 | 0.40 |
| fios | tampa ↔ aro do botão 2 | 0.40 |
| fios | tampa ↔ aro do botão 3 | 0.40 |
| fios | tampa ↔ aro do botão 4 | 0.40 |
| fios | tampa ↔ miolo do botão 2 | 0.40 |
| fios | tampa ↔ miolo do botão 3 | 0.40 |
| fios | tampa ↔ miolo do botão 4 | 0.40 |
| fios | tampa ↔ miolo do botão 1 | 0.40 |
| fios | tampa ↔ anel de luz | 0.40 |
| fios | tampa da bateria ↔ componentes da base | 0.40 |
| fios | tampa ↔ componentes da tampa | 0.49 |
| fios | tampa ↔ giratório | 0.50 |

## 5. Peças que a criança toca × cilindro de teste de peças pequenas (Ø 31,7 mm)

| Peça | Menor diâmetro que a contém (mm) | Passa no cilindro? | Como fica presa |
|---|---|---|---|
| botão | 46.1 | não | saia de 46 mm por dentro de um furo de 40,8 mm |
| giratório | 44.0 | não | aba de 44 mm por dentro de um furo de 37 mm |
| disco de acrílico 1 | 36.0 | não | disco de 36 mm atrás de uma janela de 32 mm no aro; só sai abrindo a caixa |

**Resultado: APROVADO, nenhuma interferência.**

Limite desta conferência: ela garante que o que está no modelo não se atravessa. Fios, solda e variação de componentes reais não estão no modelo; por isso imprima as peças de teste antes das grandes.
