// =====================================================================
// GIRASSOM - brinquedo de luzes e sons que cresce com a crianca
// Modelo v0.4.5 (veja CHANGELOG.md). OpenSCAD 2021.01+. Unidades: mm.
//
// Uso:  openscad -D 'parte="tampa"' -o tampa.stl girassom.scad
//
// PECAS PARA IMPRIMIR
//   "base" "tampa" "botao" (aro, 4x) "miolo" (4x) "giratorio" "anel_luz"
//   "tampa_bateria" "trava_stepdown" "trava_usb"
//   so na versao com fios: "chassi" "suporte_esp32"
//   teste (imprima primeiro): "teste_tampa" "teste_chassi"
// PECAS PARA CORTAR NO LASER: "acrilico" (anel) e "disco" (face de cada botao), 2D
// SO PARA VER / CONFERIR (nao imprimir)
//   "montagem_pcb" "montagem_fios" "corte_pcb" "corte_fios"
//   "comp_tampa_pcb" "comp_tampa_fios" "comp_base"  (componentes eletronicos em volume)
//   "placa" (PCB como solido)
//
// Coordenadas: centro da caixa em X=Y=0, Z=0 no chao. As posicoes X/Y que
// precisam coincidir com a placa vem de posicoes.scad (gerado por
// comum/geometria.py). Medidas de componentes marcadas [SUPOSICAO] devem ser
// conferidas com um paquimetro antes de imprimir as pecas grandes.
// =====================================================================
include <posicoes.scad>

parte   = "montagem_pcb";
simbolo = 0;        // 0 circulo, 1 estrela, 2 triangulo, 3 quadrado (peca "botao")
explode = 0;        // afastamento entre as pecas nas montagens
aperto  = 0;        // 0 = botoes soltos; 1 = botoes e giratorio apertados ate o fim (conferencia)

/* [Caixa] */
C        = 200;    // comprimento externo (X)
L        = 150;    // largura externa (Y)
H        = 74;     // altura total (v0.4.4: +12 mm na base, para os fios e soldas do ESP32 da versao com fios)
R        = 28;     // raio dos cantos vistos de cima
CH       = 5;      // chanfro a 45 graus nas bordas de cima e de baixo
PAREDE   = 3.0;    // paredes, teto e fundo
Z_DIV    = 42;     // altura em que base e tampa se encontram (v0.4.4: era 30; a tampa nao mudou)
LINGUETA = 3.0;    // encaixe macho/femea entre base e tampa
FOLGA    = 0.25;   // folga geral de encaixe entre pecas impressas

/* [Placa: PCB ou chassi impresso] */
D_PLACA    = 14;   // do teto interno ate a face de cima da placa (= altura das torres)
ESP_PCB    = 1.6;
ESP_CHASSI = 3.0;

/* [Chave do botao - SUPOSICAO: tactil 12x12x7.3] */
CHAVE_LADO   = 12.0;  // lado do corpo
CHAVE_CORPO  = 3.8;   // altura do corpo quadrado
CHAVE_ALT    = 7.3;   // da placa ate a ponta do pino, solta
CHAVE_CURSO  = 0.5;   // quanto o pino desce
CHAVE_PINO_D = 7.0;
CHAVE_PX     = 6.25;  // pernas em (+-6.25, +-2.5)
CHAVE_PY     = 2.5;

/* [LEDs - SUPOSICAO: 5 mm nos botoes, 3 mm no anel] */
LED_G_D   = 5.0;  LED_G_ABA = 5.9;  LED_G_ALT = 8.6;   // LED grande (corpo, aba, altura total)
LED_P_D   = 3.0;  LED_P_ABA = 3.9;  LED_P_ALT = 5.3;   // LED pequeno
LED_ABA_H = 1.0;
LED_FOLGA = 0.3;      // folga no diametro dos furos de LED do chassi
LED_G_PE  = 1.0;      // na PCB: LED grande soldado 1 mm acima da placa

/* [Encoder - SUPOSICAO: EC11 vertical, eixo 20 mm tipo D] */
ENC_CORPO   = [12.4, 13.2, 6.8];
ENC_BUCHA_D = 7.0;
ENC_BUCHA_H = 13.5;   // topo da bucha roscada acima da placa
ENC_EIXO_H  = 26.5;   // ponta do eixo acima da placa. EC11 "eixo 20 mm": os 20 mm contam da base da rosca (topo do corpo, ~6,5 mm), nao da placa. v0.4.3 usava 20 e o giratorio ficava calcado [SUPOSICAO: medir]
ENC_EIXO_D  = 6.0;
ENC_CHATO   = 4.5;    // eixo D: medida do lado chato ate o lado redondo oposto
ENC_CURSO   = 0.5;
ENC_PONTA   = 7.0;    // comprimento da parte em D (ou serrilhada) na ponta do eixo; abaixo dela o eixo e redondo

/* [Buzzer - SUPOSICAO: 12 mm x 9.5 mm, pernas a 6.5-7.6 mm] */
BUZ_D = 12.0;
BUZ_H = 9.5;

/* [ESP32 DevKit - SUPOSICAO: 30 pinos, 51.5 x 28.3 mm] */
ESP_PLACA   = [51.5, 28.3, 1.6];
ESP_FILEIRA = 25.4;   // distancia entre as duas fileiras de pinos (so afeta o suporte da versao com fios)
ESP_COMP    = 3.4;    // altura dos componentes do DevKit (blindagem, USB)
ESP_SOQUETE = 8.5;    // barra de pinos femea (versao PCB)
ESP_ESPAC   = 2.5;    // plastico preto da barra de pinos do DevKit
ESP_PINO    = 6.0;    // comprimento do pino abaixo do plastico
ESP_FOLGA_FIOS = 3.7; // versao com fios: vao entre o chassi e os componentes do DevKit (ali passam as soldas do encoder)
REB_PERNAS  = 1.8;    // versao com fios: rebaixo por baixo do chassi nas pernas curtas (chave, encoder); sobra 1,2 mm de parede

/* [Energia - SUPOSICOES] */
BAT       = [80, 42, 22];     // espaco interno para o pack 2S 18650 (~70 x 38 x 20) + espuma
BAT_C     = [0, 39];
BMS_L     = 22.0;             // largura INTERNA do bolso do BMS 2S 20 A: placa de 20 mm (confirmada pelo usuario, 48 x 20) + ~1 mm de folga de cada lado
BMS_Y     = 50.0;             // comprimento INTERNO do bolso: placa de 48 mm + ~1 mm de folga de cada lado (a v0.4.0 tinha 23,6 x 42, curto demais)
STEP      = [43.5, 21.5, 14]; // step-down LM2596 (para MP1584 use [22.5, 17.5, 5])
STEP_C    = [-66, -43];
CARREG    = [38, 18, 1.6];    // carregador step-up 2S USB-C 5 V -> 8,4 V 1 A (38 x 18 medido em 2026-11-27; espessura e altura do USB ainda SUPOSICAO)
CARREG_Y  = -34;
CARREG_PE = 5;                // altura dos trilhos sob o carregador
USB_EIXO  = 1.6;              // centro do conector USB-C acima da face de cima da placa [SUPOSICAO: conector centrado na largura]
FUS       = [48, 11.5];       // porta-fusivel 5x20 de meio de fio F103C: comprimento, diametro [SUPOSICAO]
FUS_C     = [-40, -4];        // centro do berco do porta-fusivel (deitado em X)
CHAVE_GERAL   = [19.4, 13.0]; // furo da chave liga/desliga KCD1
CHAVE_GERAL_C = [40, -46];

