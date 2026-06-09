#include <Adafruit_BME280.h>
#include <DHT.h>
#include <LiquidCrystal_I2C.h>
#include <Wire.h>
#include <math.h>

// SpaceFarm Box - agricultura espacial
// O risco ambiental permanece compativel com o nucleo Python/cloud.
// O risco operacional adiciona luz, sensores e falhas da box.

constexpr uint8_t DHT_PIN = 4;
constexpr uint8_t DHT_TYPE = DHT22;
constexpr uint8_t SOIL_PIN = 34;
constexpr uint8_t LIGHT_PIN = 35;
constexpr uint8_t SDA_PIN = 21;
constexpr uint8_t SCL_PIN = 22;

constexpr uint8_t RED_PIN = 25;
constexpr uint8_t GREEN_PIN = 26;
constexpr uint8_t BLUE_PIN = 27;
constexpr uint8_t BUZZER_PIN = 14;

constexpr uint8_t MODE_BUTTON_PIN = 13;
constexpr uint8_t PROFILE_BUTTON_PIN = 18;
constexpr uint8_t CONTROL_BUTTON_PIN = 19;

constexpr uint8_t PUMP_RELAY_PIN = 32;
constexpr uint8_t FAN_RELAY_PIN = 33;
constexpr uint8_t LIGHT_RELAY_PIN = 23;

constexpr unsigned long SENSOR_INTERVAL_MS = 2500;
constexpr unsigned long DISPLAY_INTERVAL_MS = 2000;
constexpr unsigned long BUTTON_DEBOUNCE_MS = 220;

constexpr float LDR_GAMMA = 0.7;
constexpr float LDR_RL10_KOHM = 50.0;
constexpr float ADC_VOLTAGE = 3.3;

constexpr int NORMAL = 0;
constexpr int ATENCAO = 1;
constexpr int CRITICO = 2;

const char* const MODOS[] = {
  "ESTUFA_LUNAR",
  "BASE_REMOTA_TERRA",
  "MODULO_TESTE"
};
constexpr size_t QUANTIDADE_MODOS = sizeof(MODOS) / sizeof(MODOS[0]);

const char* const NOMES_OXIDOS[] = {
  "SiO2", "TiO2", "Al2O3", "Cr2O3", "FeO", "MnO",
  "MgO", "CaO", "Na2O", "K2O", "P2O5"
};

struct PerfilSubstrato {
  const char* id;
  const char* amostra;
  const char* maturidade;
  float oxidos[11];
  int degsDia20;
  float indiceEstresse;
};

const PerfilSubstrato PERFIS[] = {
  {
    "JSC1A", "JSC-1A", "NAO_APLICAVEL",
    {49.1, 1.48, 15.5, NAN, 9.81, 0.18, 8.48, 10.1, 2.46, 0.85, 0.61},
    0, 0.0
  },
  {
    "APOLLO_11", "10084", "MADURO",
    {42.1, 7.8, 13.7, 0.30, 15.8, 0.20, 7.9, 12.0, 0.50, 0.10, 0.10},
    465, 85.12
  },
  {
    "APOLLO_12", "12070", "SUBMADURO",
    {46.6, 3.6, 14.2, 0.35, 15.4, 0.22, 9.7, 10.4, 0.43, 0.24, NAN},
    265, 53.88
  },
  {
    "APOLLO_17", "70051", "IMATURO",
    {42.2, 5.09, 15.7, NAN, 12.4, 0.15, 10.3, 11.5, 0.24, 0.07, NAN},
    113, 47.23
  }
};
constexpr size_t QUANTIDADE_PERFIS = sizeof(PERFIS) / sizeof(PERFIS[0]);

