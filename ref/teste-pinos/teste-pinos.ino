// Teste dos 18 pinos de um Arduino Pro Micro (ATmega32U4), para saber quais servem para a matriz do teclado.
//
// 1) AUTOTESTE (ao ligar e ao mandar 't' pela serial): sem nada ligado nos pinos, cada pino e levado a 0,
//    solto com pull-up e levado a 1, e o proprio pino e lido de volta. Pino em curto ou com o driver queimado
//    nao acompanha e aparece como FALHA.
// 2) ENTRADA: encoste um fio do GND em um pino: aparece "GND pino=X on". E como o firmware le uma coluna.
// 3) SAIDA: ligue um fio entre um pino bom e o pino a testar: aparece "LINK A->B on" quando A puxa B para 0.
//    Ver os dois sentidos (A->B e B->A) prova que o pino testado le e tambem aciona. E como o firmware usa uma linha.
const uint8_t P[] = {1, 0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 16, 14, 15, A0, A1, A2, A3};
const char *const N[] = {"TXO", "RXI", "2", "3", "4", "5", "6", "7", "8", "9", "10", "16", "14", "15", "A0", "A1", "A2", "A3"};
const uint8_t NP = sizeof(P);
bool gndPrev[NP];
bool linkPrev[NP][NP];
bool selfOk[NP];
unsigned long lastStatus = 0;

void allPullup() { for (uint8_t i = 0; i < NP; i++) pinMode(P[i], INPUT_PULLUP); }

void selfTest() {
  allPullup();
  delay(5);
  Serial.println(F("AUTOTESTE inicio (nao deixe nada encostado nos pinos)"));
  for (uint8_t i = 0; i < NP; i++) {
    uint8_t p = P[i];
    pinMode(p, OUTPUT); digitalWrite(p, LOW); delay(1);
    uint8_t lo = digitalRead(p);
    pinMode(p, INPUT); uint8_t fl = digitalRead(p);
    pinMode(p, INPUT_PULLUP); delay(2);
    uint8_t pu = digitalRead(p);
    pinMode(p, OUTPUT); digitalWrite(p, HIGH); delay(1);
    uint8_t hi = digitalRead(p);
    pinMode(p, INPUT_PULLUP);
    selfOk[i] = (lo == 0 && pu == 1 && hi == 1);
    Serial.print(F("AUTOTESTE pino=")); Serial.print(N[i]);
    Serial.print(F(" baixo=")); Serial.print(lo);
    Serial.print(F(" solto=")); Serial.print(fl);
    Serial.print(F(" pullup=")); Serial.print(pu);
    Serial.print(F(" alto=")); Serial.print(hi);
    Serial.println(selfOk[i] ? F(" OK") : F(" FALHA"));
  }
  Serial.println(F("AUTOTESTE fim"));
}

void setup() {
  Serial.begin(115200);
  allPullup();
  unsigned long t0 = millis();
  while (!Serial && millis() - t0 < 4000) {}
  selfTest();
}

void loop() {
  if (Serial.available()) { char c = Serial.read(); if (c == 't') selfTest(); }
  // entrada: tudo com pull-up, quem ler 0 esta encostado no GND
  allPullup();
  delayMicroseconds(200);
  bool gnd[NP];
  for (uint8_t i = 0; i < NP; i++) {
    gnd[i] = (digitalRead(P[i]) == LOW);
    if (gnd[i] != gndPrev[i]) {
      Serial.print(F("GND pino=")); Serial.print(N[i]); Serial.println(gnd[i] ? F(" on") : F(" off"));
      gndPrev[i] = gnd[i];
    }
  }
  // saida: um pino por vez em 0, os outros com pull-up; quem acompanhar esta ligado a ele por fio
  for (uint8_t a = 0; a < NP; a++) {
    if (gnd[a]) continue;
    pinMode(P[a], OUTPUT); digitalWrite(P[a], LOW);
    delayMicroseconds(200);
    for (uint8_t b = 0; b < NP; b++) {
      if (b == a) continue;
      bool on = !gnd[b] && (digitalRead(P[b]) == LOW);
      if (on != linkPrev[a][b]) {
        Serial.print(F("LINK ")); Serial.print(N[a]); Serial.print(F("->")); Serial.print(N[b]); Serial.println(on ? F(" on") : F(" off"));
        linkPrev[a][b] = on;
      }
    }
    pinMode(P[a], INPUT_PULLUP);
  }
  if (millis() - lastStatus > 5000) {
    lastStatus = millis();
    Serial.print(F("VIVO falhas_autoteste="));
    bool any = false;
    for (uint8_t i = 0; i < NP; i++) if (!selfOk[i]) { Serial.print(any ? "," : ""); Serial.print(N[i]); any = true; }
    Serial.println(any ? "" : "nenhuma");
  }
  delay(20);
}