/* [Insertos e parafusos M3] */
D_INSERTO = 4.2;   // furo do inserto de latao M3 (ajuste para o seu)
P_INSERTO = 7;
D_PARAF   = 3.4;
D_CABECA  = 6.6;
Z_CABECA  = Z_DIV - 10;   // fundo do rebaixo da cabeca: o M3 x 16 continua servindo (32 mm para dentro do fundo)

/* [Botao grande] */
D_BOTAO     = 40;
D_FURO_BOT  = 40.8;
D_SAIA      = 46;     // parte larga que fica presa por dentro (nao passa pelo furo)
D_GUIA      = 46.8;   // diametro interno da guia da tampa
D_GUIA_EXT  = 50;
ALT_GUIA    = 9;
BOTAO_SOBE  = 4;      // quanto o botao sobe acima da tampa
FACE_BOTAO  = 1.2;    // espessura da face (translucida)
SAIA_FIM    = 6.5;    // a saia e a haste terminam 6,5 mm abaixo do teto interno
D_HASTE     = 6;
// v0.4: o botao sao 3 pecas: ARO impresso (qualquer cor) + DISCO de acrilico leitoso (laser) + MIOLO impresso (branco)
D_DISCO     = 36;     // disco de acrilico da face
DISCO_ESP   = 3.0;    // espessura nominal do acrilico (aceita de 2,6 a 3,2)
D_JANELA    = 32;     // abertura do aro por onde se ve o disco
LABIO       = 1.2;    // espessura do labio do aro que segura o disco pela frente
ARO_FIM     = 5.0;    // o aro termina 5 mm abaixo do teto interno e apoia na aba do miolo

/* [Giratorio] */
D_GIRA      = 36;
D_FURO_GIRA = 37;
D_ABA_GIRA  = 44;
GIRA_SOBE   = 13;
GIRA_FOLGA  = 0.6;    // folga entre a aba e o teto (quanto da para puxar)

/* [Anel de luz] */
R_JAN_INT = 28;   R_JAN_EXT = 37;    // janelas na tampa
ANG_JAN   = 31;                      // abertura de cada janela (graus)
ACR_ESP   = 3.0;  ACR_RI = 24.5;  ACR_RE = 40.0;   // anel de acrilico leitoso 3 mm
ANEL_RI   = 25;   ANEL_RE = 40;      // peca "anel_luz"
BATENTE   = 0.7;                     // o giratorio encosta no anel depois de descer isto

$fn = 72;
zt   = H - PAREDE;        // teto interno da tampa
zp   = zt - D_PLACA;      // face de cima da placa
ZERO = 0.01;
FONTE = "Liberation Sans:style=Bold";

// ------------------------------------------------------------------ formas basicas
module rr(c, l, r) { r2 = min(r, min(c, l) / 2 - 0.01); offset(r = r2) square([c - 2 * r2, l - 2 * r2], center = true); }
module laje(c, l, r, z0, z1) { translate([0, 0, z0]) linear_extrude(z1 - z0) rr(c, l, r); }
module em(p, z = 0) { translate([p[0], p[1], z]) children(); }
module tubo(de, di, h) { difference() { cylinder(d = de, h = h); translate([0, 0, -1]) cylinder(d = di, h = h + 2); } }
module setor(r, a) { // fatia de pizza centrada em 0 graus
  polygon(concat([[0, 0]], [for (i = [0 : 12]) let(t = -a / 2 + a * i / 12) [r * cos(t), r * sin(t)]]));
}
module arco(ri, re, a) { intersection() { difference() { circle(r = re); circle(r = ri); } setor(re * 1.2, a); } }

module corpo_externo() {
  hull() {
    laje(C - 2 * CH, L - 2 * CH, R - CH, 0, ZERO);
    laje(C, L, R, CH, H - CH);
    laje(C - 2 * CH, L - 2 * CH, R - CH, H - ZERO, H);
  }
}
module corpo_interno() {
  e = PAREDE; k = CH + 0.414 * e;
  hull() {
    laje(C - 2 * k, L - 2 * k, R - k, e, e + ZERO);
    laje(C - 2 * e, L - 2 * e, R - e, k, H - k);
    laje(C - 2 * k, L - 2 * k, R - k, H - e - ZERO, H - e);
  }
}
module anel_lingueta(folga = 0) {
  difference() {
    rr(C - 2 * 1.6 + 2 * folga, L - 2 * 1.6 + 2 * folga, R - 1.6 + folga);
    rr(C - 2 * PAREDE - 0.6, L - 2 * PAREDE - 0.6, R - PAREDE - 0.3);
  }
}
module contorno_placa() { rr(PLACA[0], PLACA[1], R_PLACA); }
module coluna(p, d, z0, z1) { // coluna de parafuso colada na parede mais proxima
  intersection() {
    hull() { em(p, z0) cylinder(d = d, h = z1 - z0); translate([p[0] + 8 * p[2], p[1] + 8 * p[3], z0]) cylinder(d = d, h = z1 - z0); }
    corpo_externo();
  }
}
module simbolo2d(n, t = 15) {
  if (n == 0) circle(d = t);
  else if (n == 1) polygon([for (i = [0 : 9]) let(a = 90 + i * 36, r = (i % 2 == 0) ? t / 2 + 1.5 : t / 4.2) [r * cos(a), r * sin(a)]]);
  else if (n == 2) translate([0, -1.5]) polygon([for (i = [0 : 2]) (t / 2 + 2) * [cos(90 + 120 * i), sin(90 + 120 * i)]]);
  else square(t - 1.5, center = true);
}

// ================================================================== TAMPA
// Imprimir de cabeca para baixo (face de cima na mesa), sem suportes.
module tampa() {
  difference() {
    union() {
      difference() {
        intersection() { corpo_externo(); translate([-C, -L, Z_DIV]) cube([2 * C, 2 * L, H]); }
        corpo_interno();
      }
      intersection() {
        corpo_externo();
        union() {
          // guias dos botoes + chavetas que impedem o botao de girar
          for (b = BOTOES) em(b, zt - ALT_GUIA) {
            tubo(D_GUIA_EXT, D_GUIA, ALT_GUIA + ZERO);
            for (a = ANG_CHAVETA) rotate(a) translate([D_GUIA / 2 - 1.4, -1.2, 0]) cube([1.4 + 0.8, 2.4, ALT_GUIA + ZERO]);
          }
          // torres da placa
          for (t = TORRES) em(t, zp) cylinder(d = 8, h = D_PLACA + ZERO);
          // aro que centra o acrilico e o anel de luz (aberto em 0 graus para a aba do anel)
          translate([0, 0, zt - 6]) difference() {
            tubo(2 * ACR_RE + 0.8 + 3.2, 2 * ACR_RE + 0.8, 6 + ZERO);
            translate([ACR_RE - 2, -2.4, -1]) cube([8, 4.8, 9]);
          }
          // duto do buzzer
          em(BUZZER, zp + 2) tubo(BUZ_D + 1.0 + 2.4, BUZ_D + 1.0, D_PLACA - 2 + ZERO);
        }
      }
      // colunas dos parafusos que fecham a caixa
      for (c = COLUNAS) coluna(c, 10, Z_DIV, zt + ZERO);
    }
    // encaixe femea para a lingueta da base
    translate([0, 0, Z_DIV - ZERO]) linear_extrude(LINGUETA + 0.4) anel_lingueta(FOLGA);
    // insertos
    for (t = TORRES) em(t, zp - 1) cylinder(d = D_INSERTO, h = P_INSERTO + 1, $fn = 32);
    for (c = COLUNAS) em(c, Z_DIV - 1) cylinder(d = D_INSERTO, h = P_INSERTO + 1, $fn = 32);
    // furos dos botoes, com assento conico por dentro (o botao encosta em cone)
    for (b = BOTOES) em(b, zt) {
      translate([0, 0, -1]) cylinder(d = D_FURO_BOT, h = PAREDE + 2);
      translate([0, 0, -ZERO]) cylinder(d1 = D_FURO_BOT + 2.4, d2 = D_FURO_BOT, h = 1.2);
    }
    // furo do giratorio
    translate([0, 0, zt - 1]) cylinder(d = D_FURO_GIRA, h = PAREDE + 2);
    // 8 janelas do anel de luz
    for (a = ANG_ANEL) rotate(a) translate([0, 0, zt - 1]) linear_extrude(PAREDE + 2) arco(R_JAN_INT, R_JAN_EXT, ANG_JAN);
    // furos de som (pequenos demais para um dedo ou objeto)
    em(BUZZER, zt - 1) { cylinder(d = 1.6, h = PAREDE + 2, $fn = 16); for (i = [0 : 5]) rotate(60 * i) translate([3.3, 0, 0]) cylinder(d = 1.6, h = PAREDE + 2, $fn = 16); }
    // numeros 1 a 8 em baixo relevo ao lado de cada luz
    for (k = [0 : N_ANEL - 1]) translate([44.5 * cos(ANG_ANEL[k]), 44.5 * sin(ANG_ANEL[k]), H - 0.5])
      linear_extrude(1) text(str(k + 1), size = 5, halign = "center", valign = "center", font = FONTE);
  }
}

