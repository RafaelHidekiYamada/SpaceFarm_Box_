# ruff: noqa: E402

import csv
import json
import os
import sys
import tempfile
from datetime import datetime
from pathlib import Path

PASTA_PROJETO = Path(__file__).resolve().parents[2]
PASTA_CODIGO = PASTA_PROJETO / "src"
if str(PASTA_CODIGO) in sys.path:
    sys.path.remove(str(PASTA_CODIGO))
sys.path.insert(0, str(PASTA_CODIGO))

import spacefarm_box as _nucleo  # noqa: E402

classificar_pressao = _nucleo.classificar_pressao
classificar_risco_estufa = _nucleo.classificar_risco_estufa
classificar_temperatura = _nucleo.classificar_temperatura
classificar_umidade_ar = _nucleo.classificar_umidade_ar
classificar_umidade_solo = _nucleo.classificar_umidade_solo
normalizar_leitura = _nucleo.normalizar_leitura

# ============================================================
# SpaceFarm Box - Aplicação Python
# Sistema de cadastro, classificação e relatório ambiental
# ============================================================

# Caminho da pasta de dados
PASTA_DADOS = PASTA_PROJETO / "data"

# Caminho do arquivo CSV principal
ARQUIVO_CSV = PASTA_DADOS / "leituras_spacefarm_box.csv"

# Caminho do arquivo JSON exportado
ARQUIVO_JSON = PASTA_DADOS / "leituras_spacefarm_box.json"

# Caminho do relatório gerado
ARQUIVO_RELATORIO = PASTA_DADOS / "relatorio_spacefarm_box.txt"


# Cabeçalho padrão do CSV
CABECALHO = [
    "id",
    "modo",
    "temperatura",
    "umidade_ar",
    "umidade_solo",
    "pressao",
    "risco"
]


def classificar_risco_final(temperatura, umidade_ar, umidade_solo, pressao):
    """Mantém a API original usando a regra canônica compartilhada."""
    return classificar_risco_estufa(
        temperatura,
        umidade_ar,
        umidade_solo,
        pressao,
    )


# ============================================================
# FUNÇÕES DE ARQUIVO
# ============================================================

def garantir_arquivo_csv():
    """
    Garante que a pasta data e o arquivo CSV existam.
    """
    PASTA_DADOS.mkdir(parents=True, exist_ok=True)

    if not ARQUIVO_CSV.exists():
        with ARQUIVO_CSV.open(mode="w", newline="", encoding="utf-8") as arquivo:
            escritor = csv.DictWriter(arquivo, fieldnames=CABECALHO)
            escritor.writeheader()


def carregar_leituras():
    """
    Lê o CSV e retorna uma lista de dicionários.
    """
    garantir_arquivo_csv()

    leituras = []
    erros = []

    try:
        with ARQUIVO_CSV.open(mode="r", newline="", encoding="utf-8-sig") as arquivo:
            leitor = csv.DictReader(arquivo)

            if leitor.fieldnames != CABECALHO:
                raise ValueError(
                    "Cabeçalho inválido. Esperado: " + ",".join(CABECALHO)
                )

            for numero_linha, linha in enumerate(leitor, start=2):
                try:
                    leituras.append(normalizar_leitura(linha, exigir_id=True))
                except ValueError as erro:
                    erros.append(f"linha {numero_linha}: {erro}")

    except FileNotFoundError:
        print("Arquivo CSV não encontrado. Um novo arquivo será criado.")
        garantir_arquivo_csv()

    except (OSError, ValueError) as erro:
        print(f"Erro ao carregar leituras: {erro}")
        return []

    if erros:
        print(f"Aviso: {len(erros)} leitura(s) inválida(s) foram ignoradas.")
        for erro in erros[:5]:
            print(f"- {erro}")
        if len(erros) > 5:
            print(f"- ... e mais {len(erros) - 5} erro(s).")

    return leituras


def salvar_leituras(leituras):
    """
    Salva a lista de leituras no CSV.
    """
    garantir_arquivo_csv()

    temporario = None
    try:
        leituras_validadas = [
            normalizar_leitura(leitura, exigir_id=True)
            for leitura in leituras
        ]

        with tempfile.NamedTemporaryFile(
            mode="w",
            newline="",
            encoding="utf-8",
            dir=PASTA_DADOS,
            prefix=".leituras_",
            suffix=".tmp",
            delete=False,
        ) as arquivo:
            temporario = Path(arquivo.name)
            escritor = csv.DictWriter(arquivo, fieldnames=CABECALHO)
            escritor.writeheader()
            escritor.writerows(leituras_validadas)

        os.replace(temporario, ARQUIVO_CSV)
        return True
    except (OSError, ValueError) as erro:
        print(f"Erro ao salvar leituras: {erro}")
        return False
    finally:
        if temporario is not None and temporario.exists():
            temporario.unlink()


