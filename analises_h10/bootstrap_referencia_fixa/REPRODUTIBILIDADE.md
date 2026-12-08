# Registro de versão e reprodutibilidade — bootstrap H10 com referência fixa

Horários de Brasília (UTC−3). Os manifestos registram o início de cada execução em UTC.

## Ambiente do notebook

- Windows 11, 6 núcleos físicos e 12 lógicos.
- Python 3.14.3, numpy 2.4.3 e pandas 3.0.1. Execução com 6 processos, BLAS em 1 thread por processo.

## Entradas (sha256, iguais em todas as execuções)

| Arquivo | sha256 |
|---|---|
| `BRASIL_taxas_por_idade.csv` | `98b3a2bd6a1659694f9b5d69e6eda579b1084c68b1fde3d53700d98a1ee2f15b` |
| `CAUSAS_OBITOS_2015_2019_V2.csv` | `2a6e69cc59af77e2de24856be2da0b31369d78bb0e65667b11947b21c079f6b7` |
| `CAUSAS_OBITOS_OUTROS_PERIODOS_V2.csv` | `0850b7a72ed327bbd40359dfe98c2a8e2ad31d824ca4a00c6e0b59b057bae994` |
| `h10_shapley.py` | `05f98e91ad8ba85c746c905fd8f6852d6ce9104305e2bd43290722e06a3904a2` |
| `divergencia_modelo.py` | `a51ddf1c227168b8ead0ab6e8ebb3b73128e6913d3d76676b1c251bcceff1f0d` |

## Execuções

| Execução | Pasta | Início | Duração | Código | Referências |
|---|---|---|---|---|---|
| Validação técnica B = 200 | `resultados/B200_semente20261205` | 08/12 02:55 | 17,1 min | commit `21a2f97` (*) | completa, 558 |
| Final, segmento 0–1.999 | `resultados/segmentos_B10000_semente20261205/segmento_00000_02000` | 03:17 | 66,1 min | `bootstrap_ref_fixa.py` de `3657253` | completa |
| Final, segmento 2.000–3.999 | `…/segmento_02000_04000` | 04:23 | 63,1 min | idem (sha256 LF `5478e582…`) | completa |
| Final, segmento 4.000–5.999 | `…/segmento_04000_06000` | 05:26 | 62,5 min | idem | completa |
| Final, segmento 6.000–7.999 | `…/segmento_06000_08000` | 06:29 | 62,3 min | idem | completa |
| Final, segmento 8.000–9.999 | `…/segmento_08000_10000` | 07:31 | 62,3 min | idem | completa |
| Consolidações B = 2.000, 5.000 e 10.000 (prefixos da execução final) | `resultados/B{2000,5000,10000}_semente20261205` | 08:35 | < 1 min | commit `5fd1f69` (limpo) | completa |
| Independente B = 2.000 (outra sessão, Linux na nuvem, 2 processos) | `resultados/B2000_semente20261205_nuvem` | 02:54 | 40,2 min | sha256 `73009e67…` (ver README daquela execução no histórico, commit `2c84777`) | completa |

**Total da execução final: 10.000 réplicas, 316,3 min de cálculo.** Os 5 segmentos usaram o mesmo `bootstrap_ref_fixa.py` (sha256 com fim de linha LF `5478e5823787…`, igual ao do commit `3657253`) e o mesmo `parametros.py` (`edf88e38…`). O campo `git_commit` muda de segmento para segmento porque os commits de resultados foram feitos entre eles. O código não mudou.

(*) No B = 200, o manifesto marcou `codigo_com_alteracoes_nao_commitadas = true`. Isso foi um falso positivo: a própria pasta de saída, ainda não versionada, entrava no `git status`. O sha256 do código usado (`40c21144…`, com CRLF) é o do commit `21a2f97` convertido para CRLF. A checagem foi corrigida no commit `e847015`.

## Conferências de reprodutibilidade

| Conferência | Resultado |
|---|---|
| Pontos com referência 558 × `H10_RESULTADOS_V2.csv` (fração 0) | dif. máx. 1,4e-15 (144 células) |
| Réplica 0 com a taxa recalculada na amostra × `H10_BOOTSTRAP_UF_REPLICAS.csv` | dif. ≤ 1e-12 (teste) |
| B = 200 isolado × réplicas 0–199 da execução final | dif. 0,0 em φ e V; sorteios idênticos (`estabilidade_B/CONFERENCIA_PREFIXO.csv`) |
| Execução na nuvem (Linux, Python 3.13, numpy 2.5.3) × segmento 0–1.999 do notebook | dif. 0,0 em φ e V nas 288.000 linhas; sorteios idênticos |
| `PONTOS.csv` consolidados × segmentos | idênticos byte a byte |
| Fechamento Shapley | máx. \|Σφ − (V(∅) − V(C))\| = 4,4e-16 nos pontos e 2,7e-15 nas 120.000 decomposições das réplicas; |V(C)| ≤ 1,8e-27 |

## sha256 das réplicas (`REPLICAS.csv.gz`)

| Pasta | sha256 (início) | No Git? |
|---|---|---|
| `segmento_00000_02000` | `9fbbded4790ba0ba…` | sim |
| `segmento_02000_04000` | `507de53a26e65724…` | sim |
| `segmento_04000_06000` | `98971978d460d58a…` | sim |
| `segmento_06000_08000` | `0c42d452774c787c…` | sim |
| `segmento_08000_10000` | `6fdbdda98662c09e…` | sim |
| `B2000_semente20261205` | `7546d7b86d2eb101…` | não (recriar com `--consolidar 2000`) |
| `B5000_semente20261205` | `f66473b741bedd84…` | não (recriar com `--consolidar 5000`) |
| `B10000_semente20261205` | `504c83e78ac0a2dd…` | não (recriar com `--consolidar 10000`) |
| `B200_semente20261205` | `099905756e06e10c…` | sim |

Os hashes completos estão no `MANIFESTO.json` de cada pasta.

## Testes

```powershell
python -m unittest discover -s analises_h10\bootstrap_referencia_fixa -p "test_*.py" -v
```

São 17 testes, todos aprovados no commit final. Os 20 testes antigos do H10 (`test_h10_shapley`, `test_bootstrap_h10`) também passam sem alteração.
