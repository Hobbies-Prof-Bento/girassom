// Cenas dos manuais v0.4.0 (HTML). Peca nova do passo em LARANJA, o que ja esta montado em tons claros.
// Uso: openscad -D 'cena="l_botoes"' --camera=... --projection=o -o x.png manual2.scad
include <girassom.scad>
parte = "nada";
cena = "capa";

C_TAMPA = "#F3BCCB"; C_BASE = "#A9CDEC"; C_FEITO = "#D5D9E0"; C_NOVO = "#FF7A00"; C_ACO = "#39414F"; C_LATAO = "#D4A017";
C_PCB = "#2E8B4A"; C_CHASSI = "#A9DACF"; C_ESC = "#4A4F58"; C_APOIO = "#C8A46E"; C_SETA = "#E11D48";
AP = 22;   // altura dos apoios sob a tampa virada

module parafuso(l = 8) { color(C_ACO) { cylinder(d = 3, h = l, $fn = 16); translate([0, 0, l]) cylinder(d = 5.5, h = 3, $fn = 24); } }   // cabeca em +Z
module inserto() { color(C_LATAO) difference() { cylinder(d = 5, h = 5.7, $fn = 24); translate([0, 0, -1]) cylinder(d = 2.6, h = 8, $fn = 16); } }
module seta(h = 14) { color(C_SETA) { cylinder(d = 2.2, h = h, $fn = 12); translate([0, 0, -6]) cylinder(d1 = 0, d2 = 6.5, h = 6, $fn = 16); } }   // aponta para -Z
module mesa(c = 256) { color("#E4E7EC") translate([0, 0, -1.2]) linear_extrude(1) rr(c, c, 6); }
module tv() { translate([0, 0, AP]) rotate([180, 0, 0]) translate([0, 0, -H]) children(); }   // tampa virada sobre os apoios
module tv0() { rotate([180, 0, 0]) translate([0, 0, -H]) children(); }
module apoios() { color(C_APOIO) for (s = [-1, 1]) translate([s * 80, 0, AP / 2]) cube([104, 36, AP], center = true); }

module so_chaves() { for (b = BOTOES) em(b, zp) c_chave(); }
module so_leds_g(pcb) { for (b = BOTOES, l = LEDS_BOTAO) em(b + l, pcb ? zp : zp - ESP_CHASSI + 1.4 - LED_ABA_H) c_led(LED_G_D, LED_G_ABA, LED_G_ALT, pcb ? LED_G_PE : 0); }
module so_leds_p(pcb) { for (a = ANG_ANEL) rotate(a) translate([R_ANEL, 0, pcb ? zp : zp - ESP_CHASSI + 1.6 - LED_ABA_H]) c_led(LED_P_D, LED_P_ABA, LED_P_ALT); }
module so_devkit_fios() { translate([0, 0, zp - ESP_CHASSI - ESP_COMP - ESP_FOLGA_FIOS - ESP_PLACA[2]]) mirror([0, 0, 1]) c_devkit(); }
module so_devkit_pcb() { translate([0, 0, zp - ESP_PCB - ESP_SOQUETE - ESP_ESPAC]) c_devkit(); }
module so_soquetes() { for (s = [-1, 1]) translate([0, s * ESP_FILEIRA / 2, zp - ESP_PCB - ESP_SOQUETE / 2]) cube([38.1, 2.54, ESP_SOQUETE], center = true); }
module jst() { translate([0, -53, zp - ESP_PCB - 3.5]) cube([10, 6, 7], center = true); }

