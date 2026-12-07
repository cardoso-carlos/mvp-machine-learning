# Arquitetura, SOLID, Segurança e Privacidade

## 1. Visão geral

O MVP separa treinamento, inferência, transporte HTTP e apresentação:

```text
dataset público v12
        │
        ▼
notebook Colab ──► Pipeline scikit-learn aprovado ──► backend/model/pipeline_pagador.pkl
                                                            │
                                      ┌─────────────────────┴─────────────────────┐
                                      ▼                                           ▼
                              schema + serviço                            API FastAPI
                                                                                 │
                                                                                 ▼
                                                                    frontend/index.html
```

O Pipeline contém o pré-processamento e o KNN. O back-end não refaz `OneHotEncoder`, imputação ou escalonamento; ele apenas valida a entrada, constrói uma linha com as 18 features na ordem contratada e chama o artefato.

## 2. Componentes e responsabilidades

- `notebook/mvp_bom_mau_pagador.ipynb`: carga por URL, análise, holdout, comparação, busca, avaliação e gate;
- `src/domain/interfaces.py`: contratos `Protocol` para o modelo, repositório e construtor de entrada;
- `src/schemas/aluno_schema.py`: contrato Pydantic, limites, campos obrigatórios e invariantes financeiras;
- `src/ml/preprocessador.py`: ordem exata das 18 features, sem duplicar o pré-processamento do Pipeline;
- `src/ml/persistencia.py`: carrega somente `pipeline_pagador.pkl` no diretório aprovado;
- `src/ml/carregador.py`: cache thread-safe para não recarregar o modelo a cada requisição;
- `src/services/predicao_service.py`: caso de uso independente de FastAPI;
- `src/api/routes.py`: contratos HTTP e mapeamento de erros;
- `src/main.py`: composition root, modelo embarcado e política CORS;
- `frontend/index.html`: coleta os campos permitidos e apresenta a previsão;
- `tests/`: validação do artefato, thresholds e serviço com dublê.

## 3. Aplicação dos princípios SOLID

- Single Responsibility: schema, persistência, cache, serviço, API e apresentação possuem responsabilidades separadas;
- Open/Closed: novos repositórios ou modelos podem implementar os `Protocol` sem alterar o serviço;
- Liskov Substitution: o serviço aceita o mesmo contrato para o Pipeline real e para dublês de teste;
- Interface Segregation: os contratos são pequenos e específicos, sem obrigar todos os consumidores a conhecer HTTP ou persistência;
- Dependency Inversion: `PredicaoService` depende de contratos de modelo e construção de entrada, não de `joblib` ou FastAPI.

## 4. Contrato de entrada e prevenção de vazamento

O schema rejeita campos desconhecidos (`extra="forbid"`). Portanto, a API não aceita:

- `ID_CANDIDATO`;
- `MAU_PAGADOR`;
- `PERFIL_PAGADOR`;
- `BAIRRO` e `UF`.

Também são validados idade, percentuais, dia de vencimento, flags binárias, valores financeiros e a regra de que a parcela com desconto não supera a parcela prevista. A validação do cliente é apenas auxiliar; a validação do servidor é obrigatória.

## 5. Segurança do artefato

`joblib` usa mecanismos de serialização baseados em pickle. Carregar um arquivo não confiável pode executar código arbitrário. Por isso:

1. a API não aceita upload de modelo;
2. o caminho do arquivo é definido pelo composition root;
3. o carregador constrói internamente somente `backend/model/pipeline_pagador.pkl`;
4. links simbólicos e arquivos ausentes são rejeitados;
5. artefatos em `artifacts/rejected/` nunca são carregados;
6. dependências são fixadas em `backend/requirements.txt`;
7. alterações do modelo devem repetir o notebook, o gate e o PyTest.

Hash SHA-256 do artefato aprovado atual:

`046d745bcbbb540a48cb9bee2315d9d8974d120c5c8acced536baa63efdfb994`

Em produção, o hash deve ser verificado no processo de entrega e o arquivo deve ter permissões de leitura restritas ao processo da API.

## 6. CORS, transporte e API

O back-end permite somente, por padrão, estas origens locais:

- `http://localhost:5500`;
- `http://127.0.0.1:5500`.

São permitidos apenas `GET` e `POST`, sem credenciais. Em produção, configure uma allowlist com o domínio real, use HTTPS, autenticação/autorização, rate limiting, limite de tamanho do corpo e observabilidade sem dados sensíveis. Nunca substitua a allowlist por `*` sem uma análise específica.

## 7. Anonimização, pseudonimização e LGPD

O `ID_CANDIDATO` é um identificador direto e foi excluído das features e do payload. Isso é supressão de identificador, não prova de anonimização completa.

`CIDADE`, `CURSO`, idade, renda, parcela e comprometimento de renda podem funcionar como quasi-identificadores quando combinados. Para dados reais:

- não publique o CSV bruto;
- substitua identificadores por um token interno não reversível no ambiente de análise;
- remova ou generalize cidade e curso de baixa frequência;
- avalie faixas ou arredondamento para renda e valores financeiros, sabendo que isso exige novo treinamento e validação;
- mantenha a chave de reidentificação, se necessária, separada e com acesso restrito;
- defina finalidade, retenção, controle de acesso e descarte;
- registre base legal e revisão de privacidade antes de uso produtivo.

A v12 é adequada para a demonstração técnica do MVP, mas a presença de atributos financeiros e geográficos exige revisão de privacidade antes de qualquer uso real.

## 8. Logs e operação

Não registrar payload completo, renda, curso, cidade ou probabilidades associadas a um identificador. Logs devem conter apenas correlação técnica, status HTTP, duração e erros sanitizados. Segredos devem ficar fora do código e do Git.

## 9. Qualidade e limitações

O gate aprovado apresentou F1 `0,727637` e recall `0,693885` no holdout v12. O `golden` possui 10.000 registros e os testes PyTest confirmam F1 `>=0,70` e recall `>=0,50`.

As comparações de KNN/SVM e a estabilidade usam amostras técnicas para controlar o custo computacional da v12. O candidato final foi refitado em todo o treino antes do holdout. Isso deve ser registrado ao comparar futuras versões. O modelo não deve ser interpretado como decisão automática sem revisão de viés, monitoramento de drift e avaliação de impacto.
