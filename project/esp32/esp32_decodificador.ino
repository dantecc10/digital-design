/*
 * ESP32 - Decodificador BCD a 7 segmentos (74LS) + display de catodo comun.
 * ==========================================================================
 * Lee los 7 segmentos (y opcionalmente el DIP switch) con los divisores de
 * voltaje 1 kOhm / 2.2 kOhm, decodifica el digito y lo envia por HTTP POST al
 * backend del repo (web/backend/server.py), endpoint /api/esp/lectura.
 *
 * Conexiones (ver project/esquematico_conexiones.md):
 *   SEG_A..G  -> GPIO 36, 39, 34, 35, 32, 33, 25
 *   DIP D..A  -> GPIO 26, 27, 14, 13   (opcional)
 *   GND del protoboard -> GND del ESP32 (tierra comun, imprescindible)
 *
 * Requisitos en el IDE Arduino:
 *   - Board "ESP32 Dev Module" (o la placa que uses).
 *   - Copia secrets.h.example a secrets.h y rellena SSID, password y SERVIDOR_URL.
 *
 * ENDPOINT DESTINO (explicito):
 *   POST https://digital-design.castelancarpinteyro.com/api/esp/lectura
 *   SERVIDOR_URL se define en secrets.h; el puerto 1900 del backend es INTERNO
 *   (detras de nginx), por eso el dominio publico va sin puerto.
 *
 * En local, con el backend en tu PC:
 *   python3 web/backend/server.py --host 0.0.0.0 --port 8000
 *   SERVIDOR_URL = "http://IP_DE_TU_PC:8000"
 */

#include <WiFi.h>
#include <HTTPClient.h>
#include "secrets.h"

// ---------------------------------------------------------------- GPIO ----
const int PIN_SEG[7] = {36, 39, 34, 35, 32, 33, 25};  // A, B, C, D, E, F, G
const int PIN_DIP[4] = {26, 27, 14, 13};              // D, C, B, A
const int LED_ESTADO = 2;                             // LED integrado (ESP32 DevKit)

// Ruta del endpoint.SERVIDOR_URL + ENDPOINT_LECTURA = URL completa destino.
const char *ENDPOINT_LECTURA = "/api/esp/lectura";

// ------------------------------------------------------- tabla de verdad ----
// Segmentos A..G con 1 = segmento encendido (display de catodo comun).
const uint8_t PATRON_DIGITO[10][7] = {
  {1, 1, 1, 1, 1, 1, 0},  // 0 = abcdef
  {0, 1, 1, 0, 0, 0, 0},  // 1 = bc
  {1, 1, 0, 1, 1, 0, 1},  // 2 = abdeg
  {1, 1, 1, 1, 0, 0, 1},  // 3 = abcdg
  {0, 1, 1, 0, 0, 1, 1},  // 4 = bcfg
  {1, 0, 1, 1, 0, 1, 1},  // 5 = acdfg
  {1, 0, 1, 1, 1, 1, 1},  // 6 = acdefg
  {1, 1, 1, 0, 0, 0, 0},  // 7 = abc
  {1, 1, 1, 1, 1, 1, 1},  // 8 = abcdefg
  {1, 1, 1, 1, 0, 1, 1},  // 9 = abcdfg
};
const char *NOMBRE_SEG[7] = {"A", "B", "C", "D", "E", "F", "G"};
const char *NOMBRE_DIP[4] = {"D", "C", "B", "A"};

// ------------------------------------------------------------- estado ----
uint8_t segmentos[7] = {0, 0, 0, 0, 0, 0, 0};
uint8_t dip[4] = {0, 0, 0, 0};
int digitoActual = -2;          // -2 = sin leer, -1 = patron no valido
int digitoPrevio = -2;
unsigned long ultimoEnvio = 0;
const unsigned long CADA_ENVIO_MS = 30000;  // latido aunque no cambie

// -------------------------------------------------------------- util ----
int decodificar(const uint8_t seg[7]) {
  for (int d = 0; d < 10; d++) {
    bool igual = true;
    for (int i = 0; i < 7; i++) {
      if (PATRON_DIGITO[d][i] != seg[i]) { igual = false; break; }
    }
    if (igual) return d;
  }
  return -1;
}

uint8_t leerEstable(int pin) {
  // Tres lecturas consecutivas: se devuelve la mayoria para ignorar ruido.
  int altos = 0;
  for (int i = 0; i < 3; i++) {
    altos += digitalRead(pin) == HIGH ? 1 : 0;
    delayMicroseconds(300);
  }
  return altos >= 2 ? HIGH : LOW;
}

