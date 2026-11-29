# Girassom v0.4.4

Brinquedo eletrônico de luz e som que cresce com a criança: 4 botões grandes com face de acrílico que acende, um botão giratório no centro com um anel de 8 luzes, um buzzer com volume limitado e 8 jogos que vão dos 10 meses aos 5 anos ou mais.

> **Estado: protótipo de projeto, ainda não montado fisicamente.** Os encaixes foram conferidos numericamente (ver `verificacao/relatorio_encaixe.md`), a placa passou no DRC e o firmware passou no simulador, mas nada disso substitui a primeira montagem. Imprima as peças de teste antes das peças grandes. Não é um brinquedo certificado: use sempre com um adulto por perto.

## Por onde começar

Escolha **uma** das duas versões de eletrônica e abra o manual dela. Cada manual é completo, do teste de impressão ao brinquedo fechado.

| Versão | Manual para ler na tela (tem botão de imprimir) | PDF |
|---|---|---|
| **A, placa de circuito** | `docs/manual/html/manual_A_placa.html` | `docs/manual/manual_A_placa.pdf` |
| **B, fios soldados** | `docs/manual/html/manual_B_fios.html` | `docs/manual/manual_B_fios.pdf` |

Os HTML funcionam sozinhos (as figuras estão embutidas) e guardam no navegador os passos marcados como feitos.

1. Meça os seus componentes e compare com a tabela "Meça os seus componentes" do manual.
2. Imprima `cad/3mf/placa0_teste.3mf` e siga a parte "Peça de teste" do manual: seis testes conferem os encaixes.
3. Só então imprima a tampa e a base.

## O que mudou na v0.4.4

- Giratório refeito para o eixo real do EC11 (ponta a 26,5 mm da placa): não fica mais calcado.
- Base 12 mm mais alta (caixa de 74 mm) para caber as soldas e os fios embaixo do ESP32. A tampa não mudou.

## O que mudou na v0.4.3

- ESP32 preso sem cola no chassi (apoio novo do lado do USB).
- Manual B: passo novo para provar o ESP32 antes dos fios do giratório, mapas do 3V3 e do GND corrigidos e passo do cabo de energia refeito.

## O que mudou na v0.4.2

- **Carregador medido: 38 × 18 mm** (o anúncio dava a entender 25 × 18). Trilhos e paredes do berço ficaram mais compridos; as torres e a trava do carregador não mudaram. Quem já imprimiu a base da v0.4.1 só precisa cortar a paredinha de trás do berço (o manual mostra no passo do carregador).
- **Fotos dos componentes** nas listas dos dois manuais (as que existem; as outras entram quando houver foto).

## O que mudou na v0.4.1

- **Energia com as peças compradas:** carregador step-up 2S USB-C (5 V para 8,4 V), BMS 2S 20 A com balanceamento (bolso maior na base) e fusível de vidro de 1 A num porta-fusível de fio, com berço próprio. O TP4056 não serve para 2S e saiu do projeto.
- **Transistor BC337** no lugar do S8050 (entra girado na placa; na versão com fios é só seguir C, B, E).
- Step-down confirmado: LM2596, módulo HW-411.

## O que mudou na v0.4

- **Botão em três peças, sem cola:** aro impresso (cor), disco de acrílico leitoso cortado a laser (por onde a luz sai) e miolo branco (apoia o disco e aperta a chave).
- **Dois LEDs de 5 mm por botão**, cada um com o seu resistor.
- **Acrílico de 2 mm ou de 3 mm:** mesmos desenhos de laser; há um miolo e um anel de luz para cada espessura.
- Versão com fios: mais espaço entre o chassi e o ESP32 e rebaixos nas pernas das chaves e do encoder.
- Dois manuais novos, um por versão, em HTML e PDF.

Histórico completo em `CHANGELOG.md`.

## Pastas