// placa (A) ou chassi (B) com todos os componentes; cn = cor da placa, cc = cor dos componentes
module conjunto_placa(pcb, cn, cc, esp = true) {
  color(cn) { if (pcb) placa(); else chassi(); }
  color(cc) { so_chaves(); so_leds_g(pcb); so_leds_p(pcb); translate([0, 0, zp]) c_encoder(); em(BUZZER, zp) c_buzzer(); }
  if (pcb) { color(C_ESC) { so_soquetes(); jst(); } if (esp) color("#1E3A8A") so_devkit_pcb(); }
  else { if (esp) { color("#1E3A8A") so_devkit_fios(); color(C_ESC) translate([0, 0, z_suporte_esp()]) suporte_esp32(); } }
}
CORES = ["#FF6B6B", "#FFD93D", "#6BCB77", "#4D96FF"];
module aros(c, dz = 0) { for (i = [0 : 3]) color(c == "cores" ? CORES[i] : c) em(BOTOES[i], zt + dz) botao(i); }
module discos(c, dz = 0) { for (i = [0 : 3]) color(c) em(BOTOES[i], zt + dz + z_disco()) linear_extrude(DISCO_ESP) disco(); }
module miolos(c, dz = 0) { for (i = [0 : 3]) color(c) em(BOTOES[i], zt + dz) miolo(); }
module botoes(c, dz = 0) { aros(c, dz); discos("#FFFFFF", dz); miolos("#F4F4EC", dz); }
module gira(c, dz = 0) { color(c) translate([0, 0, zt + dz]) giratorio(); }
module acr(c, dz = 0) { color(c) translate([0, 0, zt - ACR_ESP + dz]) linear_extrude(ACR_ESP) acrilico(); }
module anel(c, dz = 0) { color(c) translate([0, 0, zp + dz]) anel_luz(); }

// modulos da base
module m_step(c, dz = 0) { color(c) translate([STEP_C[0], STEP_C[1], PAREDE + STEP[2] / 2 + dz]) cube(STEP, center = true); }
module m_carreg(c, dz = 0) { color(c) translate([0, 0, dz]) { translate([CARREG_X0 + 0.15, CARREG_Y - CARREG[1] / 2, Z_CARREG]) cube([CARREG[0] - 0.3, CARREG[1], CARREG[2]]);
    translate([CARREG_X1 - 7.5, CARREG_Y - 4.47, Z_USB - 1.6]) cube([7.3, 8.94, 3.2]); } }
module m_bat(c, dz = 0) { color(c) translate([BAT_C[0], BAT_C[1], PAREDE + 10 + dz]) { for (s = [-1, 1]) translate([0, s * 9.5, 0]) rotate([0, 90, 0]) cylinder(d = 18.4, h = 66, center = true); } }
module m_bms(c, dz = 0) { color(c) translate([BMS_X0 + BMS_L / 2, BMS_Y0 + BMS_Y / 2, PAREDE + 2.5 + dz]) cube([20.1, 48.4, 4], center = true); }
module m_fus(c, dz = 0) { color(c) em(FUS_C, PAREDE + 1 + FUS[1] / 2 + dz) rotate([0, 90, 0]) cylinder(d = FUS[1], h = FUS[0], center = true, $fn = 32); }
module m_chave(c, dz = 0) { color(c) em(CHAVE_GERAL_C, dz) { translate([0, 0, 6 + 6.5]) cube([19, 12.6, 13], center = true); translate([0, 0, 3.6 + 1.2]) cube([21, 15, 2.4], center = true);
    translate([0, 0, 2.2]) rotate([0, 12, 0]) cube([14, 10, 3], center = true); for (s = [-1, 1]) translate([s * 5, 0, 6 + 13 + 3.5]) cube([0.8, 4.8, 7], center = true); } }
module base_modulos(c) { m_step(c); color(C_ESC) translate([0, 0, Z_STEP]) trava_stepdown(); m_carreg(c); color(C_ESC) translate([0, 0, Z_USB_TORRE]) trava_usb(); m_chave(c); }

// ---------------------------------------------------------------- pecas sozinhas (galeria)
if (cena == "p_tampa") color(C_TAMPA) tv0() tampa();
if (cena == "p_base") color(C_BASE) base();
if (cena == "p_botao") color(CORES[0]) rotate([180, 0, 0]) translate([0, 0, -(PAREDE + BOTAO_SOBE)]) botao(1);
if (cena == "p_miolo") color("#F4F4EC") miolo();
if (cena == "p_disco") color("#FFFFFF") linear_extrude(DISCO_ESP) disco();
if (cena == "p_botao_montado") { color(CORES[3]) botao(1); color("#F4F4EC") miolo(); color("#FFFFFF") translate([0, 0, z_disco()]) linear_extrude(DISCO_ESP) disco(); }
if (cena == "p_giratorio") color("#FFD23F") giratorio();
if (cena == "p_anel") color(C_ESC) anel_luz();
if (cena == "p_acrilico") color("#FFFFFF") linear_extrude(ACR_ESP) acrilico();
if (cena == "p_tampa_bat") color(C_ESC) translate([-BAT_C[0], -BAT_C[1], 0]) tampa_bateria();
if (cena == "p_trava_step") color(C_ESC) translate(-[STEP_C[0], STEP_C[1], 0]) trava_stepdown();
if (cena == "p_trava_usb") color(C_ESC) rotate([180, 0, 0]) translate([-USB_TORRES[0][0], -CARREG_Y, -2.4]) trava_usb();
if (cena == "p_chassi") color(C_CHASSI) rotate([180, 0, 0]) translate([0, 0, -zp]) chassi();
if (cena == "p_suporte") color(C_ESC) suporte_esp32();