// ================================================================== BOTAO GRANDE (v0.4: aro + disco de acrilico + miolo)
// Origem: Z=0 no teto interno da tampa.
// ARO: imprimir com a face (labio) na mesa, em qualquer cor. O ombro conico nao deixa o botao sair pela frente.
// O disco de acrilico entra por dentro e fica preso entre o labio do aro e o tubo do miolo: nao sai pela frente, nao leva cola.
module rasgos_chaveta() { for (a = ANG_CHAVETA) rotate(a) translate([D_GUIA / 2 - 1.4 - 1.0, -1.6, -SAIA_FIM - 1]) cube([5, 3.2, SAIA_FIM + 1 + 0.6]); }
module botao(n = 0) {
  topo = PAREDE + BOTAO_SOBE;       // +7
  rb = D_BOTAO / 2; rs = D_SAIA / 2; e = 1.6; rj = D_JANELA / 2;
  z_ombro = 0.9;                    // onde o cone comeca: sobra 0,7 mm ate encostar no assento da tampa
  z_saia = z_ombro - (rs - rb);     // onde o cone chega no diametro da saia
  difference() {
    rotate_extrude() polygon([[rj, topo], [rb - 1.5, topo], [rb, topo - 1.5], [rb, z_ombro], [rs, z_saia], [rs, -ARO_FIM],
                              [rs - e, -ARO_FIM], [rs - e, z_saia - 0.6], [rb - e, z_ombro - 0.6], [rb - e, topo - LABIO], [rj + 0.6, topo - LABIO]]);
    rasgos_chaveta();
  }
  // dente que entra no entalhe do disco: o simbolo gravado fica sempre em pe (entalhe para o lado -Y)
  rotate(270) translate([rb - e - 0.8, -0.6, topo - LABIO - 3.2]) cube([0.9, 1.2, 3.2 + ZERO]);
}
// MIOLO: aba (onde o aro apoia) + tubo (onde o disco apoia e que espalha a luz) + cubo central que aperta a chave.
// Imprimir com a aba na mesa, de preferencia em BRANCO. As chavetas da guia deixam o miolo numa posicao so,
// com os 4 raios longe dos 2 LEDs.
module miolo() {
  zb = -SAIA_FIM; rs = D_SAIA / 2; rt = D_DISCO / 2;
  z_topo = PAREDE + BOTAO_SOBE - LABIO - DISCO_ESP - 0.3;
  difference() {
    union() {
      translate([0, 0, zb]) tubo(2 * rs, 2 * (rt - 1.2), SAIA_FIM - ARO_FIM);
      translate([0, 0, zb]) tubo(2 * rt, 2 * (rt - 1.2), z_topo - zb);
      translate([0, 0, zb]) cylinder(d = D_HASTE + 1, h = 3);
      for (a = [45, 135, 225, 315]) rotate(a) translate([0, -0.8, zb]) cube([rt - 0.6, 1.6, 2.5]);
    }
    rasgos_chaveta();
    // passagem para o dente do aro (necessaria no miolo de 2 mm, que e mais alto)
    rotate(270) translate([rt - 1.8, -1.0, PAREDE + BOTAO_SOBE - LABIO - 3.2 - 0.3]) cube([3, 2.0, 6]);
  }
}
module disco() { difference() { circle(d = D_DISCO, $fn = 180); translate([-1.0, -D_DISCO / 2 - 1]) square([2.0, 1 + 0.8]); } }   // acrilico 2 ou 3 mm (laser); entalhe embaixo do simbolo
function z_disco() = PAREDE + BOTAO_SOBE - LABIO - DISCO_ESP - 0.15;   // face de baixo do disco, no meio da folga

// ---- versao antiga (v0.3), botao impresso em uma peca translucida; mantida como alternativa ----
module botao_impresso(n = 0) {
  topo = PAREDE + BOTAO_SOBE;       // +7
  rb = D_BOTAO / 2; rs = D_SAIA / 2; e = 1.6;
  z_ombro = 0.9;                    // onde o cone comeca: sobra 0,7 mm ate encostar no assento da tampa
  z_saia = z_ombro - (rs - rb);     // onde o cone chega no diametro da saia
  difference() {
    union() {
      rotate_extrude() polygon([[0, topo], [rb - 1.5, topo], [rb, topo - 1.5], [rb, z_ombro], [rs, z_saia], [rs, -SAIA_FIM],
                                [rs - e, -SAIA_FIM], [rs - e, z_saia - 0.6], [rb - e, z_ombro - 0.6], [rb - e, topo - FACE_BOTAO], [0, topo - FACE_BOTAO]]);
      // haste que aperta a chave
      rotate_extrude() polygon([[0, -SAIA_FIM], [D_HASTE / 2, -SAIA_FIM], [D_HASTE / 2, topo - FACE_BOTAO - 2.5], [D_HASTE / 2 + 2.5, topo - FACE_BOTAO], [0, topo - FACE_BOTAO]]);
    }
    // rasgos para as chavetas da guia
    for (a = ANG_CHAVETA) rotate(a) translate([D_GUIA / 2 - 1.4 - 1.0, -1.6, -SAIA_FIM - 1]) cube([5, 3.2, SAIA_FIM + 1 + 0.6]);
    // simbolo em baixo relevo
    translate([0, 0, topo - 0.4]) linear_extrude(1) simbolo2d(n);
  }
}


