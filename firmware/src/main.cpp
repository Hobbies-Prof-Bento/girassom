// =====================================================================
// GIRASSOM - firmware v0.4.0  (ESP32 DevKit 30 pinos, Arduino-ESP32 2.x ou 3.x)
//
// 4 botoes luminosos + botao giratorio (encoder) + anel de 8 luzes + buzzer.
// 8 jogos ("fases") que acompanham a idade da crianca:
//   1 Toca e Brilha  (10 meses+)  tudo responde com luz e som, sem regra
//   2 Cade a Luz?    (18 meses+)  apertar o botao que esta aceso
//   3 Pianinho       (2 anos+)    a luz mostra a proxima nota de 3 musicas
//   4 Genius         (3 anos+)    memoria: repetir a sequencia
//   5 Pega-Luz       (4 anos+)    reflexo: apertar antes de apagar
//   6 Roleta         (4 anos+)    parar a luz que gira em cima do alvo
//   7 Contar         (4 anos+)    apertar tantas vezes quantas luzes acesas
//   8 Cofre          (5 anos+)    achar o segredo girando, pelo som
//
// MENU DOS PAIS: segure o giratorio apertado e, junto, os botoes 1 e 4 por 2 segundos.
//   No menu: gire para escolher a fase (a luz do anel mostra o numero), botao 3 = volume
//   mais baixo, botao 4 = mais alto, botao 1 = liga/desliga a trava de fase.
//   Aperte o giratorio para sair. Com a trava DESLIGADA, a crianca maior troca de jogo
//   sozinha segurando so o giratorio por 2 segundos.
//
// Seguranca: brilho e volume tem teto fixo (BRILHO_MAX, VOLUME); dorme sozinho depois de
// 3 minutos sem uso; avisa e desliga com bateria fraca.
// =====================================================================
#include <Arduino.h>
#include <Preferences.h>
#include "driver/rtc_io.h"
#include "esp_sleep.h"

// ----------------------------------------------------------------- pinos (iguais na PCB e na versao com fios)
const uint8_t PINO_BOTAO[4]     = {32, 33, 27, 14};        // chave liga o pino ao 3V3 (pulldown interno)
const uint8_t PINO_LED_BOTAO[4] = {26, 4, 2, 15};          // vermelho, amarelo, verde, azul
const uint8_t PINO_ANEL[8]      = {23, 22, 21, 19, 18, 5, 17, 16};
const uint8_t PINO_BUZZER  = 25;
const uint8_t PINO_ENC_A   = 34;   // pull-up externo de 10k
const uint8_t PINO_ENC_B   = 35;   // pull-up externo de 10k
const uint8_t PINO_ENC_SW  = 13;   // aperto do giratorio, liga ao 3V3
const uint8_t PINO_VBAT    = 36;   // (VP) divisor 100k / 22k

// ----------------------------------------------------------------- ajustes
const uint8_t  BRILHO_MAX      = 150;                // teto de brilho (0-255)
const uint16_t VOLUME[3]       = {10, 28, 70};       // largura do pulso do buzzer (0-1023): baixo, medio, alto
const uint16_t FREQ_MAX        = 1800;               // nada acima disto: longe da ressonancia (mais estridente) do buzzer
const uint32_t DORMIR_MS       = 180000;             // dorme depois de 3 min sem ninguem mexer
const int8_t   ENC_SENTIDO     = 1;                  // troque para -1 se girar para a direita andar para tras
const uint8_t  ENC_PASSOS      = 4;                  // transicoes por "clique" do encoder (EC11 comum: 4)
const float    VBAT_AVISO      = 6.6f;               // 2 celulas: 3,3 V cada
const float    VBAT_DESLIGA    = 6.2f;
const float    DIVISOR         = (100.0f + 22.0f) / 22.0f;

// notas (Hz)
enum : uint16_t { DO = 523, RE = 587, MI = 659, FA = 698, SOL = 784, LA = 880, SI = 988, DO2 = 1047, RE2 = 1175, MI2 = 1319, SOL2 = 1568, PAUSA = 0 };
const uint16_t NOTA_BOTAO[4] = {DO, RE, MI, SOL};

