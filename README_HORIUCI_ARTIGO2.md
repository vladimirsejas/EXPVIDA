# Reconstrução independente das Tabelas 2 e 3 — Artigo 2 / REBEP

Esta branch reconstrói as decomposições do intervalo 2008–2018 a partir das taxas do IBGE (revisão 2024) e dos óbitos SIM/DATASUS. Não reutiliza números arredondados do manuscrito nem resultados atribuídos a repositórios externos não disponíveis.

## Entregas principais

- **Tabela 2:** contribuição dos grupos de causas para a mudança de esperança de vida ao nascer (e₀), por sexo, Brasil e cinco grandes regiões.
- **Tabela 3:** contribuição dos mesmos grupos para a mudança da dispersão da idade à morte (e†), por sexo, Brasil e cinco grandes regiões.
- **Suplementar:** decomposição de causas externas masculinas em agressões, acidentes de transporte e demais causas externas, por região.
- **Auditoria:** contribuições completas por idade e causa, valores de e₀/e† nos endpoints e erro de fechamento de cada decomposição.

## Arquivos de código

- `horiuchi_decomposition.py`: integração numérica das contribuições pelo método de mudança contínua de Horiuchi, Wilmoth e Pletcher (2008).
- `life_table_measures.py`: cálculo de e₀ e e† com 18 grupos etários: 0, 1–4, 5–9, …, 75–79 e 80+.
- `extrair_sim_causas_horiuchi.py`: baixa os microdados SIM de 2008 e 2018 e grava apenas contagens agregadas por UF, sexo, idade e causa. Redistribui sexo/idade ignorados pela estrutura dos registros completos de cada UF-ano e registra separadamente causas básicas ausentes ou inválidas.
- `inspecionar_ibge_2024.py`: baixa e inspeciona as planilhas oficiais de população por idade simples e tábuas de mortalidade da revisão 2024.
- `gerar_tabelas_artigo2_horiuchi.py`: constrói as taxas por causa, executa as decomposições de e₀ e e† e grava as tabelas e arquivos de auditoria.

## Construção das taxas por causa

Para cada UF, sexo, idade e ano:

\[
m_{c,a}=m_{a}^{IBGE}\times\frac{D_{c,a}^{SIM}}{D_{a}^{SIM}}.
\]

As taxas totais por idade vêm das tábuas do IBGE (revisão 2024). As participações por causa vêm dos óbitos registrados no SIM. As taxas regionais são agregadas das UFs por ponderação pela população da mesma revisão e ano.

A tábua de mortalidade do IBGE apresenta faixas até 90+. Para manter a estrutura de 18 grupos usada no EXPVIDA, as faixas 80–84, 85–89 e 90+ são reunidas em 80+, com ponderação pelas populações por idade simples da revisão 2024. Os óbitos SIM são agrupados na mesma faixa terminal.

## Grupos de causas

- Infecciosas e parasitárias, gravidez, parto e puerpério;
- afecções perinatais;
- doenças circulatórias;
- doenças digestivas;
- doenças endócrinas, nutricionais e metabólicas;
- agressões;
- acidentes de transporte;
- demais causas externas;
- neoplasias malignas;
- doenças respiratórias;
- causas mal definidas;
- outras causas;
- causa básica ausente ou inválida (mantida separada para auditoria; não incorporada silenciosamente a outras causas).

## Decomposição de Horiuchi, Wilmoth e Pletcher

O vetor de entrada contém todas as taxas específicas por causa e idade. A mudança entre 2008 e 2018 é percorrida pelo caminho linear:

\[
X(t)=X_{2008}+t(X_{2018}-X_{2008}).
\]

As contribuições são aproximadas em 50 passos, com diferenças finitas centradas no ponto médio de cada passo. O script compara a soma das contribuições com a mudança direta de cada medida e grava o erro de fechamento sem o ocultar.

## Definição operacional de e†

A implementação calcula:

\[
e^\dagger=\int_0^\infty d(a)e(a)\,da.
\]

Dentro de cada faixa fechada, interpreta nMx como força de mortalidade constante e resolve a integral por faixa. No grupo aberto 80+, usa uma cauda exponencial. Essa convenção fica explícita e deve ser descrita no manuscrito; não se afirma que reproduz automaticamente todos os detalhes internos da implementação de outros autores.

## Entradas normalizadas

`IBGE2024_TAXAS_POPULACAO_2008_2018.csv`:

`uf;sexo;idade_inicio;ano;mx;pop`

`SIM_CAUSAS_2008_2018.csv`:

`uf;ano;sexo;idade_inicio;causa;obitos`

## Saídas

Gravadas em `SAIDA_HORIUCI_ARTIGO2/`:

- `TABELA2_HORIUCI_E0.csv` e `TABELA2_HORIUCI.md`;
- `TABELA3_HORIUCI_EDAGGER.csv` e `TABELA3_HORIUCI.md`;
- `TABELA_SUPLEMENTAR_EXTERNAS_HOMENS_E0.csv` e `.md`;
- `CONTRIBUICOES_HORIUCI_IDADE_CAUSA.csv`;
- `AUDITORIA_FECHAMENTO_HORIUCI.csv`;
- `MEDIDAS_ENDPOINTES_2008_2018.csv`.

Também são escritos `tab2.md` e `tab3.md` na raiz, com os nomes esperados pelo montador do manuscrito.

## Critérios de aceitação

- Todas as células de taxas e contagens devem estar presentes e válidas.
- As participações por causa devem somar 1 em cada UF/sexo/idade/ano, salvo tolerância numérica.
- Nenhuma faixa sem óbitos observados será preenchida por participação inventada; o processamento interrompe e identifica a célula.
- O erro absoluto de fechamento de cada decomposição deve ser inferior a 0,0001 ano.
- Os e₀ calculados nos endpoints devem ser confrontados com os valores das tábuas oficiais do IBGE.
- A convenção de e† deve ser validada e descrita como implementação agrupada própria.
- A decomposição suplementar de causas externas masculinas é apresentada para as cinco regiões; o Brasil permanece apenas na Tabela 2 e na Tabela 3 agregadas.