// ================================================================== GIRATORIO
// Origem: Z=0 no teto interno. Imprimir com a aba na mesa.
module giratorio() {
  topo = PAREDE + GIRA_SOBE;
  z_aba = -GIRA_FOLGA;                       // face de cima da aba
  z_fundo = z_aba - 2.0;
  z_eixo = ENC_EIXO_H - D_PLACA;             // ponta do eixo (+12,5 acima do teto interno)
  z_bucha = ENC_BUCHA_H - D_PLACA + 0.8;     // ate onde vai o alivio da bucha
  difference() {
    union() {
      translate([0, 0, z_fundo]) cylinder(d = D_ABA_GIRA, h = 2.0);
      rotate_extrude() polygon([[0, z_aba - ZERO], [D_GIRA / 2, z_aba - ZERO], [D_GIRA / 2, topo - 2], [D_GIRA / 2 - 2, topo], [0, topo]]);
    }
    // gomos para a mao pequena agarrar (so acima da tampa)
    for (i = [0 : 7]) rotate(45 * i + 22.5) translate([D_GIRA / 2 + 3.6, 0, PAREDE + 0.6]) cylinder(r = 5, h = GIRA_SOBE + 1, $fn = 48);
    // alivio para a bucha roscada do encoder
    translate([0, 0, z_fundo - 1]) cylinder(d = ENC_BUCHA_D + 3, h = z_bucha - z_fundo + 1, $fn = 48);
    // furo do eixo: redondo embaixo, em D so na parte em D da ponta; a ponta do eixo encosta no fundo do furo
    translate([0, 0, z_bucha - ZERO]) cylinder(d = ENC_EIXO_D + 0.3, h = max(0, z_eixo - ENC_PONTA - z_bucha) + 2 * ZERO, $fn = 48);
    translate([0, 0, max(z_bucha, z_eixo - ENC_PONTA) - ZERO]) linear_extrude(min(ENC_PONTA, z_eixo - z_bucha) + ZERO) intersection() {
      circle(d = ENC_EIXO_D + 0.2, $fn = 48);
      translate([-5, -(ENC_EIXO_D + 0.2) / 2]) square([10, ENC_CHATO + 0.2]);
    }
    // marca de posicao
    translate([0, D_GIRA / 2 - 7, topo - 0.6]) cylinder(d = 5, h = 1, $fn = 32);
  }
}

// ================================================================== ANEL DE LUZ
// Fica entre a placa e o acrilico. Separa a luz de cada LED, aperta o acrilico contra a tampa
// e serve de batente para o giratorio. Origem: Z=0 na face de cima da placa. Imprimir como esta.
module anel_luz() {
  h = D_PLACA - ACR_ESP;                      // 11
  z_bat = D_PLACA - GIRA_FOLGA - 2.0 - BATENTE;   // topo do batente
  difference() {
    union() {
      tubo(2 * ANEL_RE, 2 * ANEL_RI, h);
      // batente conico para dentro
      rotate_extrude() polygon([[ANEL_RI + ZERO, z_bat - 1.2 - (ANEL_RI - 19.2)], [19.2, z_bat - 1.2], [19.2, z_bat], [ANEL_RI + ZERO, z_bat]]);
      // aba que impede o anel de girar
      translate([ANEL_RE - 1, -2, 0]) cube([4.2, 4, h]);
    }
    // celulas de luz
    translate([0, 0, 1.0]) difference() {
      tubo(2 * (ANEL_RE - 1.4), 2 * (ANEL_RI + 1.4), h);
      for (a = ANG_ANEL) rotate(a + 22.5) translate([ANEL_RI, -0.8, -1]) cube([ANEL_RE - ANEL_RI, 1.6, h + 2]);
    }
    // passagem dos LEDs de 3 mm
    for (a = ANG_ANEL) rotate(a) translate([R_ANEL, 0, -1]) cylinder(d = LED_P_ABA + 0.5, h = 3, $fn = 32);
  }
}

// ================================================================== ACRILICO (laser, 2D)
module acrilico() { difference() { circle(r = ACR_RE, $fn = 180); circle(r = ACR_RI, $fn = 180); } }

// ================================================================== PLACA (PCB como solido, para conferencia)
module placa() {
  translate([0, 0, zp - ESP_PCB]) linear_extrude(ESP_PCB) difference() {
    contorno_placa();
    for (t = TORRES) em(t) circle(d = 3.2, $fn = 24);
  }
}

// ================================================================== CHASSI (versao com fios)
// Ocupa o lugar da PCB: mesmos furos e mesma altura da face de cima. Cada componente tem
// seu encaixe. Imprimir com a face de cima na mesa virada para CIMA (como esta), sem suportes.
module furos_chave() { for (sx = [-1, 1], sy = [-1, 1]) translate([sx * CHAVE_PX, sy * CHAVE_PY]) square([1.5, 1.8], center = true); }
module chassi() {
  e = ESP_CHASSI;
  z0 = zp - e;
  z_esp_placa = z0 - ESP_COMP - ESP_FOLGA_FIOS;            // face de cima da placa do DevKit (componentes para cima)
  alt_poste = ESP_COMP + ESP_FOLGA_FIOS + ESP_PLACA[2] + ESP_ESPAC;   // o suporte encosta no plastico dos pinos
  difference() {
    union() {
      translate([0, 0, z0]) linear_extrude(e) contorno_placa();
      // nervura de reforco em volta, por baixo
      translate([0, 0, z0 - 4]) linear_extrude(4 + ZERO) difference() { contorno_placa(); offset(delta = -2) contorno_placa(); }
      // postes do suporte do ESP32, por baixo
      for (s = [-1, 1]) translate([0, s * (ESP_PLACA[1] / 2 + 5.5), z0 - alt_poste]) cylinder(d = 8.5, h = alt_poste + ZERO);
      // dois apoios na ponta da antena (seguram o DevKit na altura certa)
      for (s = [-1, 1]) translate([-ESP_PLACA[0] / 2 + 2, s * (ESP_PLACA[1] / 2 - 2), z_esp_placa]) cylinder(d = 3, h = z0 - z_esp_placa + ZERO, $fn = 24);
      // v0.4.3: apoio do lado do USB, encosta em cima do conector USB. Sem ele a ponta do USB ficava solta e o DevKit caia
      // (o suporte so segura por baixo). Termina na altura dos componentes do modelo; o conector real costuma ser 0,2 mm mais baixo.
      translate([ESP_PLACA[0] / 2 - 4.5, 0, z0 - ESP_FOLGA_FIOS]) cylinder(d = 5, h = ESP_FOLGA_FIOS + ZERO, $fn = 32);
    }
    // parafusos das torres
    for (t = TORRES) em(t, z0 - 5) cylinder(d = D_PARAF, h = e + 6, $fn = 24);
    // chaves dos botoes: 4 rasgos para as pernas
    for (b = BOTOES) em(b, z0 - 1) linear_extrude(e + 2) furos_chave();
    // rebaixos por baixo onde saem as pernas curtas da chave: assim sobram ~2 mm de perna para soldar
    for (b = BOTOES, sx = [-1, 1]) em(b + [sx * CHAVE_PX, 0], z0 - 1) linear_extrude(1 + REB_PERNAS) rr(4.4, 10, 1);
    // LED grande de cada botao: entra por baixo ate a aba encostar
    for (b = BOTOES, l = LEDS_BOTAO) em(b + l, z0 - 1) { cylinder(d = LED_G_D + LED_FOLGA, h = e + 2, $fn = 32); cylinder(d = LED_G_ABA + 0.7, h = 1 + 1.4, $fn = 32); }
    // LEDs pequenos do anel
    for (a = ANG_ANEL) rotate(a) translate([R_ANEL, 0, z0 - 1]) { cylinder(d = LED_P_D + LED_FOLGA, h = e + 2, $fn = 32); cylinder(d = LED_P_ABA + 0.7, h = 1 + 1.6, $fn = 32); }
    // encoder: 3 + 2 pinos e 2 garras
    translate([0, 0, z0 - 1]) {
      for (y = [-2.5, 0, 2.5]) translate([-7.5, y, 0]) cylinder(d = 1.4, h = e + 2, $fn = 16);
      for (y = [-2.5, 2.5]) translate([7.0, y, 0]) cylinder(d = 1.4, h = e + 2, $fn = 16);
      for (y = [-5.6, 5.6]) translate([0, y, 0]) linear_extrude(e + 2) square([3.2, 1.8], center = true);
    }
    // rebaixos por baixo nas pernas do encoder (3 pinos, 2 pinos e 2 garras)
    translate([0, 0, z0 - 1]) { for (x = [-7.5, 7.0]) translate([x, 0, 0]) linear_extrude(1 + REB_PERNAS) rr(4.4, 9.6, 1); for (y = [-5.6, 5.6]) translate([0, y, 0]) linear_extrude(1 + REB_PERNAS) rr(6.4, 3.4, 1); }
    // buzzer: rasgos para pernas a 6,5 ou 7,6 mm
    em(BUZZER, z0 - 1) for (s = [-1, 1]) translate([s * 3.525, 0, 0]) linear_extrude(e + 2) square([2.0, 1.3], center = true);
    // insertos dos postes do ESP32
    for (s = [-1, 1]) translate([0, s * (ESP_PLACA[1] / 2 + 5.5), z0 - alt_poste - 1]) cylinder(d = D_INSERTO, h = P_INSERTO + 1, $fn = 32);
    // alivio para o plugue USB na hora de gravar
    translate([ESP_PLACA[0] / 2 - 1, -7, z0 - 1]) cube([22, 14, 1 + 1.5]);
    // rasgos para abracadeiras e passagem de fios
    for (p = [[-52, 0], [52, 0], [-22, 52], [22, 52], [-30, -47], [30, -47]]) em(p, z0 - 1) for (s = [-1, 1]) translate([0, s * 3.5, 0]) linear_extrude(e + 2) square([5, 2], center = true);
    // marcas em baixo relevo na face de baixo (onde se solda)
    translate([0, -53, z0 - ZERO]) linear_extrude(0.5) mirror([1, 0, 0]) text(str("GIRASSOM v", VERSAO), size = 5, halign = "center", valign = "center", font = FONTE);
    for (i = [0 : 3]) em(BOTOES[i] + [BOTOES[i][0] > 0 ? -18 : 18, 0], z0 - ZERO) linear_extrude(0.5) mirror([1, 0, 0]) text(str("B", i + 1), size = 5, halign = "center", valign = "center", font = FONTE);
    for (k = [0 : N_ANEL - 1]) translate([40 * cos(ANG_ANEL[k]), 40 * sin(ANG_ANEL[k]), z0 - ZERO]) linear_extrude(0.5) mirror([1, 0, 0]) text(str(k + 1), size = 4, halign = "center", valign = "center", font = FONTE);
  }
}

