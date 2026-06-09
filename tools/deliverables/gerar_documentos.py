"""Gera documentos PDF exigidos pelas disciplinas da Global Solution."""

import re
import textwrap
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

RAIZ = Path(__file__).resolve().parents[2]
INTEGRANTES = (
    "Arthur Lins Ocanha - RM 570110 | Lethicia Dias Pereira - RM 571431 | "
    "Rafael Hideki Yamada - RM 571041"
)


def _limpar_markdown(texto):
    texto = re.sub(r"```.*?```", "[Trecho de codigo disponivel no repositorio]", texto, flags=re.S)
    texto = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", texto)
    texto = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", texto)
    texto = texto.replace("**", "").replace("`", "")
    return texto


def _linhas_quebradas(texto, largura=96):
    linhas = []
    for linha in _limpar_markdown(texto).splitlines():
        linha = linha.rstrip()
        if not linha:
            linhas.append("")
        elif linha.startswith(("- ", "* ")):
            linhas.extend(textwrap.wrap(linha, width=largura, subsequent_indent="  "))
        else:
            linhas.extend(textwrap.wrap(linha, width=largura) or [""])
    return linhas


def texto_para_pdf(titulo, texto, destino):
    destino.parent.mkdir(parents=True, exist_ok=True)
    linhas = _linhas_quebradas(texto)
    por_pagina = 54
    with PdfPages(destino) as pdf:
        for numero, inicio in enumerate(range(0, len(linhas), por_pagina), start=1):
            figura = plt.figure(figsize=(8.27, 11.69))
            figura.text(0.07, 0.96, titulo, fontsize=16, weight="bold", va="top")
            figura.text(
                0.07,
                0.915,
                "\n".join(linhas[inicio : inicio + por_pagina]),
                fontsize=8.5,
                va="top",
                family="DejaVu Sans",
                linespacing=1.3,
            )
            figura.text(0.07, 0.025, INTEGRANTES, fontsize=6.8)
            figura.text(0.93, 0.025, str(numero), fontsize=7, ha="right")
            pdf.savefig(figura)
            plt.close(figura)


def gerar_relatorio_python():
    texto = """1. Problema

O SpaceFarm Box monitora uma estufa pressurizada e simula a viabilidade de
Arabidopsis thaliana em regolito lunar. A aplicacao Python cadastra leituras,
valida entradas, classifica risco, filtra registros, exporta JSON e gera
indicadores para decisao.

2. Requisitos implementados

- variaveis, condicionais, repeticao, listas, dicionarios e funcoes;
- cadastro de multiplos registros por menu interativo;
- validacao de faixas e tratamento de entradas invalidas;
- leitura e gravacao atomica de CSV, JSON e relatorio TXT;
- classificacao NORMAL, ATENCAO e CRITICO;
- medias ambientais, distribuicao de risco e percentual critico;
- CLI cientifico com guardrails de corpo, especie, substrato e dias.

3. Arquivos principais

- apps/cli/spacefarm_box.py
- apps/cli/simular_cultivo_espacial.py
- src/spacefarm_box/risco.py
- src/spacefarm_box/agricultura.py

4. Testes

Os testes automatizados cobrem persistencia atomica, rejeicao de registros
invalidos, classificacao de risco, contrato do simulador e extrapolacoes
fora do dominio.

5. Limitacoes

O modelo vegetal foi treinado com uma unica especie, quatro placas e dias
4 a 20 em habitat terrestre controlado. O sistema nao comprova cultivo em
gravidade lunar ou sob radiacao espacial.
"""
    texto_para_pdf(
        "Relatorio Python - SpaceFarm Box",
        texto,
        RAIZ / "apps/cli" / "RELATORIO_PYTHON.pdf",
    )


