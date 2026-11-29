// Simulador: roda o firmware de verdade com tempo simulado e uma "crianca" que aperta botoes.
// Compilar e rodar:  bash firmware/teste/rodar.sh
#include "../src/main.cpp"
#include <cstdio>
#include <vector>
namespace sim {
  uint64_t us = 0; int nivel[40] = {0}; uint32_t duty[16] = {0}; uint32_t tom_f = 0; long tons = 0; float vbat = 7.8f;
  void (*isr[40])() = {nullptr};
  struct Acao { uint64_t t; int pino; int v; };
  std::vector<Acao> roteiro; size_t prox = 0;
  uint32_t pico[16] = {0}; long max_f = 0; uint64_t limite = ~0ULL; struct Fim {};
  void passo() {
    if (us > limite) throw Fim();
    while (prox < roteiro.size() && roteiro[prox].t <= us) {
      const Acao& a = roteiro[prox++]; nivel[a.pino] = a.v;
      if ((a.pino == 34 || a.pino == 35) && isr[a.pino]) isr[a.pino]();
    }
    for (int c = 0; c < 16; c++) pico[c] = std::max(pico[c], duty[c]);
    if (duty[0] > 0) max_f = std::max<long>(max_f, tom_f);
  }
  void aperta(uint64_t ms, int pino, int dur = 120) { roteiro.push_back({ms * 1000, pino, 1}); roteiro.push_back({(ms + dur) * 1000, pino, 0}); }
  void gira(uint64_t ms, int cliques) {      // quadratura completa: 4 transicoes por clique
    static const int FR[4][2] = {{0, 1}, {0, 0}, {1, 0}, {1, 1}}, TR[4][2] = {{1, 0}, {0, 0}, {0, 1}, {1, 1}};
    uint64_t t = ms * 1000;
    for (int c = 0; c < std::abs(cliques); c++) for (int k = 0; k < 4; k++) { const int* e = cliques > 0 ? FR[k] : TR[k];
      roteiro.push_back({t, 34, e[0]}); roteiro.push_back({t, 35, e[1]}); t += 2500; }
  }
  void ordena() { std::stable_sort(roteiro.begin(), roteiro.end(), [](const Acao& a, const Acao& b) { return a.t < b.t; }); }
}
static int falhas = 0;
#define CONFERE(c, msg) do { if (!(c)) { printf("  FALHOU: %s\n", msg); falhas++; } else printf("  ok: %s\n", msg); } while (0)
static void zera() { sim::us = 0; sim::roteiro.clear(); sim::prox = 0; sim::tons = 0; sim::max_f = 0; for (int i = 0; i < 40; i++) sim::nivel[i] = 0; sim::nivel[34] = sim::nivel[35] = 1;
  for (int c = 0; c < 16; c++) sim::pico[c] = sim::duty[c] = 0;
  encConta = 0; encResto = 0; botEstavel = botBruto = botApertou = 0; pedidoMenu = false; seguraDesde = 0; proxTick = 0; proxBateria = 0; filaSom = nullptr; somLigado = false;
  for (int i = 0; i < 12; i++) alvoLuz[i] = atualLuz[i] = 0; }
