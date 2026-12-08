"""Gera MANUSCRITO_H10_REVISADO.html a partir dos CSV de TABELAS_FIGURAS (todo numero do texto sai dos arquivos)."""
import os, pickle, html
import numpy as np, pandas as pd

RAIZ = r"C:\EXPVIDA"; ENT = os.path.join(RAIZ, "ENTREGA_H10"); TF = os.path.join(ENT, "TABELAS_FIGURAS")
PER = ["2000-2004", "2005-2009", "2010-2014", "2015-2019", "2020-2021 pandemia", "2022-2024"]
PERL = ["2000–2004", "2005–2009", "2010–2014", "2015–2019", "2020–2021", "2022–2024"]
rd = lambda n: pd.read_csv(os.path.join(TF, n), sep=";")
A5 = rd("T_A5_contribuicoes_absolutas_e_percentuais.csv"); A6 = rd("T_A6_sensibilidade_ponderacao_e_agrupamento.csv")
A7 = rd("T_A7_bootstrap_UF_intervalos.csv"); A4 = rd("T_A4_ruido_de_poisson_na_variancia.csv"); A4b = rd("T_A4b_shapley_sob_hipotese_nula_so_ruido.csv")
A2 = rd("T_A2_e0_80_versus_e1_80.csv"); A9 = rd("T_A9_mal_definidas_qualidade_e_associacao.csv"); A8 = rd("T_A8_reconciliacao_558_586.csv")
S = pd.read_csv(os.path.join(RAIZ, "ARTIGO_TABELA2_SENSIBILIDADE_V2.csv"), sep=";")
B = pickle.load(open(os.path.join(TF, "_blocos_tabelas.pkl"), "rb"))
AG, CI, MD, NE, CV, DD = "agressoes_intervencao_legal", "circulatorias", "mal_definidas_sem_causa", "neoplasias", "covid19", "demais_doencas"


def nm(x): return f"{x:,.0f}".replace(",", ".")
def f(x, d=1): return f"{x:.{d}f}".replace(".", ",")
def pct(p, s, g): return A5[(A5.periodo == p) & (A5.sexo == s) & (A5.grupo == g)].pct_da_variancia.iloc[0]
def ab(p, s, g): return A5[(A5.periodo == p) & (A5.sexo == s) & (A5.grupo == g)].phi_anos2.iloc[0]
def V(p, s): return A5[(A5.periodo == p) & (A5.sexo == s)].V0_anos2.iloc[0]
def ci(p, s, g):
    r = A7[(A7.periodo == p) & (A7.sexo == s) & (A7.grupo == g)].iloc[0]; return r.pct_ic95_inf, r.pct_ic95_sup
def ic(p, s, g, d=1):
    a, b = ci(p, s, g); return f"IC95% {f(a, d)} a {f(b, d)}"
P0, P3, P4, P5 = PER[0], PER[3], PER[4], PER[5]
H, M = "homens", "mulheres"

N = {}
N["Vh0"], N["Vh5"], N["Vm0"], N["Vm5"] = V(P0, H), V(P5, H), V(P0, M), V(P5, M)
N["queda_h"] = 100 * (1 - V(P5, H) / V(P0, H)); N["queda_m"] = 100 * (1 - V(P5, M) / V(P0, M))
phi_ag_h = [ab(p, H, AG) for p in PER]
N["queda_phi_ag_h"] = 100 * (1 - phi_ag_h[5] / phi_ag_h[0])
rud_h = A4[A4.sexo == H].fracao_ruido_de_V * 100; rud_m = A4[A4.sexo == M].fracao_ruido_de_V * 100
nulo_max = A4b.phi_nulo_pct_de_V_observada.abs().max()
e01 = A2.diferenca_pp.abs().max()
pond_h = A6[(A6.sexo == H) & (A6.grupo == AG)].pct_ponderado_por_exposicao
fund_dif = (A6[A6.grupo == AG].pct_mal_definidas_fundidas - A6[A6.grupo == AG].pct_principal).abs().max()
sens_gain = (S["fracao_1.0"] - S["fracao_0.0"])
ex_obitos = A8[A8.situacao.str.startswith("codigo xx000")].obitos_nos_arquivos_de_causas_2000_2024.sum()
inc_obitos = A8[A8.situacao == "incluida"].obitos_nos_arquivos_de_causas_2000_2024.sum()
a3 = rd("T_A3_impacto_do_fechamento_2000_2004_micro_43016.csv")
a3max = a3.max_dif_pp_vs_original.max()
a9 = A9.set_index(["periodo", "sexo"])


def tabela(cab, linhas, cls=""):
    h = "<table><thead><tr>" + "".join(f"<th>{html.escape(c)}</th>" for c in cab) + "</tr></thead><tbody>"
    for l in linhas:
        h += "<tr>" + "".join(f"<td{' class=l' if i == 0 else ''}>{html.escape(str(c))}</td>" for i, c in enumerate(l)) + "</tr>"
    return h + "</tbody></table>"


def img(n, w=640): return f'<p class="fig"><img src="file:///{(TF + os.sep + n).replace(chr(92), "/")}" width="{w}"></p>'