// Curvas geradas pelo modelo RandomForest validado por placa.
// Colunas: dias 4 a 20. Linhas seguem a ordem de PERFIS.
const float CURVAS_DIAMETRO_MM[4][17] = {
  {2.620, 3.208, 3.616, 5.405, 6.268, 7.155, 7.667, 9.559, 12.060,
   12.160, 16.558, 18.260, 18.808, 19.623, 19.619, 19.714, 19.724},
  {1.773, 2.461, 2.730, 3.158, 3.544, 3.606, 3.657, 3.837, 3.994,
   3.999, 4.546, 4.705, 4.794, 4.958, 5.012, 4.942, 4.933},
  {2.003, 2.527, 2.957, 3.471, 3.779, 4.105, 4.501, 5.047, 5.277,
   5.277, 6.153, 7.181, 8.266, 9.186, 9.382, 9.479, 9.399},
  {2.082, 2.770, 3.179, 3.495, 3.790, 4.087, 4.403, 4.751, 5.051,
   5.055, 6.124, 7.061, 7.597, 7.799, 7.762, 7.669, 7.240}
};

struct Leituras {
  float temperaturaDht = NAN;
  float umidadeDht = NAN;
  float temperaturaBme = NAN;
  float umidadeBme = NAN;
  float temperatura = NAN;
  float umidadeAr = NAN;
  float pressao = NAN;
  float luminosidadeLux = NAN;
  int umidadeSolo = 0;
  bool dhtOk = false;
  bool bmeOk = false;
  bool luzOk = false;
  bool sensoresDivergentes = false;
  bool pressaoSimulada = false;
};

struct Atuadores {
  bool bomba = false;
  bool ventilador = false;
  bool luzCultivo = false;
};

DHT dht(DHT_PIN, DHT_TYPE);
Adafruit_BME280 bme;
LiquidCrystal_I2C lcd(0x27, 16, 2);

Leituras leituras;
Atuadores atuadores;

bool bmeEncontrado = false;
bool controleAutomatico = true;
int modoAtual = 0;
int perfilAtual = 3;
int diaCultivo = 20;
int riscoAmbiental = CRITICO;
int riscoOperacional = CRITICO;
int paginaDisplay = 0;
uint32_t idLeitura = 1;

unsigned long ultimaLeitura = 0;
unsigned long ultimaAtualizacaoDisplay = 0;
unsigned long ultimaAcaoModo = 0;
unsigned long ultimaAcaoPerfil = 0;
unsigned long ultimaAcaoControle = 0;
unsigned long pulsoBombaAte = 0;
unsigned long pulsoVentiladorAte = 0;
unsigned long pulsoLuzAte = 0;
bool ultimoBotaoModo = HIGH;
bool ultimoBotaoPerfil = HIGH;
bool ultimoBotaoControle = HIGH;

int maiorNivel(int primeiro, int segundo) {
  return primeiro > segundo ? primeiro : segundo;
}

const char* textoNivel(int nivel) {
  if (nivel == NORMAL) {
    return "NORMAL";
  }
  if (nivel == ATENCAO) {
    return "ATENCAO";
  }
  return "CRITICO";
}

const char* textoLigado(bool estado) {
  return estado ? "ON" : "OFF";
}

bool pulsoAtivo(unsigned long instanteFinal) {
  return instanteFinal != 0 &&
         static_cast<long>(instanteFinal - millis()) > 0;
}

bool bombaAtiva() {
  return atuadores.bomba || pulsoAtivo(pulsoBombaAte);
}

bool ventiladorAtivo() {
  return atuadores.ventilador || pulsoAtivo(pulsoVentiladorAte);
}

bool luzAtiva() {
  return atuadores.luzCultivo || pulsoAtivo(pulsoLuzAte);
}

const char* faseCultivo(int dia) {
  if (dia == 0) {
    return "PLANTIO";
  }
  if (dia == 1) {
    return "IMBIBICAO";
  }
  if (dia <= 3) {
    return "GERMINACAO";
  }
  if (dia <= 7) {
    return "PLANTULA";
  }
  if (dia <= 14) {
    return "EXPANSAO_FOLIAR";
  }
  return "ROSETA_ESTRESSE";
}

float diametroPrevistoMm() {
  if (diaCultivo < 4 || diaCultivo > 20) {
    return NAN;
  }
  return CURVAS_DIAMETRO_MM[perfilAtual][diaCultivo - 4];
}

void escreverLinhaLcd(uint8_t linha, String texto) {
  if (texto.length() > 16) {
    texto = texto.substring(0, 16);
  }
  while (texto.length() < 16) {
    texto += " ";
  }
  lcd.setCursor(0, linha);
  lcd.print(texto);
}

