/*
 * ESP32 - PRUEBA DEL ENDPOINT (sin circuito, sin leer GPIOs)
 * ==========================================================
 * Envia lecturas PROGRAMADAS al backend para comprobar WiFi, URL, token y
 * que el front pinta los digitos, ANTES de montar el decodificador 74LS.
 *
 * Endpoint destino (el mismo que el sketch real):
 *   POST https://digital-design.castelancarpinteyro.com/api/esp/lectura
 *
 * Secuencia que envia, cada INTERVALO_MS (5 s por defecto):
 *   0, 1, 2, 3, 4, 5, 6, 7, 8, 9 y un patron invalido (todos los segmentos
 *   apagados, digito = -1) para verificar el estado "no valido" del front.
 *   Despues vuelve a empezar.
 *
 * Configuracion: copia secrets.h.example como secrets.h en ESTA carpeta
 * (o copia el secrets.h que ya usas para el sketch real). No hace falta
 * conectar ningun pin: solo la ESP32 con WiFi.
 *
 * TOKEN OPCIONAL: deja ESP_TOKEN vacio en secrets.h; el sketch NO envia
 * X-ESP-Token y el backend desplegado (sin ESP_TOKEN) acepta las lecturas.
 * Si tu backend propio exige token, rellena ESP_TOKEN con el mismo valor.
 */

#include <WiFi.h>
#include <HTTPClient.h>
#include "secrets.h"

// Ruta del endpoint; se concatena con SERVIDOR_URL de secrets.h.
const char *ENDPOINT_LECTURA = "/api/esp/lectura";
const unsigned long INTERVALO_MS = 5000;   // cambia esto para acelerar la prueba
const int LED_ESTADO = 2;                  // LED integrado: parpadea si HTTP 200

// Patrones de 7 segmentos (cata comun, 1 = encendido). El indice 10 es
// propositamente invalido para probar el manejo de lecturas no validas.
const uint8_t PATRON[11][7] = {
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
  {0, 0, 0, 0, 0, 0, 0},  // 10 = patron invalido -> digito -1
};
const char *NOMBRE_SEG[7] = {"A", "B", "C", "D", "E", "F", "G"};
const char *NOMBRE_DIP[4] = {"D", "C", "B", "A"};

int indice = 0;
unsigned long ultimoEnvio = 0;

// -------------------------------------------------------------- util ----
int digitoDe(int idx) {
  return idx == 10 ? -1 : idx;
}

String jsonLectura(int idx) {
  int digito = digitoDe(idx);
  int valor = digito < 0 ? 0 : digito;   // para el DIP (BCD)
  int bits[4] = {
    (valor >> 3) & 1,
    (valor >> 2) & 1,
    (valor >> 1) & 1,
    valor & 1
  };

  String s = "{";
  s += "\"dispositivo\":\"esp32-test-endpoint\",";
  s += "\"segmentos\":{";
  for (int i = 0; i < 7; i++) {
    s += "\""; s += NOMBRE_SEG[i]; s += "\":";
    s += PATRON[idx][i] ? "1" : "0";
    if (i < 6) s += ",";
  }
  s += "},\"dip\":{";
  for (int i = 0; i < 4; i++) {
    s += "\""; s += NOMBRE_DIP[i]; s += "\":";
    s += bits[i] ? "1" : "0";
    if (i < 3) s += ",";
  }
  s += "},\"digito\":"; s += digito;
  s += ",\"rssi\":";
  s += (WiFi.status() == WL_CONNECTED) ? WiFi.RSSI() : 0;
  s += "}";
  return s;
}

bool enviar(int idx) {
  if (WiFi.status() != WL_CONNECTED) return false;

  HTTPClient http;
  http.begin(String(SERVIDOR_URL) + ENDPOINT_LECTURA);
  http.addHeader("Content-Type", "application/json");
  if (strlen(ESP_TOKEN) > 0) http.addHeader("X-ESP-Token", ESP_TOKEN);

  int codigo = http.POST(jsonLectura(idx));
  http.end();

  if (codigo == 200) {
    digitalWrite(LED_ESTADO, HIGH);
    delay(60);
    digitalWrite(LED_ESTADO, LOW);
  } else {
    Serial.print("HTTP "); Serial.print(codigo);
    Serial.print(" al enviar a ");
    Serial.println(String(SERVIDOR_URL) + ENDPOINT_LECTURA);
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
  Serial.println("\nESP32 - PRUEBA DEL ENDPOINT (sin circuito)");
  Serial.print("Endpoint: ");
  Serial.println(String(SERVIDOR_URL) + ENDPOINT_LECTURA);
  if (strlen(ESP_TOKEN) > 0) Serial.println("X-ESP-Token: configurado");
  else Serial.println("X-ESP-Token: sin configurar");
  Serial.println("Enviando digitos 0..9 + patron invalido cada 5 s");

  pinMode(LED_ESTADO, OUTPUT);
  digitalWrite(LED_ESTADO, LOW);
  conectarWifi();
}

// ---------------------------------------------------------------- loop ----
void loop() {
  conectarWifi();

  if (WiFi.status() == WL_CONNECTED && (millis() - ultimoEnvio) >= INTERVALO_MS) {
    if (enviar(indice)) {
      Serial.print("Enviado: indice="); Serial.print(indice);
      Serial.print(" digito="); Serial.println(digitoDe(indice));
    }
    indice = (indice + 1) % 11;   // 0..9, invalido, y otra vez
    ultimoEnvio = millis();
  }

  delay(100);
}
