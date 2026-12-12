# Analises de contiguidade, sub-registro, acaso e idade (dezembro de 2026)

Codigo e resultados numericos das analises por microrregiao, 2000-2024.
Entradas principais, na raiz do repositorio: `BRASIL_microrregioes.csv` e `BRASIL_taxas_por_idade.csv`.

Dependencias: numpy, pandas, scipy, networkx, matplotlib, pyshp.

Dados externos, nao redistribuidos aqui:
- malha de microrregioes do IBGE 2022 (`BR_Microrregioes_2022.zip`);
- `e0_microregion_summary.csv`, estimativas publicas de Schmertmann e Gonzaga (2018).

Ordem de execucao:

    python 01_vizinhanca_ibge.py BR_Microrregioes_2022.zip
    sh 02_blocos.sh
    python 03_subregistro.py e0_microregion_summary.csv
    python 04_poisson.py
    python 05_idades.py
    python 06_idades_robustez.py e0_microregion_summary.csv
    python 07_mapa.py BR_Microrregioes_2022.zip
    python 08_figura1.py
