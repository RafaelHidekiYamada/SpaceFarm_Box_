# Proveniencia dos datasets

Arquivos normalizados a partir dos cinco documentos fornecidos:

| Arquivo local | Conteudo |
| --- | --- |
| `medicoes_individuos.csv` | Diametro diario das rosetas por placa e substrato |
| `composicao_regolito.csv` | Composicao quimica dos quatro substratos |
| `genes_coordenados_fig3_fig4.csv` | Genes coordenados por sitio e morfologia |
| `genes_morfologia.csv` | Expressao e anotacoes de estresse por fenotipo |
| `apollo17_geoquimica.xlsx` | Catalogo geoquimico amplo de amostras Apollo 17 |

Os quatro suplementos pertencem ao artigo de Paul, Elardo e Ferl (2022),
*Plants grown in Apollo lunar regolith present stress-associated
transcriptomes that inform prospects for lunar exploration*, Communications
Biology 5, 382.

DOI: https://doi.org/10.1038/s42003-022-03334-8

O script `data/integrar_datasets_agricultura_lunar.py` registra SHA-256 e
tamanho de cada fonte em `data/agricultura_espacial/proveniencia.json`.
O arquivo geoquimico Apollo 17 nao contem uma chave confirmada para a amostra
vegetal 70051 e nao e unido diretamente as medicoes de crescimento.