void leerCircuito() {
  for (int i = 0; i < 7; i++) segmentos[i] = leerEstable(PIN_SEG[i]);
  for (int i = 0; i < 4; i++) dip[i] = leerEstable(PIN_DIP[i]);
  digitoActual = decodificar(segmentos);
}

String jsonLectura() {
  String s = "{";
  s += "\"dispositivo\":\"esp32-decodificador\",";
  s += "\"segmentos\":{";
  for (int i = 0; i < 7; i++) {
    s += "\""; s += NOMBRE_SEG[i]; s += "\":"; s += segmentos[i] ? "1" : "0";
    if (i < 6) s += ",";
  }
  s += "},\"dip\":{";
  for (int i = 0; i < 4; i++) {
    s += "\""; s += NOMBRE_DIP[i]; s += "\":"; s += dip[i] ? "1" : "0";
    if (i < 3) s += ",";
  }
  s += "},\"digito\":"; s += digitoActual;
  s += ",\"rssi\":"; s += WiFi.RSSI();
  s += "}";
  return s;
}

bool enviar() {
  if (WiFi.status() != WL_CONNECTED) return false;
  HTTPClient http;
  http.begin(String(SERVIDOR_URL) + ENDPOINT_LECTURA);
  http.addHeader("Content-Type", "application/json");
  if (strlen(ESP_TOKEN) > 0) http.addHeader("X-ESP-Token", ESP_TOKEN);
  int codigo = http.POST(jsonLectura());
  if (codigo == 200) {
    digitalWrite(LED_ESTADO, HIGH);
    delay(60);
    digitalWrite(LED_ESTADO, LOW);
  }
  http.end();
  if (codigo != 200) {
    Serial.print("HTTP "); Serial.print(codigo);
    Serial.print(" al enviar a "); Serial.println(String(SERVIDOR_URL) + ENDPOINT_LECTURA);
  }
  return codigo == 200;
}

void conectarWifi() {
  if (WiFi.status() == WL_CONNECTED) return;
  Serial.print("Conectando a WiFi");
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  for (int i = 0; i < 40 && WiFi.status() != WL_CONNECTED; i++) {
    delay(250);
    Serial.print(".");
  }
  Serial.println();
  if (WiFi.status() == WL_CONNECTED) {
    Serial.print("WiFi OK. IP: ");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println("No hay WiFi; se reintentara.");
  }
}

// --------------------------------------------------------------- setup ----
void setup() {
  Serial.begin(115200);
  delay(200);
  Serial.println("\nESP32 - decodificador BCD a 7 segmentos");
  Serial.print("Endpoint: ");
  Serial.println(String(SERVIDOR_URL) + ENDPOINT_LECTURA);
  if (strlen(ESP_TOKEN) > 0) Serial.println("X-ESP-Token: configurado");
  else Serial.println("X-ESP-Token: sin configurar (backend sin ESP_TOKEN)");

  for (int i = 0; i < 7; i++) pinMode(PIN_SEG[i], INPUT);
  for (int i = 0; i < 4; i++) pinMode(PIN_DIP[i], INPUT);
  pinMode(LED_ESTADO, OUTPUT);
  digitalWrite(LED_ESTADO, LOW);

  conectarWifi();
  leerCircuito();
  enviar();                       // primera lectura en cuanto haya WiFi
  ultimoEnvio = millis();
}

// ---------------------------------------------------------------- loop ----
void loop() {
  conectarWifi();

  leerCircuito();
  bool cambio = (digitoActual != digitoPrevio);
  bool latido = (millis() - ultimoEnvio) >= CADA_ENVIO_MS;
  digitoPrevio = digitoActual;

  if (cambio || latido) {
    if (enviar()) {
      ultimoEnvio = millis();
      Serial.print("Enviado: digito=");
      Serial.print(digitoActual);
      Serial.print(" segmentos=");
      for (int i = 0; i < 7; i++) Serial.print(segmentos[i]);
      Serial.print(" DIP=");
      for (int i = 0; i < 4; i++) Serial.print(dip[i]);
      Serial.print(" rssi=");
      Serial.println(WiFi.RSSI());
    } else {
      Serial.println("Fallo al enviar (¿backend arrancado y mismo token?)");
    }
  }

  delay(100);
}
