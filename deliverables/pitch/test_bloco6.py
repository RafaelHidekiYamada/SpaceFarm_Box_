import os

import pytest

# Paths relativos a raiz do projeto (tres niveis acima deste arquivo).
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DESCRICAO = os.path.join(RAIZ, "docs/descricao_projeto.txt")
ROTEIRO   = os.path.join(RAIZ, "deliverables/pitch", "roteiro_pitch.md")


# ─── Fixtures ────────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def conteudo_descricao():
    with open(DESCRICAO, encoding="utf-8") as f:
        return f.read()


@pytest.fixture(scope="module")
def conteudo_roteiro():
    with open(ROTEIRO, encoding="utf-8") as f:
        return f.read()


# ─── docs/descricao_projeto.txt: existência e tamanho ─────────────────────────────

def test_descricao_existe():
    assert os.path.isfile(DESCRICAO), (
        "docs/descricao_projeto.txt não encontrado na raiz do repositório"
    )


def test_descricao_tem_tamanho_minimo(conteudo_descricao):
    assert len(conteudo_descricao) >= 2000, (
        f"docs/descricao_projeto.txt muito curto: {len(conteudo_descricao)} chars "
        f"(mínimo 2000). Conteúdo insuficiente para descrever o projeto."
    )


# ─── docs/descricao_projeto.txt: identidade do projeto ────────────────────────────

def test_descricao_menciona_spacefarm(conteudo_descricao):
    assert "SpaceFarm" in conteudo_descricao, (
        "docs/descricao_projeto.txt não menciona 'SpaceFarm'. "
        "Verifique se o arquivo ainda descreve a Identidade A."
    )


def test_descricao_usa_identidade_spacefarm_box(conteudo_descricao):
    assert "SpaceFarm Box" in conteudo_descricao
    nome_antigo = "Luna" + "Guard"
    assert nome_antigo not in conteudo_descricao


def test_descricao_menciona_simulador_de_viabilidade(conteudo_descricao):
    texto_lower = conteudo_descricao.lower()
    assert "viabilidade" in texto_lower, (
        "docs/descricao_projeto.txt não menciona 'viabilidade'. "
        "O projeto deve ser descrito como simulador de viabilidade agrícola."
    )


def test_descricao_menciona_arabidopsis(conteudo_descricao):
    assert "Arabidopsis" in conteudo_descricao, (
        "docs/descricao_projeto.txt não menciona 'Arabidopsis thaliana'. "
        "A espécie vegetal dos dados reais deve aparecer na descrição."
    )


# ─── docs/descricao_projeto.txt: ancoragem científica ─────────────────────────────

def test_descricao_referencia_paul_et_al(conteudo_descricao):
    assert "Paul et al." in conteudo_descricao, (
        "docs/descricao_projeto.txt não referencia 'Paul et al.' "
        "A referência científica principal é obrigatória."
    )


def test_descricao_menciona_communications_biology(conteudo_descricao):
    assert "Communications Biology" in conteudo_descricao, (
        "docs/descricao_projeto.txt não menciona 'Communications Biology'. "
        "A publicação de referência deve ser citada."
    )


def test_descricao_menciona_simular_cultivo(conteudo_descricao):
    assert "simular_cultivo" in conteudo_descricao, (
        "docs/descricao_projeto.txt não menciona 'simular_cultivo'. "
        "O output concreto do projeto (script Python) deve estar descrito."
    )


def test_descricao_menciona_apollo(conteudo_descricao):
    assert "Apollo" in conteudo_descricao, (
        "docs/descricao_projeto.txt não menciona 'Apollo'. "
        "Os substratos lunares reais são o diferencial científico central."
    )


def test_descricao_menciona_nasa_leaf_ou_artemis(conteudo_descricao):
    assert ("NASA LEAF" in conteudo_descricao or "Artemis" in conteudo_descricao), (
        "docs/descricao_projeto.txt não menciona nem 'NASA LEAF' nem 'Artemis'. "
        "A conexão com missões reais é o argumento de impacto do projeto."
    )


# ─── docs/descricao_projeto.txt: integrantes ──────────────────────────────────────

def test_descricao_contem_rm_arthur(conteudo_descricao):
    assert "570110" in conteudo_descricao, (
        "RM 570110 (Arthur) não encontrado em docs/descricao_projeto.txt"
    )


def test_descricao_contem_rm_lethicia(conteudo_descricao):
    assert "571431" in conteudo_descricao, (
        "RM 571431 (Lethícia) não encontrado em docs/descricao_projeto.txt"
    )


def test_descricao_contem_rm_rafael(conteudo_descricao):
    assert "571041" in conteudo_descricao, (
        "RM 571041 (Rafael) não encontrado em docs/descricao_projeto.txt"
    )


# ─── docs/descricao_projeto.txt: cobertura de disciplinas ─────────────────────────

def test_descricao_menciona_esp32(conteudo_descricao):
    assert "ESP32" in conteudo_descricao


def test_descricao_menciona_oracle(conteudo_descricao):
    assert "Oracle" in conteudo_descricao or "oracledb" in conteudo_descricao


def test_descricao_menciona_aws_ou_lambda(conteudo_descricao):
    assert "AWS" in conteudo_descricao or "Lambda" in conteudo_descricao


def test_descricao_menciona_aes_ou_rsa_ou_sha(conteudo_descricao):
    assert ("AES" in conteudo_descricao or
            "RSA" in conteudo_descricao or
            "SHA-256" in conteudo_descricao), (
        "Nenhuma menção a criptografia (AES/RSA/SHA-256) em docs/descricao_projeto.txt"
    )


def test_descricao_menciona_groupkfold_ou_lopo(conteudo_descricao):
    assert ("GroupKFold" in conteudo_descricao or
            "Leave-One-Plate" in conteudo_descricao or
            "LOPO" in conteudo_descricao), (
        "Validação por placa (LOPO/GroupKFold) não mencionada. "
        "É a decisão técnica central do Bloco 2."
    )


# ─── roteiro_pitch.md: existência e estrutura ────────────────────────────────

def test_roteiro_existe():
    assert os.path.isfile(ROTEIRO), (
        "deliverables/pitch/roteiro_pitch.md não encontrado"
    )


def test_roteiro_tem_tamanho_minimo(conteudo_roteiro):
    assert len(conteudo_roteiro) >= 1500, (
        f"roteiro_pitch.md muito curto: {len(conteudo_roteiro)} chars "
        f"(mínimo 1500)"
    )


def test_roteiro_menciona_5_minutos(conteudo_roteiro):
    assert "5 minuto" in conteudo_roteiro or "5min" in conteudo_roteiro.lower()


def test_roteiro_menciona_youtube(conteudo_roteiro):
    assert "YouTube" in conteudo_roteiro or "youtube" in conteudo_roteiro.lower()


def test_roteiro_menciona_simular_cultivo_espacial(conteudo_roteiro):
    assert "simular_cultivo_espacial" in conteudo_roteiro, (
        "roteiro_pitch.md não mostra o comando principal sendo executado. "
        "O pitch deve ter código rodando na tela."
    )


def test_roteiro_menciona_rm_dos_tres_integrantes(conteudo_roteiro):
    assert "570110" in conteudo_roteiro
    assert "571431" in conteudo_roteiro
    assert "571041" in conteudo_roteiro


def test_roteiro_menciona_nasa_leaf_ou_artemis(conteudo_roteiro):
    assert "NASA LEAF" in conteudo_roteiro or "Artemis" in conteudo_roteiro