// ---------------------------------------------------------------- mapas (vista de cima)
module faixa(z0, z1) { intersection() { children(); translate([-150, -150, z0]) cube([300, 300, z1 - z0]); } }
module base_faixas() { color("#E6F0FA") faixa(-1, 3.3) base(); color("#9DC3E6") faixa(3.3, 13) base(); color("#5E8FC2") faixa(13, 26) base(); color("#2F5F97") faixa(26, 40) base(); }
module tampa_faixas() { tv0() { color("#FBE3EA") faixa(zt - 0.3, H + 1) tampa(); color("#EFA9BD") faixa(zt - 9.5, zt - 0.3) tampa(); color("#D76F8F") faixa(zp - 0.5, zt - 9.5) tampa(); color("#A8436A") faixa(0, zp - 0.5) tampa(); } }
if (cena == "mapa_base") base_faixas();
if (cena == "mapa_tampa") tampa_faixas();
if (cena == "mapa_base_cheia") { base_faixas(); m_step("#F6B26B"); m_carreg("#E06666"); m_chave("#444444"); m_bat("#6D9EEB"); m_bms("#34A853"); m_fus("#F59E0B"); }

// ---------------------------------------------------------------- placa de teste
b1 = BOTOES[1];
module tt() { color(C_TAMPA) teste_tampa(); }
module tbot(dz = 0, c = C_NOVO, c2 = "", c3 = "") { translate([0, 0, PAREDE]) rotate([180, 0, 0]) { color(c) translate([0, 0, -dz]) botao(1);
    color(c2 == "" ? "#FFFFFF" : c2) translate([0, 0, z_disco() - dz * 1.9]) linear_extrude(DISCO_ESP) disco(); color(c3 == "" ? "#F4F4EC" : c3) translate([0, 0, -dz * 2.9]) miolo(); } }
module tchave(dz = 0, c = C_NOVO) { color(c) translate([0, 0, H - zp + dz]) rotate([180, 0, 0]) c_chave(); }
module tchassi(dz = 0, c = C_CHASSI) { color(c) translate([0, 0, dz]) rotate([180, 0, 0]) translate([-b1[0], -b1[1], -H]) intersection() { chassi(); em(b1, 0) linear_extrude(H) rr(62, 62, 6); } }
if (cena == "t_pecas") { mesa(); translate([-75, 30, 0]) tt(); color(C_CHASSI) translate([0, 40, 0]) rotate([180, 0, 0]) translate([0, 0, -ESP_CHASSI]) teste_chassi();
  color(CORES[0]) translate([70, 45, 0]) rotate([180, 0, 0]) translate([0, 0, -(PAREDE + BOTAO_SOBE)]) botao(1); color("#F4F4EC") translate([70, -15, SAIA_FIM]) miolo(); }
if (cena == "t_botao") { tt(); tbot(26, C_NOVO, "#FFFFFF", "#FFB066"); }
if (cena == "t_botao_dentro") { tt(); tbot(0, CORES[0]); }
if (cena == "t_chave") { color(C_CHASSI) teste_chassi(); color(C_NOVO) translate([0, 0, ESP_CHASSI + 16]) c_chave(); translate([0, 0, ESP_CHASSI + 12]) seta(8); }
if (cena == "t_led") { rotate([0, 180, 0]) { color(C_CHASSI) teste_chassi(); color("#E11D48") { for (l = LEDS_BOTAO) translate([l[0], l[1], 0.4 - 20]) c_led(LED_G_D, LED_G_ABA, LED_G_ALT); translate([12, -45, 0.6 - 20]) c_led(LED_P_D, LED_P_ABA, LED_P_ALT); } } }
if (cena == "t_clique") { tt(); tbot(0, CORES[0]); tchave(16); tchassi(34); for (t = [TORRES[2], TORRES[3]]) translate([t[0] - b1[0], -(t[1] - b1[1]), H - zp + 3 + 34 + 12]) parafuso(8); }

