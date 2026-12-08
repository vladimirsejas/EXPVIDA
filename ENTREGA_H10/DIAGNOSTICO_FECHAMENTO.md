# Diagnóstico de fechamento — H10

## 1. Dois significados de “fechamento”

| Fechamento | Definição | Resultado |
|---|---|---|
| **Matemático (Shapley)** | Σφ = V(∅) − V(todas equalizadas) = V | **Validado.** Erro de fechamento da ordem de 10⁻¹⁶ nos 36 conjuntos V2; reprodução independente igual aos CSV originais com diferença máxima 4,4 × 10⁻¹⁶ (`T_A1`). V(todas) = 0 em todos. |
| **Dos dados** | soma dos óbitos por causa = óbitos totais, por célula | **Válido em todas as células, exceto 2000–2004.** |

## 2. A divergência de dados (`H10_DIAGNOSTICOS_V2.csv`)

Apenas 2000–2004 diverge (todas as frações de intenção indeterminada):

| Sexo | Óbitos por causa | Óbitos totais | Diferença | Células com diferença | Maior diferença por célula |
|---|---:|---:|---:|---:|---:|
| Homens | 2.830.540 | 2.830.518 | +22 | 10 | 6 |
| Mulheres | 2.044.567 | 2.044.552 | +15 | 4 | 10 |

O teste `test_fechamento_dos_dados` localizou a origem em **uma só microrregião (43016), em 2000–2004**; o conjunto de causas soma 37 óbitos a mais que a base geral (0,0007% dos óbitos). Os demais 5 períodos fecham com diferença zero.

## 3. Efeito na decomposição (`T_A3`)

| Variante | Maior mudança em qualquer contribuição (p.p.) — homens | mulheres |
|---|---:|---:|
| ajuste proporcional na 43016 | 0,0006 | 0,0006 |
| exclusão da 43016 | 0,023 | 0,089 |

O efeito é desprezível frente a intervalos de vários pontos percentuais. Os resultados não foram corrigidos; o texto declara a divergência.

## 4. Pontos de atenção na implementação original (`h10_shapley.py`)

1. **Taxas nacionais calculadas com óbitos por causa** (soma dos grupos), não com o total geral. É coerente com a construção por cenários e não altera o fechamento matemático, mas é a razão pela qual a divergência de dados de 37 óbitos entra no modelo.
2. **Validação não pega NaN** (ver `RELATORIO_TESTES.md`).
3. Os resultados V2 usam `idade_inicial=1` (e1-80), mas o manuscrito V0.2 descrevia e0-80: **inconsistência de rótulo corrigida** no manuscrito revisado; a versão e0-80 está em `T_A2` (diferença de até 9,6 p.p. em contribuições).
4. `strict_closure=False` em `rodar_h10.py`: o fechamento de dados não interrompe a execução; a divergência fica só no CSV de diagnóstico.

## 5. Reconciliação 558 × 586 (`T_A8`)
586 códigos na tabela município–microrregião: 558 incluídos; 26 códigos xx000 (município ignorado da UF, 50.232 óbitos nos arquivos de causas, 0,16% do total desses arquivos); código 00000 e um código especial, sem óbitos. Os óbitos sem microrregião identificável ficam fora da decomposição.

## 6. Conclusão
**O fechamento matemático da decomposição de Shapley está validado.** O fechamento dos dados tem uma discrepância residual conhecida, localizada e de efeito desprezível, a ser descrita na seção de métodos.