// ----------------------------------------------------------------- estado geral
Preferences memoria;
uint8_t  fase = 1;          // 1..8
uint8_t  volume = 1;        // 0..2
bool     trava = true;      // trava de fase (so os pais trocam)
bool     pedidoMenu = false;
uint32_t ultimoUso = 0;
uint32_t semente = 0;

// eventos devolvidos por espera()
enum { EV_TEMPO = -1, EV_B1 = 0, EV_B2 = 1, EV_B3 = 2, EV_B4 = 3, EV_CLIQUE = 4, EV_GIRO = 5, EV_MENU = 6 };

// ================================================================= LUZES
// canais LEDC: 0 = buzzer (o canal 1 fica livre porque divide o timer com o 0); 2..13 = LEDs
uint8_t alvoLuz[12], atualLuz[12];      // 0..3 botoes, 4..11 anel

void pwmInicia(uint8_t pino, uint8_t canal, uint32_t freq, uint8_t bits) {
#if defined(ESP_ARDUINO_VERSION_MAJOR) && ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcAttachChannel(pino, freq, bits, canal);
#else
  ledcSetup(canal, freq, bits); ledcAttachPin(pino, canal);
#endif
}
void pwmEscreve(uint8_t pino, uint8_t canal, uint32_t valor) {
#if defined(ESP_ARDUINO_VERSION_MAJOR) && ESP_ARDUINO_VERSION_MAJOR >= 3
  (void)canal; ledcWrite(pino, valor);
#else
  (void)pino; ledcWrite(canal, valor);
#endif
}
uint8_t pinoLuz(uint8_t i) { return i < 4 ? PINO_LED_BOTAO[i] : PINO_ANEL[i - 4]; }
void luz(uint8_t i, uint8_t nivel) { if (i < 12) alvoLuz[i] = nivel; }           // 0..255, com rampa suave
void botaoLuz(uint8_t b, uint8_t nivel) { luz(b, nivel); }
void anelLuz(uint8_t k, uint8_t nivel) { luz(4 + (k % 8), nivel); }
void anelTudo(uint8_t nivel) { for (uint8_t k = 0; k < 8; k++) anelLuz(k, nivel); }
void botoesTudo(uint8_t nivel) { for (uint8_t b = 0; b < 4; b++) botaoLuz(b, nivel); }
void apagaTudo() { anelTudo(0); botoesTudo(0); }
void anelBarra(uint8_t n, uint8_t nivel = 255) { for (uint8_t k = 0; k < 8; k++) anelLuz(k, k < n ? nivel : 0); }

void luzesServico() {      // chamado a cada 4 ms: rampa suave e teto de brilho
  for (uint8_t i = 0; i < 12; i++) {
    if (atualLuz[i] == alvoLuz[i]) continue;
    int d = (int)alvoLuz[i] - atualLuz[i];
    int passo = d > 0 ? min(d, 40) : max(d, -24);
    atualLuz[i] += passo;
    uint32_t v = (uint32_t)atualLuz[i] * atualLuz[i] / 255;          // curva quadratica: fica natural ao olho
    pwmEscreve(pinoLuz(i), 2 + i, v * BRILHO_MAX / 255);
  }
}

// ================================================================= SOM
struct Nota { uint16_t f; uint16_t ms; };
const Nota* filaSom = nullptr; uint8_t filaN = 0, filaI = 0; uint32_t somAte = 0; bool somLigado = false;

