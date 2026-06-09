import importlib.util
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
PASTA_CODIGO = RAIZ / "src"
if str(PASTA_CODIGO) not in sys.path:
    sys.path.insert(0, str(PASTA_CODIGO))


@pytest.fixture
def carregar_modulo():
    def _carregar(nome, caminho_relativo):
        spec = importlib.util.spec_from_file_location(nome, RAIZ / caminho_relativo)
        modulo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modulo)
        return modulo

    return _carregar
