# Reconstrução independente das Tabelas 2 e 3 — Artigo 2 / REBEP

Esta branch reconstrói as decomposições de 2008–2018 com taxas da revisão 2024 do IBGE e óbitos do SIM/DATASUS. Os resultados são gerados a partir dos insumos e do código desta branch; valores arredondados de versões anteriores do manuscrito não são tratados como validação.

## Entregas

- **Tabela 2:** contribuição dos grupos de causas para a mudança de esperança de vida ao nascer (e₀), por sexo, Brasil e cinco grandes regiões. A mudança dos parâmetros nAx da tábua é apresentada separadamente, sem atribuí-la a uma causa de morte.
- **Tabela 3:** contribuição dos mesmos grupos para a mudança da dispersão da idade à morte (e†), por sexo, Brasil e cinco grandes regiões.
- **Tabela suplementar:** decomposição das causas externas masculinas em agressões, acidentes de transporte e demais causas externas, por região.
- **Auditoria:** contribuições completas por idade e causa, endpoints, componente nAx, erro de fechamento e conferência das taxas regionais.

## Fontes e faixas etárias

A Tabela 1 oficial do IBGE fornece população por idade simples; a Tabela 5 fornece nMx, nAx e e₀ das tábuas de mortalidade da revisão 2024. A análise usa 20 grupos: 0, 1–4, 5–9, …, 85–89 e 90+. O grupo aberto é 90+, sem agregar prematuramente as faixas 80–84 e 85–89.

O SIM é extraído dos arquivos DBC anuais de 2008 e 2018 por UF. Antes da classificação etária, o campo TIPOBITO é verificado: registros fetais (TIPOBITO=1) são excluídos do denominador de mortalidade pós-neonatal/geral e contabilizados separadamente; somente óbitos não fetais (TIPOBITO=2) entram na análise. No campo IDADE, o código 000 é tratado como ignorado (não como idade inferior a um ano); os demais códigos de minutos, horas, dias e meses são corretamente alocados à faixa 0. Sexo e idade ignorados são redistribuídos proporcionalmente à estrutura observada entre registros completos da mesma UF-ano, com uso de distribuições condicionais quando apenas um dos campos está ausente. A auditoria registra registros totais do arquivo, fetais excluídos, tipo de óbito inválido, IDADE=000, sexo/idade ignorados e totais alocados. O total de óbitos não fetais antes e depois da alocação é conferido. Causa básica ausente ou inválida permanece em grupo separado e é auditada.

## Construção das taxas por causa

Para cada UF, sexo, idade e ano:

\[
m_{c,a}=m_{a}^{IBGE}\times\frac{D_{c,a}^{SIM}}{D_{a}^{SIM}}.
\]

As taxas totais por idade vêm da Tabela 5 do IBGE (revisão 2024). As participações por causa vêm dos óbitos registrados no SIM. As taxas regionais são agregadas das UFs por ponderação pela população da Tabela 1. A rotina também compara a taxa regional ponderada com a taxa regional publicada diretamente pelo IBGE; a diferença deve ficar abaixo de 1e-10.

## Grupos de causas

- doenças infecciosas e parasitárias, gravidez, parto e puerpério;
- afecções perinatais;
- doenças do aparelho circulatório;
- doenças do aparelho digestivo;
- doenças endócrinas, nutricionais e metabólicas;
- agressões;
- acidentes de transporte;
- demais causas externas;
- neoplasias malignas;
- doenças do aparelho respiratório;
- causas mal definidas;
- outras causas;
- causa básica ausente ou inválida (grupo separado para auditoria).

## Horiuchi, Wilmoth e Pletcher (2008)

A decomposição usa 50 passos e diferenças finitas centradas no ponto médio de cada passo. Para e₀, o vetor inclui as taxas específicas por causa e idade e os 19 parâmetros nAx dos grupos fechados. Os nAx de 2008 e 2018 percorrem o caminho linear e sua contribuição é agregada em uma linha separada, pois representa mudança na distribuição intrafaixa da tábua, não efeito de uma causa de morte.

A função de e₀ usa a fórmula de tábua abreviada baseada em nMx/nAx e o grupo aberto 90+ com L90+ = l90/m90+. Nos endpoints, a rotina exige reprodução do e₀ oficial do IBGE com diferença inferior a 1e-8 ano.

Para e†, a implementação calcula:

\[
e^\dagger=\int_0^\infty d(a)e(a)\,da.
\]

Dentro de cada faixa, nMx é interpretado como força de mortalidade constante; no grupo aberto 90+, usa-se cauda exponencial. Essa convenção agrupada é explicitada e não é apresentada como reprodução automática de implementações externas não disponíveis.

## Entradas normalizadas

- `IBGE2024_TAXAS_POPULACAO_2008_2018.csv`: `uf;sexo;idade_inicio;ano;mx;pop`
- `IBGE2024_AX_2008_2018.csv`: `regiao;sexo;ano;idade_inicio;ax`
- `IBGE2024_E0_2008_2018.csv`: `regiao;sexo;ano;e0_ibge`
- `SIM_CAUSAS_2008_2018.csv`: `uf;ano;sexo;idade_inicio;causa;obitos`

## Saídas

Gravadas em `SAIDA_HORIUCI_ARTIGO2/`:

- `TABELA2_HORIUCI_E0.csv` e `TABELA2_HORIUCI.md`;
- `TABELA3_HORIUCI_EDAGGER.csv` e `TABELA3_HORIUCI.md`;
- `TABELA_SUPLEMENTAR_EXTERNAS_HOMENS_E0.csv` e `.md`;
- `CONTRIBUICOES_HORIUCI_IDADE_CAUSA.csv` (inclui a contribuição de nAx por idade);
- `AUDITORIA_FECHAMENTO_HORIUCI.csv`;
- `MEDIDAS_ENDPOINTES_2008_2018.csv`.

Na raiz ficam `tab1.md`, `tab2.md` e `tab3.md`, prontos para o montador do manuscrito. O gráfico por idade e causa é produzido em `results/grafico2_artigo2.png` pelo script `gerar_grafico2_artigo2.py`.

## Critérios de aceitação

- 27 UFs, dois sexos, dois anos e 20 grupos etários completos nos insumos.
- As taxas regionais agregadas das UFs reproduzem as taxas regionais da Tabela 5 do IBGE (tolerância absoluta 1e-10).
- O e₀ reconstruído por nMx/nAx reproduz os endpoints oficiais do IBGE (tolerância absoluta 1e-8 ano).
- As participações por causa somam 1 em cada UF/sexo/idade/ano; ausência de óbitos observados interrompe o cálculo, sem imputação silenciosa.
- O erro absoluto de fechamento de cada decomposição Horiuchi é inferior a 0,0001 ano.
- A contribuição de nAx é apresentada separadamente e não é atribuída a causas de morte.