// ---------------------------------------------------------------- base
if (cena == "b_chave") { rotate([180, 0, 0]) { color(C_BASE) base(); m_chave(C_NOVO, -26); em(CHAVE_GERAL_C, -8) rotate([180, 0, 0]) seta(10); } }
if (cena == "b_step") { color(C_BASE) base(); m_chave(C_FEITO); m_step(C_NOVO, 22); color(C_NOVO) translate([0, 0, Z_STEP + 40]) trava_stepdown(); for (t = STEP_TORRES) em(t, Z_STEP + 52) rotate([180, 0, 0]) translate([0, 0, -9]) parafuso(6); }
if (cena == "b_usb") { color(C_BASE) base(); m_chave(C_FEITO); m_step(C_FEITO); color(C_ESC) translate([0, 0, Z_STEP]) trava_stepdown();
  m_carreg(C_NOVO, 20); color(C_NOVO) translate([0, 0, Z_USB_TORRE + 36]) trava_usb(); for (t = USB_TORRES) em(t, Z_USB_TORRE + 48) rotate([180, 0, 0]) translate([0, 0, -9]) parafuso(6); }
if (cena == "b_bat") { color(C_BASE) base(); base_modulos(C_FEITO); m_bat(C_NOVO, 34); m_bms("#34A853", 30); m_fus("#F59E0B", 26); }
if (cena == "b_tampa_bat") { color(C_BASE) base(); base_modulos(C_FEITO); m_bat("#5B8DEF"); m_bms("#34A853"); m_fus("#F59E0B"); color(C_NOVO) translate([0, 0, Z_BAT + 30]) tampa_bateria(); for (t = BAT_TORRES) em(t, Z_BAT + 44) rotate([180, 0, 0]) translate([0, 0, -9]) parafuso(6); }
if (cena == "b_pronta") { color(C_BASE) base(); base_modulos(C_FEITO); color(C_ESC) translate([0, 0, Z_BAT]) tampa_bateria(); }

// ---------------------------------------------------------------- tampa
if (cena == "l_apoio") { apoios(); color(C_TAMPA) tv() tampa(); }
if (cena == "l_botoes") { apoios(); tv() { color(C_TAMPA) tampa(); aros(C_NOVO, -34); } }
if (cena == "l_discos") { apoios(); tv() { color(C_TAMPA) tampa(); aros(C_FEITO); discos(C_NOVO, -30); } }
if (cena == "l_miolos") { apoios(); tv() { color(C_TAMPA) tampa(); aros(C_FEITO); discos("#FFFFFF"); miolos(C_NOVO, -30); } }
if (cena == "l_gira") { apoios(); tv() { color(C_TAMPA) tampa(); botoes(C_FEITO); gira(C_NOVO, -30); } }
if (cena == "l_acr") { apoios(); tv() { color(C_TAMPA) tampa(); botoes(C_FEITO); gira(C_FEITO); acr(C_NOVO, -30); } }
if (cena == "l_anel") { apoios(); tv() { color(C_TAMPA) tampa(); botoes(C_FEITO); gira(C_FEITO); acr("#FFFFFF"); anel(C_NOVO, -34); } }
if (cena == "l_anel_ok") { apoios(); tv() { color(C_TAMPA) tampa(); botoes(C_FEITO); gira(C_FEITO); acr("#FFFFFF"); anel(C_ESC); } }
if (cena == "l_placa_A" || cena == "l_placa_B") { pcb = cena == "l_placa_A"; apoios();
  tv() { color(C_TAMPA) tampa(); botoes(C_FEITO); gira(C_FEITO); acr("#FFFFFF"); anel(C_ESC); translate([0, 0, -40]) conjunto_placa(pcb, pcb ? C_PCB : C_CHASSI, C_NOVO, !pcb); } }