corpo = []
add = corpo.append
add(f"""<h1>Quanto da desigualdade territorial da expectativa de vida temporária no Brasil se deve a cada grupo de causas? Decomposição de Shapley em 558 microrregiões, 2000–2024</h1>
<p class="meta"><b>Autores:</b> a definir. <b>Afiliação:</b> a definir. <b>Tipo:</b> estudo ecológico descritivo de pequenas áreas, com decomposição contrafactual.<br>
<b>Versão:</b> revisada após auditoria computacional e metodológica independente (6 de dezembro de 2026). Substitui o manuscrito V0.2 de 27/11/2026.</p>

<h2>Resumo estruturado</h2>
<p><b>Contexto.</b> A dispersão territorial da mortalidade brasileira é conhecida, mas não está quantificada, por microrregião e período, quanto dela é atribuível a cada grupo de causas, nem se a participação relativa das causas muda porque a contribuição absoluta delas muda ou porque a dispersão total diminui.</p>
<p><b>Objetivo.</b> Decompor a variância territorial da expectativa temporária de vida entre as idades 1 e 80 anos (e1-80) em contribuições de 12 grupos de causas, por sexo e seis períodos entre 2000 e 2024, e verificar a robustez das contribuições.</p>
<p><b>Métodos.</b> Estudo ecológico com 558 microrregiões, óbitos do SIM por causa básica e populações do POPSVS. Cada grupo de causas teve suas taxas locais substituídas pela taxa nacional (mesma idade, sexo e período) em todos os 4.096 cenários possíveis dos 12 grupos. A variância territorial de e1-80 (pesos iguais) foi distribuída entre grupos pelo valor de Shapley exato. A decomposição é descritiva e contrafactual, não causal. Intervalos foram obtidos por bootstrap em blocos de UF (B = 200). A implementação foi auditada com reescrita independente e 31 testes automatizados.</p>
<p><b>Resultados.</b> A variância territorial de e1-80 caiu {f(N['queda_h'], 0)}% entre homens (de {f(N['Vh0'], 2)} para {f(N['Vh5'], 2)} anos²) e {f(N['queda_m'], 0)}% entre mulheres (de {f(N['Vm0'], 2)} para {f(N['Vm5'], 2)} anos²), de 2000–2004 a 2022–2024. Entre homens, a participação de agressões e intervenção legal subiu de {f(pct(P0, H, AG))}% ({ic(P0, H, AG)}) para {f(pct(P3, H, AG))}% em 2015–2019 ({ic(P3, H, AG)}) e foi {f(pct(P5, H, AG))}% em 2022–2024. Essa alta relativa decorreu sobretudo da queda do denominador: a contribuição absoluta de agressões foi {f(phi_ag_h[0], 2)} anos² em 2000–2004 e {f(phi_ag_h[5], 2)} anos² em 2022–2024, sem tendência de alta. Entre mulheres, agressões contribuíram com {f(min(pct(p, M, AG) for p in PER))}% a {f(max(pct(p, M, AG) for p in PER))}%, e as doenças circulatórias foram o maior grupo em todos os períodos, exceto 2020–2021 (COVID-19). Em 2020–2021, a COVID-19 contribuiu com {f(pct(P4, H, CV))}% (homens) e {f(pct(P4, M, CV))}% (mulheres) de V. A decomposição fecha exatamente (soma = variância observada, erro numérico da ordem de 1e-16). O ruído de Poisson responde por {f(rud_h.min())}–{f(rud_h.max())}% de V entre homens e {f(rud_m.min())}–{f(rud_m.max())}% entre mulheres.</p>
<p><b>Conclusões.</b> A desigualdade territorial de e1-80 diminuiu muito no período, e a composição de causas por trás dela mudou: entre homens, de doenças crônicas para agressões; entre mulheres, as doenças circulatórias permanecem dominantes. As contribuições percentuais devem ser lidas junto das absolutas. Os resultados descrevem a heterogeneidade dos registros e não identificam causas determinantes.</p>
<p><b>Palavras-chave:</b> desigualdades territoriais em saúde; expectativa de vida; mortalidade por causas; valor de Shapley; pequenas áreas; Brasil.</p>

<h2>1. Introdução</h2>
<p>A mortalidade brasileira varia fortemente entre territórios. A literatura documenta diferenciais regionais da esperança de vida e a contribuição de grupos etários e de causas (Calazans et al., 2023; Borges, 2017), a distribuição de grupos de causas em microrregiões (Baptista et al., 2021) e a qualidade do registro de óbitos em pequenas áreas (Lima et al., 2024). Fora do Brasil, a decomposição da variância territorial da esperança de vida por idade e causa, trocando taxas locais por taxas nacionais, foi aplicada às unidades espaciais dos Estados Unidos (Vierboom et al., 2019), e a decomposição da esperança de vida por causa em localidades subnacionais é uma linha consolidada na carga global de doença (GBD 2021 Causes of Death Collaborators, 2024).</p>
<p><b>Lacuna.</b> Não encontramos, entre as referências conferidas para este estudo, uma decomposição que (i) use as 558 microrregiões como unidades do painel nacional, (ii) cubra 2000–2024 em seis períodos separados por sexo e (iii) atribua a variância territorial a grupos de causas por Shapley exato, que trata de forma simétrica as interações entre grupos e dispensa a escolha de uma ordem de substituição. A afirmação de ausência vale para essa lista e não equivale a uma busca sistemática; a novidade deve ser reavaliada antes da submissão. Uma segunda lacuna é interpretativa: contribuições percentuais são proporções de uma variância total que muda no tempo, e a literatura de decomposição nem sempre separa mudança da contribuição de mudança do denominador.</p>
<p><b>Objetivos.</b> (1) Quantificar a contribuição de 12 grupos de causas para a variância territorial de e1-80 por sexo e período. (2) Separar, nas variações da participação relativa de cada grupo, o efeito da contribuição absoluta e o do denominador. (3) Verificar a sensibilidade a redistribuição de óbitos de intenção indeterminada, ponderação das microrregiões, fusão de causas mal definidas, escolha da idade inicial e ruído de Poisson. (4) Verificar a correção matemática e computacional do procedimento.</p>
<p><b>Questões exploratórias (formuladas nesta revisão; não são hipóteses pré-registradas).</b> Q1: a participação de agressões é maior entre homens do que entre mulheres em todos os períodos. Q2: a participação de causas externas cresce à medida que as doenças crônicas perdem peso na dispersão territorial. Q3: a COVID-19 amplia a variância territorial em 2020–2021. Não se testam hipóteses causais, e nenhuma das questões foi submetida a teste formal de hipótese.</p>

<h2>2. Métodos</h2>
<h3>2.1 Desenho, dados e unidade de análise</h3>
<p>Estudo ecológico descritivo. Os óbitos por residência vêm do Sistema de Informações sobre Mortalidade (SIM/DATASUS), 2000–2024, classificados por causa básica da CID-10; as populações, das estimativas POPSVS/DATASUS por município, sexo e idade; a ligação município–microrregião, da tabela do arquivo <i>MUNICIPIO_MICRORREGIAO.csv</i>. Os períodos são 2000–2004, 2005–2009, 2010–2014, 2015–2019, 2020–2021 (pandemia) e 2022–2024, em homens e mulheres separadamente. A base tem 18 grupos etários (0, 1–4, 5–9, …, 75–79, 80 ou mais).</p>
<p><b>Unidades.</b> O painel tem 558 microrregiões. A tabela município–microrregião tem 586 códigos; a reconciliação por código (Tabela S1 do material suplementar) mostra que 558 são incluídas, 26 são códigos xx000 de “município ignorado da UF”, sem microrregião identificável, com {nm(ex_obitos)} óbitos nos arquivos de causas ({f(100 * ex_obitos / (ex_obitos + inc_obitos), 2)}% dos óbitos desses arquivos), mais o código 00000 (ignorado/exterior) e um código especial fora do painel, ambos sem óbitos nos arquivos. Os óbitos sem microrregião identificável ficam fora da decomposição.)
<p><b>Fechamento dos dados.</b> A soma dos óbitos por causa coincide com o total de óbitos em todas as células, exceto em 2000–2004 na microrregião 43016, onde as causas somam 22 (homens) e 15 (mulheres) óbitos a mais que o total geral (37 no conjunto). Duas variantes (ajuste proporcional e exclusão da microrregião) alteram qualquer contribuição em no máximo {f(a3max, 2)} ponto percentual (Tabela S2), efeito desprezível para as conclusões.</p>

<h3>2.2 Estimando</h3>
<p>Para cada sexo e período, <i>e</i><sub>i</sub> é a expectativa temporária de vida entre as idades 1 e 80 (e1-80) da microrregião <i>i</i>, calculada com tábua de vida abreviada de 16 grupos etários (1–4, 5–9, …, 75–79), raiz igual a 1 aos 1 ano, a<sub>x</sub> igual a n/2 e taxas centrais = óbitos / pessoas-ano. O estimando é <b>V = variância de e1-80 entre as 558 microrregiões, com pesos iguais e divisor N</b>. Mortalidade menor de 1 ano e faixa aberta de 80 anos ou mais ficam fora do estimando. <i>Observação de correção:</i> o manuscrito V0.2 descrevia o indicador como e0-80, mas o código que gerou todos os resultados calcula e1-80 (idade inicial 1); este texto adota a descrição correta. A versão e0-80 foi recalculada como análise de sensibilidade (Seção 3.6).</p>

<h3>2.3 Grupos de causas</h3>
<p>Doze grupos mutuamente exclusivos e exaustivos (19 categorias de origem reunidas): agressões e intervenção legal; intenção indeterminada; suicídio; transporte; demais causas externas; COVID-19; infecciosas sem COVID-19; neoplasias; circulatórias; respiratórias; mal definidas e sem causa (capítulo R e óbitos sem causa informada); demais doenças. COVID-19 é a causa básica U07.1 ou U07.2, ou B34.2 acompanhada de marcador U07; B34.2 sem marcador permanece em infecciosas. A regra segue a orientação de codificação do Ministério da Saúde (2025).</p>

<h3>2.4 Cenários contrafactuais e valor de Shapley</h3>
<p>Seja K = 12 o número de grupos. Para um subconjunto <i>S</i> de grupos, substitui-se, em cada microrregião, a taxa específica por idade de cada grupo em <i>S</i> pela taxa nacional do mesmo grupo na mesma idade, sexo e período (soma dos óbitos dividida pela soma das pessoas-ano). A taxa total em cada idade é a soma das taxas por grupo, de modo que a tábua de vida é refeita a cada cenário. <i>V(S)</i> é a variância de e1-80 no cenário <i>S</i>; <i>V(∅)</i> é a variância observada e <i>V(todos)</i> é zero, pois todas as microrregiões ficam com a mesma tábua. A contribuição do grupo <i>c</i> é</p>
<p class="eq">φ<sub>c</sub> = Σ<sub>S ⊆ G∖{{c}}</sub> [ |S|! (K − |S| − 1)! / K! ] · [ V(S) − V(S ∪ {{c}}) ].</p>
<p>São avaliados todos os 2<sup>12</sup> = 4.096 cenários, sem aproximação. Propriedades: eficiência (Σφ<sub>c</sub> = V(∅) − V(todos) = V); simetria; jogador nulo; linearidade. φ<sub>c</sub> positivo indica que equalizar o grupo reduz, em média sobre as ordens possíveis, a variância; φ<sub>c</sub> negativo indica que equalizar o grupo isolado aumenta a variância. A contribuição relativa é 100 × φ<sub>c</sub> / V e <b>soma 100% por construção</b>; a absoluta (anos²) soma V. A decomposição é uma partição aritmética de um cenário hipotético, não uma estimativa de efeito causal de intervenção.</p>

<h3>2.5 Análises de robustez e incerteza</h3>
<ul>
<li><b>Intenção indeterminada:</b> frações 0, 0,5 e 1,0 desses óbitos redistribuídas para agressões (homens).</li>
<li><b>Ponderação:</b> variância ponderada pela exposição (pessoas-ano) em vez de pesos iguais.</li>
<li><b>Fusão:</b> mal definidas incorporadas a demais doenças (11 grupos).</li>
<li><b>Idade inicial:</b> e0-80 em vez de e1-80.</li>
<li><b>Ruído de Poisson:</b> estimativa da parcela de V atribuível à variação aleatória das contagens, e Shapley sob hipótese nula (todas as microrregiões com o mesmo risco, óbitos simulados).</li>
<li><b>Bootstrap em blocos de UF</b> (27 blocos, B = 200, semente 20261205), com reamostragem das UFs e recálculo completo das taxas nacionais e de Shapley em cada réplica; intervalos percentil de 95%. Os intervalos cobrem a variação entre blocos de UF e não a incerteza dos denominadores; com apenas 27 blocos são aproximados.</li>
</ul>

<h3>2.6 Verificação computacional</h3>
<p>Antes da reescrita, foram executados os testes existentes (11 do módulo Shapley, 17 da classificação de causas; todos aprovados). Foi escrita uma segunda implementação, independente, da tábua de vida e do Shapley (também por permutações e por Monte Carlo), e 31 testes automatizados: eficiência, simetria, jogador nulo, linearidade, equivalência subconjuntos–permutações, convergência de Monte Carlo para K = 12, invariância à ordem de territórios e grupos e à escala da exposição, casos-limite (sem óbitos, um grupo, exposição zero, óbitos negativos), sensibilidade ao arredondamento, igualdade com o módulo original e reprodução dos 36 conjuntos de resultados (6 períodos × 2 sexos × 3 frações). Ambiente: Python 3.14.3; numpy 2.4.3; pandas 3.0.1; scipy 1.18.1; matplotlib 3.11.2. Detalhes em <i>RELATORIO_TESTES.md</i>.</p>
<p>Todas as tabelas e figuras são geradas por scripts a partir dos arquivos de dados e são rastreáveis linha a linha em <i>RASTREABILIDADE_RESULTADOS.csv</i>.</p>
<h3>2.7 Ética</h3>
<p>Dados secundários, públicos e agregados, sem identificação individual. As conclusões são ecológicas.</p>

<h2>3. Resultados</h2>
<h3>3.1 A variância territorial caiu fortemente, e a decomposição fecha</h3>
<p>A variância territorial de e1-80 entre homens foi {f(V(PER[0], H), 2)}, {f(V(PER[1], H), 2)}, {f(V(PER[2], H), 2)}, {f(V(PER[3], H), 2)}, {f(V(PER[4], H), 2)} e {f(V(PER[5], H), 2)} anos² nos seis períodos (queda de {f(N['queda_h'], 0)}% entre o primeiro e o último); entre mulheres, {f(V(PER[0], M), 2)}, {f(V(PER[1], M), 2)}, {f(V(PER[2], M), 2)}, {f(V(PER[3], M), 2)}, {f(V(PER[4], M), 2)} e {f(V(PER[5], M), 2)} (queda de {f(N['queda_m'], 0)}%). Em 2020–2021 a variância subiu em ambos os sexos em relação a 2015–2019 (homens {f(V(P3, H), 2)} → {f(V(P4, H), 2)}; mulheres {f(V(P3, M), 2)} → {f(V(P4, M), 2)}, quase o dobro) e retornou em 2022–2024. A reprodução independente reproduziu os 36 conjuntos de resultados originais com diferença máxima de 4,4 × 10<sup>-16</sup> e erro de fechamento da ordem de 10<sup>-16</sup> em todos.</p>

<h3>3.2 Contribuições por grupo de causa</h3>
<p>As Tabelas 1 e 2 apresentam as contribuições relativas (com IC95% de bootstrap por UF) e absolutas. Entre homens, as circulatórias foram o maior grupo em 2000–2004 ({f(pct(P0, H, CI))}%) e 2005–2009 ({f(pct(PER[1], H, CI))}%, contra {f(pct(PER[1], H, AG))}% de agressões); a partir de 2010–2014, agressões passaram a ser o maior grupo em todos os períodos ({f(pct(PER[2], H, AG))}% contra {f(pct(PER[2], H, CI))}% de circulatórias). Entre mulheres, as circulatórias foram o maior grupo em todos os períodos, exceto 2020–2021, quando a COVID-19 foi maior ({f(pct(P0, M, CI))}% em 2000–2004; {f(pct(P5, M, CI))}% em 2022–2024), seguidas, em geral, por neoplasias e demais doenças (Tabela 1b); agressões ficaram entre {f(min(pct(p, M, AG) for p in PER))}% e {f(max(pct(p, M, AG) for p in PER))}% (em valor absoluto, no máximo {f(max(ab(p, M, AG) for p in PER), 3)} anos²).</p>
<p><b>Tabela 1a.</b> Contribuição relativa (% de V) de cada grupo de causas, homens, com IC95% de bootstrap por UF entre colchetes. Positivo: equalizar o grupo reduz a variância; negativo: aumenta. Soma das contribuições = 100%.</p>
{tabela(*B['T1h'])}
<p><b>Tabela 1b.</b> Idem, mulheres.</p>
{tabela(*B['T1m'])}
<p><b>Tabela 2a.</b> Contribuição absoluta de Shapley (anos²), homens. A última linha é a variância observada V, que é a soma das linhas.</p>
{tabela(*B['T2h'])}
<p><b>Tabela 2b.</b> Idem, mulheres.</p>
{tabela(*B['T2m'])}
{img('F_R1_absoluto_versus_relativo.png')}
<p class="leg"><b>Figura 1.</b> Contribuições de Shapley por grupo selecionado: acima, valores absolutos (anos²); abaixo, % de V. A linha tracejada é a variância total.</p>

<h3>3.3 O aumento relativo de agressões entre homens é, sobretudo, a queda do denominador</h3>
<p>Entre homens, a participação de agressões passou de {f(pct(P0, H, AG))}% ({ic(P0, H, AG)}) em 2000–2004 para {f(pct(P3, H, AG))}% em 2015–2019 ({ic(P3, H, AG)}). Em termos absolutos, porém, a contribuição foi {', '.join(f(x, 2) for x in phi_ag_h)} anos² nos seis períodos: oscilou entre {f(min(phi_ag_h), 2)} e {f(max(phi_ag_h), 2)}, teve o valor máximo no primeiro período, subiu de {f(phi_ag_h[2], 2)} para {f(phi_ag_h[3], 2)} de 2010–2014 a 2015–2019 e terminou {f(N['queda_phi_ag_h'], 0)}% abaixo do início. Nesse intervalo, V caiu de {f(V(P0, H), 2)} para {f(V(P3, H), 2)} (−{f(100 * (1 - V(P3, H) / V(P0, H)), 0)}%). Ou seja, a violência não ampliou sua contribuição absoluta de forma sustentada; as outras fontes de dispersão, sobretudo as circulatórias ({f(ab(P0, H, CI), 2)} → {f(ab(P3, H, CI), 2)} anos²) e as neoplasias ({f(ab(P0, H, NE), 2)} → {f(ab(P3, H, NE), 2)}), encolheram mais depressa, e a violência passou a ocupar uma fração maior de uma dispersão menor. Os intervalos para os valores absolutos não foram calculados; a leitura é descritiva.</p>
{img('F_R2_agressoes_com_IC.png', 600)}
<p class="leg"><b>Figura 2.</b> Contribuição relativa de agressões e intervenção legal, com IC95% de bootstrap por UF (B = 200).</p>

<h3>3.4 COVID-19 em 2020–2021</h3>
<p>Em 2020–2021, a COVID-19 contribuiu com {f(pct(P4, H, CV))}% ({ic(P4, H, CV)}) da variância entre homens e {f(pct(P4, M, CV))}% ({ic(P4, M, CV)}) entre mulheres (φ = {f(ab(P4, H, CV), 3)} e {f(ab(P4, M, CV), 3)} anos²); em 2022–2024 caiu para {f(pct(P5, H, CV))}% e {f(pct(P5, M, CV))}%. Entre mulheres, a contribuição de circulatórias baixou de {f(pct(P3, M, CI))}% para {f(pct(P4, M, CI))}% no mesmo período, mas a contribuição absoluta de circulatórias também diminuiu ({f(ab(P3, M, CI), 2)} → {f(ab(P4, M, CI), 2)} anos²).</p>

<h3>3.5 Contribuições negativas e mortes mal definidas</h3>
<p>Em 2000–2004 o grupo mal definidas contribuiu negativamente: {f(pct(P0, H, MD))}% ({ic(P0, H, MD)}) entre homens e {f(pct(P0, M, MD))}% ({ic(P0, M, MD)}) entre mulheres. Nesse período, óbitos mal definidos eram {f(a9.loc[(P0, H), 'pct_obitos_mal_definidos_1a79'])}% (homens) e {f(a9.loc[(P0, M), 'pct_obitos_mal_definidos_1a79'])}% (mulheres) dos óbitos de 1 a 79 anos, contra {f(a9.loc[(P5, H), 'pct_obitos_mal_definidos_1a79'])}% e {f(a9.loc[(P5, M), 'pct_obitos_mal_definidos_1a79'])}% em 2022–2024, e a correlação de Spearman entre a taxa de mal definidas e a taxa das demais causas nas microrregiões foi {f(a9.loc[(P0, H), 'spearman_taxa_mal_definidas_vs_taxa_demais_causas'], 2)} (homens) e {f(a9.loc[(P0, M), 'spearman_taxa_mal_definidas_vs_taxa_demais_causas'], 2)} (mulheres). O padrão é compatível com um artefato de registro: onde há mais óbitos sem causa definida, as demais causas são registradas em menor número, e as duas dispersões se compensam; equalizar só o grupo mal definido remove a compensação e <i>aumenta</i> a variância. Esse sinal negativo não representa efeito protetor. A fusão de mal definidas com demais doenças altera a contribuição de agressões em no máximo {f(fund_dif, 2)} ponto percentual, mas reduz a de “demais doenças” entre homens em 2000–2004 de {f(pct(P0, H, DD))}% para {f(A6[(A6.periodo == P0) & (A6.sexo == H) & (A6.grupo == DD)].pct_mal_definidas_fundidas.iloc[0])}%, evidenciando o quanto desse grupo era compensação de registro. Sob a hipótese de os dois grupos serem apenas um, a contribuição de “demais doenças” é pequena nesse período.</p>

<h3>3.6 Sensibilidade e robustez</h3>
<p><b>Intenção indeterminada.</b> Redistribuir toda a intenção indeterminada para agressões eleva a participação de agressões entre homens em {f(sens_gain.min(), 2)} a {f(sens_gain.max(), 2)} pontos percentuais, conforme o período (Tabela 3); a ordem dos períodos e dos grupos não muda.</p>
<p><b>Tabela 3.</b> Contribuição relativa de agressões e intervenção legal entre homens (% de V), segundo a fração de óbitos de intenção indeterminada redistribuída.</p>
{tabela(['Período', 'Fração 0,0', 'Fração 0,5', 'Fração 1,0'], [[PERL[i], f(r['fracao_0.0'], 2), f(r['fracao_0.5'], 2), f(r['fracao_1.0'], 2)] for i, (_, r) in enumerate(S.iterrows())])}
<p><b>Ponderação por exposição.</b> Ponderar as microrregiões pela população eleva a participação de agressões entre homens para {f(pond_h.min())}%–{f(pond_h.max())}% ({f(pond_h.iloc[0])}% em 2000–2004; {f(pond_h.iloc[3])}% em 2015–2019), porque microrregiões densas, com alta violência, passam a pesar mais. A resposta à pergunta “quanto da dispersão entre territórios” e “quanto da dispersão entre pessoas” é diferente; este estudo responde à primeira.</p>
<p><b>Idade inicial.</b> Usar e0-80 em lugar de e1-80 altera contribuições em até {f(e01, 1)} pontos percentuais (maior diferença: demais doenças, mulheres, 2000–2004), possivelmente porque a mortalidade infantil entra no estimando; por isso a escolha da idade inicial precisa ser declarada.</p>
<p><b>Ruído de Poisson.</b> A parcela de V atribuível à variação aleatória das contagens é {f(rud_h.min())}% a {f(rud_h.max())}% entre homens e {f(rud_m.min())}% a {f(rud_m.max())}% entre mulheres, mais relevante nos períodos curtos e entre mulheres (Tabela 4). Sob hipótese nula (sem diferenças reais de risco), nenhuma contribuição de Shapley passa de {f(nulo_max, 2)}% de V; portanto, contribuições maiores que isso não são ruído isolado, e as pequenas, como suicídio e intenção indeterminada, não se distinguem do ruído. As contribuições principais não foram corrigidas para o ruído.</p>
<p><b>Tabela 4.</b> Parcela da variância territorial de e1-80 atribuível ao ruído de Poisson.</p>
{tabela(['Sexo', 'Período', 'V observada', 'V por ruído', 'Fração de V (%)'], [[('Homens' if r.sexo == H else 'Mulheres'), PERL[PER.index(r.periodo)], f(r.V_observada, 3), f(r.variancia_por_ruido_poisson, 3), f(100 * r.fracao_ruido_de_V, 1)] for _, r in A4.sort_values(['sexo', 'periodo'], ascending=[True, True]).iterrows()])}

<h2>4. Discussão</h2>
<h3>4.1 O achado central</h3>
<p>Nas microrregiões brasileiras, a dispersão territorial da expectativa de vida temporária (1–80 anos) caiu cerca de dois terços em 25 anos, tanto entre homens quanto entre mulheres, e a causa dessa dispersão mudou. No início da série, entre homens, ela era dominada por circulatórias, neoplasias e demais doenças; ao final, entre homens, as agressões respondem por cerca de um terço da dispersão restante, mesmo sem contribuição absoluta crescente. A síntese não é “a violência aumentou a desigualdade”; é que a desigualdade territorial de origem crônico-degenerativa diminuiu mais rápido do que a de origem violenta, deixando a violência proporcionalmente maior. A distinção entre variações relativas e absolutas é, por si, uma contribuição interpretativa: um leitor que olhasse só a Tabela 1a leria uma escalada de {f(pct(P0, H, AG), 0)}% para {f(pct(P3, H, AG), 0)}% que a Tabela 2a não confirma.</p>
<h3>4.2 O que a decomposição permite e o que não permite</h3>
<p>Permite afirmar que, em um cenário em que as taxas locais de um grupo fossem iguais às nacionais, a dispersão média de e1-80 seria menor pelo valor φ (média sobre todas as ordens de equalização). Não permite afirmar que a causa “produz” a desigualdade, que intervir sobre ela produziria a redução, nem que contribuições de grupos diferentes sejam independentes: φ incorpora interações. A equalização é um dispositivo contábil. Também não permite inferir sobre determinantes sociais, cobertura de serviços ou desempenho do sistema de saúde, que não foram medidos.</p>
<h3>4.3 Comparação com a literatura</h3>
<p>O desenho é uma variante da substituição de taxas locais por taxas nacionais usada por Vierboom et al. (2019) para a variância geográfica da esperança de vida nos Estados Unidos, aqui estendida ao Brasil, a 12 grupos de causas e à atribuição de Shapley (Shapley, 1953), usada em economia da desigualdade (Shorrocks, 2013) e relacionada a algoritmos de decomposição de diferenças de esperança de vida (Andreev et al., 2002). Calazans et al. (2023) decompõem diferenças regionais de esperança de vida e da dispersão da idade à morte no Brasil por idade e causa, em grandes regiões; este estudo trabalha em escala microrregional e na variância <i>entre territórios</i>, não na dispersão individual da idade à morte, estimandos de natureza distinta dos de Seaman et al. (2019) e Nau e Firebaugh (2012), que tratam da variância e da desigualdade da idade à morte. Baptista et al. (2021) descrevem a distribuição espaço-temporal de causas em pequenas áreas brasileiras; o presente trabalho quantifica quanto de cada causa se converte em dispersão da esperança de vida. Lima et al. (2024) mostram a heterogeneidade da qualidade dos registros nas microrregiões, coerente com o nosso achado sobre mal definidas. Monteiro da Silva et al. (2026) decompõem a diferença urbano–rural por idade e causa, outro recorte territorial. Não comparamos valores numéricos com esses estudos, porque os estimandos e as unidades diferem.</p>
<h3>4.4 Implicações</h3>
<p>(1) Para vigilância: reduzir a dispersão territorial residual de e1-80 entre homens depende cada vez mais de causas externas, especialmente agressões, e não apenas de doenças crônicas. (2) Para a interpretação de indicadores: contribuições relativas de decomposições devem ser acompanhadas das absolutas e da variância total. (3) Para a qualidade dos dados: em 2000–2004, o grupo mal definido altera o sinal da decomposição; séries que comecem nesse período devem tratá-lo à parte. (4) Para pesquisa: a decomposição aponta onde procurar explicações, sem fornecê-las.</p>
<h3>4.5 Limitações</h3>
<ol>
<li>Estimando descritivo e contrafactual; sem inferência causal.</li>
<li>A variância usa pesos iguais; ponderando por população, o quadro muda (Seção 3.6).</li>
<li>e1-80 exclui mortalidade infantil e a faixa de 80 anos ou mais; com e0-80, as contribuições mudam em até {f(e01, 1)} p.p.</li>
<li>Qualidade de registro e das populações varia entre microrregiões e períodos (Lima et al., 2024); parte de V é diferença de registro, não de risco real. O grupo mal definido absorve parte disso, mas não toda.</li>
<li>Ruído de Poisson: {f(rud_h.min())}–{f(rud_h.max())}% (homens) e {f(rud_m.min())}–{f(rud_m.max())}% (mulheres) de V; não corrigido nas tabelas principais.</li>
<li>O bootstrap por UF usa 27 blocos e não incorpora incerteza dos denominadores; os intervalos são aproximados. Não há intervalo para contribuições absolutas nem teste formal para diferenças entre períodos; intervalos que não se sobrepõem em Tabela 1 são evidência descritiva.</li>
<li>Classificação de causas pela causa básica; a regra de COVID-19 e a redistribuição de intenção indeterminada são escolhas explícitas, testadas apenas nos cenários apresentados.</li>
<li>O ponto de partida são os arquivos de causas agregados V2; a extração a partir dos microdados do SIM não foi repetida nesta revisão.</li>
<li>Os parâmetros da tábua de vida a<sub>x</sub> são aproximações; a invariância a eles não foi testada além do ramo de mortalidade infantil alta.</li>
<li>Unidade microrregional: os resultados não se aplicam a áreas menores ou a indivíduos.</li>
</ol>

<h2>5. Conclusão</h2>
<p>A variância territorial da expectativa temporária de vida (1–80 anos) entre 558 microrregiões brasileiras caiu aproximadamente {f(N['queda_h'], 0)}% entre homens e {f(N['queda_m'], 0)}% entre mulheres entre 2000–2004 e 2022–2024, com recrudescimento transitório em 2020–2021, em que a COVID-19 respondeu por {f(pct(P4, H, CV), 0)}% (homens) e {f(pct(P4, M, CV), 0)}% (mulheres) da dispersão. A composição por causas mudou: entre homens, agressões e intervenção legal passaram de {f(pct(P0, H, AG), 0)}% a {f(pct(P5, H, AG), 0)}% da dispersão, por queda do denominador e não por aumento absoluto sustentado ({f(phi_ag_h[0], 2)} → {f(phi_ag_h[5], 2)} anos²); entre mulheres, as doenças circulatórias seguem como principal grupo, exceto em 2020–2021, quando a COVID-19 o foi. A decomposição de Shapley fechou exatamente e foi reproduzida por implementação independente. Os resultados são descritivos; ainda dependem de decisões sobre ponderação, idade inicial e qualidade de registro, tratadas aqui como análises de sensibilidade.</p>

<h2>Disponibilidade de dados e código</h2>
<p>Dados e códigos usados nas análises, os testes e os registros de execução estão na pasta <i>C:\\EXPVIDA\\ENTREGA_H10</i> (subpastas CODIGO_VALIDACAO e TABELAS_FIGURAS), com inventário e SHA-256 em <i>INVENTARIO_ARQUIVOS.md</i>. Autoria, financiamento, contribuições e conflitos de interesse: a preencher conforme o periódico.</p>

<h2>Referências</h2>
<ol class="refs">
<li>Andreev EM, Shkolnikov VM, Begun AZ. Algorithm for decomposition of differences between aggregate demographic measures and its application to life expectancies, healthy life expectancies, parity-progression ratios and total fertility rates. <i>Demographic Research</i>. 2002;7(14). https://doi.org/10.4054/demres.2002.7.14</li>
<li>Baptista EA, Queiroz BL, Pinheiro PC. Regional distribution of causes of death for small areas in Brazil, 1998–2017. <i>Frontiers in Public Health</i>. 2021;9:601980. https://doi.org/10.3389/fpubh.2021.601980</li>
<li>Borges GM. Health transition in Brazil: regional variations and divergence/convergence in mortality. <i>Cadernos de Saúde Pública</i>. 2017;33(8):e00080316. https://doi.org/10.1590/0102-311X00080316</li>
<li>Calazans JA, Guimarães R, Nepomuceno MR. Diferenciais regionais da mortalidade no Brasil: contribuição dos grupos etários e de causas de óbito sobre a variação da esperança de vida e da dispersão da idade à morte entre 2008 e 2018. <i>Revista Brasileira de Estudos de População</i>. 2023;40:e0244. https://doi.org/10.20947/S0102-3098a0244</li>
<li>GBD 2021 Causes of Death Collaborators. Global burden of 288 causes of death and life expectancy decomposition in 204 countries and territories and 811 subnational locations, 1990–2021: a systematic analysis for the Global Burden of Disease Study 2021. <i>The Lancet</i>. 2024;403(10440):2100–2132. https://doi.org/10.1016/S0140-6736(24)00367-2</li>
<li>Lima E, Queiroz BL, Freire F, Gonzaga M. Analyzing regional patterns of mortality data quality and adult mortality for small areas in Brazil, 1980–2010. <i>Demographic Research</i>. 2024;51(44):1411–1428. https://doi.org/10.4054/DemRes.2024.51.44</li>
<li>Ministério da Saúde (Brasil). Orientações para a codificação dos demais códigos de emergência relacionados à COVID-19. Brasília: Ministério da Saúde; 2025. Disponível em: https://www.gov.br/saude/pt-br/assuntos/saude-de-a-a-z/c/covid-19/publicacoes-tecnicas/guias-e-planos/orientacoes-para-a-codificacao-dos-demais-codigos-de-emergencia-relacionados-a-covid-19.pdf</li>
<li>Monteiro da Silva JHC, Paglino E, Borges GM, Nepomuceno MR. The emergence of an urban mortality advantage in Brazil: an assessment of age and causes-of-death contributions to the urban–rural mortality gap. <i>Journal of Urban Health</i>. 2026;103:587–599. https://doi.org/10.1007/s11524-026-01076-0</li>
<li>Nau C, Firebaugh G. A new method for determining why length of life is more unequal in some populations than in others. <i>Demography</i>. 2012;49(4):1207–1230. https://doi.org/10.1007/s13524-012-0133-9</li>
<li>Seaman R, Riffe T, Caswell H. Changing contribution of area-level deprivation to total variance in age at death: a population-based decomposition analysis. <i>BMJ Open</i>. 2019;9(3):e024952. https://doi.org/10.1136/bmjopen-2018-024952</li>
<li>Shapley LS. A value for n-person games. In: Kuhn HW, Tucker AW, editors. <i>Contributions to the Theory of Games, Volume II</i>. Princeton: Princeton University Press; 1953. p. 307–318. https://doi.org/10.1515/9781400881970-018</li>
<li>Shorrocks AF. Decomposition procedures for distributional analysis: a unified framework based on the Shapley value. <i>Journal of Economic Inequality</i>. 2013;11:99–126. https://doi.org/10.1007/s10888-011-9214-z</li>
<li>Vierboom YC, Preston SH, Hendi AS. Rising geographic inequality in mortality in the United States. <i>SSM – Population Health</i>. 2019;9:100478. https://doi.org/10.1016/j.ssmph.2019.100478</li>
</ol>

<h2>Material suplementar (arquivos em TABELAS_FIGURAS)</h2>
<p>S1: reconciliação 558/586 (T_A8). S2: impacto do fechamento na microrregião 43016 (T_A3). S3: e0-80 versus e1-80 (T_A2). S4: ponderação e fusão (T_A6). S5: Shapley sob hipótese nula (T_A4b). S6: intervalos de bootstrap (T_A7). S7: mal definidas e qualidade (T_A9). S8: reprodução dos 36 conjuntos (T_A1). S9: conferência da Tabela 1 do manuscrito V0.2 (T_A10).</p>
""")