void tomLiga(uint16_t f) {
  if (f == 0) { pwmEscreve(PINO_BUZZER, 0, 0); somLigado = false; return; }
  if (f > FREQ_MAX) f = FREQ_MAX;
#if defined(ESP_ARDUINO_VERSION_MAJOR) && ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcWriteTone(PINO_BUZZER, f);
#else
  ledcWriteTone(0, f);
#endif
  pwmEscreve(PINO_BUZZER, 0, VOLUME[volume]);     // pulso estreito = som mais baixo
  somLigado = true;
}
void tom(uint16_t f, uint16_t ms) { filaSom = nullptr; tomLiga(f); somAte = millis() + ms; }
void toca(const Nota* m, uint8_t n) { filaSom = m; filaN = n; filaI = 0; tomLiga(m[0].f); somAte = millis() + m[0].ms; }
bool tocando() { return somLigado || filaSom != nullptr; }
void somServico() {
  if ((int32_t)(millis() - somAte) < 0) return;
  if (filaSom && ++filaI < filaN) { tomLiga(filaSom[filaI].f); somAte = millis() + filaSom[filaI].ms; return; }
  filaSom = nullptr;
  if (somLigado) tomLiga(0);
}

const Nota M_OLA[]     = {{DO, 110}, {MI, 110}, {SOL, 110}, {DO2, 220}};
const Nota M_TCHAU[]   = {{DO2, 140}, {SOL, 140}, {MI, 140}, {DO, 300}};
const Nota M_ACERTO[]  = {{MI, 90}, {SOL, 90}, {DO2, 180}};
const Nota M_FESTA[]   = {{DO, 100}, {MI, 100}, {SOL, 100}, {DO2, 100}, {SOL, 100}, {DO2, 300}};
const Nota M_ERRO[]    = {{MI, 160}, {DO, 320}};
const Nota M_BOOP[]    = {{DO, 90}};
const Nota M_MENU[]    = {{SOL, 80}, {PAUSA, 40}, {SOL, 80}};
const Nota M_BATERIA[] = {{DO, 200}, {PAUSA, 100}, {DO, 200}, {PAUSA, 100}, {DO, 400}};
#define TOCA(m) toca(m, sizeof(m) / sizeof(m[0]))

// ================================================================= ENTRADAS
volatile int32_t encConta = 0; volatile uint8_t encEstado = 0;
void IRAM_ATTR encoderISR() {
  static const int8_t TAB[16] = {0, -1, 1, 0, 1, 0, 0, -1, -1, 0, 0, 1, 0, 1, -1, 0};
  uint8_t s = (digitalRead(PINO_ENC_A) << 1) | digitalRead(PINO_ENC_B);
  encConta += TAB[(encEstado << 2) | s]; encEstado = s;
}
int32_t encResto = 0; uint32_t encMexeu = 0;
int giroLe() {       // cliques desde a ultima leitura (+ direita, - esquerda)
  noInterrupts(); int32_t c = encConta; encConta = 0; interrupts();
  if (c != 0) { encResto += c; encMexeu = millis(); }
  else if (encResto != 0 && millis() - encMexeu > 300) encResto = 0;     // parou entre dois cliques: realinha
  int d = encResto / ENC_PASSOS; encResto -= d * ENC_PASSOS;
  return d * ENC_SENTIDO;
}

uint8_t botEstavel = 0, botBruto = 0; uint32_t botMudou = 0;   // bits 0..3 botoes, bit 4 giratorio
uint8_t botApertou = 0;                                        // bordas de subida ainda nao lidas
uint32_t seguraDesde = 0;
uint8_t leBotoes() {
  uint8_t v = 0;
  for (uint8_t b = 0; b < 4; b++) if (digitalRead(PINO_BOTAO[b])) v |= 1 << b;
  if (digitalRead(PINO_ENC_SW)) v |= 1 << 4;
  return v;
}
void entradasServico() {
  uint8_t v = leBotoes(); uint32_t t = millis();
  if (v != botBruto) { botBruto = v; botMudou = t; }
  else if (v != botEstavel && t - botMudou >= 25) {
    botApertou |= v & ~botEstavel; botEstavel = v; ultimoUso = t;
  }
  // pedido de menu: giratorio segurado 2 s (com os botoes 1 e 4 juntos se a trava estiver ligada)
  bool combo = (botEstavel & 0x10) && (!trava || (botEstavel & 0x09) == 0x09);
  if (!combo) seguraDesde = 0;
  else if (seguraDesde == 0) seguraDesde = t;
  else if (t - seguraDesde > 2000 && !pedidoMenu) { pedidoMenu = true; botApertou = 0; }
}
bool apertado(uint8_t b) { return botEstavel & (1 << b); }

