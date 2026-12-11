# Auditoria da completude do SIM no H10 — RELATÓRIO PARCIAL (interrompido)

7/12/2026. A execução parou por limite de uso. **Nenhum cálculo de sensibilidade foi feito.** Nenhum arquivo original do EXPVIDA foi alterado e não houve commit nem troca de branch.

## 1. O que o H10 estima de fato (código lido)
- `rodar_h10.py` → `h10_shapley.run_h10(..., agrupamento="violencia_detalhada", versao_causas="v2", idade_inicial=1, strict_closure=False)`.
- Estimando: Var(e1-80) entre 558 microrregiões, com pesos iguais e divisor N. O Shapley é exato sobre 12 grupos (2^12 cenários). A referência é a taxa nacional (Σóbitos/Σpessoas-ano).
- Atenção: é **e1-80**, não e0-80 (já registrado em `ENTREGA_H10/RELATORIO_AUDITORIA_METODOLOGICA.md`).

## 2. Fontes de completude localizadas no EXPVIDA
| Fonte | Unidade | Período | Uso atual |
|---|---|---|---|
| Queiroz et al. 2017, RBE 20(S1):21-33, Tab. 1 (GGB, SEG-adj; homens) | UF | 1991/2000 e 2000/2010 | `sensibilidade_subregistro_3059.py` (τ, homens 30-59) |
| Cenários k=1,2,3 sobre o déficit da UF | UF | 2000-2009 | `bootstrap_subregistro_*.py`, `ADENDO_*` |
| Cobertura implícita = óbitos SIM / óbitos das tábuas IBGE (revisões 2013/2024) | Brasil/região/UF, por ano | 2000-2024 | **Não validada nesta auditoria.** A antiga atribuição a `CALAZANS_COBERTURA_SIM.csv` foi invalidada por erro de procedência; consultar `AVISO_ESTRUTURA_CALAZANS_INVALIDADA.md`. |
| Costa et al. 2020 (SIM ≈ 98% em 2015-16) | Brasil | 2015-16 | citado em `SENSIBILIDADE_SUBREGISTRO_3059.md` |
| Lima et al. 2024 | ver §3 | 1980-2010 | só citado; nunca aplicado |

Nenhum script do EXPVIDA aplica correção de cobertura ao H10.

## 3. Lima, Queiroz, Freire & Gonzaga (2024), Demogr. Res. 51(44):1411-1428
Lido na íntegra (PDF em `fontes_externas/`, sha256 e6a38d93…).
- **Método:** TOPALS para suavizar as taxas, depois DDM (GGB–SEG combinado, pacote R `DDM`, com faixas etárias escolhidas automaticamente), aplicado a **137 mesorregiões**. Os fatores da mesorregião são **repetidos em todas as suas microrregiões** (Fig. 1, passo 3; p. 1416). Segundo os autores, a estimativa municipal violou os pressupostos do método.
- **Desfecho:** só 45q15, ou seja, mortalidade adulta de 15 a 60 anos. Não há completude infantil, juvenil, acima de 60 anos nem por causa.
- **Períodos:** intervalos intercensitários 1980-91, 1991-00 e 2000-10. **Nada depois de 2010.**
- **Unidade:** 558 microrregiões harmonizadas (548 em 1980-91), por sexo.
- **Cobertura média (Tab. 1, 2000-10):** Brasil 0,939 (mulheres) e 0,950 (homens); Norte 0,863/0,872; Nordeste 0,898/0,936; Sudeste 0,978/0,977. A cobertura do Sudeste **cai** entre 1980-91 e 2000-10, o que indica um artefato do método.
- **Repositório** github.com/blanza/DataQualityMortalitySmallArea: baixei, com autorização, `Lima2024_Tabela1.xlsx` (sha256 965c3603…). Ela traz **só a 45q15 corrigida**, por microrregião, sexo e "ano" (1980, 1991, 2000, 2010: 4 rótulos para 3 intervalos, mapeamento não documentado). **Não traz o fator nem a 45q15 observada.** Também baixei `Lima2024_qx_intercensitaria_sem_prorata.RData` (sha256 983e1a77…, gzip), que **ainda não foi lido**. Pelo script R dos autores, ele contém `qx1545`, `qx1545.fcmean` e `qx1545.fcggbseg`.

## 4. Avaliação preliminar de identificabilidade (a confirmar com os dados)
Mesmo com os fatores em mãos, há quatro incompatibilidades estruturais com o H10:
1. **Território:** o fator é da mesorregião. A variância **dentro** da mesorregião não é corrigida, e é ela que compõe boa parte de Var entre 558 microrregiões.
2. **Tempo:** há um único fator médio para 2000-2010, que serve para 2000-04 e 2005-09. **Não há fator para 2010-2024.** Assumir completude = 1 depois de 2010 seria uma hipótese externa. Ela é defensável apenas como cenário-limite (Costa et al. 2020), não como correção.
3. **Idade:** o DDM corrige só óbitos adultos. A e1-80 inclui de 1 a 14 anos e de 60 a 79 anos, sem fator publicado.
4. **Causa:** não há fator por causa. Corrigir as 12 contribuições exige supor que os óbitos não registrados têm a mesma composição por causa dos registrados. Essa hipótese não é testável com essas fontes e é especialmente duvidosa para agressões, que passam por investigação obrigatória (os próprios autores, p. 1419).

Conclusão provisória: uma correção válida do H10 para 2000-2024 **não é identificável**. No máximo, cabe uma sensibilidade exploratória restrita a 2000-04 e 2005-09, idades de 15 a 59 anos, com fator da mesorregião e causa proporcional, rotulada como cenário. **Nenhum resultado numérico foi produzido: não afirmar que a completude explica ou não explica a queda de V.**

## 5. O que falta
1. Ler o `.RData` (leitor Python próprio) e extrair os fatores por microrregião, sexo e período. Checar a compatibilidade dos códigos com os 558 do EXPVIDA, a consistência (fator ≤ 1, constante na mesorregião) e o rótulo dos anos.
2. Reproduzir `H10_RESULTADOS_V2.csv` sem correção e conferir o fechamento do Shapley.
3. Rodar a sensibilidade restrita (§4) e o cenário-limite pós-2010. Comparar V, as 12 contribuições absolutas, a participação das agressões e a diferença entre homens e mulheres.
4. Testes de estabilidade (k=1,2; fatores da UF de Queiroz 2017 como alternativa) e o parecer final.
