# Ingestão Cloud

Fluxo de referência:

```text
S3 (.json) -> Lambda -> validação -> RDS MySQL -> CloudWatch
```

## Banco

Execute `criar_tabela_rds.sql` em uma instância MySQL 8 antes de publicar a
Lambda. O schema usa `id_evento` como chave idempotente: uma nova entrega do
mesmo evento S3 não duplica registros.

Se já existir uma tabela criada pela versão anterior do projeto, faça backup e
recrie-a com o schema atual antes de implantar esta Lambda.

## Pacote da Lambda

O runtime da AWS já fornece `boto3`. Inclua `PyMySQL` no ZIP ou em uma Layer:

```powershell
python -m pip install -r infrastructure/cloud_telemetry/requirements.txt -t .lambda-package
Copy-Item infrastructure/cloud_telemetry/lambda_function.py .lambda-package/
Compress-Archive .lambda-package/* spacefarm_box-lambda.zip
```

Variáveis obrigatórias:

- `DB_HOST`
- `DB_USER`
- `DB_PASSWORD`
- `DB_NAME`

Variáveis opcionais:

- `DB_PORT`, padrão `3306`
- `DB_SSL_CA`, caminho do certificado CA do RDS
- `MAX_ARQUIVO_BYTES`, padrão `5242880`
- `MAX_LEITURAS_POR_ARQUIVO`, padrão `1000`
- `LOG_LEVEL`, padrão `INFO`

Em produção, armazene a credencial no Secrets Manager, use RDS em sub-rede
privada, TLS e um security group que aceite conexões apenas da Lambda.

## Contrato JSON

O arquivo pode conter um objeto ou uma lista. Exemplo:

```json
{
  "modo": "ESTUFA_LUNAR",
  "temperatura": 24.0,
  "umidade_ar": 55.0,
  "umidade_solo": 50.0,
  "pressao": 1013.0,
  "risco": "NORMAL"
}
```

O risco é recalculado pela Lambda. Um valor informado que contradiga as regras
é rejeitado, e a transação atual sofre rollback.