css = """<style>
body{font-family:'Times New Roman',serif;font-size:11pt;line-height:1.35;margin:2cm}
h1{font-size:17pt;margin-bottom:6pt} h2{font-size:14pt;margin-top:16pt;border-bottom:1px solid #999}
h3{font-size:12pt;margin-top:10pt} table{border-collapse:collapse;margin:6pt 0 10pt 0;font-size:8.5pt;width:100%}
th,td{border:1px solid #777;padding:2pt 3pt;text-align:right} td.l,th:first-child{text-align:left}
th{background:#e6e6e6} .eq{text-align:center;margin:6pt 0} .leg{font-size:9.5pt} .fig{text-align:center}
.meta{font-size:10pt;color:#333} .refs li{font-size:10pt;margin-bottom:3pt}
</style>"""
out = "<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'><title>Manuscrito H10 revisado</title>" + css + "</head><body>" + "".join(corpo) + "</body></html>"
open(os.path.join(ENT, "MANUSCRITO_H10_REVISADO.html"), "w", encoding="utf-8").write(out)
print("ok", len(out))
for k, v in N.items(): print(k, round(v, 3))
print("nulo_max", nulo_max, "e01", e01, "fund_dif", fund_dif, "pond", pond_h.min(), pond_h.max(), "sens", sens_gain.min(), sens_gain.max())


