# Cloud AWS - SpaceFarm Box

Pipeline principal da simulacao:

```text
simular_cultivo_espacial.py -> JSON -> S3 -> Lambda -> RDS MySQL -> CloudWatch
```

A Lambda aceita diretamente o contrato JSON gerado por:

```powershell
python apps/cli/simular_cultivo_espacial.py `
  --substrato APOLLO_17 `
  --dias 20 `
  --saida examples/agriculture_space/exemplo_apollo17_dia20.json
```

## Configuracao

Variaveis obrigatorias:

- `RDS_HOST`
- `RDS_DB`
- `RDS_USER`
- `RDS_PASSWORD`

Variaveis opcionais:

- `RDS_PORT`, padrao `3306`;
- `RDS_SSL_CA`, caminho do certificado CA para TLS;
- `MAX_S3_OBJECT_BYTES`, padrao `5242880`.

Para montar o pacote da Lambda:

```powershell
python -m pip install -r deliverables/cloud/requirements.txt -t pacote
```

Em producao, use AWS Secrets Manager, RDS privado, TLS, IAM de privilegio
minimo e um security group que permita acesso somente a partir da Lambda.

## Evidencias obrigatorias

O codigo e os testes locais nao comprovam implantacao. A entrega da disciplina
deve incluir capturas ou exportacoes verificaveis de:

1. objeto JSON no bucket S3;
2. trigger S3 configurado na Lambda;
3. execucao bem-sucedida no CloudWatch Logs;
4. linha inserida no RDS consultada pelo MySQL Workbench ou cliente equivalente;
5. reprocessamento do mesmo objeto retornando `skipped`, demonstrando idempotencia.

O fluxo de telemetria ambiental complementar permanece em `infrastructure/cloud_telemetry`.