void setRGB(bool vermelho, bool verde, bool azul) {
  digitalWrite(RED_PIN, vermelho ? HIGH : LOW);
  digitalWrite(GREEN_PIN, verde ? HIGH : LOW);
  digitalWrite(BLUE_PIN, azul ? HIGH : LOW);
}

void aplicarAlertas(int risco) {
  if (risco == NORMAL) {
    setRGB(false, true, false);
    noTone(BUZZER_PIN);
    return;
  }
  if (risco == ATENCAO) {
    setRGB(true, true, false);
    noTone(BUZZER_PIN);
    return;
  }
  setRGB(true, false, false);
  tone(BUZZER_PIN, 1200);
}

void aplicarSaidas() {
  digitalWrite(PUMP_RELAY_PIN, bombaAtiva() ? HIGH : LOW);
  digitalWrite(FAN_RELAY_PIN, ventiladorAtivo() ? HIGH : LOW);
  digitalWrite(LIGHT_RELAY_PIN, luzAtiva() ? HIGH : LOW);
}

int classificarTemperatura(float temperatura) {
  if (temperatura < 15 || temperatura > 34) {
    return CRITICO;
  }
  if (temperatura < 18 || temperatura > 28) {
    return ATENCAO;
  }
  return NORMAL;
}

int classificarUmidadeAr(float umidade) {
  if (umidade < 30 || umidade > 80) {
    return CRITICO;
  }
  if (umidade < 40 || umidade > 70) {
    return ATENCAO;
  }
  return NORMAL;
}

int classificarUmidadeSolo(int umidade) {
  if (umidade < 25 || umidade > 85) {
    return CRITICO;
  }
  if (umidade < 40 || umidade > 70) {
    return ATENCAO;
  }
  return NORMAL;
}

int classificarPressao(float pressao) {
  if (pressao < 900 || pressao > 1100) {
    return CRITICO;
  }
  if (pressao < 950 || pressao > 1050) {
    return ATENCAO;
  }
  return NORMAL;
}

int classificarLuminosidade(float lux) {
  if (lux < 100 || lux > 50000) {
    return CRITICO;
  }
  if (lux < 300 || lux > 25000) {
    return ATENCAO;
  }
  return NORMAL;
}

int calcularRiscoAmbiental() {
  int niveis[] = {
    classificarTemperatura(leituras.temperatura),
    classificarUmidadeAr(leituras.umidadeAr),
    classificarUmidadeSolo(leituras.umidadeSolo),
    classificarPressao(leituras.pressao)
  };
  int quantidadeAtencao = 0;
  for (int nivel : niveis) {
    if (nivel == CRITICO) {
      return CRITICO;
    }
    if (nivel == ATENCAO) {
      quantidadeAtencao++;
    }
  }
  if (quantidadeAtencao >= 2) {
    return CRITICO;
  }
  return quantidadeAtencao == 1 ? ATENCAO : NORMAL;
}

int calcularSaudeSensores() {
  if ((!leituras.dhtOk && !leituras.bmeOk) || leituras.pressaoSimulada) {
    return CRITICO;
  }
  if (!leituras.dhtOk || !leituras.bmeOk || !leituras.luzOk ||
      leituras.sensoresDivergentes) {
    return ATENCAO;
  }
  return NORMAL;
}

float lerLuminosidadeLux() {
  int leitura = constrain(analogRead(LIGHT_PIN), 1, 4094);
  float tensao = leitura / 4095.0 * ADC_VOLTAGE;
  float resistencia = 10000.0 * tensao / (ADC_VOLTAGE - tensao);
  float fator = LDR_RL10_KOHM * 1000.0 * pow(10.0, LDR_GAMMA);
  return pow(fator / resistencia, 1.0 / LDR_GAMMA);
}

