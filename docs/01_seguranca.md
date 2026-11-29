# Segurança

Este é um projeto caseiro, não um brinquedo certificado (não passou por ensaios da NBR NM 300 nem do Inmetro). As escolhas abaixo reduzem os riscos, mas a regra principal continua: **uso sempre com um adulto por perto** e carga da bateria **desligado e longe da criança**.

## O que o projeto faz por construção

| Risco | Medida |
|---|---|
| Peça pequena solta | Botões (Ø 40) e giratório (Ø 36) ficam presos por dentro por um ombro maior que o furo. Só saem abrindo a caixa. Nenhuma peça externa passa no cilindro de teste de peças pequenas (Ø 31,7 mm). |
| Acesso à bateria | Duas barreiras: 6 parafusos M3 por baixo, com a cabeça 20 mm para dentro, e uma tampa interna parafusada sobre as células. |
| Curto ou sobrecarga | BMS 2S 20 A com balanceamento na bateria, fusível de vidro de 1 A logo depois do BMS (tenha um de reserva), step-down ajustado para 5,0 V. |
| Volume alto | Buzzer passivo com pulso estreito (três níveis fixos no código) e frequência máxima de 1800 Hz. O som sai por um duto com furos de 1,6 mm. |
| Luz forte | Brilho limitado a 150/255 no código, LEDs difusos atrás de acrílico leitoso ou fosco. |
| Cantos e quinas | Raio de 28 mm nos cantos, chanfro de 5 mm em todas as bordas. |
| Dedos presos | Folga de 0,4 mm em volta dos botões e 0,5 mm em volta do giratório. |
| Chave geral e USB | Chave rebaixada no fundo da caixa, com paredes a 45°. A entrada USB fica em um rebaixo. |
| Bateria esquecida ligada | Dorme sozinho depois de 3 minutos; avisa em 6,6 V e desliga em 6,2 V. |

## O que depende de você

- **Material:** PETG ou PLA de marca conhecida, sem brilho (glitter) e sem carga de fibra ou metal. Os botões vão à boca.
- **Camadas bem fundidas:** 4 paredes na caixa. Peça com camada descolando não serve.
- **Insertos de latão** bem assentados. Não use parafuso direto no plástico nos 6 pontos de fechamento.
- **Nunca solde direto na célula de lítio.** Use pack pronto com BMS ou suporte de 18650.
- **Termo-retrátil em toda emenda** e fios presos com abraçadeira.
- **Sem cola quente perto da bateria.**

## Testes antes de entregar (repita depois de qualquer queda forte)

1. **Queda:** 10 quedas de 1 m sobre piso duro. Nada solta, nada trinca.
2. **Tração:** puxe cada botão e o giratório com 9 kg (balança de mala) por 10 segundos. Nada sai.
3. **Som:** com um aplicativo de decibelímetro a 25 cm, menos de 70 dB no volume mais alto. Se passar, deixe o volume travado no nível baixo pelo menu dos pais ou reduza `VOLUME` no firmware.
4. **Temperatura:** depois de 30 minutos de uso e depois de uma carga completa, a caixa deve estar fria ao toque.

## Idade

Com 10 meses a criança só usa a fase 1, no colo ou ao lado de um adulto. O brinquedo pronto deve pesar mais de meio quilo (estimativa): não deixe no berço.
