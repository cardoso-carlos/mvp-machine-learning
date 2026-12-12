# MVP — Classificação de Bom ou Mau Pagador

MVP de classificação do perfil de pagamento de alunos. O fluxo completo é:

`dataset v12 → notebook Colab → Pipeline aprovado → API FastAPI → formulário web → PyTest`


## Estado atual

- dataset v12 validado: 50.000 registros e 23 colunas;
- alvo: `PERFIL_PAGADOR`;
- modelo aprovado: KNN com `StandardScaler`, `n_neighbors=3` e `weights="uniform"`;
- holdout: F1 `0,727637`, recall `0,693885` para `MAU_PAGADOR`;
- thresholds: F1 `>=0,70` e recall `>=0,50`;
- PyTest: `9 passed`;
- API: `GET /health` e `POST /predict`;
- front-end: `frontend/index.html`.

O modelo não deve ser substituído sem repetir o gate de qualidade e os testes.

## Estrutura

- `notebook/`: notebook Colab e experimentos de Machine Learning;
- `dataset/`: cópia de trabalho do dataset usado na demonstração;
- `data/`: espaço reservado para dados derivados;
- `backend/src/`: contratos, schema, serviço, API e persistência;
- `backend/model/`: somente o Pipeline aprovado;
- `artifacts/rejected/`: candidatos reprovados, nunca carregados pela API;
- `frontend/`: formulário web;
- `tests/`: testes automatizados e conjunto `golden`;
- `docs/`: arquitetura, segurança e roteiro do vídeo.

## Dados e contrato do modelo

Fonte pública da v12:

`https://raw.githubusercontent.com/cardoso-carlos/mvp-dataset-publico/refs/heads/main/dataset_dados_financeiro_alunos_v12.csv`

O modelo recebe somente estas 18 features:

`IDADE`, `SEXO`, `ESTADO_CIVIL`, `CIDADE`, `CURSO`, `MODALIDADE_ENSINO`, `PERIODO_CURSO`, `TIPO_INGRESSO`, `BENEFICIO_FINANCEIRO`, `BENEFICIO_FINANCEIRO_PERCENTUAL`, `DIA_VENCIMENTO_ESCOLHIDO`, `TRABALHA_ATUALMENTE`, `RESIDENCIA_PROPRIA_SIM_NAO`, `POSSUI_DEPENDENTES`, `RENDA_FAMILIAR`, `VALOR_PARCELA_PREVISTA`, `VALOR_PARCELA_PREVISTA_COM_DESCONTO`, `COMPROMETIMENTO_RENDA`.

`ID_CANDIDATO`, `BAIRRO`, `UF`, `MAU_PAGADOR` e `PERFIL_PAGADOR` não são aceitos no payload da API. A documentação de segurança explica por que a remoção de um identificador não equivale, sozinha, à anonimização completa.

## Interpretação das estimativas

As probabilidades apresentadas representam a proporção de votos dos três vizinhos mais próximos pelo modelo KNN. Portanto, os resultados podem aparecer em 0%, 33,3%, 66,7% ou 100%. Esses valores são estimativas do modelo e não probabilidades calibradas nem garantias de comportamento futuro.

## Instalação

Na raiz de `mvp-machine-learning`:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r backend/requirements.txt
```

## Execução da API

```bash
.venv/bin/uvicorn src.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

Verificação:

```bash
curl http://127.0.0.1:8000/health
```

Resposta esperada:

```json
{"status":"ok","model_loaded":true}
```

## Execução do front-end

Em outro terminal:

```bash
python3 -m http.server 5500 --directory frontend
```

Abra `http://127.0.0.1:5500`. A API permite, por padrão, as origens locais `localhost:5500` e `127.0.0.1:5500`. Em outro ambiente, configure `MVP_ALLOWED_ORIGINS` com uma lista separada por vírgulas e nunca use `*` com credenciais.

## Testes

```bash
.venv/bin/pytest -q
```

Os testes usam o `tests/fixtures/golden_test_pagador.csv`, não treinam novamente o modelo e falham se F1 ou recall ficarem abaixo dos thresholds.

## Notebook

Abra `notebook/mvp_bom_mau_pagador.ipynb` no Google Colab. O notebook carrega a v12 por URL, mantém o holdout separado, compara algoritmos, executa `GridSearchCV`, aplica o gate da Etapa 3A e só promove um artefato aprovado.

## Links da entrega

- [Notebook no Google Colab](https://colab.research.google.com/drive/1MfPfHPREB6tssITcQCcr6zy76OVMGUmA?usp=sharing)
- [Notebook no GitHub](notebook/mvp_bom_mau_pagador.ipynb)
- [Vídeo de apresentação](docs/MVP_Classificacao_Perfil_Pagamento_3min.mp4)
- [Vídeo de apresentação - Google Drive](https://drive.google.com/file/d/1Y2RftKhyaM36qsn6pgZ7iygLT0REo94E/view?usp=sharing)
- [Dataset público v12](https://raw.githubusercontent.com/cardoso-carlos/mvp-dataset-publico/refs/heads/main/dataset_dados_financeiro_alunos_v12.csv)

O link do Colab e o repositório devem estar acessíveis ao avaliador no momento da entrega. O vídeo está versionado junto ao projeto e tem duração inferior a três minutos.

## Segurança e privacidade

Leia [`docs/arquitetura_solid_e_seguranca.md`](docs/arquitetura_solid_e_seguranca.md) antes de usar dados reais. O documento cobre validação, pseudonimização, riscos de quasi-identificação, CORS, logs e carregamento seguro de `joblib`.

## Manuais de entrega

- [`docs/manual_execucao_local.md`](docs/manual_execucao_local.md): instalação e execução na máquina local;