def salvar_texto_atomico(caminho, conteudo):
    """Grava texto sem deixar um arquivo parcial em caso de falha."""
    caminho.parent.mkdir(parents=True, exist_ok=True)
    temporario = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=caminho.parent,
            prefix=f".{caminho.stem}_",
            suffix=".tmp",
            delete=False,
        ) as arquivo:
            temporario = Path(arquivo.name)
            arquivo.write(conteudo)
        os.replace(temporario, caminho)
    finally:
        if temporario is not None and temporario.exists():
            temporario.unlink()


# ============================================================
# FUNÇÕES DE ENTRADA E VALIDAÇÃO
# ============================================================

def ler_float(mensagem, minimo=None, maximo=None):
    """
    Lê um número decimal com validação.
    """
    while True:
        try:
            valor = float(input(mensagem).replace(",", "."))

            if minimo is not None and valor < minimo:
                print(f"Valor inválido. Digite um valor maior ou igual a {minimo}.")
                continue

            if maximo is not None and valor > maximo:
                print(f"Valor inválido. Digite um valor menor ou igual a {maximo}.")
                continue

            return valor

        except ValueError:
            print("Entrada inválida. Digite apenas números.")


def escolher_modo():
    """
    Permite escolher o modo de operação.
    """
    modos = {
        "1": "ESTUFA_LUNAR",
        "2": "BASE_REMOTA_TERRA",
        "3": "MODULO_TESTE"
    }

    while True:
        print("\nEscolha o modo de operação:")
        print("1 - ESTUFA_LUNAR")
        print("2 - BASE_REMOTA_TERRA")
        print("3 - MODULO_TESTE")

        opcao = input("Digite a opção: ").strip()

        if opcao in modos:
            return modos[opcao]

        print("Opção inválida. Tente novamente.")


# ============================================================
# FUNÇÕES DO MENU
# ============================================================

def listar_leituras():
    leituras = carregar_leituras()

    if not leituras:
        print("\nNenhuma leitura cadastrada.")
        return

    print("\n==============================")
    print("LEITURAS CADASTRADAS")
    print("==============================")

    for leitura in leituras:
        print(f"""
ID: {leitura['id']}
Modo: {leitura['modo']}
Temperatura: {leitura['temperatura']} °C
Umidade do ar: {leitura['umidade_ar']} %
Umidade do solo: {leitura['umidade_solo']} %
Pressão: {leitura['pressao']} hPa
Risco: {leitura['risco']}
------------------------------
""")


def cadastrar_leitura():
    leituras = carregar_leituras()

    if leituras:
        novo_id = max(leitura["id"] for leitura in leituras) + 1
    else:
        novo_id = 1

    print("\n==============================")
    print("CADASTRO DE NOVA LEITURA")
    print("==============================")

    modo = escolher_modo()

    temperatura = ler_float("Digite a temperatura em °C: ", minimo=-50, maximo=80)
    umidade_ar = ler_float("Digite a umidade do ar em %: ", minimo=0, maximo=100)
    umidade_solo = ler_float("Digite a umidade do solo em %: ", minimo=0, maximo=100)
    pressao = ler_float("Digite a pressão atmosférica em hPa: ", minimo=500, maximo=1300)

    risco = classificar_risco_final(
        temperatura,
        umidade_ar,
        umidade_solo,
        pressao
    )

    nova_leitura = {
        "id": novo_id,
        "modo": modo,
        "temperatura": temperatura,
        "umidade_ar": umidade_ar,
        "umidade_solo": umidade_solo,
        "pressao": pressao,
        "risco": risco
    }

    leituras.append(nova_leitura)
    if salvar_leituras(leituras):
        print("\nLeitura cadastrada com sucesso!")
        print(f"Risco calculado automaticamente: {risco}")


