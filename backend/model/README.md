# Modelo embarcado

Somente um Pipeline aprovado pelos thresholds pode existir neste diretório: `pipeline_pagador.pkl`.

Artefatos reprovados ficam em `../artifacts/rejected/` e não podem ser carregados pelo back-end. O carregador constrói o nome do arquivo internamente e rejeita links simbólicos.

O artefato atual foi aprovado no holdout v12 com F1 `0,727637` e recall `0,693885`. Antes de substituir o arquivo, execute novamente o notebook, o gate de qualidade e `pytest -q`.