def gerar_diagrama_oracle():
    destino = RAIZ / "deliverables/oracle" / "modelo_relacional.png"
    figura, eixo = plt.subplots(figsize=(12, 7))
    eixo.set_xlim(0, 12)
    eixo.set_ylim(0, 7)
    eixo.axis("off")
    entidades = {
        "SUBSTRATO": (0.6, 4.6, "PK id_substrato\nnome, tipo, FeO, SiO2"),
        "PLANTA": (0.6, 1.3, "PK id_planta\nnome, ecotipo, germinacao"),
        "EXPERIMENTO": (4.3, 3.0, "PK id_experimento\nFK id_substrato\nFK id_planta"),
        "MEDICAO": (8.0, 3.0, "PK id_medicao\nFK id_experimento\ndia, diametro"),
        "PREDICAO_ML": (8.0, 0.3, "PK id_predicao\nFK id_medicao\nrotulos, probabilidade"),
    }
    caixas = {}
    for nome, (x, y, campos) in entidades.items():
        caixa = FancyBboxPatch(
            (x, y),
            2.8,
            1.35,
            boxstyle="round,pad=0.08",
            facecolor="#e9f3ee",
            edgecolor="#276749",
            linewidth=1.6,
        )
        eixo.add_patch(caixa)
        eixo.text(x + 1.4, y + 1.05, nome, ha="center", weight="bold", fontsize=11)
        eixo.text(x + 0.15, y + 0.78, campos, va="top", fontsize=8)
        caixas[nome] = (x, y)

    setas = [
        ((3.4, 5.2), (4.3, 4.0)),
        ((3.4, 2.0), (4.3, 3.4)),
        ((7.1, 3.7), (8.0, 3.7)),
        ((9.4, 3.0), (9.4, 1.65)),
    ]
    for origem, destino_seta in setas:
        eixo.add_patch(
            FancyArrowPatch(
                origem,
                destino_seta,
                arrowstyle="->",
                mutation_scale=16,
                linewidth=1.5,
                color="#4a5568",
            )
        )
    eixo.set_title("Modelo Relacional SpaceFarm Box - Oracle", fontsize=17, weight="bold")
    figura.tight_layout()
    figura.savefig(destino, dpi=220, bbox_inches="tight")
    plt.close(figura)
    return destino


def gerar_relatorio_oracle():
    diagrama = gerar_diagrama_oracle()
    texto = """1. Cenario

O banco organiza substratos, plantas, experimentos, medicoes reais de diametro
e predicoes de viabilidade. O objetivo e preservar a rastreabilidade entre o
dado experimental e o resultado do modelo.

2. Modelagem

O modelo possui cinco tabelas em Primeira Forma Normal, chaves primarias,
chaves estrangeiras, restricoes CHECK e pelo menos cinco registros por tabela.
Os valores de MEDICAO sao provenientes do dataset de crescimento versionado.

3. Comandos e integracao

O arquivo spacefarm_schema.sql contem DROP controlado, CREATE TABLE, INSERT
INTO e COMMIT para Oracle SQL Developer. O diferencial spacefarm_oracle.py usa
oracledb thin mode, executa SELECTs com JOIN e apresenta relatorio agregado.

4. Validacao

Os testes locais validam formatacao, consultas, conexao mockada e encerramento
de recursos. Esses testes nao substituem os prints obrigatorios do Oracle SQL
Developer conectado a uma instancia real.
"""
    destino = RAIZ / "deliverables/oracle" / "RELATORIO_COGNITIVE_DATA_SCIENCE.pdf"
    linhas = _linhas_quebradas(texto)
    with PdfPages(destino) as pdf:
        figura = plt.figure(figsize=(8.27, 11.69))
        figura.text(
            0.07,
            0.96,
            "Cognitive Data Science - SpaceFarm Box",
            fontsize=16,
            weight="bold",
            va="top",
        )
        figura.text(
            0.07,
            0.91,
            "\n".join(linhas),
            fontsize=9,
            va="top",
            linespacing=1.35,
        )
        figura.text(0.07, 0.025, INTEGRANTES, fontsize=6.8)
        pdf.savefig(figura)
        plt.close(figura)

        figura, eixo = plt.subplots(figsize=(11.69, 8.27))
        eixo.imshow(plt.imread(diagrama))
        eixo.axis("off")
        pdf.savefig(figura, bbox_inches="tight")
        plt.close(figura)


def gerar_relatorio_seguranca():
    origem = RAIZ / "security" / "relatorio_seguranca.md"
    texto_para_pdf(
        "Cognitive Security - SpaceFarm Box",
        origem.read_text(encoding="utf-8"),
        RAIZ / "security" / "RELATORIO_COGNITIVE_SECURITY.pdf",
    )


