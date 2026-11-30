# Histórico

## 0.4.5 + manual de uso (2026-11-29)

O brinquedo foi montado (versão B) e funcionou. Nada mudou nas peças nem no firmware.

- **Manual de uso** para quem cuida da criança: guia rápido, segurança, conhecer o brinquedo, ligar/desligar/dormir, os 8 jogos com um desenho cada, menu dos pais, bateria e carga, limpeza, problemas e ficha. `docs/manual/manual_uso.pdf` e `docs/manual/html/manual_uso.html`, gerados por `gerar_manual_uso.py` e `gerar_pdf_uso.js`. O texto segue o comportamento de `firmware/src/main.cpp`: se o firmware mudar, confira o manual.

## 0.4.5 (2026-11-29)

Só o manual mudou (as peças são as mesmas da 0.4.4, mudou apenas a marcação de versão gravada).

- **Diodo do buzzer bem explicado:** o passo "Buzzer e transistor" do manual B ganhou um desenho grande e numerado com o buzzer, o transistor BC337, os dois resistores e o diodo 1N4148. O desenho mostra onde vai cada perna e que a faixa preta do diodo fica na perna + do buzzer. A lista de peças diz como reconhecer cada uma.

## 0.4.4 (2026-11-29)

Mais correções da primeira montagem (versão B).

- **Giratório calcado:** o modelo contava os "20 mm" do eixo do EC11 a partir da placa, mas nos encoders EC11 essa medida é do eixo a partir da base da rosca (topo do corpo, cerca de 6,5 mm acima da placa). A ponta real fica a ~26,5 mm da placa, 6,5 mm mais alta que no modelo. O furo do giratório era raso: o eixo empurrava o giratório para cima, a aba prendia no teto e o encoder ficava apertado. Agora `ENC_EIXO_H = 26,5`. O furo do giratório é redondo embaixo e em D só nos 7 mm da ponta, e a ponta do eixo encosta no fundo dele. A altura do giratório para fora da tampa não mudou.
- **Base 12 mm mais alta:** a caixa passou de 62 para 74 mm, e a divisão de 30 para 42 mm. A tampa não mudou: só a base cresceu. Isso dá espaço para as soldas e os fios embaixo do ESP32, que encostavam na tampa da bateria e não deixavam fechar. Os parafusos M3 × 16 continuam: o rebaixo das cabeças passou de 20 para 32 mm de fundo (use chave Allen de braço longo).
- Quem já montou: reimprima o **giratório** e a **base**. A tampa, o chassi, o anel de luz e as travas continuam valendo.
- Encoder: medida a conferir com o paquímetro, da face de cima da placa/chassi até a ponta do eixo (o modelo espera 26,5 mm).

## 0.4.3 (2026-11-29)

Correções do manual B depois da primeira montagem de verdade.

- **ESP32 firme no chassi:** apoio redondo novo no chassi, do lado do USB, que encosta em cima do conector USB. Antes só a ponta da antena tinha apoio e o suporte segurava por baixo, então o lado do USB ficava solto e o DevKit caía. Quem já imprimiu o chassi pode usar um calço de EVA ou cola quente no mesmo lugar.
- **Ordem dos passos do ESP32:** passo novo "Prove o ESP32 no lugar (sem soldar)" antes dos fios do giratório, mostrando que o ESP32 fica em cima das pernas do giratório. Depois de montado, o passo do ESP32 diz quais pontas soltas do giratório vão em D34, D35 e D13; os passos do 3V3 e do GND dizem onde entram o fio vermelho e o preto do giratório.
- **Mapas do 3V3 e do GND:** tirado o pedaço de fio vermelho (giratório até 3V3) desenhado por baixo do ESP32, que não existe assim na montagem; no lugar, um aviso no pino. No mapa do GND, os resistores dos botões 1 e 3 passavam por cima da perna longa (vermelha) do LED e pareciam um fio vermelho; agora saem desviando dela.
- **Passo do cabo de energia refeito:** desenho novo, ampliado, só com a fileira de pinos que começa em VIN, com os três fios do cabo, o 100 kΩ, o 22 kΩ, o 100 nF e o 100 µF numerados como no texto; texto passo a passo, um teste com o multímetro e a explicação de para que servem os resistores.
- Os números dos passos de solda do manual B andaram uma casa por causa do passo novo.

## 0.4.2 (2026-11-27)

