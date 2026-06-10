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
        SELECT id_substrato,
               nome_substrato,
               tipo_substrato,
               retencao_agua,
               ph_recomendado_min,
               ph_recomendado_max
        FROM TB_SUBSTRATO
        ORDER BY id_substrato
    """)
    return formatar_tabela(
        ["ID", "Substrato", "Tipo", "Retenção", "pH mín.", "pH máx."],
        cursor.fetchall(),
        "SUBSTRATOS CADASTRADOS"
    )


def listar_cultivos(cursor):
    """Consulta cultivos com habitat, semente e substrato."""
    cursor.execute("""
        SELECT c.id_cultivo,
               h.nome_habitat,
               s.nome_semente,
               sub.nome_substrato,
               c.estagio_atual,
               c.crescimento_pct,
               c.status_cultivo
        FROM TB_CULTIVO c
        JOIN TB_HABITAT h ON c.id_habitat = h.id_habitat
        JOIN TB_SEMENTE s ON c.id_semente = s.id_semente
        JOIN TB_SUBSTRATO sub ON c.id_substrato = sub.id_substrato
        ORDER BY c.id_cultivo
    """)
    return formatar_tabela(
        ["ID", "Habitat", "Semente", "Substrato", "Estágio", "Cresc.%", "Status"],
        cursor.fetchall(),
        "CULTIVOS REGISTRADOS"
    )


def listar_leituras(cursor):
    """Consulta telemetria com sensor, cultivo e habitat."""
    cursor.execute("""
        SELECT l.id_leitura,
               s.nome_sensor,
               h.nome_habitat,
               l.id_cultivo,
               l.valor_medido,
               s.unidade_medida,
               l.origem_dado,
               l.qualidade_dado
        FROM TB_LEITURA_SENSOR l
        JOIN TB_SENSOR s ON l.id_sensor = s.id_sensor
        JOIN TB_HABITAT h ON s.id_habitat = h.id_habitat
        ORDER BY l.id_leitura
    """)
    return formatar_tabela(
        ["ID", "Sensor", "Habitat", "Cultivo", "Valor", "Unid.", "Origem", "Qualidade"],
        cursor.fetchall(),
        "LEITURAS DE TELEMETRIA"
    )


def listar_predicoes(cursor):
    """Consulta predições de risco com modelo e cultivo."""
    cursor.execute("""
        SELECT pr.id_predicao,
               m.nome_modelo,
               s.nome_semente,
               pr.risco_previsto,
               pr.probabilidade_pct,
               pr.recomendacao_ia
        FROM TB_PREDICAO_RISCO pr
        JOIN TB_MODELO_IA m ON pr.id_modelo = m.id_modelo
        JOIN TB_CULTIVO c ON pr.id_cultivo = c.id_cultivo
        JOIN TB_SEMENTE s ON c.id_semente = s.id_semente
        ORDER BY pr.id_predicao
    """)
    return formatar_tabela(
        ["ID", "Modelo", "Semente", "Risco", "Prob.%", "Recomendação"],
        cursor.fetchall(),
        "PREDIÇÕES DE RISCO DA LUNA AI"
    )


def relatorio_viabilidade(cursor):
    """Relatório agregado de risco por habitat e corpo celeste."""
    cursor.execute("""
        SELECT h.nome_habitat,
               cc.nome_corpo,
               COUNT(pr.id_predicao) AS total_predicoes,
               SUM(CASE WHEN pr.risco_previsto = 'NORMAL'
                        THEN 1 ELSE 0 END) AS normais,
               SUM(CASE WHEN pr.risco_previsto = 'ATENCAO'
                        THEN 1 ELSE 0 END) AS atencoes,
               SUM(CASE WHEN pr.risco_previsto = 'CRITICO'
                        THEN 1 ELSE 0 END) AS criticos,
               ROUND(AVG(pr.probabilidade_pct), 2) AS confianca_media
        FROM TB_PREDICAO_RISCO pr
        JOIN TB_CULTIVO c ON pr.id_cultivo = c.id_cultivo
        JOIN TB_HABITAT h ON c.id_habitat = h.id_habitat
        JOIN TB_CORPO_CELESTE cc ON h.id_corpo = cc.id_corpo
        GROUP BY h.nome_habitat, cc.nome_corpo
        ORDER BY criticos DESC, atencoes DESC, h.nome_habitat
    """)
    return formatar_tabela(
        ["Habitat", "Corpo", "Total", "Normal", "Atenção", "Crítico", "Conf.%"],
        cursor.fetchall(),
        "RELATÓRIO DE RISCO POR HABITAT"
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
    print(listar_cultivos(cursor))
    print(listar_leituras(cursor))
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
