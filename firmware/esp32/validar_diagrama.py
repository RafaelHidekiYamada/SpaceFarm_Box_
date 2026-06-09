"""Valida estrutura basica e pinagem do circuito Wokwi."""

import json
import re
from pathlib import Path

PASTA = Path(__file__).resolve().parent
DIAGRAMA = PASTA / "diagram.json"
FIRMWARE = PASTA / "src" / "spacefarm_box_esp32.ino"

PINOS_ESPERADOS = {
    "DHT_PIN": [("dht1", "SDA")],
    "SOIL_PIN": [("soil1", "SIG")],
    "LIGHT_PIN": [("ldr1", "AO")],
    "SDA_PIN": [("bme1", "SDA"), ("lcd1", "SDA")],
    "SCL_PIN": [("bme1", "SCL"), ("lcd1", "SCL")],
    "RED_PIN": [("rRed", "1")],
    "GREEN_PIN": [("rGreen", "1")],
    "BLUE_PIN": [("rBlue", "1")],
    "BUZZER_PIN": [("buzzer1", "1")],
    "MODE_BUTTON_PIN": [("btnMode", "2.r")],
    "PROFILE_BUTTON_PIN": [("btnProfile", "2.r")],
    "CONTROL_BUTTON_PIN": [("btnControl", "2.r")],
    "PUMP_RELAY_PIN": [("relayPump", "IN")],
    "FAN_RELAY_PIN": [("relayFan", "IN")],
    "LIGHT_RELAY_PIN": [("relayLight", "IN")],
}

RELES = ("relayPump", "relayFan", "relayLight")


def extrair_pinos_firmware(texto):
    encontrados = re.findall(
        r"constexpr uint8_t ([A-Z_]+) = (\d+);",
        texto,
    )
    return {nome: int(pino) for nome, pino in encontrados}


def conexoes_normalizadas(diagrama):
    return {
        frozenset((origem, destino))
        for origem, destino, *_ in diagrama["connections"]
    }


def validar():
    diagrama = json.loads(DIAGRAMA.read_text(encoding="utf-8"))
    firmware = FIRMWARE.read_text(encoding="utf-8")
    pinos = extrair_pinos_firmware(firmware)
    conexoes = conexoes_normalizadas(diagrama)
    partes = {parte["id"]: parte for parte in diagrama["parts"]}

    erros = []
    if len(partes) != len(diagrama["parts"]):
        erros.append("Existem IDs de componentes duplicados.")

    for constante, alvos in PINOS_ESPERADOS.items():
        if constante not in pinos:
            erros.append(f"Constante ausente no firmware: {constante}")
            continue
        for componente, terminal in alvos:
            conexao = frozenset((f"esp:{pinos[constante]}", f"{componente}:{terminal}"))
            if conexao not in conexoes:
                erros.append(
                    f"Pinagem divergente: {constante}=GPIO{pinos[constante]} "
                    f"nao esta ligado a {componente}:{terminal}."
                )

    pinos_usados = [pinos[nome] for nome in PINOS_ESPERADOS if nome in pinos]
    if len(pinos_usados) != len(set(pinos_usados)):
        erros.append("Existem GPIOs duplicados entre as constantes controladas.")

    for rele in RELES:
        if rele not in partes:
            erros.append(f"Rele ausente: {rele}")
        elif partes[rele].get("attrs", {}).get("transistor") != "pnp":
            erros.append(f"{rele} deve usar transistor pnp para acionamento em nivel alto.")

    for origem, destino, *_ in diagrama["connections"]:
        for endpoint in (origem, destino):
            componente = endpoint.split(":", 1)[0]
            if componente not in partes:
                erros.append(f"Conexao referencia componente ausente: {endpoint}")

    if erros:
        raise ValueError("\n".join(erros))

    return {
        "componentes": len(diagrama["parts"]),
        "conexoes": len(diagrama["connections"]),
        "pinos_controlados_validados": len(PINOS_ESPERADOS),
        "conexoes_de_pinos_validadas": sum(len(alvos) for alvos in PINOS_ESPERADOS.values()),
    }


if __name__ == "__main__":
    resultado = validar()
    print("Diagrama SpaceFarm Box valido:")
    for chave, valor in resultado.items():
        print(f"- {chave}: {valor}")