// roda setup + loop ate o tempo simulado passar de ms; devolve true se o brinquedo dormiu
static bool roda(uint64_t ms) {
  sim::limite = ms * 1000;
  try { setup(); for (;;) loop(); } catch (Dormiu&) { return true; } catch (sim::Fim&) { return false; }
  return false;
}
int main() {
  const int BOT[4] = {32, 33, 27, 14};
  printf("1) Cada fase com uma crianca apertando tudo ao acaso por 3 minutos\n");
  for (int f = 1; f <= 8; f++) {
    zera(); Preferences::m()["fase"] = f; Preferences::m()["trava"] = 1; srand(f);
    for (uint64_t t = 1500; t < 185000; t += 150 + rand() % 900) { int r = rand() % 10; if (r < 7) sim::aperta(t, BOT[rand() % 4], 60 + rand() % 200); else if (r < 9) sim::gira(t, (rand() % 7) - 3); else sim::aperta(t, 13); }
    sim::ordena();
    bool dormiu = roda(180000);
    char m[120]; snprintf(m, sizeof m, "fase %d: nao travou, nao dormiu no meio, tocou %ld notas", f, sim::tons);
    CONFERE(!dormiu && sim::tons > 20, m);
    uint32_t pl = 0; for (int c = 2; c < 14; c++) pl = std::max(pl, sim::pico[c]);
    snprintf(m, sizeof m, "fase %d: brilho maximo %u <= %u, pulso do buzzer %u <= %u, nota mais aguda %ld Hz <= %u", f, pl, BRILHO_MAX, sim::pico[0], VOLUME[2], sim::max_f, FREQ_MAX);
    CONFERE(pl <= BRILHO_MAX && sim::pico[0] <= VOLUME[2] && sim::max_f <= FREQ_MAX, m);
  }
  printf("2) Sem ninguem mexer: dorme sozinho\n");
  zera(); Preferences::m()["fase"] = 1; sim::ordena();
  { bool d = roda(200000); char m[100]; snprintf(m, sizeof m, "dormiu aos %.0f s (esperado ~%u s)", sim::us / 1e6, DORMIR_MS / 1000 + 2); CONFERE(d && sim::us / 1000 > DORMIR_MS && sim::us / 1000 < DORMIR_MS + 6000, m); }
  printf("3) Trava de fase: so o giratorio segurado NAO abre o menu; com os botoes 1 e 4 abre\n");
  zera(); Preferences::m()["fase"] = 1; Preferences::m()["trava"] = 1; sim::aperta(3000, 13, 4000); sim::ordena();
  roda(9000); CONFERE(fase == 1 && !pedidoMenu, "giratorio sozinho por 4 s: continua na fase 1");
  zera(); Preferences::m()["fase"] = 1; Preferences::m()["trava"] = 1;
  sim::aperta(3000, 13, 3000); sim::aperta(3000, 32, 3000); sim::aperta(3000, 14, 3000);   // combinacao dos pais
  sim::gira(8000, 3);                                                                      // 3 cliques: fase 4
  sim::aperta(10000, 13);                                                                  // confirma
  sim::ordena(); roda(14000);
  CONFERE(fase == 4 && Preferences::m()["fase"] == 4, "combinacao dos pais + 3 cliques + aperto: foi para a fase 4 e gravou");
  printf("4) Menu: volume e trava\n");
  zera(); Preferences::m()["fase"] = 2; Preferences::m()["trava"] = 1; Preferences::m()["vol"] = 1;
  sim::aperta(3000, 13, 3000); sim::aperta(3000, 32, 3000); sim::aperta(3000, 14, 3000);
  sim::aperta(8000, 27); sim::aperta(8600, 32); sim::aperta(9500, 13); sim::ordena(); roda(13000);
  CONFERE(volume == 0 && trava == false, "botao 3 baixou o volume e botao 1 desligou a trava");
  zera(); sim::aperta(3000, 13, 3000); sim::gira(8000, -1); sim::aperta(9500, 13); sim::ordena(); roda(13000);
  CONFERE(fase == 1, "sem trava: so o giratorio segurado abre o menu (fase 2 -> 1)");
  printf("5) Bateria fraca: avisa e desliga\n");
  zera(); Preferences::m()["trava"] = 1; sim::vbat = 6.0f; sim::ordena();
  { bool d = roda(60000); CONFERE(d && sim::us / 1000 < 30000, "com 6,0 V desligou sozinho em menos de 30 s"); }
  zera(); sim::vbat = 0.0f; sim::aperta(5000, 32); sim::ordena();
  { bool d = roda(30000); CONFERE(!d, "sem bateria (so USB): nao desliga"); }
  printf(falhas ? "\nRESULTADO: %d FALHA(S)\n" : "\nRESULTADO: tudo certo\n", falhas);
  return falhas ? 1 : 0;
}
