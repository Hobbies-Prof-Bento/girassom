# Firmware pronto do Girassom (v0.4.2)

Arquivo: `girassom_v0.4.2_merged.bin` (380 KB). Um único arquivo com bootloader, tabela de partições, boot_app0 e programa juntos.

- Placa: ESP32 DevKit 30 pinos (DOIT ESP32 DEVKIT V1), chip ESP32, flash 4 MB
- Endereço de gravação: **0x0**
- Gravado com modo de flash DIO a 40 MHz (o mesmo que o MetaBee Flash Tool usa para arquivo único)
- SHA-256: 556f4bd1e57dee9e22f61a994f97e81b4c34ee94339d738b5e8a91c2e7401817

## Gravar com o MetaBee Flash Tool

1. Ligue o ESP32 no USB e escolha a porta COM.
2. Clique em "Arquivo .bin..." e escolha `girassom_v0.4.2_merged.bin` (deve aparecer "Firmware merged detectado" e "flash no endereço 0x0").
3. Clique em GRAVAR FIRMWARE. Se parar em "Connecting...", segure o botão BOOT da placa até começar.

## Linha de comando (alternativa)

    esptool --chip esp32 --baud 460800 write-flash -z 0x0 girassom_v0.4.2_merged.bin

## Como foi compilado

PlatformIO com a plataforma pioarduino (`platform-espressif32`, versão "stable" de 2026-11), núcleo Arduino-ESP32 4.0.0, placa `esp32doit-devkit-v1`, a partir de `firmware/src/main.cpp`. Compilou sem erros. Uso: 24 % da flash do programa, 7 % da RAM.