def _slide(pdf, titulo, itens, imagem=None):
    figura = plt.figure(figsize=(13.333, 7.5), facecolor="#07131f")
    figura.text(0.055, 0.9, titulo, color="#7ee8a2", fontsize=25, weight="bold", va="top")
    y = 0.79
    largura = 62 if imagem else 100
    for item in itens:
        quebradas = textwrap.wrap(item, width=largura)
        figura.text(0.07, y, "• " + "\n  ".join(quebradas), color="white", fontsize=15, va="top")
        y -= 0.095 + 0.035 * max(0, len(quebradas) - 1)
    if imagem and imagem.exists():
        eixo = figura.add_axes([0.66, 0.17, 0.3, 0.62])
        eixo.imshow(plt.imread(imagem))
        eixo.axis("off")
    figura.text(0.055, 0.045, INTEGRANTES, color="#a0aec0", fontsize=8)
    pdf.savefig(figura)
    plt.close(figura)


def gerar_slides():
    destino = RAIZ / "deliverables/pitch" / "SLIDES_SPACEFARM_BOX.pdf"
    with PdfPages(destino) as pdf:
        _slide(
            pdf,
            "SpaceFarm Box",
            [
                "Simulador de viabilidade agricola planetaria com dados reais de regolito Apollo.",
                "Global Solution 2026.1 - Solucoes Cognitivas para a Nova Economia Espacial.",
            ],
        )
        _slide(
            pdf,
            "Problema",
            [
                "Missoes longas dependem de suprimentos enviados da Terra.",
                "O crescimento em regolito lunar real e limitado e pouco estudado.",
                "Decisoes agronomicas precisam de dados, limites e rastreabilidade.",
            ],
        )
        _slide(
            pdf,
            "Dados e metodo",
            [
                "256 observacoes de Arabidopsis em Apollo 11, 12, 17 e JSC-1A.",
                "Validacao Leave-One-Plate-Out com referencia JSC-1A calculada apenas no treino.",
                "Hashes SHA-256 conectam datasets, modelos e resultados.",
            ],
            RAIZ / "analytics/statistics" / "resultados_agricultura_lunar" / "curvas_crescimento.png",
        )
        _slide(
            pdf,
            "Machine Learning",
            [
                "Arvore de Decisao: F1 macro LOPO 0,870 e acuracia 0,871.",
                "Features geoquimicas e fenologicas; diametro nao entra como feature.",
                "Interpretabilidade favorece auditoria dos limiares.",
            ],
            RAIZ / "analytics/machine_learning" / "resultados" / "matriz_confusao_ml.png",
        )
        _slide(
            pdf,
            "Rede Neural MLP",
            [
                "Camadas ocultas 64 e 32, ReLU, padronizacao e Early Stopping.",
                "F1 macro LOPO 0,810; desempenho inferior a arvore nesta base pequena.",
                "Loss de treino e acuracia de validacao sao apresentadas sem misturar metricas.",
            ],
            RAIZ / "analytics/neural_networks" / "resultados" / "grafico_loss_mlp.png",
        )
        _slide(
            pdf,
            "Sistema integrado",
            [
                "ESP32: sensores redundantes, atuadores, alertas e telemetria JSON.",
                "Frontend WebGL: simulacao, Luna AI, relatorios e Web Serial.",
                "Cloud: JSON no S3 aciona Lambda e persiste no RDS com logs CloudWatch.",
                "Oracle: cinco tabelas relacionais e consultas Python.",
            ],
        )
        _slide(
            pdf,
            "Impacto e sustentabilidade",
            [
                "Reduzir dependencia logistica e desperdicio de recursos em habitats remotos.",
                "ODS 2, 9, 12 e 13: alimento, inovacao, consumo responsavel e resiliencia.",
                "A solucao apoia decisao; nao substitui validacao biologica em voo.",
            ],
        )
        _slide(
            pdf,
            "Limites e proximos passos",
            [
                "Somente Arabidopsis Col-0, quatro substratos e dias 0 a 20.",
                "Experimento original realizado na Terra, nao na superficie lunar.",
                "Pendentes: evidencias reais AWS/Oracle e gravacao do pitch de ate 5 minutos.",
            ],
        )


def main():
    gerar_relatorio_python()
    gerar_relatorio_oracle()
    gerar_relatorio_seguranca()
    gerar_slides()
    auditoria = RAIZ / "docs/RELATORIO_AUDITORIA_GLOBAL_SOLUTION.md"
    if auditoria.exists():
        texto_para_pdf(
            "Auditoria Global Solution 2026.1",
            auditoria.read_text(encoding="utf-8"),
            RAIZ / "docs/RELATORIO_AUDITORIA_GLOBAL_SOLUTION.pdf",
        )
    print("Documentos gerados com sucesso.")


if __name__ == "__main__":
    main()