void lerSensores() {
  leituras.temperaturaDht = dht.readTemperature();
  leituras.umidadeDht = dht.readHumidity();
  leituras.dhtOk = isfinite(leituras.temperaturaDht) &&
                   isfinite(leituras.umidadeDht);

  if (bmeEncontrado) {
    leituras.temperaturaBme = bme.readTemperature();
    leituras.umidadeBme = bme.readHumidity();
    leituras.pressao = bme.readPressure() / 100.0F;
    leituras.bmeOk = isfinite(leituras.temperaturaBme) &&
                    isfinite(leituras.umidadeBme) &&
                    isfinite(leituras.pressao) &&
                    leituras.pressao > 0;
  } else {
    leituras.bmeOk = false;
  }

  if (leituras.dhtOk && leituras.bmeOk) {
    leituras.temperatura =
      (leituras.temperaturaDht + leituras.temperaturaBme) / 2.0;
    leituras.umidadeAr = (leituras.umidadeDht + leituras.umidadeBme) / 2.0;
    leituras.sensoresDivergentes =
      fabs(leituras.temperaturaDht - leituras.temperaturaBme) > 3.0 ||
      fabs(leituras.umidadeDht - leituras.umidadeBme) > 15.0;
  } else if (leituras.dhtOk) {
    leituras.temperatura = leituras.temperaturaDht;
    leituras.umidadeAr = leituras.umidadeDht;
    leituras.sensoresDivergentes = false;
  } else if (leituras.bmeOk) {
    leituras.temperatura = leituras.temperaturaBme;
    leituras.umidadeAr = leituras.umidadeBme;
    leituras.sensoresDivergentes = false;
  } else {
    leituras.temperatura = 80.0;
    leituras.umidadeAr = 0.0;
    leituras.sensoresDivergentes = false;
  }

  if (!leituras.bmeOk) {
    leituras.pressao = 1013.25;
    leituras.pressaoSimulada = true;
  } else {
    leituras.pressaoSimulada = false;
  }

  int leituraSoloBruta = analogRead(SOIL_PIN);
  leituras.umidadeSolo = constrain(map(leituraSoloBruta, 0, 4095, 0, 100), 0, 100);

  leituras.luminosidadeLux = lerLuminosidadeLux();
  leituras.luzOk = isfinite(leituras.luminosidadeLux) &&
                   leituras.luminosidadeLux >= 0;
  if (!leituras.luzOk) {
    leituras.luminosidadeLux = 0;
  }
}

void atualizarControleAutomatico() {
  if (!controleAutomatico) {
    return;
  }

  if (leituras.umidadeSolo < 40) {
    atuadores.bomba = true;
  } else if (leituras.umidadeSolo > 55) {
    atuadores.bomba = false;
  }

  if (leituras.temperatura > 28 || leituras.umidadeAr > 70) {
    atuadores.ventilador = true;
  } else if (leituras.temperatura < 26 && leituras.umidadeAr < 65) {
    atuadores.ventilador = false;
  }

  if (leituras.luminosidadeLux < 500) {
    atuadores.luzCultivo = true;
  } else if (leituras.luminosidadeLux > 900) {
    atuadores.luzCultivo = false;
  }

  aplicarSaidas();
}

bool botaoPressionado(
  uint8_t pin,
  bool& estadoAnterior,
  unsigned long& ultimaAcao
) {
  bool estadoAtual = digitalRead(pin);
  bool pressionado = estadoAtual == LOW &&
                     estadoAnterior == HIGH &&
                     millis() - ultimaAcao > BUTTON_DEBOUNCE_MS;
  if (pressionado) {
    ultimaAcao = millis();
  }
  estadoAnterior = estadoAtual;
  return pressionado;
}

void verificarBotoes() {
  if (botaoPressionado(
        MODE_BUTTON_PIN, ultimoBotaoModo, ultimaAcaoModo)) {
    modoAtual = (modoAtual + 1) % QUANTIDADE_MODOS;
    Serial.print("Modo alterado: ");
    Serial.println(MODOS[modoAtual]);
  }

  if (botaoPressionado(
        PROFILE_BUTTON_PIN, ultimoBotaoPerfil, ultimaAcaoPerfil)) {
    perfilAtual = (perfilAtual + 1) % QUANTIDADE_PERFIS;
    Serial.print("Perfil alterado: ");
    Serial.println(PERFIS[perfilAtual].id);
  }

  if (botaoPressionado(
        CONTROL_BUTTON_PIN, ultimoBotaoControle, ultimaAcaoControle)) {
    controleAutomatico = !controleAutomatico;
    Serial.print("Controle: ");
    Serial.println(controleAutomatico ? "AUTOMATICO" : "MANUAL");
  }
}