// ================================================================= BATERIA E SONO
float lerBateria() {
  uint32_t mv = 0; for (uint8_t i = 0; i < 8; i++) mv += analogReadMilliVolts(PINO_VBAT);
  return mv / 8 / 1000.0f * DIVISOR;
}
void dormir() {
  apagaTudo(); for (uint8_t i = 0; i < 60; i++) { luzesServico(); delay(4); }
  tomLiga(0);
  uint64_t mascara = 0;
  for (uint8_t b = 0; b < 4; b++) { mascara |= 1ULL << PINO_BOTAO[b]; rtc_gpio_pulldown_en((gpio_num_t)PINO_BOTAO[b]); rtc_gpio_pullup_dis((gpio_num_t)PINO_BOTAO[b]); }
  mascara |= 1ULL << PINO_ENC_SW; rtc_gpio_pulldown_en((gpio_num_t)PINO_ENC_SW); rtc_gpio_pullup_dis((gpio_num_t)PINO_ENC_SW);
  esp_sleep_pd_config(ESP_PD_DOMAIN_RTC_PERIPH, ESP_PD_OPTION_ON);
  esp_sleep_enable_ext1_wakeup(mascara, ESP_EXT1_WAKEUP_ANY_HIGH);
  esp_deep_sleep_start();
}
uint32_t proxBateria = 0; bool bateriaFraca = false;
void bateriaServico() {
  if ((int32_t)(millis() - proxBateria) < 0) return;
  proxBateria = millis() + 20000;
  float v = lerBateria();
  if (v < 4.0f) { bateriaFraca = false; return; }           // sem bateria ligada (alimentado pelo USB): ignora
  if (v < VBAT_DESLIGA) { TOCA(M_BATERIA); for (uint8_t i = 0; i < 3; i++) { botaoLuz(0, 255); delay(300); luzesServico(); botaoLuz(0, 0); delay(300); luzesServico(); } dormir(); }
  bateriaFraca = v < VBAT_AVISO;
}

// ================================================================= NUCLEO: servico() e espera()
uint32_t proxTick = 0;
void servico() {
  uint32_t t = millis();
  somServico();
  if ((int32_t)(t - proxTick) >= 0) {
    proxTick = t + 4;
    entradasServico(); luzesServico(); bateriaServico();
    if (t - ultimoUso > DORMIR_MS) { TOCA(M_TCHAU); uint32_t f = millis() + 900; while ((int32_t)(millis() - f) < 0) { somServico(); delay(2); } dormir(); }
  }
  delay(1);
}
int giroPendente = 0;
// Espera ate ms milissegundos por um evento. Devolve EV_*; em EV_GIRO, *giro recebe os cliques.
int espera(uint32_t ms, int* giro = nullptr) {
  uint32_t fim = millis() + ms;
  for (;;) {
    servico();
    if (pedidoMenu) return EV_MENU;
    int g = giroLe();
    if (g != 0) { ultimoUso = millis(); if (giro) { *giro = g; return EV_GIRO; } }
    if (botApertou) {
      for (uint8_t b = 0; b < 5; b++) if (botApertou & (1 << b)) { botApertou &= ~(1 << b); semente += micros(); return b; }
    }
    if ((int32_t)(millis() - fim) >= 0) return EV_TEMPO;
  }
}
bool pausa(uint32_t ms) {      // espera sem ligar para os botoes; devolve false se pediram o menu
  uint32_t fim = millis() + ms;
  while ((int32_t)(millis() - fim) < 0) { servico(); if (pedidoMenu) return false; }
  botApertou = 0; giroLe();
  return true;
}
uint8_t sorteia(uint8_t n) { semente = semente * 1664525UL + 1013904223UL + micros(); return (semente >> 16) % n; }