- **Carregador medido:** a placa do step-up 2S USB-C tem 38 × 18 mm, não 25 × 18 como o anúncio sugeria. Os trilhos, as paredes laterais e o batente de trás do berço ficaram 13 mm mais compridos para dentro da caixa. As torres e a trava do carregador ficaram no mesmo lugar (agora medidas a partir do lado do USB), então a trava impressa continua servindo.
- **Para quem já imprimiu a base da v0.4.1:** corte rente ao fundo a paredinha de trás do berço do carregador (a que tem um rasgo no meio, uns 28 mm para dentro da parede do USB) e lixe. A placa apoia nos trilhos curtos e a ponta que sobra fica no ar. O manual traz esse aviso no passo do carregador.
- **Fotos reais dos componentes** nas tabelas dos dois manuais (`imagens/fotos/`). Por enquanto: ESP32 DevKit, step-down HW-411 e células 18650, recortadas de fotos dos componentes usados na montagem. As outras entram quando houver foto: basta salvar `imagens/fotos/<nome>.jpg` com o nome da lista `FOTOS` em `docs/manual/gerar_manuais.py`.
- **Manual B, passo 10 (insertos do chassi):** figura nova só com o chassi e os dois insertos dourados sobre os postes, e texto que diz onde ficam os postes (na linha do número 1 ao 5 do anel). A figura antiga mostrava os LEDs e confundia.
- Manual A apontava para `girassom_gerbers_v0.4.1.zip`, que não existe: agora aponta para `girassom_gerbers_v0.4.0.zip` (a placa não mudou).
- Ainda supostos no carregador: espessura da placa e altura do conector USB-C (centrado na largura).

## 0.4.1 (2026-11-23)

Ajustes para as peças que foram compradas.

- **Energia:** o carregador agora é um step-up 2S USB-C (5 V para 8,4 V, 1 A), com trilhos para uma placa de 25 × 18 mm. O BMS é um 2S 20 A com balanceamento, de 48,4 × 20,1 mm: o bolso dele ficou mais comprido que a bateria, e a tampa da bateria e as torres acompanharam. O TP4056 e o balanceador 3S que eu tinha não servem para 2S e saíram do projeto.
- **Fusível:** o PTC de 1,1 A foi trocado por fusível de vidro de 1 A em porta-fusível de fio. Há um berço novo no fundo da base, com duas selas e passagem para abraçadeira.
- **Transistor:** BC337 no lugar do S8050. A placa não mudou: o BC337 entra girado 180°. Manuais e desenho do transistor atualizados.
- Step-down confirmado: LM2596, módulo HW-411.
- Lista de materiais com o que foi para os carrinhos da Ryndack e do Mercado Livre; a versão com fios (B) é a primeira a ser montada.
- **Suposições novas** (medidas dos anúncios, confirmar com as peças na mão antes de imprimir a base): carregador 25 × 18 mm com USB-C no meio da borda curta, BMS 48,4 × 20,1 mm, porta-fusível até 11,5 mm de diâmetro.

## 0.4.0 (2026-11-22)

- Botão redesenhado em três peças sem cola: aro impresso, disco de acrílico (Ø 36, com entalhe contra giro) e miolo branco. O botão inteiriço antigo continua no modelo como `botao_impresso`.
- Dois LEDs de 5 mm por botão, no mesmo pino, cada um com o seu resistor (150 Ω; 47 Ω no azul). LEDs do anel continuam com 220 Ω. Placa, esquema e chassi atualizados.
- Acrílico de 2 mm ou de 3 mm: `botao_miolo_2mm/3mm` e `anel_luz_2mm/3mm`; conferência de encaixe aprovada nas duas espessuras.
- Versão com fios: vão de 3,7 mm entre o chassi e o ESP32, rebaixos nas pernas das chaves e do encoder.
- Tampa da bateria com recorte nas colunas de fechamento.
- Laser: novo arquivo `discos_botoes` com os símbolos para gravar.
- Dois manuais novos (placa de circuito e fios soldados) em HTML e PDF, com a parte de validação da peça de teste, o passo do anel de acrílico e mapas de solda. Corrigida a orientação do ESP32 na versão com placa (componentes de costas para a placa).
- Removidos o manual em PDF da v0.3 e os documentos 03, 04, 05, 06 e 08, substituídos pelos manuais.

## 0.3.0 (2026-11-22)

Projeto novo, "Girassom". Substitui o brinquedo de luzes e bips v0.2.

- Caixa 200 × 150 × 62 mm com alojamento modelado para cada componente.
- 4 botões com ombro cônico, chavetas e LED interno; botão giratório preso por aba; anel de 8 LEDs atrás de acrílico leitoso.
- Compartimento de bateria com tampa parafusada por dentro; chave geral rebaixada; entrada USB-C para carga.
- PCB de 168 × 120 mm e versão com fios sobre chassi impresso, mesmos pinos.
- Firmware com 8 fases, menu dos pais, teto de brilho e volume, sono automático e aviso de bateria.
- Verificação de interferência par a par em 4 situações.
- Manual visual em PDF com 37 passos.

Pendências: confirmar medidas dos componentes, primeira impressão de teste, compilar com o pacote ESP32 real.