if (cena == "l_paraf_A" || cena == "l_paraf_B") { pcb = cena == "l_paraf_A"; apoios();
  tv() { color(C_TAMPA) tampa(); botoes(C_FEITO); gira(C_FEITO); conjunto_placa(pcb, pcb ? C_PCB : C_CHASSI, C_FEITO, !pcb); for (t = TORRES) em(t, zp - (pcb ? ESP_PCB : ESP_CHASSI) - 30) parafuso(8); } }
if (cena == "l_esp_A") { apoios(); tv() { color(C_TAMPA) tampa(); botoes(C_FEITO); gira(C_FEITO); conjunto_placa(true, C_PCB, C_FEITO, false); translate([0, 0, -26]) color(C_NOVO) so_devkit_pcb(); } }
if (cena == "l_pronta_A" || cena == "l_pronta_B") { pcb = cena == "l_pronta_A"; apoios(); tv() { color(C_TAMPA) tampa(); botoes(C_FEITO); gira(C_FEITO); conjunto_placa(pcb, pcb ? C_PCB : C_CHASSI, C_FEITO, true); } }

// ---------------------------------------------------------------- fechar
if (cena == "f_fechar_A" || cena == "f_fechar_B") { pcb = cena == "f_fechar_A";
  color(C_BASE) base(); base_modulos(C_FEITO); color(C_ESC) translate([0, 0, Z_BAT]) tampa_bateria();
  translate([0, 0, 52]) { color(C_TAMPA) tampa(); botoes("cores"); gira("#FFD23F"); conjunto_placa(pcb, pcb ? C_PCB : C_CHASSI, C_FEITO, true); } }
if (cena == "f_paraf") { rotate([180, 0, 0]) { color(C_BASE) base(); color(C_TAMPA) intersection() { corpo_externo(); translate([-150, -150, Z_DIV + 0.4]) cube([300, 300, 100]); } for (c = COLUNAS) em(c, -34) parafuso(16); } }
if (cena == "capa") { color(C_BASE) base(); color(C_TAMPA) tampa(); botoes("cores"); gira("#FFD23F"); acr("#FFF7D6"); }

// ---------------------------------------------------------------- versao B: chassi
module chassi_cima() { color(C_CHASSI) chassi(); }                                       // face lisa para cima
module chassi_baixo() { rotate([0, 180, 0]) translate([0, 0, -zp]) children(); }           // virado como uma pagina (X espelha): face de solda para cima
if (cena == "c_cima") { chassi_cima(); color(C_NOVO) { translate([0, 0, 18]) so_chaves(); translate([0, 0, zp + 18]) c_encoder(); em(BUZZER, zp + 18) c_buzzer(); } }
if (cena == "c_leds") { chassi_baixo() { chassi_cima(); color("#C0392B") so_chaves(); color(C_ESC) { translate([0, 0, zp]) c_encoder(); em(BUZZER, zp) c_buzzer(); } color(C_NOVO) translate([0, 0, -18]) { so_leds_g(false); so_leds_p(false); } } }
if (cena == "c_insertos") { chassi_baixo() { chassi_cima(); color("#D4A017") for (s = [-1, 1]) translate([0, s * (ESP_PLACA[1] / 2 + 5.5), zp - ESP_CHASSI - (ESP_COMP + ESP_FOLGA_FIOS + ESP_PLACA[2] + ESP_ESPAC) - 3 - 5.7]) difference() { cylinder(d = 4.6, h = 5.7, $fn = 32); translate([0, 0, -1]) cylinder(d = 3, h = 8, $fn = 24); } } }
if (cena == "c_esp") { chassi_baixo() { chassi_cima(); color("#E11D48") { so_leds_g(false); so_leds_p(false); } color(C_NOVO) translate([0, 0, -14]) so_devkit_fios(); color(C_ESC) translate([0, 0, z_suporte_esp() - 28]) suporte_esp32();
    for (s = [-1, 1]) translate([0, s * (ESP_PLACA[1] / 2 + 5.5), z_suporte_esp() - 28 - 14]) parafuso(8); } }
if (cena == "c_baixo") { chassi_baixo() { chassi_cima(); color("#E11D48") { so_leds_g(false); so_leds_p(false); } color("#1E3A8A") so_devkit_fios(); color(C_ESC) translate([0, 0, z_suporte_esp()]) suporte_esp32(); } }