void festa() {       // comemoracao curta
  TOCA(M_FESTA);
  for (uint8_t i = 0; i < 16 && !pedidoMenu; i++) { anelTudo(0); anelLuz(i, 255); anelLuz(i + 4, 255); botoesTudo(0); botaoLuz(i % 4, 255); pausa(70); }
  apagaTudo();
}
void mostraPontos(uint8_t n) {    // mostra um numero no anel (8 por volta)
  for (uint8_t i = 0; i < n && !pedidoMenu; i++) { anelLuz(i % 8, 255); tom(NOTA_BOTAO[i % 4], 50); pausa(110); if (i % 8 == 7) { pausa(250); anelTudo(0); } }
  pausa(900); anelTudo(0);
}

// ================================================================= FASE 1: TOCA E BRILHA
void fase1() {
  static uint8_t pos = 0, acoes = 0; static uint32_t proxChamada = 0;
  int g = 0;
  int e = espera(60, &g);
  if (e >= EV_B1 && e <= EV_B4) {
    botaoLuz(e, 255); tom(NOTA_BOTAO[e], 220); anelLuz(e * 2, 200); anelLuz(e * 2 + 1, 200);
    uint32_t t0 = millis();
    while (apertado(e) && millis() - t0 < 1500 && !pedidoMenu) servico();      // fica aceso enquanto segura
    botaoLuz(e, 0); anelLuz(e * 2, 0); anelLuz(e * 2 + 1, 0); acoes++;
  } else if (e == EV_GIRO) {
    anelLuz(pos, 0); pos = (pos + 8 + (g > 0 ? 1 : -1)) % 8; anelLuz(pos, 255);
    static const uint16_t ESCALA[8] = {DO, RE, MI, SOL, LA, DO2, RE2, MI2};
    tom(ESCALA[pos], 70); acoes++;
  } else if (e == EV_CLIQUE) {
    static const Nota ARP[] = {{DO, 70}, {MI, 70}, {SOL, 70}, {DO2, 120}};
    TOCA(ARP); for (uint8_t k = 0; k < 8 && !pedidoMenu; k++) { anelLuz(k, 255); pausa(35); } pausa(120); anelTudo(0); acoes += 2;
  } else if (e == EV_TEMPO) {
    // chama a atencao de vez em quando, bem de leve, enquanto ninguem mexe
    uint32_t parado = millis() - ultimoUso;
    if (parado > 12000 && parado < 120000 && (int32_t)(millis() - proxChamada) > 0) {
      uint8_t b = sorteia(4); botaoLuz(b, 90); pausa(700); botaoLuz(b, 0); proxChamada = millis() + 15000;
    }
    if (parado > 1500) anelLuz(pos, 0);
  }
  if (acoes >= 12) { acoes = 0; festa(); }
}

// ================================================================= FASE 2: CADE A LUZ?
void fase2() {
  static uint8_t acertos = 0;
  uint8_t alvo = sorteia(4);
  for (;;) {
    // o botao certo "respira"
    uint8_t n = (millis() / 6) % 256; botaoLuz(alvo, 80 + (n < 128 ? n : 255 - n));
    int e = espera(30);
    if (e == EV_MENU) return;
    if (e == alvo) break;
    if (e >= EV_B1 && e <= EV_B4) { TOCA(M_BOOP); botaoLuz(e, 60); pausa(120); botaoLuz(e, 0); }   // sem bronca: so um som neutro
  }
  botaoLuz(alvo, 255); TOCA(M_ACERTO); acertos++; anelBarra(acertos);
  pausa(450); botaoLuz(alvo, 0);
  if (acertos >= 8) { acertos = 0; festa(); }
  pausa(250);
}

