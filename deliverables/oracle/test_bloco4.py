import os
import sys
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(
    0,
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
)

from deliverables.oracle.spacefarm_oracle import (
    conectar_oracle,
    formatar_tabela,
    listar_experimentos,
    listar_medicoes,
    listar_predicoes,
    listar_substratos,
    main,
    relatorio_viabilidade,
)

# ─── helpers ───────────────────────────────────────────────────────────────

def cursor_mock(rows):
    """Retorna um cursor Oracle mockado com fetchall() pré-configurado."""
    c = MagicMock()
    c.fetchall.return_value = rows
    return c


# ─── formatar_tabela ───────────────────────────────────────────────────────

def test_formatar_tabela_retorna_string():
    resultado = formatar_tabela(["ID", "Nome"], [(1, "Apollo 11")], "T")
    assert isinstance(resultado, str)


def test_formatar_tabela_contem_titulo():
    resultado = formatar_tabela(["ID"], [(1,)], "MEU TITULO")
    assert "MEU TITULO" in resultado


def test_formatar_tabela_contem_nomes_de_colunas():
    resultado = formatar_tabela(["SUBSTRATO", "TIPO"], [(1, "lunar")], "T")
    assert "SUBSTRATO" in resultado
    assert "TIPO" in resultado


def test_formatar_tabela_conta_registros_correto():
    resultado = formatar_tabela(["ID"], [(1,), (2,), (3,)], "T")
    assert "3 registro(s)" in resultado


def test_formatar_tabela_zero_registros():
    resultado = formatar_tabela(["ID", "Nome"], [], "VAZIO")
    assert "0 registro(s)" in resultado


def test_formatar_tabela_valor_none_nao_quebra():
    resultado = formatar_tabela(["A", "B"], [(1, None)], "T")
    assert isinstance(resultado, str)


def test_formatar_tabela_multiplas_linhas():
    linhas = [(i, f"item_{i}") for i in range(10)]
    resultado = formatar_tabela(["ID", "Nome"], linhas, "T")
    assert "10 registro(s)" in resultado


# ─── listar_substratos ─────────────────────────────────────────────────────

def test_listar_substratos_chama_execute():
    c = cursor_mock([(1, "Apollo 17", "LUNAR_REAL", 17.5, 43.8)])
    listar_substratos(c)
    c.execute.assert_called_once()


def test_listar_substratos_query_tem_from_substrato():
    c = cursor_mock([])
    listar_substratos(c)
    query = c.execute.call_args[0][0].upper()
    assert "FROM SUBSTRATO" in query


def test_listar_substratos_retorna_string_com_dado():
    c = cursor_mock([(3, "Apollo 17", "LUNAR_REAL", 17.5, 43.8)])
    resultado = listar_substratos(c)
    assert "Apollo 17" in resultado


# ─── listar_experimentos ───────────────────────────────────────────────────

def test_listar_experimentos_usa_join():
    c = cursor_mock([(1, "Apollo 11", "Arabidopsis thaliana", "01/02/2021", 4)])
    listar_experimentos(c)
    query = c.execute.call_args[0][0].upper()
    assert "JOIN" in query


def test_listar_experimentos_join_substrato_e_planta():
    c = cursor_mock([])
    listar_experimentos(c)
    query = c.execute.call_args[0][0].upper()
    assert "SUBSTRATO" in query
    assert "PLANTA" in query


def test_listar_experimentos_retorna_string():
    c = cursor_mock([(1, "JSC-1A", "Arabidopsis thaliana", "01/02/2021", 16)])
    resultado = listar_experimentos(c)
    assert isinstance(resultado, str)


# ─── listar_medicoes ───────────────────────────────────────────────────────

def test_listar_medicoes_chama_execute():
    c = cursor_mock([])
    listar_medicoes(c)
    c.execute.assert_called_once()


def test_listar_medicoes_query_referencia_medicao():
    c = cursor_mock([])
    listar_medicoes(c)
    query = c.execute.call_args[0][0].upper()
    assert "MEDICAO" in query


def test_listar_medicoes_retorna_string_com_dado():
    c = cursor_mock([(1, "Apollo 17", "AP17_A", 20, 7.8, 0.013)])
    resultado = listar_medicoes(c)
    assert "Apollo 17" in resultado


# ─── listar_predicoes ──────────────────────────────────────────────────────

def test_listar_predicoes_query_tem_predicao_ml():
    c = cursor_mock([])
    listar_predicoes(c)
    query = c.execute.call_args[0][0].upper()
    assert "PREDICAO_ML" in query


def test_listar_predicoes_query_join_medicao_e_substrato():
    c = cursor_mock([])
    listar_predicoes(c)
    query = c.execute.call_args[0][0].upper()
    assert "MEDICAO" in query
    assert "SUBSTRATO" in query


