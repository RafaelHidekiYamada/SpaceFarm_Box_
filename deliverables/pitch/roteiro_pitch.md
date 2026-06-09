# SpaceFarm Box — Roteiro do Pitch
## Global Solution 2026.1 — FIAP Tecnólogo em IA

**Duração total: 5 minutos**
**Formato: narração humana com código rodando na tela**
**Plataforma: YouTube não listado**
**Quem grava:** um integrante narra; outro compartilha a tela

---

## PREPARO ANTES DE GRAVAR

1. Abrir terminal no diretório raiz do projeto
2. Garantir que `pip install -e .` foi executado
3. Ter abertos (mas minimizados): Oracle SQL Developer, AWS Console, Wokwi
4. Testar o comando principal antes de gravar:
   ```
   python apps/cli/simular_cultivo_espacial.py --substrato APOLLO_17 --dias 20
   python apps/cli/simular_cultivo_espacial.py --substrato JSC1A --dias 20
   ```
5. Ter o paper Paul et al. 2022 aberto em uma aba do navegador
6. Garantir `pytest . -v` retorna 0 failed antes de iniciar

---

## SEGMENTO 1 — O PROBLEMA REAL [0:00–0:30] (30 segundos)

**Tela:** slide ou imagem do solo lunar Apollo + capa do paper Paul et al. 2022

**Narração:**
"Cada quilograma de carga enviado ao espaço custa mais de dois mil dólares.
Em missões de longa duração à Lua ou a Marte, cultivar alimentos no local
pode mudar esse cálculo — mas ninguém ainda sabe com certeza se as plantas
crescem no solo lunar real.

Em 2022, pesquisadores da Universidade da Flórida publicaram na Communications
Biology o experimento usado neste projeto: Arabidopsis thaliana
cultivada em amostras de regolito das missões Apollo 11, 12 e 17.
Nenhum modelo preditivo foi construído sobre esses dados. Até agora."

---

## SEGMENTO 2 — A SOLUÇÃO EM AÇÃO [0:30–2:00] (90 segundos)

**Tela:** terminal em tela cheia

**Narração + ação simultânea:**

"SpaceFarm Box é um simulador de viabilidade agrícola planetária.
Você informa o substrato lunar — eu vou rodar agora com Apollo 17."

*[DIGITAR E EXECUTAR ao vivo:]*
```
python apps/cli/simular_cultivo_espacial.py --substrato APOLLO_17 --dias 20
```

*[Enquanto o JSON aparece na tela:]*
"Olha o resultado: diâmetro da roseta previsto — 7.24 milímetros no dia 20.
Crescimento relativo ao controle terrestre: 36.7%. Abaixo do threshold de
viabilidade de 60%. Rótulo: NAO_VIAVEL.

Agora o controle. O mesmo sistema com JSC-1A — o simulante terrestre:"

*[EXECUTAR:]*
```
python apps/cli/simular_cultivo_espacial.py --substrato JSC1A --dias 20
```

*[Enquanto o segundo JSON aparece:]*
"100% de crescimento relativo. VIAVEL. A diferença não está no cultivo —
está no solo. É exatamente essa diferença que o modelo aprendeu a prever,
a partir de dados reais das missões Apollo."

---

## SEGMENTO 3 — O PIPELINE INTEGRADO [2:00–3:30] (90 segundos)

**Tela:** alternar rapidamente entre janelas abertas (8-10 segundos cada)

**Narração:**
"Cada disciplina do semestre alimenta esse pipeline."

*[MOSTRAR: Wokwi ou ESP32 físico com sensores funcionando]*
"O ESP32 é a câmara de simulação física. Temperatura, umidade, pressão.
Três níveis de alerta. Dois sensores com redundância automática."

*[MOSTRAR: terminal com `pytest . -v` rodando — resultado: 0 failed]*
"A suíte automatizada cobre dados, modelos, firmware, cloud e frontend.
Rastreabilidade científica por
SHA-256: qualquer pessoa pode verificar que o modelo treinado corresponde
exatamente aos dados publicados na Communications Biology."

*[MOSTRAR: Oracle SQL Developer — SELECT nas 5 tabelas]*
"Banco relacional Oracle com cinco tabelas. Os mesmos substratos Apollo
que estão no paper estão aqui, com FK garantindo integridade."

*[MOSTRAR: AWS Console — S3 com arquivo + CloudWatch logs]*
"AWS: um arquivo JSON cai no S3, o Lambda processa, insere no RDS MySQL,
CloudWatch registra. Idempotência garantida por chave única."

*[MOSTRAR: terminal com o resultado do OSINT — eventos NASA DONKI]*
"OSINT via NASA DONKI: coletamos 41 eventos solares reais. Um flare M3.9
ocorreu em sete de maio de 2021 — o mesmo período do experimento Paul et al.
Dados públicos da NASA confirmados automaticamente por Python."

---

## SEGMENTO 4 — HONESTIDADE CIENTÍFICA [3:30–4:30] (60 segundos)

**Tela:** mostrar o JSON com campo de métricas/limitações ou o relatório ML

**Narração:**
"O que diferencia esse projeto não é só o que ele faz — é o que ele admite
que não faz.

R² menos 0.21 no Apollo 17. O modelo erra especificamente no substrato
que dá nome ao exemplo principal. Está documentado: quatro repetições com
desvio padrão de 5.2 milímetros. Esconder isso seria desonestidade.
Declarar é maturidade científica.

O experimento ocorreu na Terra, com gravidade terrestre. Não modelamos
microgravidade nem radiação cósmica. Isso está declarado no contrato da API.

E a validação do modelo — nunca usamos divisão aleatória de dados.
Sempre Leave-One-Plate-Out: o modelo nunca viu dados da placa que está
sendo avaliada. É a mesma estratégia que um laboratório real usaria."

---

## SEGMENTO 5 — CONEXÃO COM O FUTURO [4:30–5:00] (30 segundos)

**Tela:** slide final com nome do projeto + logo FIAP + nomes dos integrantes

**Narração:**
"O NASA LEAF — o primeiro experimento com plantas cultivadas na superfície
lunar — está previsto para Artemis IV, em 2028.

Quando os dados chegarem, vão precisar de um modelo terrestre para
comparação e interpretação. Construímos esse modelo, sobre os mesmos dados
que fundamentaram as hipóteses da missão.

SpaceFarm Box. Arthur Lins Ocanha RM 570110, Lethícia Dias Pereira
RM 571431, Rafael Hideki Yamada RM 571041. FIAP, 2026."

---

## CHECKLIST ANTES DE POSTAR

- [ ] Duração total: <= 5 minutos
- [ ] Narração humana (não TTS)
- [ ] Código executando ao vivo na tela (segmento 2 obrigatório)
- [ ] Output do pytest visível (0 failed)
- [ ] Nome completo e RM dos três integrantes mencionados ou na tela
- [ ] YouTube: visibilidade = Não listado (unlisted)
- [ ] Link copiado para incluir no ZIP de entrega

---

## ARQUIVOS PARA O ZIP DE ENTREGA (Bloco 6)

  - docs/descricao_projeto.txt (raiz do repositório)
  - deliverables/pitch/roteiro_pitch.md
  - Link do YouTube unlisted com o pitch gravado