// ================================================================= FASE 3: PIANINHO
// 3 musicas de dominio publico que so usam as 4 notas dos botoes (0=do 1=re 2=mi 3=sol)
const uint8_t MUS_A[] = {2, 1, 0, 1, 2, 2, 2, 1, 1, 1, 2, 3, 3, 2, 1, 0, 1, 2, 2, 2, 2, 1, 1, 2, 1, 0};   // Mary tinha um carneirinho
const uint8_t MUS_B[] = {2, 1, 0, 2, 1, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 1, 0};                              // Hot cross buns
const uint8_t MUS_C[] = {0, 0, 0, 1, 2, 1, 0, 2, 1, 1, 0};                                                // Au clair de la lune
const uint8_t* const MUSICA[3] = {MUS_A, MUS_B, MUS_C};
const uint8_t MUSICA_N[3] = {sizeof(MUS_A), sizeof(MUS_B), sizeof(MUS_C)};
void fase3() {
  static uint8_t qual = 0, i = 0;
  anelTudo(0); anelLuz(qual, 120);
  uint8_t alvo = MUSICA[qual][i];
  botaoLuz(alvo, 255);
  int g = 0; int e = espera(8000, &g);
  if (e == EV_MENU) return;
  if (e == EV_GIRO || e == EV_CLIQUE) {                        // gira ou aperta o giratorio: proxima musica
    botoesTudo(0); qual = (qual + (e == EV_GIRO && g < 0 ? 2 : 1)) % 3; i = 0;
    tom(NOTA_BOTAO[qual], 120); pausa(250); return;
  }
  if (e >= EV_B1 && e <= EV_B4) {
    tom(NOTA_BOTAO[e], 260);                                    // qualquer botao toca a sua nota (piano livre)
    if (e == alvo) { botaoLuz(alvo, 0); i++; pausa(140); }
    if (i >= MUSICA_N[qual]) { i = 0; pausa(300); festa(); }
  }
}

// ================================================================= FASE 4: GENIUS
void fase4() {
  static uint8_t seq[32]; uint8_t n = 0;
  apagaTudo(); if (!pausa(600)) return;
  for (;;) {
    if (n < 32) seq[n++] = sorteia(4);
    uint16_t passo = n < 5 ? 420 : n < 9 ? 330 : 250;
    for (uint8_t i = 0; i < n; i++) {
      botaoLuz(seq[i], 255); tom(NOTA_BOTAO[seq[i]], passo - 60);
      if (!pausa(passo - 40)) return;
      botaoLuz(seq[i], 0); if (!pausa(90)) return;
    }
    for (uint8_t i = 0; i < n; i++) {
      int e;
      do { e = espera(6000); if (e == EV_MENU) return; } while (e == EV_CLIQUE);
      if (e != seq[i]) {                                         // errou ou demorou
        TOCA(M_ERRO); botaoLuz(seq[i], 255); pausa(700); botaoLuz(seq[i], 0);
        mostraPontos(n - 1); return;
      }
      botaoLuz(e, 255); tom(NOTA_BOTAO[e], 160); pausa(150); botaoLuz(e, 0);
    }
    anelBarra(n % 8 == 0 ? 8 : n % 8, 120);
    if (n % 8 == 0) festa();
    if (!pausa(500)) return;
  }
}

// ================================================================= FASE 5: PEGA-LUZ
void fase5() {
  uint8_t pontos = 0, vidas = 3; uint16_t janela = 1500;
  apagaTudo(); TOCA(M_MENU); if (!pausa(700)) return;
  while (vidas) {
    if (!pausa(250 + 40 * sorteia(12))) return;
    uint8_t alvo = sorteia(4); botaoLuz(alvo, 255);
    int e = espera(janela);
    botaoLuz(alvo, 0);
    if (e == EV_MENU) return;
    if (e == alvo) { pontos++; tom(NOTA_BOTAO[alvo], 90); anelBarra(pontos % 8 == 0 ? 8 : pontos % 8); if (janela > 450) janela -= 60; if (pontos % 8 == 0) festa(); }
    else { vidas--; TOCA(M_ERRO); botoesTudo(60); pausa(350); botoesTudo(0); }
  }
  mostraPontos(pontos);
}

