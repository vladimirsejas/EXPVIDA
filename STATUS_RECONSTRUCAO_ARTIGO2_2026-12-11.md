# Estado consolidado — Artigo 2 / reconstrução das Tabelas 2 e 3

**Atualizado em:** 11/12/2026, 06h (horário de Brasília)  
**Repositório:** `vladimirsejas/EXPVIDA`  
**Branch de trabalho:** `reconstrucao-horiuchi-artigo2`  
**Commit executado pelo workflow:** `5cef7370e019fcd770ec4ead9409a87823dcdac4`  
**Workflow concluído:** run `48749148070` — sucesso integral.  
**Artefato:** `tabelas-artigo2-horiuchi-2008-2018`, ID `16501933678`, SHA-256 `9747c146c67fa1a29ecfef7c6ed10ba0e139a3d2e97b420d766c306463d1bc14`. Expira em 25/12/2026.

## 1. O que está efetivamente concluído

- Extração do SIM para 2008 e 2018 refeita a partir dos arquivos DBC, com auditoria de `TIPOBITO`, idade desconhecida e registros inválidos.
- Insumos demográficos IBGE — revisão 2024 — inspecionados, normalizados e conferidos entre UFs e grandes regiões.
- Tabelas 2 (decomposição de e₀) e 3 (decomposição de e†) geradas por Horiuchi, Wilmoth e Pletcher (2008), com 50 passos.
- Tabela suplementar de decomposição das causas externas para homens/e₀ gerada.
- Auditoria de fechamento e comparação independente com Shapley exato executadas.
- Artefato de execução armazenado no GitHub Actions; contém 20 arquivos, incluindo insumos, auditorias, tabelas CSV/Markdown e diretório `SAIDA_HORIUCI_ARTIGO2/`.

## 2. Auditoria do SIM — execução 48749148070

- 54 combinações UF-ano auditadas (27 UFs × 2008/2018).
- 2.393.726 registros lidos e analisados.
- 2.393.726 registros alocados.
- Óbitos fetais excluídos: 0.
- TIPOBITO inválido: 0.
- IDADE=000 ignorada: 0.
- Causa básica ausente/inválida: 0.
- 23.366 linhas agregadas por causa/idade/sexo.
- Faixas etárias: 0, 1, 5, 10, …, 85 e 90+.

**Nota de interpretação:** os contadores zerados significam que, nesta extração, não houve registros classificados nessas categorias; não significam que as regras de tratamento deixaram de ser aplicadas. Confirmar localmente a composição dos DBCs e a codificação de `TIPOBITO` na retomada com VS Code.

## 3. Resultados de fechamento

- e₀: as contribuições por causa mais o componente nAx reproduzem a mudança observada.
- e†: as contribuições por causa reproduzem a mudança observada.
- Maior erro absoluto de fechamento Horiuchi: **1,424431 × 10⁻⁶ ano**.
- Maior diferença entre endpoint reconstruído de e₀ e IBGE: **3,1494 × 10⁻¹⁰**.
- A decomposição foi executada com 50 passos.

## 4. Comparação Horiuchi × Shapley exato

- 276 linhas comparadas.
- Shapley fecha numericamente com erro máximo de **2,442 × 10⁻¹⁵**.
- Maior diferença absoluta entre as contribuições dos métodos: **0,006620 ano**.
- A maior diferença observada foi em e†, Norte, mulheres, causas mal definidas: Horiuchi 0,226350; Shapley 0,232971.
- Para e₀, o componente nAx permanece separado das causas; o cálculo Shapley usa 12 fatores (11 grupos de causas + nAx), com 4.096 coalizões. Para e†, usa 11 grupos e 2.048 coalizões.

**Interpretação provisória:** a comparação não indica divergência numérica grande entre os métodos; ainda é necessário avaliar se as diferenças alteram a interpretação substantiva de cada grupo e confirmar a convenção metodológica no manuscrito.

## 5. Valores nacionais que saíram nesta execução

### Tabela 2 — mudança de e₀, Brasil, 2008–2018 (anos)

