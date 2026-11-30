# Lista de materiais (v0.4.5)

A coluna "Situação" diz se você já tem a peça ou onde ela vai ser comprada. A mesma lista está em `bom.csv`, e os manuais trazem a lista de cada versão. Medidas marcadas como suposição no `cad/girassom.scad` (BMS, porta-fusível) vieram dos anúncios; o carregador já foi medido (38 × 18 mm): meça as peças quando chegarem, antes de imprimir a base.

## Eletrônica

| Item | Qtd | Ref. | Observação | Situação |
|---|---|---|---|---|
| ESP32 DevKit 30 pinos | 1 | U1 | fileiras a 25.4 mm (a placa aceita 23 a 28) | sim |
| Chave tatil 12x12x7.3 mm | 4 | SW1-SW4 | Ryndack SKU 3307 (6 un, 2 de reserva) | comprar Ryndack |
| LED 5 mm difuso vermelho | 2 | LB1 LC1 | dois por botao | sim |
| LED 5 mm difuso amarelo | 2 | LB2 LC2 |  | sim |
| LED 5 mm difuso verde | 2 | LB3 LC3 |  | sim |
| LED 5 mm difuso azul | 2 | LB4 LC4 | resistor de 47 ohm | sim |
| LED 3 mm difuso amarelo ou branco quente | 8 | LA1-LA8 |  | sim |
| Encoder rotativo EC11 vertical com botao eixo D 20 mm | 1 | ENC1 | Ryndack: EC11 5 terminais com chave L20 (eixo D conferido na foto) | comprar Ryndack |
| Buzzer passivo 12 mm | 1 | BZ1 | Ryndack: Buzzer Passivo 5V (12 x 9.5 mm) | comprar Ryndack |
| Transistor NPN BC337-25 TO-92 (no lugar do S8050) | 1 | Q1 | Ryndack nao tem S8050; BC337 montado girado 180 graus (ordem C-B-E invertida) | comprar Ryndack |
| Diodo 1N4148 | 1 | D1 |  | comprar Ryndack |
| Resistor 150 ohm 1/4 W | 6 | R1-R3 R19-R21 | LEDs vermelhos amarelos e verdes comuns; Ryndack vende de 50 em 50 | comprar Ryndack |
| Resistor 47 ohm 1/4 W | 2 | R4 R22 | LEDs azuis (ou brancos / verde puro); Ryndack vende de 50 em 50 | comprar Ryndack |
| Resistor 220 ohm 1/4 W | 8 | R5-R12 | LEDs do anel; Ryndack vende de 50 em 50 | comprar Ryndack |
| Resistor 10 k 1/4 W | 2 | R13 R14 | Ryndack vende de 50 em 50 | comprar Ryndack |
| Resistor 100 k 1/4 W | 1 | R15 | Ryndack vende de 50 em 50 | comprar Ryndack |
| Resistor 22 k 1/4 W | 1 | R16 | Ryndack vende de 50 em 50 | comprar Ryndack |
| Resistor 1 k 1/4 W | 1 | R17 | Ryndack vende de 50 em 50 | comprar Ryndack |
| Resistor 100 ohm 1/4 W | 1 | R18 | Ryndack vende de 50 em 50 | comprar Ryndack |
| Capacitor ceramico disco 100 nF 50 V | 1 | C1 | Ryndack vende de 10 em 10 | comprar Ryndack |
| Capacitor eletrolitico 100 uF 35 V 6x11 mm | 1 | C2 | equivalente ao de 16 V; 11 mm de altura | comprar Ryndack |
| Barra de pinos femea 1x40 passo 2.54 (cortar 2 de 15) | 1 | U1 | so versao A | so versao A (tirada do carrinho: primeiro sera a versao B) |
| Conector XH 3 vias: 2 machos + 2 alojamentos + 10 terminais | 1 | J1 | terminais precisam de alicate de crimpar | comprar Ryndack |
| Placa de circuito impresso 168x120 mm | 1 |  | so versao A; pcb/girassom_gerbers_v0.4.0.zip | so versao A (fica para depois) |

## Energia