// ================================================================== SUPORTE DO ESP32 (versao com fios)
// Origem: Z=0 na face de cima do suporte (a que encosta no plastico dos pinos). Imprimir deitado.
module suporte_esp32() {
  larg = ESP_PLACA[1] + 11 + 8.5;
  translate([0, 0, -2.4]) difference() {
    linear_extrude(2.4) rr(44, larg, 4);
    for (s = [-1, 1]) translate([0, s * (ESP_PLACA[1] / 2 + 5.5), -1]) cylinder(d = D_PARAF, h = 5, $fn = 24);
    // rasgos finos por onde passam as duas fileiras de pinos; o plastico preto dos pinos apoia nas bordas
    for (s = [-1, 1]) translate([0, s * ESP_FILEIRA / 2, -1]) linear_extrude(5) rr(37.4, 1.6, 0.5);
    // janela central (economia de material e passagem de ar)
    translate([0, 0, -1]) linear_extrude(5) rr(30, ESP_FILEIRA - 12, 2);
  }
}
function z_suporte_esp() = zp - ESP_CHASSI - (ESP_COMP + ESP_FOLGA_FIOS + ESP_PLACA[2] + ESP_ESPAC);

// ================================================================== BASE
BAT_X0 = BAT_C[0] - BAT[0] / 2;  BAT_X1 = BAT_C[0] + BAT[0] / 2;
BAT_Y0 = BAT_C[1] - BAT[1] / 2;  BAT_Y1 = BAT_C[1] + BAT[1] / 2;
BMS_X0 = BAT_X0 - 2.4 - BMS_L;
BMS_Y0 = BAT_Y1 - BMS_Y;                      // o bolso do BMS e mais comprido que a bateria
Z_BAT  = PAREDE + BAT[2];                    // topo das paredes do compartimento
BAT_TORRES = [[BAT_X1 + 5.5, BAT_Y0 + 6], [BAT_X1 + 5.5, BAT_Y1 - 6], [BMS_X0 - 5.5, BMS_Y0 + 6], [BMS_X0 - 5.5, BAT_Y1 - 6]];
STEP_TORRES = [[STEP_C[0], STEP_C[1] + STEP[1] / 2 + 5.5], [STEP_C[0], STEP_C[1] - STEP[1] / 2 - 5.5]];
Z_STEP = PAREDE + STEP[2] + 0.5;
CARREG_X1 = C / 2 - PAREDE;                  // a borda da placa do carregador encosta na parede
CARREG_X0 = CARREG_X1 - CARREG[0];
Z_CARREG = PAREDE + CARREG_PE;               // face de baixo da placa do carregador
Z_USB = Z_CARREG + CARREG[2] + USB_EIXO;     // centro do conector
USB_TORRES = [[CARREG_X1 - 13, CARREG_Y + CARREG[1] / 2 + 6], [CARREG_X1 - 13, CARREG_Y - CARREG[1] / 2 - 6]];   // perto do USB, independente do comprimento
Z_USB_TORRE = Z_CARREG + CARREG[2] + 4;
GUIAS_FIO = [[-20, -30], [10, -30], [60, -8], [-80, -5]];