| Grupo | Homens | Mulheres |
|---|---:|---:|
| Infecciosas, gravidez, parto e puerpério | +0,1570 | +0,1059 |
| Afecções perinatais | +0,2314 | +0,1921 |
| Circulatórias | +0,8397 | +1,0210 |
| Digestivas | +0,1477 | +0,0563 |
| Endócrinas, nutricionais e metabólicas | +0,0602 | +0,1811 |
| Causas externas | +0,2562 | +0,0509 |
| Neoplasias | +0,1579 | +0,0326 |
| Respiratórias | +0,0590 | −0,0321 |
| Causas mal definidas | +0,3970 | +0,3908 |
| Outras causas | −0,0811 | −0,2539 |
| nAx (componente não atribuível a causas) | +0,0073 | +0,0073 |
| Mudança total de e₀ | **+2,2322** | **+1,7520** |

### Tabela 3 — mudança de e†, Brasil, 2008–2018 (anos)

| Grupo | Homens | Mulheres |
|---|---:|---:|
| Infecciosas, gravidez, parto e puerpério | −0,1206 | −0,1259 |
| Afecções perinatais | −0,1834 | −0,1613 |
| Circulatórias | +0,1290 | +0,0914 |
| Digestivas | −0,0749 | −0,0238 |
| Endócrinas, nutricionais e metabólicas | −0,0018 | −0,0123 |
| Causas externas | −0,1830 | −0,1016 |
| Neoplasias | −0,0515 | −0,0485 |
| Respiratórias | −0,1431 | −0,1668 |
| Causas mal definidas | +0,0826 | +0,1015 |
| Outras causas | −0,2397 | −0,3099 |
| Mudança total de e† | **−0,7864** | **−0,7573** |

**Importante:** estes são os valores efetivamente impressos pela execução concluída. Não devem ser inseridos no manuscrito como finais antes da conferência dos CSVs do artefato e da revisão da definição operacional de e†, das causas e dos denominadores.

## 6. Arquivos do artefato

Artefato GitHub Actions:  
`https://github.com/vladimirsejas/EXPVIDA/actions/runs/48749148070/artifacts/16501933678`

Arquivos esperados no pacote:
- `SIM_CAUSAS_2008_2018.csv`
- `SIM_QUALIDADE_2008_2018.csv`
- `IBGE2024_TAXAS_POPULACAO_2008_2018.csv`
- `IBGE2024_AUDITORIA_2008_2018.csv`
- `IBGE2024_AX_2008_2018.csv`
- `IBGE2024_E0_2008_2018.csv`
- `IBGE2024_CONFERENCIA_AGREGACAO_UF_REGIAO.csv`
- `SAIDA_HORIUCI_ARTIGO2/TABELA2_HORIUCI_E0.csv`
- `SAIDA_HORIUCI_ARTIGO2/TABELA3_HORIUCI_EDAGGER.csv`
- `SAIDA_HORIUCI_ARTIGO2/AUDITORIA_FECHAMENTO_HORIUCI.csv`
- `SAIDA_HORIUCI_ARTIGO2/COMPARACAO_HORIUCI_SHAPLEY.csv`
- `tab2.md`, `tab3.md` e tabela suplementar.

## 7. Pendências para a próxima sessão — não perder esta ordem

1. Baixar e preservar localmente o artefato antes de 25/12/2026.
2. Conferir diretamente os CSVs: combinações esperadas, duplicatas, valores ausentes, somas e sinais; confirmar que a comparação Shapley está incluída no pacote.
3. Auditar a extração DBC e a codificação de `TIPOBITO`, apesar dos contadores zerados; confirmar se os DBCs fornecidos já contêm apenas óbitos não fetais.
4. Rodar análise de estabilidade com dados reais usando 50, 100 e 200 passos (o teste automatizado atual 50 × 200 é sintético).
5. Verificar se os grupos de causas e a fórmula operacional de e† correspondem exatamente ao texto do método e às fontes.
6. Só depois atualizar a narrativa, tabelas e documento DOCX do manuscrito; conferir também gráficos e suplemento.
7. Registrar proveniência de cada tabela: DBC → extração → agregação → taxa → decomposição → CSV/Markdown → manuscrito.

## 8. Integridade do projeto

- Trabalho restrito à branch `reconstrucao-horiuchi-artigo2`.
- Não houve merge em `main`, publicação ou submissão à revista.
- As saídas anteriores sem proveniência documental completa, associadas à tentativa de reprodução do estudo de Calazans, continuam descartadas como validação. A execução atual é uma reconstrução independente com insumos e código rastreáveis.
- O sucesso do workflow comprova que o pipeline executou e fechou numericamente; não substitui a auditoria científica final nem a conferência local dos arquivos.