| Pasta | Conteúdo |
|---|---|
| `docs/manual/` | Os dois manuais (HTML e PDF) e os scripts que os geram |
| `docs/` | Segurança, lista de materiais (`bom.csv`) e firmware |
| `cad/` | Modelo paramétrico OpenSCAD, STL (`stl/`) e placas de impressão 3MF (`3mf/`) |
| `laser/` | Anel e discos de acrílico em SVG e DXF |
| `pcb/` | Placa KiCad 7, Gerbers (`girassom_gerbers_v0.4.0.zip`, sem mudança desde então), furação, DRC e mapa de pinos |
| `eletrica/` | Esquema elétrico em SVG e PDF |
| `firmware/` | Código (PlatformIO e Arduino IDE) e simulador de teste |
| `verificacao/` | Conferência de encaixe e relatórios (acrílico de 3 mm e de 2 mm) |
| `comum/` | `geometria.py`: posições usadas pelo CAD, pela placa e pelo laser |

## Suposições que precisam ser confirmadas

| Item | Suposto | Parâmetro |
|---|---|---|
| ESP32 DevKit | 30 pinos, fileiras a 25,4 mm (a PCB aceita de 23 a 28 mm) | `ESP_FILEIRA` |
| Chave tátil | 12 × 12 mm, 7,3 mm de altura total (comprada) | `CHAVE_ALT` |
| Buzzer | passivo, 12 mm × 9,5 mm | `BUZ_D`, `BUZ_H` |
| LED dos botões | LED redondo de 5 mm (aba de 5,9 mm) | `LED_G_D`, `LED_G_ABA` |
| Encoder | EC11 vertical, eixo D de 20 mm (comprado) | `ENC_EIXO_H`, `ENC_CHATO` |
| Bateria | 2 × 18650 de notebook em série | `BAT` |
| BMS | 2S 20 A balanceado, 48,4 × 20,1 × 4 mm (do anúncio) | `BMS_L`, `BMS_Y` |
| Porta-fusível | 5 × 20 de fio, até 11,5 mm de diâmetro | `FUS` |
| Step-down | LM2596 HW-411, 43 × 21 mm (confirmado) | `STEP` |
| Carregador | step-up 2S USB-C de 38 × 18 mm (medido); conector no meio da borda curta e altura ainda supostos | `CARREG`, `USB_EIXO` |
| Chave geral | KCD1 de 19 × 13 mm | `CHAVE_GERAL` |
| Acrílico | 2 mm ou 3 mm nominais (meça a espessura real) | `DISCO_ESP`, `ACR_ESP` |

Depois de mudar qualquer medida: `bash cad/exportar.sh` e `python3 verificacao/conferir.py`.

## Refazer os manuais

`python3 docs/manual/renderizar_cenas.py` (figuras 3D, precisa de OpenSCAD e xvfb), `python3 docs/manual/gerar_manuais.py` (HTML) e `node docs/manual/gerar_pdf.js` (PDF, precisa de Playwright).

## Limitações conhecidas

- Nada foi montado ainda. Só a placa de teste da v0.3 foi impressa.
- O firmware ainda não foi compilado com o pacote ESP32 real. Foi compilado e testado contra um simulador em `firmware/teste/`.
- A placa foi roteada por um script próprio. O DRC do KiCad dá zero erro elétrico e zero ligação faltando, mas vale abrir no KiCad e olhar antes de mandar fabricar.
- Tempos e pesos de impressão são estimativas.

## Licença

- **Firmware, scripts e código** (`firmware/`, `*.py`, `*.sh`, `*.js`, `*.scad`): MIT, ver `LICENSE`.
- **Hardware e documentação** (modelos 3D, arquivos de corte, placa, esquema, manuais e imagens): Creative Commons Atribuição 4.0 Internacional (CC BY 4.0), ver `LICENSE-CC-BY-4.0.txt`.

Pode usar, modificar e até vender, desde que cite: "Girassom, de Clístenes Grizafis Bento (MetaBee)".

## Autor

Clístenes Grizafis Bento · [MetaBee](https://metabee.tec.br)
