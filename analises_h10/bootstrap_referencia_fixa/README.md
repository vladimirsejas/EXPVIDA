# Bootstrap H10 com referência nacional fixa

Projeto EXPVIDA, estudo H10: decomposição de Shapley da variância territorial de e1-80 entre as 558 microrregiões, com 12 grupos de causas, 6 períodos e 2 sexos.

## O que esta pasta corrige

No bootstrap anterior (`bootstrap_h10.py`, ramo `bootstrap-h10-pareado`), a taxa nacional de referência era recalculada em cada réplica, dentro de `shapley_variance`, a partir das microrregiões sorteadas. Aqui a referência nacional é calculada **uma única vez**, com os dados completos, antes das réplicas. Ela fica congelada: o array é marcado como somente leitura. Só o conjunto de territórios (blocos de UF) é reamostrado.

A referência principal ("completa") soma, no numerador, os óbitos das 558 microrregiões e os óbitos com código de UF sem município identificável (xx000). Esses óbitos sem microrregião entram **só** na taxa nacional. Eles não formam território e não entram na variância. Correspondem a 0,03% a 0,46% dos óbitos, conforme o período e o sexo (`DIAGNOSTICOS.csv`). A referência "558" (só as microrregiões) reproduz a taxa dos resultados validados `H10_RESULTADOS_V2.csv` e fica como ponte com os resultados históricos.

O estimando não muda:
- e1-80 (`idade_inicial = 1`);
- causas V2, agrupamento `violencia_detalhada` (12 grupos);
- fração de intenção indeterminada atribuída a agressões igual a 0;
- pesos iguais, variância com divisor N;
- Shapley exato sobre 2^12 = 4.096 cenários, com contribuições com sinal e soma das contribuições igual a V.

A reamostragem é pareada por blocos de UF. Os 27 sorteios com reposição (semente 20261205) são os mesmos em todos os períodos e nos dois sexos, e uma UF sorteada duas vezes entra duas vezes.

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `parametros.py` | Todos os parâmetros do estimando e da reamostragem |
| `bootstrap_ref_fixa.py` | Implementação (referência fixa, Shapley, reamostragem, resumos, manifesto) |
| `test_bootstrap_ref_fixa.py` | 17 testes unitários e de integração (2 com dados reais) |
| `comparar_e_estabilidade.py` | Comparação com o bootstrap antigo e estabilidade em B |
| `RELATORIO_METODOLOGICO.md` | Correção metodológica, validação e resultados |
| `resultados/B2000_semente20261205_nuvem/` | Execução final, B = 2.000 réplicas, referência "completa" |
| `resultados/comparacao_B2000/` | Comparação com o bootstrap antigo e estabilidade (B = 200, 500, 1.000, 2.000) |

Em `resultados/B2000_semente20261205_nuvem/` há sete arquivos:
- `PONTOS.csv`: estimativas pontuais de φ, % de V e V;
- `IC95.csv`: IC95% percentil e erro-padrão bootstrap;
- `CONTRASTES.csv`: contrastes pareados entre períodos e entre sexos;
- `REPLICAS.csv.gz`: as 2.000 réplicas;
- `SORTEIOS.csv`: as UFs sorteadas em cada réplica;
- `DIAGNOSTICOS.csv`: fechamento, óbitos sem microrregião e multiplicidade;
- `MANIFESTO.json`: versões e hashes SHA-256 das entradas, do código e das saídas.

## Como rodar (na raiz `C:\EXPVIDA`)

```
python -m unittest discover -s analises_h10\bootstrap_referencia_fixa -p "test_*.py"
python analises_h10\bootstrap_referencia_fixa\bootstrap_ref_fixa.py --replicas 2000 --referencias completa
```

O script recusa gravar numa pasta de resultados que não esteja vazia, então nunca sobrescreve uma execução anterior.

## Proveniência da execução B = 2.000

Execução em 08/12/2026, das 02:54 às 03:34 (horário de Brasília), numa máquina Linux na nuvem com 2 processos: Python 3.13, numpy 2.5.3, pandas 3.0.5. Foram concluídas 2.000 réplicas de 2.000. As entradas são as mesmas do notebook (`BRASIL_taxas_por_idade.csv`, `CAUSAS_OBITOS_*_V2.csv`, `h10_shapley.py`, `divergencia_modelo.py`; os hashes estão no `MANIFESTO.json`).

O `MANIFESTO.json` registra o hash da versão do código vigente no início da execução (sha256 `73009e67…`). Depois disso, o `bootstrap_ref_fixa.py` recebeu só otimizações de desempenho e a opção `--referencias`. A versão atual (sha256 `40c21144…`) passou nos mesmos 17 testes e reproduziu as réplicas 0, 999 e 1.999 da execução com diferença máxima de 3×10⁻¹⁰ em φ, que é o arredondamento de 10 dígitos do arquivo de réplicas.

As execuções B = 5.000 e B = 10.000 não foram feitas nesta entrega. A estabilidade entre B = 1.000 e B = 2.000 (ver relatório) indica que não alterariam as conclusões.

## Nota sobre a pasta `_nuvem`

A execução B = 2.000 foi feita na nuvem com a versão do código de sha256 40c21144… (equivalente, testada). Ela fica em `B2000_semente20261205_nuvem/` para não ocupar o nome `B2000_semente20261205/`. Esse nome é o que `--consolidar 2000` usa quando junta os segmentos da execução B = 10.000 no notebook. A versão atual de `bootstrap_ref_fixa.py` só acrescenta a execução segmentada e a consolidação; o cálculo não muda. Os sorteios são os mesmos (semente 20261205), então as 2.000 primeiras réplicas da execução segmentada devem coincidir com estas.