void mostrarAjuda() {
  Serial.println("Comandos:");
  Serial.println("  STATUS | AJUDA");
  Serial.println("  PERFIL=JSC1A|APOLLO_11|APOLLO_12|APOLLO_17");
  Serial.println("  DIA=0..20 | AUTO=ON|OFF");
  Serial.println("  BOMBA=ON|OFF | VENTILADOR=ON|OFF | LUZ=ON|OFF");
  Serial.println("  PULSO_BOMBA=1..60 | PULSO_VENT=1..120 | PULSO_LUZ=1..900");
}

void imprimirAckComando(
  const String& comando,
  const char* status,
  const char* atuador,
  bool estado,
  int duracaoSegundos,
  const char* mensagem
) {
  Serial.print("{\"tipo\":\"ACK_COMANDO\",\"comando\":\"");
  Serial.print(comando);
  Serial.print("\",\"status\":\"");
  Serial.print(status);
  Serial.print("\",\"atuador\":\"");
  Serial.print(atuador);
  Serial.print("\",\"estado\":");
  Serial.print(estado ? "true" : "false");
  Serial.print(",\"duracao_s\":");
  Serial.print(duracaoSegundos);
  Serial.print(",\"mensagem\":\"");
  Serial.print(mensagem);
  Serial.println("\"}");
}

bool comandoPulso(
  const String& comando,
  const char* nome,
  const char* atuador,
  unsigned long& instanteFinal,
  int duracaoMaxima
) {
  String prefixo = String(nome) + "=";
  if (!comando.startsWith(prefixo)) {
    return false;
  }

  String valor = comando.substring(prefixo.length());
  int duracao = valor.toInt();
  if ((duracao == 0 && valor != "0") || duracao < 1 || duracao > duracaoMaxima) {
    imprimirAckComando(
      comando,
      "REJEITADO",
      atuador,
      false,
      0,
      "DURACAO_INVALIDA"
    );
    return true;
  }

  instanteFinal = millis() + static_cast<unsigned long>(duracao) * 1000UL;
  aplicarSaidas();
  imprimirAckComando(
    comando,
    "ACEITO",
    atuador,
    true,
    duracao,
    "PULSO_INICIADO"
  );
  return true;
}

bool comandoEstado(const String& comando, const char* nome, bool& destino) {
  String prefixo = String(nome) + "=";
  if (!comando.startsWith(prefixo)) {
    return false;
  }
  if (controleAutomatico) {
    Serial.println("Comando manual bloqueado. Use AUTO=OFF primeiro.");
    return true;
  }
  String valor = comando.substring(prefixo.length());
  if (valor == "ON") {
    destino = true;
  } else if (valor == "OFF") {
    destino = false;
  } else {
    Serial.println("Valor invalido. Use ON ou OFF.");
    return true;
  }
  aplicarSaidas();
  Serial.print(nome);
  Serial.print(": ");
  Serial.println(textoLigado(destino));
  return true;
}