def gerar_relatorio():
    leituras = carregar_leituras()

    if not leituras:
        print("\nNão há dados para gerar relatório.")
        return

    total = len(leituras)

    temperaturas = [leitura["temperatura"] for leitura in leituras]
    umidades_ar = [leitura["umidade_ar"] for leitura in leituras]
    umidades_solo = [leitura["umidade_solo"] for leitura in leituras]
    pressoes = [leitura["pressao"] for leitura in leituras]

    qtd_normal = sum(1 for leitura in leituras if leitura["risco"] == "NORMAL")
    qtd_atencao = sum(1 for leitura in leituras if leitura["risco"] == "ATENCAO")
    qtd_critico = sum(1 for leitura in leituras if leitura["risco"] == "CRITICO")

    media_temperatura = sum(temperaturas) / total
    media_umidade_ar = sum(umidades_ar) / total
    media_umidade_solo = sum(umidades_solo) / total
    media_pressao = sum(pressoes) / total

    percentual_critico = (qtd_critico / total) * 100

    data_relatorio = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

    texto_relatorio = f"""
==================================================
RELATÓRIO DO SPACEFARM BOX
==================================================

Data de geração: {data_relatorio}

Total de leituras analisadas: {total}

Médias ambientais:
- Temperatura média: {media_temperatura:.2f} °C
- Umidade média do ar: {media_umidade_ar:.2f} %
- Umidade média do solo: {media_umidade_solo:.2f} %
- Pressão média: {media_pressao:.2f} hPa

Distribuição dos riscos:
- Normal: {qtd_normal}
- Atenção: {qtd_atencao}
- Crítico: {qtd_critico}

Percentual de leituras críticas: {percentual_critico:.2f} %

Interpretação:
O sistema SpaceFarm Box analisou as leituras ambientais cadastradas e classificou automaticamente os níveis de risco. Leituras classificadas como críticas indicam condições ambientais fora dos limites seguros, exigindo atenção operacional e possível acionamento de protocolos de segurança.

==================================================
"""

    print(texto_relatorio)

    try:
        salvar_texto_atomico(ARQUIVO_RELATORIO, texto_relatorio)
        print(f"Relatório salvo em: {ARQUIVO_RELATORIO}")

    except OSError as erro:
        print(f"Erro ao salvar relatório: {erro}")


def exportar_json():
    leituras = carregar_leituras()

    if not leituras:
        print("\nNão há dados para exportar.")
        return

    try:
        conteudo = json.dumps(leituras, indent=4, ensure_ascii=False) + "\n"
        salvar_texto_atomico(ARQUIVO_JSON, conteudo)
        print(f"\nArquivo JSON exportado com sucesso em: {ARQUIVO_JSON}")

    except (OSError, TypeError) as erro:
        print(f"Erro ao exportar JSON: {erro}")


def filtrar_por_risco():
    leituras = carregar_leituras()

    if not leituras:
        print("\nNenhuma leitura cadastrada.")
        return

    print("\nEscolha o risco para filtrar:")
    print("1 - NORMAL")
    print("2 - ATENCAO")
    print("3 - CRITICO")

    opcao = input("Digite a opção: ").strip()

    if opcao == "1":
        risco_escolhido = "NORMAL"
    elif opcao == "2":
        risco_escolhido = "ATENCAO"
    elif opcao == "3":
        risco_escolhido = "CRITICO"
    else:
        print("Opção inválida.")
        return

    filtradas = [
        leitura for leitura in leituras
        if leitura["risco"] == risco_escolhido
    ]

    if not filtradas:
        print(f"\nNenhuma leitura encontrada com risco {risco_escolhido}.")
        return

    print(f"\nLeituras com risco {risco_escolhido}:")

    for leitura in filtradas:
        print(f"""
ID: {leitura['id']}
Modo: {leitura['modo']}
Temperatura: {leitura['temperatura']} °C
Umidade do ar: {leitura['umidade_ar']} %
Umidade do solo: {leitura['umidade_solo']} %
Pressão: {leitura['pressao']} hPa
Risco: {leitura['risco']}
------------------------------
""")


# ============================================================
# MENU PRINCIPAL
# ============================================================

def mostrar_menu():
    print("\n====================================")
    print("SPACEFARM BOX - SISTEMA PYTHON")
    print("====================================")
    print("1 - Listar leituras")
    print("2 - Cadastrar nova leitura")
    print("3 - Gerar relatório")
    print("4 - Exportar dados para JSON")
    print("5 - Filtrar leituras por risco")
    print("0 - Sair")
    print("====================================")


def main():
    garantir_arquivo_csv()

    while True:
        mostrar_menu()

        opcao = input("Escolha uma opção: ").strip()

        if opcao == "1":
            listar_leituras()

        elif opcao == "2":
            cadastrar_leitura()

        elif opcao == "3":
            gerar_relatorio()

        elif opcao == "4":
            exportar_json()

        elif opcao == "5":
            filtrar_por_risco()

        elif opcao == "0":
            print("\nEncerrando o SpaceFarm Box. Até logo!")
            break

        else:
            print("\nOpção inválida. Tente novamente.")


if __name__ == "__main__":
    main()
