# EXPVIDA — reordenação territorial e fechamento estatístico

Branch de trabalho: `analise-spearman-espacial-2026-12`  
Manuscrito atual: `manuscritos/Convergence_Without_Stability_v0.4.md`

## Fonte de verdade para a versão atual

A análise principal usa painel fixo de seis períodos: 557 microrregiões masculinas e 554 femininas estáveis em todos os períodos. Os resultados disponíveis por período (com composição territorial variável) foram preservados como sensibilidade, mas não são os valores principais do manuscrito.

- `P90_P10_painel_fixo.csv`: distribuição P90–P10 por sexo e período no painel fixo.
- `matrizes_transicao_quintis_painel_fixo.csv`: matrizes de transição de quintis no painel fixo.
- `spearman_bootstrap_blocos_espaciais.csv`: Spearman com 5.000 reamostragens espaciais por resolução (20, 40, 60 blocos).
- `diferenca_sexos_bootstrap_blocos_espaciais.csv`: contraste pareado rho(homens)-rho(mulheres).
- `sensibilidade_replicas_particao_espacial.csv`: sensibilidade a cinco realizações alternativas da partição BFS por resolução.
- `diagnostico_particoes_espaciais.csv`: diagnóstico de conectividade e tamanho dos blocos.
- `RELATORIO_BOOTSTRAP_BLOCOS_ESPACIAIS_2026-12-10.md`: desenho e resultados do bootstrap principal.
- `RELATORIO_SENSIBILIDADE_PARTICOES_ESPACIAIS_2026-12-10.md`: sensibilidade a realizações alternativas da árvore BFS.
- `reconciliacao_universo_territorial_558_586.csv`: reconciliação do universo territorial.

## Reprodução

No diretório raiz do repositório:

```bash
python analises_reordenacao/bootstrap_spearman_blocos_espaciais.py BRASIL_microrregioes.csv MICRORREGIOES_VIZINHAS.csv --out analises_reordenacao
python analises_reordenacao/bootstrap_spearman_partition_sensitivity.py BRASIL_microrregioes.csv MICRORREGIOES_VIZINHAS.csv --out analises_reordenacao
```

Dependências: `pandas`, `numpy`, `scipy`, `networkx`.

## Interpretação principal

A dispersão territorial P90–P10 diminui no longo prazo, enquanto a correlação de postos entre 2000–04 e 2022–24 é menor entre homens (rho=0,218) do que entre mulheres (rho=0,553). O contraste pareado é negativo e seus intervalos espaciais excluem zero em 20, 40 e 60 blocos. Na comparação 2015–19 versus 2022–24, a persistência dos postos é alta em ambos os sexos e o contraste entre eles inclui zero.

## Limites ainda abertos

A inferência espacial foi testada com três resoluções e cinco realizações alternativas da árvore BFS. Não foi executada uma partição por algoritmo espectral ou multilevel. O manuscrito também requer confirmação humana final, dados de autoria/afiliações, funding e competing interests, além de um link de repositório anonimizado para revisão duplo-cega.
