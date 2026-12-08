# AVISO: bootstrap H10 antigo é OBSOLETO

Os arquivos abaixo, na raiz do repositório, vêm do bootstrap antigo do H10 e **não devem ser usados nem citados**:

- `bootstrap_h10.py` (execução bloqueada)
- `H10_BOOTSTRAP_UF_SORTEIOS.csv`, `H10_BOOTSTRAP_UF_REPLICAS.csv`, `H10_BOOTSTRAP_UF_PHI_IC95.csv`, `H10_BOOTSTRAP_UF_CONTRASTES.csv`

O motivo é que, nesse bootstrap, a taxa nacional de referência era recalculada a cada réplica a partir das UFs sorteadas. O correto é calculá-la uma única vez, com todos os dados, e mantê-la fixa.

A versão correta está em `analises_h10/bootstrap_referencia_fixa/`. Ela tem o código (`bootstrap_ref_fixa.py`), os testes, o relatório metodológico e os resultados com B = 2.000, 5.000 e 10.000 réplicas. A execução final é `resultados/B10000_semente20261205/`.

Os arquivos antigos ficam no repositório só como registro histórico e para a comparação antigo × novo feita em `comparar_e_estabilidade.py`. As branches antigas `bootstrap-h10-pareado` e `sincroniza-notebook` foram removidas. O conteúdo delas está preservado apenas nas etiquetas (tags) `obsoleto/bootstrap-h10-pareado` e `obsoleto/sincroniza-notebook`.