void verificarComandosSerial() {
  if (!Serial.available()) {
    return;
  }

  String comando = Serial.readStringUntil('\n');
  comando.trim();
  comando.toUpperCase();
  if (comando.length() == 0) {
    return;
  }

  if (comando == "AJUDA") {
    mostrarAjuda();
    return;
  }
  if (comando == "STATUS") {
    ultimaLeitura = 0;
    return;
  }
  if (comando.startsWith("PERFIL=")) {
    String solicitado = comando.substring(7);
    for (size_t i = 0; i < QUANTIDADE_PERFIS; i++) {
      if (solicitado.equals(PERFIS[i].id)) {
        perfilAtual = i;
        Serial.print("Perfil selecionado: ");
        Serial.println(PERFIS[i].id);
        return;
      }
    }
    Serial.println("Perfil invalido.");
    return;
  }
  if (comando.startsWith("DIA=")) {
    String valor = comando.substring(4);
    int dia = valor.toInt();
    if ((dia == 0 && valor != "0") || dia < 0 || dia > 20) {
      Serial.println("Dia invalido. Use um inteiro entre 0 e 20.");
      return;
    }
    diaCultivo = dia;
    Serial.print("Dia de cultivo: ");
    Serial.println(diaCultivo);
    return;
  }
  if (comando == "AUTO=ON") {
    controleAutomatico = true;
    atualizarControleAutomatico();
    Serial.println("Controle automatico ativado.");
    return;
  }
  if (comando == "AUTO=OFF") {
    controleAutomatico = false;
    Serial.println("Controle manual ativado.");
    return;
  }
  if (comandoPulso(comando, "PULSO_BOMBA", "pump", pulsoBombaAte, 60) ||
      comandoPulso(comando, "PULSO_VENT", "fan", pulsoVentiladorAte, 120) ||
      comandoPulso(comando, "PULSO_LUZ", "light", pulsoLuzAte, 900)) {
    return;
  }
  if (comandoEstado(comando, "BOMBA", atuadores.bomba) ||
      comandoEstado(comando, "VENTILADOR", atuadores.ventilador) ||
      comandoEstado(comando, "LUZ", atuadores.luzCultivo)) {
    return;
  }
  Serial.println("Comando desconhecido. Digite AJUDA.");
}

void imprimirFloatJson(float valor, int casas) {
  if (!isfinite(valor)) {
    Serial.print("null");
  } else {
    Serial.print(valor, casas);
  }
}