module base() {
  difference() {
    union() {
      difference() {
        intersection() { corpo_externo(); translate([-C, -L, 0]) cube([2 * C, 2 * L, Z_DIV]); }
        corpo_interno();
      }
      translate([0, 0, Z_DIV - ZERO]) linear_extrude(LINGUETA) anel_lingueta();
      for (c = COLUNAS) coluna(c, 11, 0, Z_DIV);
      intersection() {
        corpo_externo();
        union() {
          // --- compartimento da bateria + bolso do BMS ---
          difference() {
            union() {
              translate([BMS_X0 - 2.4, BAT_Y0 - 2.4, 0]) cube([BAT_X1 - BMS_X0 + 4.8, BAT[1] + 4.8, Z_BAT]);
              translate([BMS_X0 - 2.4, BMS_Y0 - 2.4, 0]) cube([BMS_L + 4.8, BMS_Y + 4.8, Z_BAT]);
            }
            translate([BAT_X0, BAT_Y0, PAREDE]) cube([BAT[0], BAT[1], BAT[2] + 1]);
            translate([BMS_X0, BMS_Y0, PAREDE]) cube([BMS_L, BMS_Y, BAT[2] + 1]);
            // passagem de fios bateria -> BMS (na divisoria)
            translate([BAT_X0 - 3, BAT_C[1] - 5, Z_BAT - 9]) cube([4, 10, 10]);
            // saida de fios do bolso do BMS para a frente
            translate([BMS_X0 + BMS_L / 2 - 5, BMS_Y0 - 3, Z_BAT - 7]) cube([10, 4, 8]);
          }
          for (t = BAT_TORRES) em(t) cylinder(d = 8, h = Z_BAT);
          // --- bandeja do step-down ---
          em(STEP_C) difference() {
            linear_extrude(PAREDE + 6) rr(STEP[0] + 4.5, STEP[1] + 4.5, 2);
            translate([0, 0, PAREDE]) linear_extrude(10) rr(STEP[0] + 0.5, STEP[1] + 0.5, 0.5);
            for (s = [-1, 1]) translate([s * (STEP[0] / 2 + 1), 0, PAREDE + 2 + 5]) cube([6, 9, 10], center = true); // fios
          }
          for (t = STEP_TORRES) em(t) cylinder(d = 8, h = Z_STEP);
          // --- berco do carregador USB-C ---
          for (s = [-1, 1]) {
            // trilhos onde a placa apoia
            translate([CARREG_X0, CARREG_Y + s * (CARREG[1] / 2 - 1) - 1, 0]) cube([CARREG[0] + 1, 2, Z_CARREG]);
            // paredes laterais
            translate([CARREG_X0 - 2.3, CARREG_Y + s * (CARREG[1] / 2 + 0.3 + 1) - 1, 0]) cube([CARREG[0] + 3.3, 2, Z_CARREG + CARREG[2] + 2.5]);
          }
          // batente de tras (segura a forca de enfiar o cabo), com passagem de fios no meio
          difference() {
            translate([CARREG_X0 - 2.3, CARREG_Y - CARREG[1] / 2 - 1.3, 0]) cube([2, CARREG[1] + 2.6, Z_CARREG + CARREG[2] + 2.5]);
            translate([CARREG_X0 - 3, CARREG_Y - 4, Z_CARREG - 1]) cube([4, 8, 10]);
          }
          for (t = USB_TORRES) em(t) cylinder(d = 8, h = Z_USB_TORRE);
          // --- berco do porta-fusivel: 2 selas abertas por cima, com rasgo para abracadeira ---
          for (s = [-1, 1]) em(FUS_C + [s * FUS[0] * 0.3, 0]) difference() {
            translate([-3, -(FUS[1] / 2 + 2.5), 0]) cube([6, FUS[1] + 5, PAREDE + FUS[1] * 0.75]);
            translate([-4, 0, PAREDE + 1 + FUS[1] / 2]) rotate([0, 90, 0]) cylinder(d = FUS[1] + 0.6, h = 8, $fn = 40);
            translate([-1.5 / 2 - 0.0, -(FUS[1] / 2 + 4), PAREDE + 1.2]) cube([1.6, FUS[1] + 8, 3.2]);   // passagem da abracadeira
          }
          // --- bloco da chave liga/desliga ---
          em(CHAVE_GERAL_C) linear_extrude(7.6) rr(36, 30, 3);
          // --- guias de fio ---
          for (g = GUIAS_FIO) em(g) for (s = [-1, 1]) translate([s * 4.5, 0, 0]) cylinder(d = 4, h = PAREDE + 9, $fn = 24);
        }
      }
    }
    // parafusos que fecham a caixa: furo + rebaixo fundo por baixo
    for (c = COLUNAS) em(c) {
      translate([0, 0, -1]) cylinder(d = D_PARAF, h = Z_DIV + 5, $fn = 24);
      translate([0, 0, -1]) cylinder(d = D_CABECA, h = Z_CABECA + 1, $fn = 32);
    }
    // insertos das tampas internas
    for (t = BAT_TORRES) em(t, Z_BAT - P_INSERTO) cylinder(d = D_INSERTO, h = P_INSERTO + 1, $fn = 32);
    for (t = STEP_TORRES) em(t, Z_STEP - P_INSERTO) cylinder(d = D_INSERTO, h = P_INSERTO + 1, $fn = 32);
    for (t = USB_TORRES) em(t, Z_USB_TORRE - P_INSERTO) cylinder(d = D_INSERTO, h = P_INSERTO + 1, $fn = 32);
    // abertura USB-C: rasgo so do tamanho do conector + rebaixo por fora para o corpo do plugue
    translate([C / 2 - PAREDE - 1, CARREG_Y, Z_USB]) rotate([90, 0, 90]) linear_extrude(PAREDE + 2) rr(9.6, 3.9, 1.6);
    translate([C / 2 - 2, CARREG_Y, Z_USB]) rotate([90, 0, 90]) linear_extrude(3) rr(13.5, 8, 3);
    // chave liga/desliga: bolsao por fora (a tecla fica escondida) + furo de encaixe em painel de 1,6 mm
    // (paredes do bolsao a 45 graus: imprime sem suporte e o teto fica firme para o encaixe da chave)
    em(CHAVE_GERAL_C) hull() { translate([0, 0, -1]) linear_extrude(1 + ZERO) rr(30 + 2, 24 + 2, 3); translate([0, 0, 4.2]) linear_extrude(1.8) rr(22, 16, 1); }
    em(CHAVE_GERAL_C, 5) linear_extrude(5) square(CHAVE_GERAL, center = true);
    // textos no fundo
    translate([0, 8, -ZERO]) linear_extrude(0.6) mirror([1, 0, 0]) text(str("GIRASSOM v", VERSAO), size = 9, halign = "center", valign = "center", font = FONTE);
    translate([0, -8, -ZERO]) linear_extrude(0.6) mirror([1, 0, 0]) text("PETG  -  uso com supervisao", size = 5, halign = "center", valign = "center", font = FONTE);
    em(CHAVE_GERAL_C + [0, 19], -ZERO) linear_extrude(0.6) mirror([1, 0, 0]) text("LIGA", size = 5, halign = "center", valign = "center", font = FONTE);
  }
}

// ================================================================== TAMPAS INTERNAS
// Tampa do compartimento da bateria e do BMS. Origem: Z=0 na face de baixo. Imprimir deitada.
module tampa_bateria() {
  difference() {
    linear_extrude(2.4) union() {
      hull() for (t = BAT_TORRES) em(t) circle(d = 11);
      translate([BMS_X0 - 2.4, BAT_Y0 - 2.4]) square([BAT_X1 - BMS_X0 + 4.8, BAT[1] + 4.8]);   // cobre as paredes inteiras
      translate([BMS_X0 - 2.4, BMS_Y0 - 2.4]) square([BMS_L + 4.8, BMS_Y + 4.8]);
    }
    for (t = BAT_TORRES) em(t, -1) cylinder(d = D_PARAF, h = 5, $fn = 24);
    // recorte em volta das colunas de fechamento da caixa (folga 0,5)
    for (c = COLUNAS) hull() { em(c, -1) cylinder(d = 12, h = 5); translate([c[0] + 8 * c[2], c[1] + 8 * c[3], -1]) cylinder(d = 12, h = 5); }
    translate([BAT_C[0], BAT_C[1], 1.9]) linear_extrude(1) text("BATERIA  -  NAO ABRIR", size = 6, halign = "center", valign = "center", font = FONTE);
  }
  // rebordo que entra no compartimento e nao deixa a tampa escorregar
  translate([0, 0, -1.6]) linear_extrude(1.6 + ZERO) difference() {
    translate([BAT_X0 + 0.4, BAT_Y0 + 0.4]) square([BAT[0] - 0.8, BAT[1] - 0.8]);
    translate([BAT_X0 + 2, BAT_Y0 + 2]) square([BAT[0] - 4, BAT[1] - 4]);
    translate([BAT_X0 - 1, BAT_C[1] - 7]) square([6, 14]);
  }
}
// Trava do step-down. Origem: Z=0 na face de baixo. Imprimir deitada.
module trava_stepdown() {
  difference() {
    linear_extrude(2.4) hull() for (t = STEP_TORRES) em(t) circle(d = 12);
    for (t = STEP_TORRES) em(t, -1) cylinder(d = D_PARAF, h = 5, $fn = 24);
    em(STEP_C, -1) linear_extrude(5) rr(5, STEP[1] - 4, 2);   // janela: da para ver/ajustar
  }
}
// Trava do carregador USB-C. Origem: Z=0 na face de baixo (apoia nas torres). Imprimir de cabeca para baixo.
module trava_usb() {
  difference() {
    linear_extrude(2.4) hull() for (t = USB_TORRES) em(t) circle(d = 11);
    for (t = USB_TORRES) em(t, -1) cylinder(d = D_PARAF, h = 5, $fn = 24);
  }
  // dois dedos que apertam as bordas da placa
  for (s = [-1, 1]) translate([USB_TORRES[0][0] - 3, CARREG_Y + s * (CARREG[1] / 2 - 1.2) - 0.8, -(4 - 0.2)]) cube([6, 1.6, 4 - 0.2 + ZERO]);
}

