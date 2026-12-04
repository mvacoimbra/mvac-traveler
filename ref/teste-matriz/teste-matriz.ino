// Teste da matriz de uma metade do mvac-traveler (5 linhas x 6 colunas, diodos COL2ROW), com a mesma pinagem
// do firmware QMK. A cada tecla apertada diz a posicao e o estado do diodo:
//   OK        a tecla fecha no sentido do firmware (linha em 0, coluna lida)
//   INVERTIDO so fecha no sentido contrario: diodo soldado ao contrario
//   SEMDIODO  fecha nos dois sentidos: sem diodo, diodo em curto, ou outra tecla apertada junto
// Apertar uma tecla de cada vez.
#ifdef SCRATCH   // arduino-cli compile ... --build-property compiler.cpp.extra_flags=-DSCRATCH
const uint8_t ROWS[] = {1, 2, 9, 16, A3};          // L1..L5 = TXO, 2, 9, 16, A3
const uint8_t COLS[] = {10, A2, A1, A0, 15, 14};   // C1..C6 (C1 = a mais perto dos polegares)
#else          // V3 MX
const uint8_t ROWS[] = {5, 6, 7, 8, 9};            // L1..L5
const uint8_t COLS[] = {10, 16, 14, 15, A0, A1};   // C1..C6 (C1 = a mais perto dos polegares)
#endif
const uint8_t NR = 5, NC = 6;
uint8_t state[NR][NC], cand[NR][NC], cnt[NR][NC];
uint8_t gstate[NR + NC], gcand[NR + NC], gcnt[NR + NC];

void idle() {
  for (uint8_t r = 0; r < NR; r++) pinMode(ROWS[r], INPUT_PULLUP);
  for (uint8_t c = 0; c < NC; c++) pinMode(COLS[c], INPUT_PULLUP);
}

void report(uint8_t r, uint8_t c, uint8_t s) {
  Serial.print(F("TECLA L")); Serial.print(r + 1); Serial.print(F(" C")); Serial.print(c + 1);
  if (s == 0) Serial.println(F(" off"));
  else { Serial.print(s == 1 ? F(" OK") : s == 2 ? F(" INVERTIDO") : F(" SEMDIODO")); Serial.println(F(" on")); }
}

void setup() {
  Serial.begin(115200);
  idle();
  unsigned long t0 = millis();
  while (!Serial && millis() - t0 < 4000) {}
  Serial.println(F("INICIO teste-matriz"));
}

void loop() {
  if (Serial.available()) { if (Serial.read() == 'i') { memset(state, 0, sizeof(state)); Serial.println(F("INICIO teste-matriz")); } }
  uint8_t a[NR][NC], b[NR][NC];
  idle();
  delayMicroseconds(200);
  for (uint8_t i = 0; i < NR + NC; i++) {          // fio encostado no GND (curto ou solda escorrida)
    uint8_t g = digitalRead(i < NR ? ROWS[i] : COLS[i - NR]) == LOW;
    if (g == gcand[i]) { if (gcnt[i] < 255) gcnt[i]++; } else { gcand[i] = g; gcnt[i] = 0; }
    if (gcnt[i] == 4 && g != gstate[i]) {
      gstate[i] = g; Serial.print(F("GND ")); Serial.print(i < NR ? 'L' : 'C'); Serial.print(i < NR ? i + 1 : i - NR + 1);
      Serial.println(g ? F(" on") : F(" off"));
    }
  }
  for (uint8_t r = 0; r < NR; r++) {               // sentido do firmware: linha em 0, le as colunas
    pinMode(ROWS[r], OUTPUT); digitalWrite(ROWS[r], LOW);
    delayMicroseconds(150);
    for (uint8_t c = 0; c < NC; c++) a[r][c] = (digitalRead(COLS[c]) == LOW);
    pinMode(ROWS[r], INPUT_PULLUP);
    delayMicroseconds(150);
  }
  for (uint8_t c = 0; c < NC; c++) {               // sentido contrario: coluna em 0, le as linhas
    pinMode(COLS[c], OUTPUT); digitalWrite(COLS[c], LOW);
    delayMicroseconds(150);
    for (uint8_t r = 0; r < NR; r++) b[r][c] = (digitalRead(ROWS[r]) == LOW);
    pinMode(COLS[c], INPUT_PULLUP);
    delayMicroseconds(150);
  }
  for (uint8_t r = 0; r < NR; r++) for (uint8_t c = 0; c < NC; c++) {
    uint8_t s = (a[r][c] ? 1 : 0) | (b[r][c] ? 2 : 0);
    if (s == cand[r][c]) { if (cnt[r][c] < 255) cnt[r][c]++; } else { cand[r][c] = s; cnt[r][c] = 0; }
    if (cnt[r][c] == 6 && s != state[r][c]) { state[r][c] = s; report(r, c, s); }
  }
  static unsigned long last = 0;
  if (millis() - last > 5000) { last = millis(); Serial.println(F("VIVO")); }
  delay(4);
}
