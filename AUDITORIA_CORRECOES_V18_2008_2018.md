# Auditoria das correções numéricas do V18 — Artigo 2 (2008–2018)

**Data:** 12/12/2026  
**Branch:** `reconstrucao-horiuchi-artigo2`

## Conclusão

Os valores da coluna “Recalculado” do arquivo de correções do V18 foram confirmados, até o arredondamento apresentado, contra as saídas versionadas da decomposição Horiuchi do Artigo 2. A conferência foi feita diretamente sobre as contribuições por idade e causa, a tabela suplementar de causas externas e os endpoints de e₀.

## Cadeia de cálculo

1. `IBGE2024_TAXAS_POPULACAO_2008_2018.csv`: taxas totais por idade e população.
2. `SIM_CAUSAS_2008_2018.csv`: óbitos agregados por UF, ano, sexo, idade e causa.
3. `gerar_tabelas_artigo2_horiuchi.py`: agrega UFs por região, calcula a participação das causas nos óbitos SIM e aplica essa participação às taxas totais do IBGE.
4. `horiuchi_decomposition.py`: decomposição de Horiuchi, Wilmoth e Pletcher (2008), com 50 passos e diferenças finitas centradas.
5. `CONTRIBUICOES_HORIUCI_IDADE_CAUSA.csv`: contribuições por causa e faixa etária.
6. `TABELA_SUPLEMENTAR_EXTERNAS_HOMENS_E0.csv`: soma as contribuições de agressões, transporte e demais externas.
7. `MEDIDAS_ENDPOINTES_2008_2018.csv`: níveis de e₀ em 2008 e 2018.

## Valores confirmados

Valores em anos; números integrais reproduzidos do CSV suplementar.

| Região | Agressões | Transporte | Demais externas | Causas externas | Mudança total e₀ |
|---|---:|---:|---:|---:|---:|
| Norte | −0,465034 | +0,228010 | +0,010116 | −0,226908 | +1,905620 |
| Nordeste | −0,333289 | +0,084941 | +0,105926 | −0,142423 | +1,536086 |
| Sudeste | +0,259971 | +0,312279 | −0,027597 | +0,544653 | +2,519184 |
| Sul | +0,205439 | +0,345376 | −0,022735 | +0,528080 | +2,660936 |
| Centro-Oeste | +0,089630 | +0,325645 | +0,027593 | +0,442867 | +2,302830 |

Os valores arredondados a duas casas reproduzem a coluna recalculada do memorando.

### Conferência dos trechos do texto

- e₀ masculino em 2018: Sul = 73,299793 (73,30); Nordeste = 71,562541 (71,56).
- Ganhos 2008–2018: Sul = 2,660936; Nordeste = 1,536086; diferença = 1,124850 (1,12).
- Agressões no contraste Sul–Nordeste: 0,205439 − (−0,333289) = 0,538729 (0,54); participação = 47,89% (48%).
- Agressões aos 15–29 anos: Nordeste = −0,267874 (−0,27), de −0,333289; Norte = −0,323905 (−0,32), de −0,465034.
- Transporte no contraste Sul–Nordeste = +0,260435 (+0,26).
- Demais externas = −0,128661 (−0,13).
- Neoplasias = +0,381958 (+0,38); circulatórias = +0,294084 (+0,29); respiratórias = +0,254725 (+0,25); perinatais = −0,212583 (−0,21).

### Fechamento

O maior erro absoluto de fechamento para e₀ masculino nas cinco regiões foi 1,134701 × 10⁻⁶ ano (Sul). A nota “erro inferior a 0,00001 ano” é correta e conservadora. A nota anterior “inferior a 0,000001 ano” era incorreta.

## Proveniência SIM: distinção necessária

O memorando informa que seu recálculo específico usou os insumos SIM já agregados e não repetiu a extração DBC naquela operação. Separadamente, a execução GitHub Actions `48750941444` foi concluída com sucesso e registrou a etapa “Extrair novamente o SIM com a correção de IDADE=000”, seguida de auditoria, geração das tabelas, comparação Horiuchi–Shapley e versionamento dos resultados. A tabela suplementar dessa branch reproduz os valores do memorando até o arredondamento.

Portanto, os valores estão confirmados contra a saída do pipeline versionado e executado. A descrição do memorando sobre a extração não deve ser confundida com a execução automatizada posterior, que efetivamente repetiu a extração SIM.

## Escopo da alteração editorial

As correções numéricas foram incorporadas ao manuscrito V18: tabela regional de causas externas, níveis de e₀ de 2018, ganhos regionais, contraste Sul–Nordeste, contribuições por idade e causa na seção de resultados e discussão, e nota de fechamento.

Esta atualização corrige o bloco de causas externas e os trechos textuais dependentes. Não substitui as tabelas completas de decomposição por todos os grupos de causas; essas saídas permanecem separadas e exigem decisão editorial específica para incorporação ao artigo.
