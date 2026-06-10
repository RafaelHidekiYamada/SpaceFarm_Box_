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
indicadores para decisao. O simulador tambem consome um dataset lunar integrado
com 126 registros, baseado em fontes reais e modelagem operacional explicita.

2. Requisitos implementados

- variaveis, condicionais, repeticao, listas, dicionarios e funcoes;
- cadastro de multiplos registros por menu interativo;
- validacao de faixas e tratamento de entradas invalidas;
- leitura e gravacao atomica de CSV, JSON e relatorio TXT;
- classificacao NORMAL, ATENCAO e CRITICO;
- medias ambientais, distribuicao de risco e percentual critico;
- CLI cientifico com guardrails de corpo, especie, substrato e dias.
- carregamento, validacao e consulta do dataset integrado em CSV, JSON e XLSX;
- avaliacao de radiacao, atmosfera, poeira, irrigacao e crescimento comparado.

3. Arquivos principais

- apps/cli/spacefarm_box.py
- apps/cli/simular_cultivo_espacial.py
- src/spacefarm_box/risco.py
- src/spacefarm_box/agricultura.py
- src/spacefarm_box/dataset_integrado.py
- data/integrated_dataset/spacefarm_dataset_lunar_plant_integrado.json

4. Testes

Os testes automatizados cobrem persistencia atomica, rejeicao de registros
invalidos, classificacao de risco, contrato do simulador e extrapolacoes
fora do dominio. Os testes dedicados ao dataset e ao simulador validam schema,
carregamento, risco integrado, recomendacoes da Luna AI e navegacao principal.

5. Limitacoes

O modelo vegetal foi treinado com uma unica especie, quatro placas e dias
4 a 20 em habitat terrestre controlado. O sistema nao comprova cultivo em
gravidade lunar ou sob radiacao espacial. O dataset integrado nao e uma
medicao de uma estufa lunar real: combina dados publicados, analogos e
telemetria simulada para uso academico.
"""
    texto_para_pdf(
        "Relatorio Python - SpaceFarm Box",
        texto,
        RAIZ / "apps/cli" / "RELATORIO_PYTHON.pdf",
    )


def gerar_diagrama_oracle():
    destino = RAIZ / "deliverables/oracle" / "modelo_relacional.png"
    figura, eixo = plt.subplots(figsize=(15, 9))
    eixo.set_xlim(0, 15)
    eixo.set_ylim(0, 9)
    eixo.axis("off")
    entidades = {
        "TB_CORPO_CELESTE": (0.2, 7.1, "PK id_corpo\ngravidade, temperatura\nradiacao"),
        "TB_HABITAT": (3.1, 7.1, "PK id_habitat\nFK id_corpo\npressao, umidade"),
        "TB_SEMENTE": (0.2, 4.7, "PK id_semente\nnome cientifico\ngerminacao"),
        "TB_SUBSTRATO": (0.2, 2.3, "PK id_substrato\ncomposicao, pH\nretencao de agua"),
        "TB_CULTIVO": (3.1, 4.7, "PK id_cultivo\nFK habitat/semente/substrato\nestagio, crescimento"),
        "TB_SENSOR": (6.0, 7.1, "PK id_sensor\nFK id_habitat\ntipo, unidade"),
        "TB_LEITURA_SENSOR": (8.9, 7.1, "PK id_leitura\nFK sensor/cultivo\nvalor, qualidade"),
        "TB_MODELO_IA": (6.0, 2.3, "PK id_modelo\nalgoritmo, acuracia\nstatus"),
        "TB_PREDICAO_RISCO": (8.9, 4.1, "PK id_predicao\nFK modelo/cultivo\nrisco, recomendacao"),
        "TB_ALERTA": (11.8, 4.1, "PK id_alerta\nFK id_predicao\nnivel, acao, status"),
    }
    for nome, (x, y, campos) in entidades.items():
        caixa = FancyBboxPatch(
            (x, y),
            2.55,
            1.35,
            boxstyle="round,pad=0.08",
            facecolor="#e9f3ee",
            edgecolor="#276749",
            linewidth=1.6,
        )
        eixo.add_patch(caixa)
        eixo.text(x + 1.275, y + 1.05, nome, ha="center", weight="bold", fontsize=9)
        eixo.text(x + 0.12, y + 0.78, campos, va="top", fontsize=7.2)

    setas = [
        ((2.75, 7.78), (3.1, 7.78)),
        ((4.38, 7.1), (4.38, 6.05)),
        ((2.75, 5.38), (3.1, 5.38)),
        ((2.75, 2.98), (3.1, 4.9)),
        ((5.65, 7.78), (6.0, 7.78)),
        ((8.55, 7.78), (8.9, 7.78)),
        ((5.65, 5.38), (8.9, 7.35)),
        ((8.55, 2.98), (8.9, 4.45)),
        ((5.65, 5.38), (8.9, 4.78)),
        ((11.45, 4.78), (11.8, 4.78)),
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
    eixo.set_title(
        "Modelo Relacional SpaceFarm Box - Oracle (10 tabelas)",
        fontsize=17,
        weight="bold",
    )
    figura.tight_layout()
    figura.savefig(destino, dpi=220, bbox_inches="tight")
    plt.close(figura)
    return destino


def gerar_relatorio_oracle():
    diagrama = gerar_diagrama_oracle()
    texto = """1. Cenario