// ================================================================= FASE 6: ROLETA
void fase6() {
  static uint8_t nivel = 0;
  uint8_t alvo = sorteia(8), pos = (alvo + 3 + sorteia(4)) % 8; uint16_t passo = 260 - min<int>(nivel, 9) * 20;
  for (;;) {
    anelTudo(0); anelLuz(alvo, 70); anelLuz(pos, 255); botoesTudo(pos == alvo ? 120 : 0);
    if (pos == alvo) tom(SOL, 30);
    int e = espera(passo);
    if (e == EV_MENU) return;
    if (e >= EV_B1 && e <= EV_CLIQUE) break;
    pos = (pos + 1) % 8;
  }
  botoesTudo(0);
  if (pos == alvo) { nivel++; TOCA(M_ACERTO); for (uint8_t i = 0; i < 3; i++) { anelLuz(alvo, 255); pausa(120); anelLuz(alvo, 0); pausa(90); } if (nivel % 5 == 0) festa(); }
  else { if (nivel) nivel--; TOCA(M_BOOP); pausa(500); }
  anelTudo(0); pausa(300);
}

// ================================================================= FASE 7: CONTAR
void fase7() {
  uint8_t n = 1 + sorteia(8), conta = 0;
  apagaTudo(); if (!pausa(400)) return;
  for (uint8_t k = 0; k < n; k++) { anelLuz(k, 255); tom(NOTA_BOTAO[k % 4], 80); if (!pausa(280)) return; }   // conta em voz de bip
  for (;;) {
    int e = espera(15000);
    if (e == EV_MENU) return;
    if (e == EV_TEMPO) { TOCA(M_BOOP); return; }
    if (e >= EV_B1 && e <= EV_B4) { conta++; botaoLuz(e, 255); tom(NOTA_BOTAO[(conta - 1) % 4], 80); pausa(110); botaoLuz(e, 0); if (conta > n) break; }
    if (e == EV_CLIQUE) break;                                   // giratorio = "pronto!"
  }
  if (conta == n) { TOCA(M_ACERTO); pausa(400); festa(); }
  else { TOCA(M_ERRO); pausa(600); for (uint8_t k = 0; k < n; k++) { anelLuz(k, 0); pausa(60); anelLuz(k, 255); tom(NOTA_BOTAO[k % 4], 80); pausa(260); } pausa(600); }
}

// ================================================================= FASE 8: COFRE
void fase8() {
  int segredo = 4 + sorteia(17) - 12, pos = 0;                   // segredo entre -8 e +8 cliques, nunca perto do zero
  if (segredo > -3 && segredo < 3) segredo += segredo >= 0 ? 4 : -4;
  apagaTudo(); TOCA(M_MENU);
  uint32_t proxBip = 0;
  for (uint8_t etapa = 0; etapa < 3;) {
    int d = abs(pos - segredo);
    anelBarra(d >= 8 ? 0 : 8 - d, 160);                          // quanto mais perto, mais luzes
    if ((int32_t)(millis() - proxBip) > 0) { tom(d == 0 ? (uint16_t)DO2 : (uint16_t)max(300, 900 - 70 * d), 30); proxBip = millis() + 120 + 90 * min(d, 8); }
    int g = 0; int e = espera(40, &g);
    if (e == EV_MENU) return;
    if (e == EV_GIRO) pos += g;
    if (e == EV_CLIQUE) {
      if (d == 0) { etapa++; botaoLuz(etapa - 1, 255); TOCA(M_ACERTO); pausa(500); pos = 0; segredo = (etapa % 2 ? -1 : 1) * (3 + sorteia(6)); }
      else { TOCA(M_BOOP); pausa(200); }
    }
  }
  festa();
}

