#!/usr/bin/env python3
"""
SpaceFarm Box — Integração Python + Oracle Database
Disciplina: Cognitive Data Science — Global Solution 2026.1
Grupo:
    Arthur Lins Ocanha       RM 570110
    Lethícia Dias Pereira    RM 571431
    Rafael Hideki Yamada     RM 571041

Uso:
    # Configurar variáveis de ambiente antes de executar:
    export ORACLE_USER=spacefarm_app
    export ORACLE_PASSWORD=sua_senha
    export ORACLE_DSN=localhost:1521/XE

    python deliverables/oracle/spacefarm_oracle.py
"""

import os
import sys
from datetime import datetime

import oracledb

# ---------- Configuração via variáveis de ambiente ----------
ORACLE_USER = os.getenv("ORACLE_USER")
ORACLE_PASSWORD = os.getenv("ORACLE_PASSWORD")
ORACLE_DSN = os.getenv("ORACLE_DSN")


# ---------- Conexão ----------

def conectar_oracle():
    """Conecta ao Oracle Database em thin mode (sem Oracle Client).

    Returns:
        oracledb.Connection: conexão ativa

    Raises:
        ConnectionError: se a conexão falhar
    """
    configuracao = {
        "ORACLE_USER": ORACLE_USER,
        "ORACLE_PASSWORD": ORACLE_PASSWORD,
        "ORACLE_DSN": ORACLE_DSN,
    }
    ausentes = [nome for nome, valor in configuracao.items() if not valor]
    if ausentes:
        raise ConnectionError(
            "Variáveis de ambiente obrigatórias ausentes: " + ", ".join(ausentes)
        )

    try:
        conn = oracledb.connect(
            user=ORACLE_USER,
            password=ORACLE_PASSWORD,
            dsn=ORACLE_DSN
        )
        return conn
    except oracledb.DatabaseError as e:
        raise ConnectionError(f"Falha ao conectar ao Oracle ({ORACLE_DSN}): {e}") from e


# ---------- Formatação ----------

def formatar_tabela(colunas, linhas, titulo):
    """Formata lista de tuplas como tabela ASCII com título.

    Args:
        colunas (list[str]): nomes das colunas
        linhas  (list[tuple]): linhas retornadas pelo cursor.fetchall()
        titulo  (str): título exibido acima da tabela

    Returns:
        str: tabela formatada pronta para print
    """
    larguras = [len(c) for c in colunas]
    for linha in linhas:
        for i, val in enumerate(linha):
            larguras[i] = max(larguras[i], len(str(val) if val is not None else ""))

    sep    = "+" + "+".join("-" * (w + 2) for w in larguras) + "+"
    header = "|" + "|".join(f" {c:<{w}} " for c, w in zip(colunas, larguras)) + "|"

    linhas_fmt = []
    for linha in linhas:
        células = []
        for val, w in zip(linha, larguras):
            células.append(f" {str(val) if val is not None else '':<{w}} ")
        linhas_fmt.append("|" + "|".join(células) + "|")

    largura_total = len(sep)
    return "\n".join([
        "",
        "=" * largura_total,
        f"  {titulo}  ".center(largura_total),
        "=" * largura_total,
        sep,
        header,
        sep,
        *linhas_fmt,
        sep,
        f"  {len(linhas)} registro(s) encontrado(s)",
    ])


# ---------- Consultas ----------

def listar_substratos(cursor):
    """Consulta e formata todos os substratos cadastrados."""
    cursor.execute("""
        SELECT id_substrato, nome, tipo, feo_percentual, sio2_percentual
        FROM SUBSTRATO
        ORDER BY id_substrato
    """)
    return formatar_tabela(
        ["ID", "Nome", "Tipo", "Fe%", "Si%"],
        cursor.fetchall(),
        "SUBSTRATOS CADASTRADOS"
    )


def listar_experimentos(cursor):
    """Consulta experimentos com JOIN em SUBSTRATO e PLANTA."""
    cursor.execute("""
        SELECT e.id_experimento,
               s.nome          AS substrato,
               p.nome_cientifico AS planta,
               TO_CHAR(e.data_inicio, 'DD/MM/YYYY') AS inicio,
               e.n_placas
        FROM EXPERIMENTO e
        JOIN SUBSTRATO s ON e.id_substrato = s.id_substrato
        JOIN PLANTA    p ON e.id_planta    = p.id_planta
        ORDER BY e.id_experimento
    """)
    return formatar_tabela(
        ["ID", "Substrato", "Planta", "Início", "Placas"],
        cursor.fetchall(),
        "EXPERIMENTOS REGISTRADOS"
    )


