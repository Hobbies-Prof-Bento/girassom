# Firmware

- Arduino IDE: abra `firmware/arduino/girassom/girassom.ino`. Placa "DOIT ESP32 DEVKIT V1". Funciona com o pacote esp32 2.x ou 3.x.
- PlatformIO: `firmware/platformio.ini` e `firmware/src/main.cpp` (os dois arquivos de código são idênticos).
- Se travar em "Connecting...", segure o botão BOOT do ESP32 até começar.

**Aviso:** neste ambiente não foi possível baixar o pacote ESP32, então o código não foi compilado para o chip real. Foi compilado e exercitado em um simulador (`bash firmware/teste/rodar.sh`) que aperta botões, gira o encoder e confere LEDs, sons, menu, sono e bateria. Se a primeira compilação real acusar algum erro, me mande a mensagem.

## As 8 fases

| Fase | Nome | Idade | Como é |
|---|---|---|---|
| 1 | Toca e Brilha | 10 meses + | Tudo responde com luz e som, sem regra |
| 2 | Cadê a Luz? | 18 meses + | Apertar o botão que está aceso |
| 3 | Pianinho | 2 anos + | A luz mostra a próxima nota de 3 músicas |
| 4 | Genius | 3 anos + | Memória: repetir a sequência que cresce |
| 5 | Pega-Luz | 4 anos + | Reflexo: apertar antes de apagar, 3 vidas |
| 6 | Roleta | 4 anos + | Parar a luz que gira em cima do alvo |
| 7 | Contar | 4 anos + | Apertar tantas vezes quantas luzes acesas |
| 8 | Cofre | 5 anos + | Achar o segredo girando, pelo som e pela luz |

## Menu dos pais

Segure o giratório apertado e, junto, os botões 1 e 4 por 2 segundos.

- Girar: escolhe a fase (a luz do anel mostra o número).
- Botão 1: liga ou desliga a trava de fase.
- Botão 3 e botão 4: volume mais baixo e mais alto (3 níveis).
- Apertar o giratório: sai e grava.

Sai de fábrica na fase 1, com a trava ligada. Com a trava desligada, a criança maior troca de jogo sozinha segurando só o giratório por 2 segundos.

## Ajustes no topo do código

| Constante | Padrão | Para quê |
|---|---|---|
| `BRILHO_MAX` | 150 | teto de brilho (0 a 255) |
| `VOLUME` | 10, 28, 70 | largura do pulso do buzzer nos 3 níveis |
| `FREQ_MAX` | 1800 | nota mais aguda permitida, em Hz |
| `DORMIR_MS` | 180000 | tempo parado até dormir |
| `ENC_SENTIDO` | 1 | troque para −1 se o giro sair invertido |
| `ENC_PASSOS` | 4 | transições por clique do encoder |
| `VBAT_AVISO`, `VBAT_DESLIGA` | 6,6 e 6,2 | bateria fraca |

Qualquer botão acorda o brinquedo. O pino D2 (LED do botão 3) também acende o LED azul da própria placa do ESP32, o que é normal.