void imprimirTelemetriaJson() {
  const PerfilSubstrato& perfil = PERFIS[perfilAtual];
  Serial.print("{\"id\":");
  Serial.print(idLeitura);
  Serial.print(",\"uptime_ms\":");
  Serial.print(millis());
  Serial.print(",\"modo\":\"");
  Serial.print(MODOS[modoAtual]);
  Serial.print("\",\"corpo_celeste\":\"LUA");
  Serial.print("\",\"semente\":\"ARABIDOPSIS_THALIANA_COL0");
  Serial.print("\",\"substrato\":\"");
  Serial.print(perfil.id);
  Serial.print("\",\"dia_cultivo\":");
  Serial.print(diaCultivo);
  Serial.print(",\"fase_cultivo\":\"");
  Serial.print(faseCultivo(diaCultivo));
  Serial.print("\",\"diametro_previsto_mm\":");
  imprimirFloatJson(diametroPrevistoMm(), 3);
  Serial.print(",\"temperatura\":");
  imprimirFloatJson(leituras.temperatura, 1);
  Serial.print(",\"umidade_ar\":");
  imprimirFloatJson(leituras.umidadeAr, 1);
  Serial.print(",\"umidade_solo\":");
  Serial.print(leituras.umidadeSolo);
  Serial.print(",\"pressao\":");
  imprimirFloatJson(leituras.pressao, 1);
  Serial.print(",\"luminosidade_lux\":");
  imprimirFloatJson(leituras.luminosidadeLux, 1);
  Serial.print(",\"risco\":\"");
  Serial.print(textoNivel(riscoAmbiental));
  Serial.print("\",\"risco_operacional\":\"");
  Serial.print(textoNivel(riscoOperacional));
  Serial.print("\",\"controle_automatico\":");
  Serial.print(controleAutomatico ? "true" : "false");
  Serial.print(",\"atuadores\":{\"bomba\":");
  Serial.print(bombaAtiva() ? "true" : "false");
  Serial.print(",\"ventilador\":");
  Serial.print(ventiladorAtivo() ? "true" : "false");
  Serial.print(",\"luz_cultivo\":");
  Serial.print(luzAtiva() ? "true" : "false");
  Serial.print("},\"sensores\":{\"dht22_ok\":");
  Serial.print(leituras.dhtOk ? "true" : "false");
  Serial.print(",\"bme280_ok\":");
  Serial.print(leituras.bmeOk ? "true" : "false");
  Serial.print(",\"ldr_ok\":");
  Serial.print(leituras.luzOk ? "true" : "false");
  Serial.print(",\"sensor_luz_tipo\":\"LDR_LUX_NAO_PPFD\"");
  Serial.print(",\"divergencia_temperatura_umidade\":");
  Serial.print(leituras.sensoresDivergentes ? "true" : "false");
  Serial.print(",\"pressao_origem\":\"");
  Serial.print(leituras.pressaoSimulada ? "SIMULADA" : "SENSOR_BME280");
  Serial.print("\",\"co2_disponivel\":false,\"radiacao_disponivel\":false}");
  Serial.print(",\"redundancia\":{\"temperatura_dht22\":");
  imprimirFloatJson(leituras.temperaturaDht, 1);
  Serial.print(",\"temperatura_bme280\":");
  imprimirFloatJson(leituras.temperaturaBme, 1);
  Serial.print(",\"umidade_dht22\":");
  imprimirFloatJson(leituras.umidadeDht, 1);
  Serial.print(",\"umidade_bme280\":");
  imprimirFloatJson(leituras.umidadeBme, 1);
  Serial.print("},\"perfil_solo\":{\"amostra\":\"");
  Serial.print(perfil.amostra);
  Serial.print("\",\"maturidade\":\"");
  Serial.print(perfil.maturidade);
  Serial.print("\",\"degs_dia20\":");
  Serial.print(perfil.degsDia20);
  Serial.print(",\"indice_estresse_dia20\":");
  Serial.print(perfil.indiceEstresse, 2);
  Serial.print(",\"composicao_oxidos_pct\":{");
  for (size_t i = 0; i < 11; i++) {
    if (i > 0) {
      Serial.print(",");
    }
    Serial.print("\"");
    Serial.print(NOMES_OXIDOS[i]);
    Serial.print("\":");
    imprimirFloatJson(perfil.oxidos[i], 2);
  }
  Serial.print("}},\"modelo_crescimento\":{\"versao\":\"RF_PLACAS_2026_06\"");
  Serial.print(",\"origem\":\"MODELO_VALIDADO_POR_PLACA\"");
  Serial.print(",\"mae_mm\":1.663,\"r2\":0.750}");
  Serial.print(",\"referencia_externa\":{\"ambiente_cultivo\":\"HABITAT_PRESSURIZADO\"");
  Serial.print(",\"pressao_lunar\":\"QUASE_VACUO\"");
  Serial.print(",\"atmosfera\":\"EXOSFERA_MUITO_TENUE\"");
  Serial.print(",\"gases_principais\":[\"HELIO\",\"NEONIO\",\"ARGONIO\"]");
  Serial.print(",\"gravidade_relativa_terra\":0.165");
  Serial.print(",\"temperatura_superficie_c_min\":-173");
  Serial.println(",\"temperatura_superficie_c_max\":127}}");
}

void imprimirResumoHumano() {
  Serial.println();
  Serial.println("=== SPACEFARM BOX ===");
  Serial.print("Perfil: ");
  Serial.print(PERFIS[perfilAtual].id);
  Serial.print(" | Dia: ");
  Serial.print(diaCultivo);
  Serial.print(" | Fase: ");
  Serial.println(faseCultivo(diaCultivo));
  Serial.print("T/H/P: ");
  Serial.print(leituras.temperatura, 1);
  Serial.print(" C / ");
  Serial.print(leituras.umidadeAr, 1);
  Serial.print(" % / ");
  Serial.print(leituras.pressao, 1);
  Serial.println(" hPa");
  Serial.print("Solo/Luz: ");
  Serial.print(leituras.umidadeSolo);
  Serial.print(" % / ");
  Serial.print(leituras.luminosidadeLux, 0);
  Serial.println(" lx");
  Serial.print("Risco ambiental/operacional: ");
  Serial.print(textoNivel(riscoAmbiental));
  Serial.print(" / ");
  Serial.println(textoNivel(riscoOperacional));
  Serial.print("Bomba/Vent/Luz: ");
  Serial.print(textoLigado(bombaAtiva()));
  Serial.print("/");
  Serial.print(textoLigado(ventiladorAtivo()));
  Serial.print("/");
  Serial.println(textoLigado(luzAtiva()));
  imprimirTelemetriaJson();
}

