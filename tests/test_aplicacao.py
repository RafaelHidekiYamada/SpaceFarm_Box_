import csv


def test_salvar_e_carregar_leituras_atomicas(tmp_path, monkeypatch, carregar_modulo):
    app = carregar_modulo("app_spacefarm_box", "apps/cli/spacefarm_box.py")
    monkeypatch.setattr(app, "PASTA_DADOS", tmp_path)
    monkeypatch.setattr(app, "ARQUIVO_CSV", tmp_path / "leituras.csv")

    leituras = [
        {
            "id": 1,
            "modo": "ESTUFA_LUNAR",
            "temperatura": 24,
            "umidade_ar": 55,
            "umidade_solo": 50,
            "pressao": 1013,
            "risco": "NORMAL",
        }
    ]

    assert app.salvar_leituras(leituras) is True
    assert app.carregar_leituras() == [
        {
            **leituras[0],
            "temperatura": 24.0,
            "umidade_ar": 55.0,
            "umidade_solo": 50.0,
            "pressao": 1013.0,
        }
    ]
    assert not list(tmp_path.glob("*.tmp"))


def test_carregamento_ignora_linha_invalida(tmp_path, monkeypatch, carregar_modulo, capsys):
    app = carregar_modulo("app_spacefarm_box_invalida", "apps/cli/spacefarm_box.py")
    arquivo = tmp_path / "leituras.csv"
    monkeypatch.setattr(app, "PASTA_DADOS", tmp_path)
    monkeypatch.setattr(app, "ARQUIVO_CSV", arquivo)

    with arquivo.open("w", newline="", encoding="utf-8") as stream:
        escritor = csv.DictWriter(stream, fieldnames=app.CABECALHO)
        escritor.writeheader()
        escritor.writerow(
            {
                "id": 1,
                "modo": "ESTUFA_LUNAR",
                "temperatura": 24,
                "umidade_ar": 150,
                "umidade_solo": 50,
                "pressao": 1013,
                "risco": "NORMAL",
            }
        )

    assert app.carregar_leituras() == []
    assert "inválida" in capsys.readouterr().out


def test_simular_cultivo_importa_e_retorna_json():
    """Smoke test: garante que o CLI funciona sem erros de importação."""
    from spacefarm_box import simular_desenvolvimento
    resultado = simular_desenvolvimento("LUA", "ARABIDOPSIS_THALIANA_COL0", "APOLLO_17", 20)
    assert resultado["versao_contrato"] == "1.0.0"
    assert resultado["resultado_no_dia_solicitado"]["diametro_roseta_previsto_mm"] is not None