def test_listar_predicoes_rotulo_aparece_no_output():
    c = cursor_mock([(1, "Apollo 11", "AP11_A", "DecisionTree", "NAO_VIAVEL", 0.87, 0.87)])
    resultado = listar_predicoes(c)
    assert "NAO_VIAVEL" in resultado


def test_listar_predicoes_viavel_aparece_no_output():
    c = cursor_mock([(1, "JSC-1A", "P01", "DecisionTree", "VIAVEL", 0.95, 0.87)])
    resultado = listar_predicoes(c)
    assert "VIAVEL" in resultado


# ─── relatorio_viabilidade ─────────────────────────────────────────────────

def test_relatorio_viabilidade_usa_group_by():
    c = cursor_mock([])
    relatorio_viabilidade(c)
    query = c.execute.call_args[0][0].upper()
    assert "GROUP BY" in query


def test_relatorio_viabilidade_usa_count():
    c = cursor_mock([])
    relatorio_viabilidade(c)
    query = c.execute.call_args[0][0].upper()
    assert "COUNT" in query


def test_relatorio_viabilidade_usa_sum_e_avg():
    c = cursor_mock([])
    relatorio_viabilidade(c)
    query = c.execute.call_args[0][0].upper()
    assert "SUM" in query
    assert "AVG" in query


def test_relatorio_viabilidade_retorna_string():
    c = cursor_mock([("JSC-1A", 1, 1, 0, 0.87)])
    resultado = relatorio_viabilidade(c)
    assert isinstance(resultado, str)


# ─── conectar_oracle ───────────────────────────────────────────────────────

def test_conectar_oracle_chama_connect_com_credenciais_corretas():
    with patch.multiple(
        "deliverables.oracle.spacefarm_oracle",
        ORACLE_USER="spacefarm",
        ORACLE_PASSWORD="segredo",
        ORACLE_DSN="localhost:1521/XEPDB1",
    ), patch("deliverables.oracle.spacefarm_oracle.oracledb") as mock_db:
        mock_db.connect.return_value = MagicMock()
        conectar_oracle()
        mock_db.connect.assert_called_once_with(
            user="spacefarm",
            password="segredo",
            dsn="localhost:1521/XEPDB1",
        )


def test_conectar_oracle_levanta_connection_error_em_falha():
    with patch.multiple(
        "deliverables.oracle.spacefarm_oracle",
        ORACLE_USER="spacefarm",
        ORACLE_PASSWORD="segredo",
        ORACLE_DSN="localhost:1521/XEPDB1",
    ), patch("deliverables.oracle.spacefarm_oracle.oracledb") as mock_db:
        mock_db.DatabaseError = Exception
        mock_db.connect.side_effect = Exception("ORA-12541: no listener")
        with pytest.raises(ConnectionError):
            conectar_oracle()


def test_conectar_oracle_retorna_conexao_em_sucesso():
    with patch.multiple(
        "deliverables.oracle.spacefarm_oracle",
        ORACLE_USER="spacefarm",
        ORACLE_PASSWORD="segredo",
        ORACLE_DSN="localhost:1521/XEPDB1",
    ), patch("deliverables.oracle.spacefarm_oracle.oracledb") as mock_db:
        mock_conn = MagicMock()
        mock_db.connect.return_value = mock_conn
        conn = conectar_oracle()
        assert conn is mock_conn


def test_conectar_oracle_rejeita_configuracao_ausente():
    with patch.multiple(
        "deliverables.oracle.spacefarm_oracle",
        ORACLE_USER=None,
        ORACLE_PASSWORD=None,
        ORACLE_DSN=None,
    ):
        with pytest.raises(ConnectionError, match="obrigatórias ausentes"):
            conectar_oracle()


# ─── main ──────────────────────────────────────────────────────────────────

def test_main_retorna_zero_em_sucesso():
    with patch("deliverables.oracle.spacefarm_oracle.conectar_oracle") as mock_c:
        mock_conn   = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.fetchall.return_value = []
        mock_conn.cursor.return_value = mock_cursor
        mock_c.return_value = mock_conn
        assert main() == 0


def test_main_retorna_um_em_falha_de_conexao():
    with patch("deliverables.oracle.spacefarm_oracle.conectar_oracle") as mock_c:
        mock_c.side_effect = ConnectionError("ORA-12541")
        assert main() == 1


def test_main_fecha_conexao_apos_consultas():
    with patch("deliverables.oracle.spacefarm_oracle.conectar_oracle") as mock_c:
        mock_conn   = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.fetchall.return_value = []
        mock_conn.cursor.return_value = mock_cursor
        mock_c.return_value = mock_conn
        main()
        mock_conn.close.assert_called_once()