def listar_medicoes(cursor):
    """Consulta medições com JOIN em EXPERIMENTO e SUBSTRATO."""
    cursor.execute("""
        SELECT m.id_medicao,
               s.nome          AS substrato,
               m.id_placa,
               m.dia_pos_germinacao AS dia,
               m.diametro_roseta_mm,
               m.fonte_dado
        FROM MEDICAO m
        JOIN EXPERIMENTO e ON m.id_experimento = e.id_experimento
        JOIN SUBSTRATO   s ON e.id_substrato   = s.id_substrato
        ORDER BY m.id_medicao
    """)
    return formatar_tabela(
        ["ID", "Substrato", "Placa", "Dia", "Roseta(mm)", "Fonte"],
        cursor.fetchall(),
        "MEDIÇÕES REGISTRADAS (dia 20 pós-germinação)"
    )


def listar_predicoes(cursor):
    """Consulta predições do modelo ML com contexto do substrato."""
    cursor.execute("""
        SELECT pr.id_predicao,
               s.nome           AS substrato,
               m.id_placa,
               pr.algoritmo,
               pr.rotulo_previsto,
               pr.rotulo_observado,
               pr.probabilidade,
               pr.f1_score
        FROM PREDICAO_ML pr
        JOIN MEDICAO     m  ON pr.id_medicao    = m.id_medicao
        JOIN EXPERIMENTO e  ON m.id_experimento = e.id_experimento
        JOIN SUBSTRATO   s  ON e.id_substrato   = s.id_substrato
        ORDER BY pr.id_predicao
    """)
    return formatar_tabela(
        ["ID", "Substrato", "Placa", "Algoritmo", "Previsto", "Real", "Prob.", "F1"],
        cursor.fetchall(),
        "PREDIÇÕES DO MODELO ML (Bloco 2)"
    )


def relatorio_viabilidade(cursor):
    """Relatório agregado de viabilidade agrícola por substrato."""
    cursor.execute("""
        SELECT s.nome AS substrato,
               COUNT(pr.id_predicao) AS total_predicoes,
               SUM(CASE WHEN pr.rotulo_previsto = 'VIAVEL'
                        THEN 1 ELSE 0 END) AS viaveis,
               SUM(CASE WHEN pr.rotulo_previsto = 'NAO_VIAVEL'
                        THEN 1 ELSE 0 END) AS nao_viaveis,
               ROUND(AVG(pr.f1_score), 4) AS f1_medio
        FROM PREDICAO_ML pr
        JOIN MEDICAO     m  ON pr.id_medicao    = m.id_medicao
        JOIN EXPERIMENTO e  ON m.id_experimento = e.id_experimento
        JOIN SUBSTRATO   s  ON e.id_substrato   = s.id_substrato
        GROUP BY s.nome
        ORDER BY 3 DESC
    """)
    return formatar_tabela(
        ["Substrato", "Total", "Viáveis", "Não Viáveis", "F1 Médio"],
        cursor.fetchall(),
        "RELATÓRIO DE VIABILIDADE AGRÍCOLA POR SUBSTRATO"
    )


# ---------- Orquestrador ----------

def executar_consultas(conn):
    """Executa todas as consultas e imprime resultados."""
    cursor = conn.cursor()

    print()
    print(" SPACEFARM BOX — SISTEMA DE PREDIÇÃO AGRÍCOLA ESPACIAL ".center(80, "="))
    print(f"  Gerado em: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}".center(80))
    print("=" * 80)

    print(listar_substratos(cursor))
    print(listar_experimentos(cursor))
    print(listar_medicoes(cursor))
    print(listar_predicoes(cursor))
    print(relatorio_viabilidade(cursor))

    cursor.close()


# ---------- Ponto de entrada ----------

def main():
    """Conecta ao Oracle, executa consultas e encerra conexão.

    Returns:
        int: 0 em sucesso, 1 em falha de conexão
    """
    print(f"[SpaceFarm Box] Conectando ao Oracle: {ORACLE_DSN} ...")
    try:
        conn = conectar_oracle()
        print("[OK] Conexão estabelecida.")
        executar_consultas(conn)
        conn.close()
        print("[OK] Conexão encerrada.")
        return 0
    except ConnectionError as e:
        print(f"[ERRO] {e}", file=sys.stderr)
        print("[DICA] Exporte: ORACLE_USER, ORACLE_PASSWORD, ORACLE_DSN", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
