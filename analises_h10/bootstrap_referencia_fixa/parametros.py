"""Parâmetros do bootstrap H10 com referência nacional fixa (EXPVIDA).

Todos os parâmetros que definem o estimando e a reamostragem ficam aqui, num só lugar.
Alterar qualquer valor muda a análise: registre a mudança no README e no relatório.
"""
from pathlib import Path

PASTA = Path(__file__).resolve().parent          # analises_h10/bootstrap_referencia_fixa
RAIZ = PASTA.parent.parent                        # raiz do repositório EXPVIDA (dados e h10_shapley.py)
RESULTADOS = PASTA / "resultados"

# ---------------------------------------------------------------- estimando (idêntico a rodar_h10.py)
PERIODOS = ("2000-2004", "2005-2009", "2010-2014", "2015-2019", "2020-2021 pandemia", "2022-2024")
SEXOS = (1, 2)
NOME_SEXO = {1: "homens", 2: "mulheres"}
AGRUPAMENTO = "violencia_detalhada"   # 12 grupos
VERSAO_CAUSAS = "v2"
IDADE_INICIAL = 1                     # e1-80 (NÃO e0-80)
FRACAO_INDETERMINADA_AGRESSAO = 0.0   # intenção indeterminada mantida como grupo próprio
GRUPO_AGRESSOES = "agressoes_intervencao_legal"

# ---------------------------------------------------------------- referência nacional
# "completa": soma dos óbitos das 558 microrregiões + óbitos com código de UF sem município
#             identificável (xx000), dividida pelas pessoas-ano das 558 microrregiões. ANÁLISE PRINCIPAL.
# "558":      só as 558 microrregiões (a mesma taxa dos resultados validados H10_RESULTADOS_V2.csv).
#             Mantida como ponte com os resultados históricos.
REFERENCIAS = ("completa", "558")
REFERENCIA_PRINCIPAL = "completa"

# ---------------------------------------------------------------- reamostragem
SEMENTE = 20261205                    # a mesma do bootstrap antigo: sorteios idênticos e pareáveis
B_VALIDACAO = 200
B_SERIE = (200, 2000, 5000, 10000)
NIVEL_IC = 0.95

# Contrastes pré-especificados (os mesmos do bootstrap antigo + contraste homens - mulheres).
CONTRASTES_PERIODOS = (("2000-2004", "2022-2024"), ("2010-2014", "2015-2019"), ("2015-2019", "2022-2024"))