| Item | Qtd | Ref. | Observação | Situação |
|---|---|---|---|---|
| Pack 2S de 18650 soldado a ponto | 1 |  | nunca soldar direto na celula | sim |
| BMS 2S 20 A com balanceamento | 1 |  | Mercado Livre MLBU3251135664 (no carrinho) | comprar ML |
| Carregador step-up 2S USB-C 5 V para 8,4 V 1 A | 1 |  | Mercado Livre MLBU3212975069; placa medida 38 × 18 mm | comprar ML |
| Step-down LM2596 ajustavel HW-411 | 1 |  | modulo HW-411 do usuario; ajustar para 5.0 V | sim |
| Fusivel de vidro 1 A 5x20 + porta-fusivel de meio de fio | 1 |  | Ryndack nao tem PTC; 2 fusiveis (1 reserva); logo depois do BMS; precisa de lugar na base | comprar Ryndack |
| Chave gangorra KCD1-101 preta | 1 |  |  | comprar Ryndack |
| Modulo TP4056 micro-USB do usuario | 0 |  | nao usado: so carrega 1 celula; fica guardado | sim |

## Mecânica e consumíveis

| Item | Qtd | Ref. | Observação | Situação |
|---|---|---|---|---|
| Inserto de latao M3 para plastico (furo 4.2 mm) | 24 |  | versao B: 14 tampa, 8 base, 2 chassi; ML kit 100 un M3 x 5,7 x 4,6 mm (no carrinho) | comprar ML |
| Parafuso M3 x 16 cabeca cilindrica Allen | 6 |  | fecha a caixa; ML 20 un inox (no carrinho) | comprar ML |
| Parafuso M3 x 8 | 10 |  | versao B: 8 chassi + 2 suporte ESP32; ML (falta pôr no carrinho) | comprar ML |
| Parafuso M3 x 6 | 8 |  | tampa da bateria e travas; ML (falta pôr no carrinho) | comprar ML |
| Acrilico fundido 2 ou 3 mm para o anel 100x100 mm | 1 |  | branco leitoso de preferencia | sim |
| Acrilico fundido 2 ou 3 mm para os 4 discos 200x50 mm | 1 |  | leitoso; transparente so lixado | sim |
| Filamento PETG | 500 g |  | mais branco para os miolos e cor escura para o anel de luz | sim |
| Cabo manga 10 vias 26 AWG (1 m = 10 m de fio colorido) | 1 m |  | versao B: ligacoes; tirar a capa preta | comprar Ryndack |
| Termo-retratil preto 1,6 mm e 2,4 mm | 1 m cada |  | cobrir toda emenda | comprar Ryndack |
| Fita Kapton 10 mm | 1 rolo |  | isolar o ESP32 | comprar Ryndack |
| Abracadeiras pequenas e espuma |  |  | prender fios e calcar a bateria | confirmar |

## Peças impressas e cortadas

Tampa, base, 4 aros, 4 miolos (versão de 2 mm ou de 3 mm), giratório, anel de luz (2 mm ou 3 mm), tampa da bateria, trava do step-down, trava do carregador (o carregador step-up 2S) e, na versão B, chassi e suporte do ESP32. No laser: 1 anel e 4 discos de acrílico.

## Compra na Ryndack (2026-11-23) e mudanças no projeto

O `bom.csv` já está atualizado com o que foi para o carrinho. Resumo do que muda e ainda precisa ser corrigido no projeto:

- **Alimentação:** fica pack 2S (células de notebook) com um carregador USB-C 2S e um BMS 2S com proteção comprados no Mercado Livre (o balanceador B-..B4 é 3S e não protege, fica de fora). O **TP4056 não entra**: ele só carrega 1 célula (4,2 V).
- **Step-down:** LM2596 módulo HW-411 (o seu), ajustado para 5,0 V.
- **Transistor:** BC337-25 no lugar do S8050 (montar girado 180 graus). Corrigir serigrafia e manuais.
- **Fusível:** PTC 1,1 A trocado por fusível de vidro 1 A 5x20 em porta-fusível de meio de fio. Precisa de um lugar na base.
- **C2:** 100 µF 35 V 6x11 mm (cabe no limite de 11 mm).
- **J1:** conector XH montado com terminais crimpados (precisa de alicate).
- **Sem estoque na Ryndack:** insertos M3, parafusos M3, fio 26 AWG avulso.

### Atualização 2026-11-23 (tarde): versão B primeiro

- Primeiro será montada a **versão B (fios)**. A barra de pinos fêmea saiu do carrinho da Ryndack. Entraram no carrinho cabo manga de 10 vias 26 AWG, termo-retrátil de 1,6 e 2,4 mm e fita Kapton.
- **Mercado Livre (carrinho):** carregador step-up 2S USB-C de 8,4 V e 1 A, BMS 2S 20 A com balanceamento, kit com 100 insertos M3 (5,7 × 4,6 mm) e 20 parafusos M3 × 16 inox. Ainda faltam os parafusos M3 × 8 (10) e M3 × 6 (8).
- **Pendente no projeto:** medir o BMS e o porta-fusível quando chegarem. O carregador já foi medido e corrigido na v0.4.2.
