# Girassom

Brinquedo eletrônico de luz e som que cresce com a criança: 4 botões grandes com face de acrílico que acende, um botão giratório no centro com um anel de 8 luzes, um buzzer com volume limitado e 8 jogos que vão dos 10 meses aos 5 anos ou mais. Feito com ESP32, peças impressas em 3D e acrílico cortado a laser.

| Modelo 3D | Montado | Funcionando |
|---|---|---|
| ![Render do Girassom](imagens/girassom-render.jpg) | ![Girassom montado](imagens/fotos/girassom-montado.jpg) | ![Girassom com as luzes acesas](imagens/fotos/girassom-luzes-acesas.jpg) |

> **Versão 0.4.5: montado e funcionando.** A versão com fios soldados (B) foi montada e funciona; as correções dessa montagem estão nas versões 0.4.3 a 0.4.5. A versão com placa de circuito (A) ainda não foi montada. Imprima as peças de teste antes das peças grandes. Não é um brinquedo certificado: use sempre com um adulto por perto.

## Vídeo

[![Vídeo no YouTube: a montagem do Girassom e os jogos funcionando](imagens/video-montagem.jpg)](https://youtu.be/23Knp1JlwAQ)

**[Fiz o presente de Natal da minha filha: um brinquedo de luz e som com ESP32 e impressão 3D](https://youtu.be/23Knp1JlwAQ)** (10 min). A montagem completa em timelapse, em dois dias de bancada, e os jogos funcionando no final.

| Trecho | Começa em |
|---|---|
| A ideia: o presente de Natal | [00:00](https://youtu.be/23Knp1JlwAQ) |
| Insertos e solda dos botões | [01:19](https://youtu.be/23Knp1JlwAQ?t=79) |
| Fios, ESP32 e luzes | [02:40](https://youtu.be/23Knp1JlwAQ?t=160) |
| Primeiro teste com tudo ligado | [03:24](https://youtu.be/23Knp1JlwAQ?t=204) |
| Bateria, BMS e carregador | [05:14](https://youtu.be/23Knp1JlwAQ?t=314) |
| Segundo dia: ligando na bateria | [05:48](https://youtu.be/23Knp1JlwAQ?t=348) |
| Os jogos do Girassom | [06:54](https://youtu.be/23Knp1JlwAQ?t=414) |
| O que eu mudaria no projeto | [09:00](https://youtu.be/23Knp1JlwAQ?t=540) |

## Como funciona

A criança aperta os botões coloridos e gira o botão do centro; o brinquedo responde com luz e som. Os jogos mudam conforme a idade, então o mesmo brinquedo serve do bebê que só quer apertar até a criança que já joga memória e conta.

| Fase | Jogo | Idade | Como é |
|---|---|---|---|
| 1 | Toca e Brilha | 10 meses + | Tudo responde com luz e som, sem regra |
| 2 | Cadê a Luz? | 18 meses + | Apertar o botão que está aceso |
| 3 | Pianinho | 2 anos + | A luz mostra a próxima nota de 3 músicas |
| 4 | Genius | 3 anos + | Memória: repetir a sequência que cresce |
| 5 | Pega-Luz | 4 anos + | Reflexo: apertar antes de apagar, 3 vidas |
| 6 | Roleta | 4 anos + | Parar a luz que gira em cima do alvo |
| 7 | Contar | 4 anos + | Apertar tantas vezes quantas luzes acesas |
| 8 | Cofre | 5 anos + | Achar o segredo girando, pelo som e pela luz |

**Menu dos pais:** segure o giratório apertado e, junto, os botões 1 e 4 por 2 segundos. Girando, escolhe a fase (o anel mostra o número); o botão 1 liga ou desliga a trava de fase; os botões 3 e 4 baixam e sobem o volume (3 níveis); apertar o giratório sai e grava. Sai de fábrica na fase 1, com a trava ligada. Com a trava desligada, a criança maior troca de jogo sozinha segurando o giratório por 2 segundos.

Qualquer botão acorda o brinquedo, que dorme sozinho depois de 3 minutos parado. O brilho e a nota mais aguda têm teto no código, e o firmware avisa e desliga quando a bateria fica fraca.

## Do que é feito

- **Cérebro:** ESP32 DevKit de 30 pinos, com firmware para PlatformIO ou Arduino IDE.
- **Botões:** cada um tem aro impresso, disco de acrílico leitoso (2 ou 3 mm) por onde a luz sai, miolo branco que aperta a chave e dois LEDs de 5 mm. Tudo encaixado, sem cola.
- **Centro:** encoder EC11 com anel de 8 LEDs e buzzer passivo com volume limitado.
- **Energia:** duas células 18650 em série com BMS 2S, carregador USB-C, fusível de 1 A e chave geral.
- **Caixa:** PETG, modelada em OpenSCAD de forma paramétrica.
- **Duas versões de eletrônica:** A, com placa de circuito (KiCad), ou B, com fios soldados num chassi impresso. Cada uma tem o seu manual completo, em HTML e PDF.

## Por onde começar

Escolha **uma** das duas versões de eletrônica e abra o manual dela. Cada manual é completo, do teste de impressão ao brinquedo fechado.

| Versão | Manual para ler na tela (baixe e abra no navegador; tem botão de imprimir) | PDF |
|---|---|---|
| **A, placa de circuito** | [manual_A_placa.html](docs/manual/html/manual_A_placa.html) | [manual_A_placa.pdf](docs/manual/manual_A_placa.pdf) |
| **B, fios soldados** | [manual_B_fios.html](docs/manual/html/manual_B_fios.html) | [manual_B_fios.pdf](docs/manual/manual_B_fios.pdf) |

**Brinquedo pronto?** O manual de uso, para quem cuida da criança (ligar, carregar, jogos, menu dos pais, limpeza, problemas), está em [manual_uso.pdf](docs/manual/manual_uso.pdf) e [manual_uso.html](docs/manual/html/manual_uso.html).

Os HTML funcionam sozinhos (as figuras estão embutidas) e guardam no navegador os passos marcados como feitos.

1. Meça os seus componentes e compare com a tabela "Meça os seus componentes" do manual.
2. Imprima `cad/3mf/placa0_teste.3mf` e siga a parte "Peça de teste" do manual: seis testes conferem os encaixes.
3. Só então imprima a tampa e a base.

Firmware pronto para gravar: `firmware/bin/girassom_v0.4.2_merged.bin` (instruções em `firmware/bin/LEIA-ME.md`).

## O que mudou na v0.4.5

- Manual B: passo do buzzer com desenho grande mostrando onde vai o diodo (faixa preta na perna + do buzzer).
- Manual de uso novo, para quem cuida da criança.

## O que mudou na v0.4.4

- Giratório refeito para o eixo real do EC11 (ponta a 26,5 mm da placa): não fica mais calcado.
- Base 12 mm mais alta (caixa de 74 mm) para caber as soldas e os fios embaixo do ESP32. A tampa não mudou.

## O que mudou na v0.4.3

- ESP32 preso sem cola no chassi (apoio novo do lado do USB).
- Manual B: passo novo para provar o ESP32 antes dos fios do giratório, mapas do 3V3 e do GND corrigidos e passo do cabo de energia refeito.

Histórico completo em `CHANGELOG.md`.

## Pastas

| Pasta | Conteúdo |
|---|---|
| `docs/manual/` | Os manuais de montagem A e B e o manual de uso (HTML e PDF), e os scripts que os geram |
| `docs/` | Segurança, lista de materiais (`bom.csv`) e firmware |
| `cad/` | Modelo paramétrico OpenSCAD, STL (`stl/`) e placas de impressão 3MF (`3mf/`) |
| `laser/` | Anel e discos de acrílico em SVG e DXF |
| `pcb/` | Placa KiCad 7, Gerbers (`girassom_gerbers_v0.4.0.zip`, sem mudança desde então), furação, DRC e mapa de pinos |
| `eletrica/` | Esquema elétrico em SVG e PDF |
| `firmware/` | Código (PlatformIO e Arduino IDE), simulador de teste e `.bin` pronto (`bin/`) |
| `apresentacao/` | Apresentação do projeto (HTML e PDF) |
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

- A versão B foi montada e funciona (veja o [vídeo](https://youtu.be/23Knp1JlwAQ)). A versão A (placa de circuito) ainda não foi montada.
- O firmware foi compilado com o pacote ESP32 real (pioarduino, Arduino-ESP32 4.0.0) e também é testado contra um simulador em `firmware/teste/`.
- A placa foi roteada por um script próprio. O DRC do KiCad dá zero erro elétrico e zero ligação faltando, mas vale abrir no KiCad e olhar antes de mandar fabricar.
- Tempos e pesos de impressão são estimativas.

## Licença

- **Firmware, scripts e código** (`firmware/`, `*.py`, `*.sh`, `*.js`, `*.scad`): MIT, ver `LICENSE`.
- **Hardware e documentação** (modelos 3D, arquivos de corte, placa, esquema, manuais e imagens): Creative Commons Atribuição 4.0 Internacional (CC BY 4.0), ver `LICENSE-CC-BY-4.0.txt`.

Pode usar, modificar e até vender, desde que cite: "Girassom, de Clístenes Grizafis Bento (MetaBee)".

## Autor

Clístenes Grizafis Bento · [MetaBee](https://metabee.tec.br)
