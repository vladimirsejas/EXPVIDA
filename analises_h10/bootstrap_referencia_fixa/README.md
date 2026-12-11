# H10 — bootstrap pareado por UF com referência nacional fixa

Projeto EXPVIDA, estudo H10: decomposição de Shapley da variância territorial de e1-80 entre as 558 microrregiões, com 12 grupos de causas, 6 períodos e 2 sexos.

- Pasta no notebook: `C:\EXPVIDA\analises_h10\bootstrap_referencia_fixa\`
- Branch: `bootstrap-h10-referencia-fixa` do repositório `vladimirsejas/EXPVIDA`: <https://github.com/vladimirsejas/EXPVIDA/tree/bootstrap-h10-referencia-fixa>

## O que esta pasta corrige

No bootstrap anterior (`bootstrap_h10.py`, branch `bootstrap-h10-pareado`), a taxa nacional de referência era recalculada em cada réplica, dentro de `shapley_variance`, a partir das microrregiões sorteadas. Aqui ela é calculada **uma única vez**, com os dados completos, e fica congelada: o array é marcado como somente leitura. Só o conjunto de territórios (blocos de UF) é reamostrado. A explicação completa e os resultados estão em [`RELATORIO_METODOLOGICO.md`](RELATORIO_METODOLOGICO.md). O que foi executado, quando e com qual código está em [`REPRODUTIBILIDADE.md`](REPRODUTIBILIDADE.md).

**Referência principal (`completa`).** Soma, no numerador, os óbitos das 558 microrregiões e os óbitos com código de UF sem município identificável (`xx000`), que vão de 0,03% a 0,46% do total conforme o período e o sexo. Esses óbitos entram **só** na taxa nacional: não formam território e não entram na variância. A referência `558`, só com as microrregiões, é a dos resultados validados `H10_RESULTADOS_V2.csv` e serve de ponte com eles.

**O estimando não muda:**
- e1-80 (`idade_inicial = 1`), não e0-80;
- causas V2 e agrupamento `violencia_detalhada` (12 grupos);
- fração de intenção indeterminada atribuída a agressões = 0;
- pesos iguais e variância com divisor N;
- Shapley exato sobre 2^12 = 4.096 cenários, com contribuições com sinal e Σφ = V.

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `parametros.py` | Todos os parâmetros: estimando, períodos, referências, semente e contrastes |
| `bootstrap_ref_fixa.py` | Implementação: referência fixa, Shapley, reamostragem, resumos, segmentos, consolidação e manifesto |
| `comparar_e_estabilidade.py` | Comparação com o bootstrap antigo e estabilidade entre B = 200, 2.000, 5.000 e 10.000 |
| `test_bootstrap_ref_fixa.py` | 17 testes (unittest), 2 deles com dados reais |
| `RELATORIO_METODOLOGICO.md` | Problema, correção, desenho, resultados, estabilidade, interpretação e limitações |
| `REPRODUTIBILIDADE.md` | Execuções, commits, tempos, hashes e conferências |

| Pasta em `resultados/` | Conteúdo |
|---|---|
| `B200_semente20261205/` | Validação técnica, B = 200, referências `completa` e `558` (notebook) |
| `segmentos_B10000_semente20261205/` | Execução final B = 10.000 (referência `completa`) em 5 segmentos de 2.000 réplicas, com as réplicas brutas |
| `B2000_…/`, `B5000_…/`, `B10000_semente20261205/` | Consolidações das réplicas 0..B−1 da execução final (`--consolidar`) |
| `estabilidade_B/` | IC e contrastes com B = 200, 2.000, 5.000 e 10.000, e conferência de prefixo |
| `comparacao_antigo_B200/` | Bootstrap antigo × corrigido com os mesmos sorteios (B = 200) |
| `B2000_semente20261205_nuvem/`, `comparacao_B2000/` | Execução independente B = 2.000 feita por outra sessão, na nuvem (Linux), idêntica às réplicas 0–1.999 do notebook |

Os resultados do bootstrap antigo seguem intactos na raiz do repositório: `bootstrap_h10.py`, `test_bootstrap_h10.py` e `H10_BOOTSTRAP_UF_*.csv`.

Cada pasta de execução tem sete arquivos:

| Arquivo | Conteúdo |
|---|---|
| `SORTEIOS.csv` | UFs sorteadas em cada réplica (27 por réplica, com repetição) |
| `PONTOS.csv` | Estimativas pontuais: φ (anos²), % de V e V, por referência, período, sexo e grupo |
| `REPLICAS.csv.gz` | φ, % e V em cada réplica, com o erro de fechamento |
| `IC95.csv` | IC 95% percentil e erro-padrão bootstrap de φ, % e V |
| `CONTRASTES.csv` | Contrastes pareados entre períodos (B − A) e entre sexos (homens − mulheres) |
| `DIAGNOSTICOS.csv` | Fechamento, óbitos sem microrregião e multiplicidade dos sorteios |
| `MANIFESTO.json` | B, semente, commit, versões e sha256 das entradas, do código e das saídas |

**Armazenamento.** As réplicas brutas da execução final estão versionadas nos 5 segmentos (cerca de 5 MB cada). Os `REPLICAS.csv.gz` das pastas consolidadas B2000, B5000 e B10000 repetem os segmentos (42 MB) e por isso ficam fora do Git (`.gitignore` desta pasta). Para recriá-los, use `--consolidar`, abaixo. O sha256 esperado de cada um está no `MANIFESTO.json` da pasta.

## Requisitos

- Windows, com Python 3.12 ou mais recente e os pacotes `numpy` e `pandas`. Foi testado com Python 3.14.3, numpy 2.4.3 e pandas 3.0.1 no notebook, e com Python 3.13, numpy 2.5.3 e pandas 3.0.5 em Linux, com o mesmo resultado.
- Dados na raiz do repositório, já versionados: `BRASIL_taxas_por_idade.csv`, `CAUSAS_OBITOS_2015_2019_V2.csv` e `CAUSAS_OBITOS_OUTROS_PERIODOS_V2.csv`.
- Código do H10 na raiz: `h10_shapley.py` e `divergencia_modelo.py`.

Não é preciso ambiente virtual. Se faltar algum pacote:

```powershell
python -m pip install numpy pandas
```

## Como executar (PowerShell)

Todos os comandos rodam a partir da raiz do repositório:

```powershell
cd C:\EXPVIDA
```

Testes (cerca de 10 s):

```powershell
python -m unittest discover -s analises_h10\bootstrap_referencia_fixa -p "test_*.py" -v
```

Validação técnica, B = 200, com as duas referências (cerca de 17 min neste notebook):

```powershell
python analises_h10\bootstrap_referencia_fixa\bootstrap_ref_fixa.py --replicas 200
```

Execução final, B = 10.000, só com a referência principal, num único comando (cerca de 5 h 20 min):

```powershell
python analises_h10\bootstrap_referencia_fixa\bootstrap_ref_fixa.py --replicas 10000 --referencias completa
```

Ou em segmentos de 2.000 réplicas, como foi feito (cerca de 63 min cada). Assim, uma interrupção perde no máximo um segmento:

```powershell
python analises_h10\bootstrap_referencia_fixa\bootstrap_ref_fixa.py --replicas 10000 --referencias completa --inicio 0 --fim 2000
```

Para os segmentos seguintes, repita o comando com `--inicio 2000 --fim 4000`, depois `4000 6000`, `6000 8000` e `8000 10000`.

Para juntar as réplicas 0..B−1 numa pasta `resultados\B<B>_semente20261205` (a pasta não pode existir):

```powershell
python analises_h10\bootstrap_referencia_fixa\bootstrap_ref_fixa.py --replicas 10000 --consolidar 10000
```

Comparação com o bootstrap antigo e estabilidade em B:

```powershell
python analises_h10\bootstrap_referencia_fixa\comparar_e_estabilidade.py
```

Parâmetros de `bootstrap_ref_fixa.py`:

| Parâmetro | Padrão | Significado |
|---|---|---|
| `--replicas` | 200 | B total da execução; define os sorteios |
| `--semente` | 20261205 | Semente do `numpy.random.default_rng`; é a mesma do bootstrap antigo |
| `--processos` | min(6, núcleos lógicos / 2) | Processos paralelos. Neste notebook (6 núcleos físicos), 11 processos dão metade da vazão de 6 |
| `--referencias` | `completa 558` | Referências fixas a reamostrar |
| `--inicio`, `--fim` | 0, B | Trecho de réplicas a calcular (execução segmentada) |
| `--consolidar B` | — | Não calcula nada: junta os segmentos contíguos 0..B−1 |
| `--saida` | automático | Pasta de saída. O script recusa uma pasta que não esteja vazia e nunca sobrescreve resultados |

Com a mesma semente, a réplica b é sempre a mesma, seja qual for B ou o segmento. B = 2.000 e B = 5.000 são, portanto, as primeiras réplicas da execução de B = 10.000.

## Atualizar a cópia local

```powershell
cd C:\EXPVIDA
```

```powershell
git fetch origin
```

```powershell
git switch bootstrap-h10-referencia-fixa
```

```powershell
git pull --ff-only
```

A antiga instrução para alternar à branch `calazans-ampliacao` foi removida: essa branch não existe no repositório. Consulte `git branch -a` para listar branches disponíveis.
