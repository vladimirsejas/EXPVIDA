# Relatório de testes — auditoria H10

Data: 6 de dezembro de 2026. Ambiente: Windows 11; Python 3.14.3 (`C:\Python314`, sem ambiente virtual novo); numpy 2.4.3; pandas 3.0.1; scipy 1.18.1; matplotlib 3.11.2. Todos os comandos usaram `python -B` e `PYTHONDONTWRITEBYTECODE=1` para não gravar `.pyc` na pasta original. Nenhuma biblioteca foi instalada.

## 1. Testes existentes (antes de qualquer reescrita)

| Comando (executado em `C:\EXPVIDA`) | Resultado |
|---|---|
| `python -B -m unittest test_h10_shapley` | 11 testes, **todos aprovados** |
| `python -B -m unittest test_classificacao_causas` | 17 testes, **todos aprovados** |

Esses testes não cobriam NaN, escala de exposição nem reprodução dos 36 conjuntos de resultados.

## 2. Testes novos (`CODIGO_VALIDACAO/testes_h10_auditoria.py`, 31 testes)

Comando: `python -B -m unittest -v testes_h10_auditoria` (em `CODIGO_VALIDACAO`). Registro integral: `saida_testes_auditoria_stderr.txt` (execução final) e `saida_testes_auditoria_execucao1_com_2_falhas_do_proprio_teste.txt` (primeira execução).

### 2.1 Primeira execução: 29 aprovados, 2 falhas
1. `e0_80_escalar` falhou com `TypeError: only 0-dimensional arrays can be converted` (NumPy 2.4). **Defeito do meu código de verificação**, corrigido com `float(x[0])`.
2. `test_monte_carlo_converge_para_exato_k12` falhou: erro relativo de 5,7% com 20.000 permutações contra tolerância de 5%. **Teste mal calibrado**, não defeito do módulo; o erro de Monte Carlo cai com √(permutações). Elevadas para 100.000 permutações, tolerância mantida em 5%.
O módulo original não foi alterado em nenhum dos casos.

### 2.2 Execução final: 31 testes, **todos aprovados** (235 s)

| Classe | Testes | O que verifica |
|---|---|---|
| TestTabuaDeVida | 6 | limites de e, monotonia, ausência de mortalidade, ramo de mortalidade infantil alta (limiar m0 ≥ 0,107), versão vetorizada = escalar, original = independente |
| TestShapleyAbstrato | 7 | eficiência, simetria, jogador nulo, linearidade, pesos somam 1, subconjuntos = permutações, Monte Carlo converge ao exato (K = 12) |
| TestShapleyVarianciaTerritorial | 14 | fechamento exato, equalizar tudo zera V, grupo sem heterogeneidade tem φ = 0, invariância (ordem de territórios, ordem de grupos, escala de exposição), grupos idênticos recebem φ iguais, um grupo só, sem óbitos, exposição zero e óbitos negativos rejeitados, **NaN não detectado pelo original (achado)**, sensibilidade a ±1 óbito, original = independente |
| TestReproducaoDosResultadosV2 | 4 | tensor igual ao do módulo original, fechamento dos dados, eficiência nos CSV originais, reprodução independente dos 36 conjuntos |

Reprodução dos 36 conjuntos (6 períodos × 2 sexos × 3 frações de intenção indeterminada): **diferença máxima absoluta entre original e independente = 4,4 × 10⁻¹⁶** (ruído de ponto flutuante).

## 3. Achados dos testes

- **NaN (fragilidade do módulo original, não afeta os resultados publicados).** `shapley_variance` valida exposição ≤ 0 e óbitos negativos, mas **não valida NaN**: um NaN em óbitos produz resultado NaN sem erro. Os 36 conjuntos V2 não contêm NaN (o teste de reprodução passa). Recomenda-se `np.isfinite` na validação, em cópia.
- **Fechamento dos dados.** A soma dos óbitos por causa difere do total em 37 óbitos (22 homens, 15 mulheres), todos em 2000–2004, microrregião 43016 (ver `DIAGNOSTICO_FECHAMENTO.md`).
- **Sensibilidade a arredondamento de óbitos:** ±1 óbito por célula altera as contribuições por ordem muito inferior às casas decimais reportadas.

## 4. Análises complementares (não são testes de aprovação)

`analises_auditoria.py --bootstrap 200` (1.790 s; stdout em `saida_analises.txt`, stderr vazio): tabelas T_A1–T_A9 e figuras. Bootstrap de UF com semente 20261205.
`gerar_entrega.py`: conferência das 156 células da Tabela 1 do manuscrito V0.2 contra o recálculo independente (T_A10): **0 divergências**; rastreabilidade (486 linhas) e inventário.

## 5. O que NÃO foi testado
- Reextração dos microdados do SIM e reclassificação de causas (partiu-se dos arquivos V2 agregados).
- τ (modelo Poisson-lognormal) e contagens B34.2/U07 do manuscrito V0.2: não reestimados; foram retirados do manuscrito revisado.
- Invariância às constantes aₓ da tábua de vida além do ramo de mortalidade infantil alta.
- Nenhum teste foi declarado aprovado sem ser executado; todos os resultados acima têm log gravado.