// ================================================================== COMPONENTES (volumes para conferencia)
module c_chave(desce = 0) { // origem: centro, Z=0 na placa
  translate([0, 0, CHAVE_CORPO / 2]) cube([CHAVE_LADO, CHAVE_LADO, CHAVE_CORPO], center = true);
  cylinder(d = CHAVE_PINO_D, h = CHAVE_ALT - desce, $fn = 32);
}
module c_led(d, aba, alt, pe = 0) { // origem: Z=0 onde a aba apoia
  translate([0, 0, pe]) { cylinder(d = aba, h = LED_ABA_H, $fn = 32); cylinder(d = d, h = alt - d / 2, $fn = 32); translate([0, 0, alt - d / 2]) sphere(d = d, $fn = 32); }
}
module c_encoder(desce = 0) {
  translate([0, 0, ENC_CORPO[2] / 2]) cube(ENC_CORPO, center = true);
  cylinder(d = ENC_BUCHA_D, h = ENC_BUCHA_H, $fn = 32);
  cylinder(d = ENC_EIXO_D, h = ENC_EIXO_H - ENC_PONTA - desce, $fn = 32);
  // ponta em D (7 mm), lado chato para +Y
  translate([0, 0, ENC_EIXO_H - ENC_PONTA - desce]) linear_extrude(ENC_PONTA) intersection() { circle(d = ENC_EIXO_D, $fn = 32); translate([-5, -ENC_EIXO_D / 2]) square([10, ENC_CHATO]); }
}
module c_buzzer() { cylinder(d = BUZ_D, h = BUZ_H, $fn = 48); }
module c_resistor() { rotate([0, 90, 0]) cylinder(d = 2.5, h = 6.5, center = true, $fn = 16); }
module c_devkit() { // origem: centro, Z=0 na face da placa do DevKit que tem os pinos; componentes para -Z
  translate([0, 0, -ESP_PLACA[2] / 2]) cube(ESP_PLACA, center = true);
  translate([0, 0, -ESP_PLACA[2] - ESP_COMP / 2]) cube([ESP_PLACA[0] - 1, ESP_PLACA[1] - 8, ESP_COMP], center = true);
  for (s = [-1, 1]) translate([0, s * ESP_FILEIRA / 2, 0]) {
    translate([0, 0, ESP_ESPAC / 2]) cube([38.1, 2.54, ESP_ESPAC], center = true);
    translate([0, 0, (ESP_ESPAC + ESP_PINO) / 2]) cube([36.2, 0.64, ESP_ESPAC + ESP_PINO], center = true);
  }
}
module comp_tampa(pcb = true) {
  ap = aperto;
  zc = pcb ? zp : zp;   // a face de cima do chassi fica na mesma altura da PCB
  for (b = BOTOES) {
    em(b, zc) c_chave(ap * CHAVE_CURSO);
    for (l = LEDS_BOTAO) {
      if (pcb) em(b + l, zc) c_led(LED_G_D, LED_G_ABA, LED_G_ALT, LED_G_PE);
      else em(b + l, zp - ESP_CHASSI + 1.4 - LED_ABA_H) c_led(LED_G_D, LED_G_ABA, LED_G_ALT);
    }
    if (pcb) for (sx = [-1, 1]) em(b + [sx * 10.16, 0], zc + 1.25) rotate(90) c_resistor();
  }
  for (a = ANG_ANEL) rotate(a) translate([R_ANEL, 0, 0]) {
    if (pcb) translate([0, 0, zc]) c_led(LED_P_D, LED_P_ABA, LED_P_ALT);
    else translate([0, 0, zp - ESP_CHASSI + 1.6 - LED_ABA_H]) c_led(LED_P_D, LED_P_ABA, LED_P_ALT);
  }
  translate([0, 0, zc]) c_encoder(ap * ENC_CURSO);
  em(BUZZER, zc) c_buzzer();
  if (pcb) {
    // DevKit por baixo da PCB, em barras femea
    translate([0, 0, zp - ESP_PCB - ESP_SOQUETE - ESP_ESPAC]) c_devkit();
    for (s = [-1, 1]) translate([0, s * ESP_FILEIRA / 2, zp - ESP_PCB - ESP_SOQUETE / 2]) cube([38.1, 2.54, ESP_SOQUETE], center = true);
    // conector JST por baixo
    translate([0, -53, zp - ESP_PCB - 5]) cube([10, 6, 10], center = true);
  } else {
    // DevKit pendurado no chassi, componentes para cima, pinos para baixo
    translate([0, 0, zp - ESP_CHASSI - ESP_COMP - ESP_FOLGA_FIOS - ESP_PLACA[2]]) mirror([0, 0, 1]) c_devkit();
  }
}
module comp_base() {
  // pack de bateria (com espuma em volta)
  translate([BAT_C[0], BAT_C[1], PAREDE + 10]) cube([70, 38, 20], center = true);
  // BMS
  translate([BMS_X0 + BMS_L / 2, BMS_Y0 + BMS_Y / 2, PAREDE + 2.5]) cube([20.1, 48.4, 4], center = true);
  // porta-fusivel deitado no berco
  em(FUS_C, PAREDE + 1 + FUS[1] / 2) rotate([0, 90, 0]) cylinder(d = FUS[1], h = FUS[0], center = true, $fn = 32);
  // step-down
  translate([STEP_C[0], STEP_C[1], PAREDE + STEP[2] / 2]) cube(STEP, center = true);
  // carregador + conector USB-C
  translate([CARREG_X0 + 0.15, CARREG_Y - CARREG[1] / 2, Z_CARREG]) cube([CARREG[0] - 0.3, CARREG[1], CARREG[2]]);
  translate([CARREG_X1 - 7.5, CARREG_Y - 4.47, Z_USB - 1.6]) cube([7.3, 8.94, 3.2]);
  // chave liga/desliga KCD1
  em(CHAVE_GERAL_C, 6) translate([0, 0, 6.5]) cube([CHAVE_GERAL[0] - 0.4, CHAVE_GERAL[1] - 0.4, 13], center = true);
  em(CHAVE_GERAL_C, 6 + 13) for (s = [-1, 1]) translate([s * 5, 0, 3.5]) cube([0.8, 4.8, 7], center = true);
  em(CHAVE_GERAL_C, 3.6) translate([0, 0, 1.2]) cube([21, 15, 2.4], center = true);
}