void atualizarDisplay() {
  if (millis() - ultimaAtualizacaoDisplay < DISPLAY_INTERVAL_MS) {
    return;
  }
  ultimaAtualizacaoDisplay = millis();
  paginaDisplay = (paginaDisplay + 1) % 4;

  if (paginaDisplay == 0) {
    escreverLinhaLcd(
      0,
      "T:" + String(leituras.temperatura, 1) +
      " H:" + String(leituras.umidadeAr, 0) + "%"
    );
    escreverLinhaLcd(
      1,
      "Solo:" + String(leituras.umidadeSolo) +
      "% " + textoNivel(riscoOperacional)
    );
  } else if (paginaDisplay == 1) {
    escreverLinhaLcd(0, "Luz:" + String(leituras.luminosidadeLux, 0) + " lx");
    escreverLinhaLcd(1, "P:" + String(leituras.pressao, 0) + " hPa");
  } else if (paginaDisplay == 2) {
    escreverLinhaLcd(
      0,
      String(PERFIS[perfilAtual].id) + " D" + String(diaCultivo)
    );
    float diametro = diametroPrevistoMm();
    escreverLinhaLcd(
      1,
      isfinite(diametro)
        ? "Roseta:" + String(diametro, 1) + "mm"
        : String(faseCultivo(diaCultivo))
    );
  } else {
    escreverLinhaLcd(0, controleAutomatico ? "CTRL AUTOMATICO" : "CTRL MANUAL");
    escreverLinhaLcd(
      1,
      "B" + String(bombaAtiva() ? 1 : 0) +
      " V" + String(ventiladorAtivo() ? 1 : 0) +
      " L" + String(luzAtiva() ? 1 : 0)
    );
  }
}

void realizarCiclo() {
  lerSensores();
  riscoAmbiental = calcularRiscoAmbiental();

  int riscoLuz = leituras.luzOk
    ? classificarLuminosidade(leituras.luminosidadeLux)
    : ATENCAO;
  riscoOperacional = maiorNivel(
    riscoAmbiental,
    maiorNivel(riscoLuz, calcularSaudeSensores())
  );

  atualizarControleAutomatico();
  aplicarAlertas(riscoOperacional);
  imprimirResumoHumano();
  idLeitura++;
}

void setup() {
  Serial.begin(115200);
  Serial.setTimeout(25);

  pinMode(SOIL_PIN, INPUT);
  pinMode(LIGHT_PIN, INPUT);
  pinMode(RED_PIN, OUTPUT);
  pinMode(GREEN_PIN, OUTPUT);
  pinMode(BLUE_PIN, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(MODE_BUTTON_PIN, INPUT_PULLUP);
  pinMode(PROFILE_BUTTON_PIN, INPUT_PULLUP);
  pinMode(CONTROL_BUTTON_PIN, INPUT_PULLUP);
  pinMode(PUMP_RELAY_PIN, OUTPUT);
  pinMode(FAN_RELAY_PIN, OUTPUT);
  pinMode(LIGHT_RELAY_PIN, OUTPUT);

  analogReadResolution(12);
  aplicarSaidas();
  setRGB(false, false, false);
  noTone(BUZZER_PIN);

  dht.begin();
  Wire.begin(SDA_PIN, SCL_PIN);
  bmeEncontrado = bme.begin(0x76) || bme.begin(0x77);

  lcd.init();
  lcd.backlight();
  escreverLinhaLcd(0, "SpaceFarm Box");
  escreverLinhaLcd(1, "Iniciando box...");

  Serial.println();
  Serial.println("SpaceFarm Box - agricultura espacial");
  Serial.print("BME280: ");
  Serial.println(bmeEncontrado ? "OK" : "AUSENTE");
  mostrarAjuda();

  delay(1200);
  realizarCiclo();
  ultimaLeitura = millis();
}

void loop() {
  verificarBotoes();
  verificarComandosSerial();
  aplicarSaidas();
  atualizarDisplay();

  if (millis() - ultimaLeitura >= SENSOR_INTERVAL_MS) {
    ultimaLeitura = millis();
    realizarCiclo();
  }
}