O banco organiza corpos celestes, habitats, sementes, substratos, cultivos,
sensores, leituras, modelos de IA, predicoes de risco e alertas. O objetivo e
preservar a rastreabilidade entre ambiente, telemetria, cultivo e decisao.

2. Modelagem

O schema atual possui dez tabelas em Primeira Forma Normal: TB_CORPO_CELESTE,
TB_HABITAT, TB_SEMENTE, TB_SUBSTRATO, TB_CULTIVO, TB_SENSOR,
TB_LEITURA_SENSOR, TB_MODELO_IA, TB_PREDICAO_RISCO e TB_ALERTA. O modelo usa
chaves primarias, nove relacionamentos por chave estrangeira, restricoes CHECK
e pelo menos cinco registros por tabela.

3. Comandos e integracao

O arquivo spacefarm_schema.sql contem DROP controlado, CREATE TABLE, INSERT
INTO, consultas de evidencia e COMMIT para Oracle SQL Developer. O adaptador
spacefarm_oracle.py usa oracledb thin mode e consulta as tabelas TB_* atuais
com JOINs para produzir relatorios de telemetria e risco.

4. Relacao com o dataset integrado

O dataset lunar integrado com 126 cenarios alimenta o simulador e orienta os
campos ambientais do modelo. Dados modelados nao sao apresentados como
medicoes biologicas observadas: ORIGEM_DADO e QUALIDADE_DADO preservam essa
distincao, enquanto risco e recomendacoes ficam em tabelas especificas.

5. Validacao

Os testes locais validam a estrutura das dez tabelas, insercoes minimas,
relacionamentos e aderencia das consultas Python ao schema atual. Esses testes
nao substituem os prints obrigatorios do Oracle SQL Developer conectado a uma
instancia real.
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
        figura.text(0.07, y, "- " + "\n  ".join(quebradas), color="white", fontsize=15, va="top")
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
                "Simulador agricola planetario com dataset integrado, fontes reais e modelagem explicita.",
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
                "126 cenarios integrados combinam gravidade, radiacao, poeira, atmosfera e cultivo.",
                "Fontes reais incluem NASA Moon Facts, OSDR/GeneLab, RadLab, ECLSS e estudos Apollo.",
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
                "Frontend WebGL: dashboard responsivo, cena 3D, Luna AI, relatorios e Web Serial.",
                "Luna AI considera radiacao, dose interna, pressao, O2, CO2, poeira e crescimento.",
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
                "O dataset integrado nao representa uma estufa lunar real em operacao.",
                "Variaveis sem medicao conjunta publicada sao modeladas e identificadas.",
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