// ================================================================== MONTAGENS
module pecas_tampa(pcb) {
  dz = aperto;
  color("#F4A7B9") tampa();
  for (i = [0 : 3]) em(BOTOES[i], zt - explode * 0.6 - dz * (CHAVE_CURSO + 0.2)) { color(["#FF6B6B", "#FFD93D", "#6BCB77", "#4D96FF"][i]) botao(i); color("#FFFFFF") miolo(); color("#FFFFFF", 0.7) translate([0, 0, z_disco()]) linear_extrude(DISCO_ESP) disco(); }
  color("#FFD23F") translate([0, 0, zt - dz * ENC_CURSO]) giratorio();
  color("#FFFFFF", 0.6) translate([0, 0, zt - ACR_ESP - explode * 0.3]) linear_extrude(ACR_ESP) acrilico();
  color("#3A3A3A") translate([0, 0, zp - explode * 0.6]) anel_luz();
  translate([0, 0, -explode]) {
    if (pcb) color("#1E7F3C") placa(); else color("#8EC6E6") chassi();
    if (!pcb) color("#555555") translate([0, 0, z_suporte_esp()]) suporte_esp32();
    color("#C0392B", 0.9) comp_tampa(pcb);
  }
}
module pecas_base() {
  color("#7FB7E6") base();
  color("#555555") translate([0, 0, Z_BAT]) tampa_bateria();
  color("#555555") translate([0, 0, Z_STEP]) trava_stepdown();
  color("#555555") translate([0, 0, Z_USB_TORRE]) trava_usb();
  color("#2E86C1", 0.9) comp_base();
}
module montagem(pcb) { translate([0, 0, explode * 2]) pecas_tampa(pcb); pecas_base(); }
corte_y = 42;
module corte(pcb, y = corte_y) { difference() { montagem(pcb); translate([-200, y - 400, -10]) cube([400, 400, 200]); } }

// ---- pecas de teste: um botao completo em miniatura ----
module teste_tampa() { // pedaco da tampa com uma guia, uma torre e um furo de inserto
  b = BOTOES[1];
  rotate([180, 0, 0]) translate([-b[0], -b[1], -H]) intersection() {
    tampa();
    em(b, zp - 2) linear_extrude(H) rr(62, 62, 6);
  }
}
module teste_chassi() { // pedaco do chassi com chave, LED grande, LED pequeno e encoder
  b = BOTOES[1];
  translate([-b[0], -b[1], -(zp - ESP_CHASSI)]) intersection() { chassi(); em(b, 0) linear_extrude(H) rr(62, 62, 6); }
  translate([0, -45, 0]) difference() {
    linear_extrude(ESP_CHASSI) rr(40, 24, 3);
    translate([-10, 0, -1]) { for (y = [-2.5, 0, 2.5]) translate([-7.5, y, 0]) cylinder(d = 1.4, h = 6, $fn = 16); for (y = [-2.5, 2.5]) translate([7.0, y, 0]) cylinder(d = 1.4, h = 6, $fn = 16);
      for (y = [-5.6, 5.6]) translate([0, y, 0]) linear_extrude(6) square([3.2, 1.8], center = true);
      for (x = [-7.5, 7.0]) translate([x, 0, 0]) linear_extrude(1 + REB_PERNAS) rr(4.4, 9.6, 1); for (y = [-5.6, 5.6]) translate([0, y, 0]) linear_extrude(1 + REB_PERNAS) rr(6.4, 3.4, 1); }
    translate([12, 0, -1]) { cylinder(d = LED_P_D + LED_FOLGA, h = 6, $fn = 32); cylinder(d = LED_P_ABA + 0.7, h = 1 + 1.6, $fn = 32); }
  }
}

if (parte == "base") base();
else if (parte == "tampa") rotate([180, 0, 0]) translate([0, 0, -H]) tampa();
else if (parte == "botao") rotate([180, 0, 0]) translate([0, 0, -(PAREDE + BOTAO_SOBE)]) botao();
else if (parte == "miolo") translate([0, 0, SAIA_FIM]) miolo();
else if (parte == "disco") disco();
else if (parte == "botao_impresso") rotate([180, 0, 0]) translate([0, 0, -(PAREDE + BOTAO_SOBE)]) botao_impresso(simbolo);
else if (parte == "giratorio") translate([0, 0, GIRA_FOLGA + 2.0]) giratorio();
else if (parte == "anel_luz") anel_luz();
else if (parte == "acrilico") acrilico();
else if (parte == "tampa_bateria") rotate([180, 0, 0]) translate([-BAT_C[0], -BAT_C[1], -2.4]) tampa_bateria();
else if (parte == "trava_stepdown") translate(-[STEP_C[0], STEP_C[1], 0]) trava_stepdown();
else if (parte == "trava_usb") rotate([180, 0, 0]) translate([-USB_TORRES[0][0], -CARREG_Y, -2.4]) trava_usb();
else if (parte == "chassi") rotate([180, 0, 0]) translate([0, 0, -zp]) chassi();
else if (parte == "suporte_esp32") translate([0, 0, 2.4]) suporte_esp32();
else if (parte == "teste_tampa") teste_tampa();
else if (parte == "teste_chassi") rotate([180, 0, 0]) translate([0, 0, -ESP_CHASSI]) teste_chassi();
else if (parte == "placa") placa();
else if (parte == "comp_tampa_pcb") comp_tampa(true);
else if (parte == "comp_tampa_fios") comp_tampa(false);
else if (parte == "comp_base") comp_base();
else if (parte == "montagem_fios") montagem(false);
else if (parte == "corte_pcb") corte(true);
else if (parte == "corte_fios") corte(false);
else if (parte == "nada") { }
else montagem(true);

// ---- posicionadores usados pela conferencia e pelo manual (pecas ja na posicao de montagem) ----
module na_posicao(nome) {
  if (nome == "base") base();
  else if (nome == "tampa") tampa();
  else if (nome == "botao0" || nome == "botao1" || nome == "botao2" || nome == "botao3") { i = nome == "botao0" ? 0 : nome == "botao1" ? 1 : nome == "botao2" ? 2 : 3; em(BOTOES[i], zt - aperto * (CHAVE_CURSO + 0.2)) botao(i); }
  else if (nome == "miolo0" || nome == "miolo1" || nome == "miolo2" || nome == "miolo3") { i = nome == "miolo0" ? 0 : nome == "miolo1" ? 1 : nome == "miolo2" ? 2 : 3; em(BOTOES[i], zt - aperto * (CHAVE_CURSO + 0.2)) miolo(); }
  else if (nome == "disco0" || nome == "disco1" || nome == "disco2" || nome == "disco3") { i = nome == "disco0" ? 0 : nome == "disco1" ? 1 : nome == "disco2" ? 2 : 3; em(BOTOES[i], zt - aperto * (CHAVE_CURSO + 0.2) + z_disco()) linear_extrude(DISCO_ESP) disco(); }
  else if (nome == "giratorio") translate([0, 0, zt - aperto * ENC_CURSO]) giratorio();
  else if (nome == "acrilico") translate([0, 0, zt - ACR_ESP]) linear_extrude(ACR_ESP) acrilico();
  else if (nome == "anel_luz") translate([0, 0, zp]) anel_luz();
  else if (nome == "placa") placa();
  else if (nome == "chassi") chassi();
  else if (nome == "suporte_esp32") translate([0, 0, z_suporte_esp()]) suporte_esp32();
  else if (nome == "tampa_bateria") translate([0, 0, Z_BAT]) tampa_bateria();
  else if (nome == "trava_stepdown") translate([0, 0, Z_STEP]) trava_stepdown();
  else if (nome == "trava_usb") translate([0, 0, Z_USB_TORRE]) trava_usb();
  else if (nome == "comp_tampa_pcb") comp_tampa(true);
  else if (nome == "comp_tampa_fios") comp_tampa(false);
  else if (nome == "comp_base") comp_base();
}
posicionada = "";
if (posicionada != "") na_posicao(posicionada);