// ================================================================= MENU DOS PAIS
void salva() { memoria.putUChar("fase", fase); memoria.putUChar("vol", volume); memoria.putBool("trava", trava); }
void menu() {
  apagaTudo(); TOCA(M_MENU);
  while (botEstavel) servico();                                  // espera soltar tudo
  pedidoMenu = false; botApertou = 0; giroLe(); seguraDesde = 0;
  uint32_t fim = millis() + 20000;
  for (;;) {
    anelTudo(0); anelLuz(fase - 1, 255);
    botaoLuz(0, trava ? 255 : 40);                               // vermelho forte = trava ligada
    botaoLuz(2, 60 + 60 * volume); botaoLuz(3, 60 + 60 * volume);
    int g = 0; int e = espera(200, &g);
    if (e == EV_MENU) { pedidoMenu = false; continue; }
    if (e != EV_TEMPO) fim = millis() + 20000;
    if (e == EV_GIRO) { fase = 1 + (fase - 1 + 8 + (g > 0 ? 1 : -1)) % 8; tom(NOTA_BOTAO[(fase - 1) % 4] * (fase > 4 ? 2 : 1), 80); }
    else if (e == EV_B1) { trava = !trava; tom(trava ? DO : DO2, 150); }
    else if (e == EV_B3) { if (volume > 0) volume--; tom(SOL, 150); }
    else if (e == EV_B4) { if (volume < 2) volume++; tom(SOL, 150); }
    else if (e == EV_CLIQUE || (e == EV_TEMPO && (int32_t)(millis() - fim) > 0)) break;
  }
  salva(); apagaTudo();
  for (uint8_t i = 0; i < fase; i++) { tom(DO2, 60); anelLuz(i, 255); pausa(140); }    // confirma: N bips = fase N
  pausa(400); apagaTudo(); pedidoMenu = false;
}

// ================================================================= SETUP / LOOP
void setup() {
  for (uint8_t b = 0; b < 4; b++) { rtc_gpio_deinit((gpio_num_t)PINO_BOTAO[b]); pinMode(PINO_BOTAO[b], INPUT_PULLDOWN); }
  rtc_gpio_deinit((gpio_num_t)PINO_ENC_SW); pinMode(PINO_ENC_SW, INPUT_PULLDOWN);
  pinMode(PINO_ENC_A, INPUT); pinMode(PINO_ENC_B, INPUT);
  analogSetPinAttenuation(PINO_VBAT, ADC_11db);
  pwmInicia(PINO_BUZZER, 0, 1000, 10); pwmEscreve(PINO_BUZZER, 0, 0);
  for (uint8_t i = 0; i < 12; i++) { pwmInicia(pinoLuz(i), 2 + i, 5000, 8); pwmEscreve(pinoLuz(i), 2 + i, 0); }
  encEstado = (digitalRead(PINO_ENC_A) << 1) | digitalRead(PINO_ENC_B);
  attachInterrupt(digitalPinToInterrupt(PINO_ENC_A), encoderISR, CHANGE);
  attachInterrupt(digitalPinToInterrupt(PINO_ENC_B), encoderISR, CHANGE);
  memoria.begin("girassom", false);
  fase = constrain(memoria.getUChar("fase", 1), 1, 8); volume = min<uint8_t>(memoria.getUChar("vol", 1), 2); trava = memoria.getBool("trava", true);
  ultimoUso = millis(); semente = esp_random();
  // ola: anel acende em roda
  TOCA(M_OLA);
  for (uint8_t k = 0; k < 8; k++) { anelLuz(k, 255); pausa(60); }
  botoesTudo(160); pausa(300); apagaTudo(); pausa(200);
  pedidoMenu = false;
}

void loop() {
  if (pedidoMenu) menu();
  switch (fase) {
    case 1: fase1(); break; case 2: fase2(); break; case 3: fase3(); break; case 4: fase4(); break;
    case 5: fase5(); break; case 6: fase6(); break; case 7: fase7(); break; default: fase8(); break;
  }
  if (bateriaFraca && !tocando() && sorteia(200) == 0) { botaoLuz(0, 255); pausa(80); botaoLuz(0, 0); }   // piscadinha vermelha
}
