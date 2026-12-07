# Manual de execução local — MVP de Classificação de Pagador

Este manual explica como executar o notebook, a API, o formulário web e os testes em uma máquina local.

## 1. Pré-requisitos

- Python 3.12 ou superior;
- Git;
- navegador web;
- acesso à internet para carregar o dataset público da v12 e instalar dependências.

O projeto deve ser executado a partir de `04_MVP/mvp-machine-learning/`.

## 2. Criar o ambiente e instalar dependências

Linux/macOS:

```bash
cd 04_MVP/mvp-machine-learning
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r backend/requirements.txt
```

Windows PowerShell:

```powershell
Set-Location 04_MVP/mvp-machine-learning
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
```

O ambiente `.venv/` é local e está no `.gitignore`; nunca deve ser enviado ao GitHub.

## 3. Conferir os artefatos

O modelo aprovado precisa existir em `backend/model/pipeline_pagador.pkl` e o conjunto de testes em `tests/fixtures/golden_test_pagador.csv`.

Para conferir o hash atual do modelo:

```bash
sha256sum backend/model/pipeline_pagador.pkl
```

Hash registrado na documentação atual:

```text
046d745bcbbb540a48cb9bee2315d9d8974d120c5c8acced536baa63efdfb994
```

Não carregue arquivos de `artifacts/rejected/` manualmente. O back-end aceita somente o nome `pipeline_pagador.pkl` no diretório `backend/model/`.

## 4. Executar a API

Na raiz do projeto:

```bash
.venv/bin/uvicorn src.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

No Windows PowerShell:

```powershell
.\.venv\Scripts\python.exe -m uvicorn src.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

A API ficará disponível em `http://127.0.0.1:8000`.

### 4.1 Verificar disponibilidade

```bash
curl http://127.0.0.1:8000/health
```

Resposta esperada:

```json
{"status":"ok","model_loaded":true}
```

### 4.2 Testar uma predição via terminal

O payload precisa conter exatamente as 18 features abaixo, sem `ID_CANDIDATO` e sem qualquer coluna de alvo:

```bash
curl -X POST http://127.0.0.1:8000/predict \
  -H 'Content-Type: application/json' \
  -d '{
    "IDADE": 25,
    "SEXO": "F",
    "ESTADO_CIVIL": "SOLTEIRO(A)",
    "CIDADE": "GOIANIA",
    "CURSO": "ADMINISTRACAO",
    "MODALIDADE_ENSINO": "PRESENCIAL",
    "PERIODO_CURSO": "NOTURNO",
    "TIPO_INGRESSO": "VESTIBULAR",
    "BENEFICIO_FINANCEIRO": "NENHUM",
    "BENEFICIO_FINANCEIRO_PERCENTUAL": 0,
    "DIA_VENCIMENTO_ESCOLHIDO": 10,
    "TRABALHA_ATUALMENTE": 1,
    "RESIDENCIA_PROPRIA_SIM_NAO": 0,
    "POSSUI_DEPENDENTES": 0,
    "RENDA_FAMILIAR": 3000,
    "VALOR_PARCELA_PREVISTA": 500,
    "VALOR_PARCELA_PREVISTA_COM_DESCONTO": 500,
    "COMPROMETIMENTO_RENDA": 16.67
  }'
```

Resposta esperada, com valores que podem variar conforme a entrada:

```json
{
  "classe": "BOM_PAGADOR",
  "probabilidade_bom_pagador": 0.66,
  "probabilidade_mau_pagador": 0.33
}
```

Campos ausentes, extras, alvo enviado ou parcela com desconto superior à parcela prevista resultam em HTTP 422.

## 5. Executar o front-end

Com a API rodando, abra outro terminal na raiz do projeto:

```bash
python3 -m http.server 5500 --directory frontend
```

No Windows PowerShell:

```powershell
py -m http.server 5500 --directory frontend
```

Abra `http://127.0.0.1:5500`. A API permite, por padrão, as origens locais `localhost:5500` e `127.0.0.1:5500`. Para outra origem, configure `MVP_ALLOWED_ORIGINS` antes de iniciar a API. Não use `*` em produção.

## 6. Executar os testes

```bash
.venv/bin/pytest -q
```

Resultado validado atualmente:

```text
9 passed
```

Os testes usam o `tests/fixtures/golden_test_pagador.csv`, não treinam novamente o modelo e falham se F1 ou recall ficarem abaixo dos thresholds.

## 7. Executar o notebook

O notebook principal está em `notebook/mvp_bom_mau_pagador.ipynb`. Ele carrega a v12 diretamente da URL pública:

```text
https://raw.githubusercontent.com/cardoso-carlos/mvp-dataset-publico/refs/heads/main/dataset_dados_financeiro_alunos_v12.csv
```

O fluxo é: carga e validação; análise exploratória; separação de features e alvo; holdout 80/20; pré-processamento em Pipeline; comparação de KNN, árvore, Naive Bayes e SVM; `GridSearchCV`; avaliação; diagnóstico de estabilidade; gate; exportação condicional.

Para a entrega acadêmica, o notebook ainda deve ser aberto e executado em uma sessão limpa do Google Colab. A execução local não substitui essa evidência.

## 8. Solução de problemas

### `ModuleNotFoundError: No module named 'src'`

Execute a API com `--app-dir backend` e a partir da raiz de `mvp-machine-learning`.

### HTTP 422 em `/predict`

Verifique os 18 campos, os tipos numéricos, flags `0/1`, percentuais dentro dos limites e a regra da parcela com desconto.

### Erro de CORS no navegador

Confirme que o front-end está em uma origem permitida ou configure `MVP_ALLOWED_ORIGINS` antes de iniciar a API.

### Modelo não encontrado

Confirme que `backend/model/pipeline_pagador.pkl` existe e que não foi substituído por um arquivo de `artifacts/rejected/`.
