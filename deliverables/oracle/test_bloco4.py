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
    listar_cultivos,
    listar_leituras,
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
    c = cursor_mock([(1, "Regolito lunar tratado", "REGOLITO_TRATADO", "MEDIA", 6.0, 7.2)])
    listar_substratos(c)
    c.execute.assert_called_once()


def test_listar_substratos_query_tem_from_substrato():
    c = cursor_mock([])
    listar_substratos(c)
    query = c.execute.call_args[0][0].upper()
    assert "FROM TB_SUBSTRATO" in query


def test_listar_substratos_retorna_string_com_dado():
    c = cursor_mock([(2, "Regolito lunar tratado", "REGOLITO_TRATADO", "MEDIA", 6.0, 7.2)])
    resultado = listar_substratos(c)
    assert "Regolito lunar tratado" in resultado


# ─── listar_cultivos ───────────────────────────────────────────────────────

def test_listar_cultivos_usa_join():
    c = cursor_mock([(1, "SF-7 Hydro Lunar", "Alface", "Hidrogel", "CRESCIMENTO", 62.5, "EM_ANDAMENTO")])
    listar_cultivos(c)
    query = c.execute.call_args[0][0].upper()
    assert "JOIN" in query


def test_listar_cultivos_join_habitat_semente_e_substrato():
    c = cursor_mock([])
    listar_cultivos(c)
    query = c.execute.call_args[0][0].upper()
    assert "TB_HABITAT" in query
    assert "TB_SEMENTE" in query
    assert "TB_SUBSTRATO" in query


def test_listar_cultivos_retorna_string():
    c = cursor_mock([(1, "SF-7 Hydro Lunar", "Arabidopsis lunar", "Regolito lunar", "CRESCIMENTO", 34.2, "PAUSADO")])
    resultado = listar_cultivos(c)
    assert isinstance(resultado, str)


# ─── listar_leituras ───────────────────────────────────────────────────────

def test_listar_leituras_chama_execute():
    c = cursor_mock([])
    listar_leituras(c)
    c.execute.assert_called_once()


def test_listar_leituras_query_referencia_telemetria():
    c = cursor_mock([])
    listar_leituras(c)
    query = c.execute.call_args[0][0].upper()
    assert "TB_LEITURA_SENSOR" in query
    assert "TB_SENSOR" in query


def test_listar_leituras_retorna_string_com_dado():
    c = cursor_mock([(1, "Sensor Radiacao", "SF-7 Hydro Lunar", 1, 74.0, "%", "SPACEFARM_BOX", "VALIDO")])
    resultado = listar_leituras(c)
    assert "Sensor Radiacao" in resultado


# ─── listar_predicoes ──────────────────────────────────────────────────────

def test_listar_predicoes_query_tem_predicao_risco():
    c = cursor_mock([])
    listar_predicoes(c)
    query = c.execute.call_args[0][0].upper()
    assert "TB_PREDICAO_RISCO" in query


def test_listar_predicoes_query_join_modelo_cultivo_e_semente():
    c = cursor_mock([])
    listar_predicoes(c)
    query = c.execute.call_args[0][0].upper()
    assert "TB_MODELO_IA" in query
    assert "TB_CULTIVO" in query
    assert "TB_SEMENTE" in query


def test_listar_predicoes_rotulo_aparece_no_output():
    c = cursor_mock([(1, "Luna AI Decision Tree", "Alface", "CRITICO", 91.1, "Revisar pressurizacao")])
    resultado = listar_predicoes(c)
    assert "CRITICO" in resultado


def test_listar_predicoes_normal_aparece_no_output():
    c = cursor_mock([(1, "Luna AI Decision Tree", "Alface", "NORMAL", 94.2, "Manter automacao")])
    resultado = listar_predicoes(c)
    assert "NORMAL" in resultado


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
    c = cursor_mock([("SF-7 Hydro Lunar", "Lua", 1, 1, 0, 0, 94.2)])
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
