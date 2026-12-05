"""Convergencia da expectativa de vida (e0-80) entre microrregioes, decomposta por causa.

Pergunta: as microrregioes que partiam pior no periodo-base ganharam mais ate 2022-2024?
Medida: inclinacao da regressao (mudanca em e0-80) sobre (nivel inicial de e0-80).
Valor negativo = quem partia pior ganhou mais.

A mudanca de cada microrregiao e decomposta por causa de morte (Arriaga). Como a
decomposicao e exata, as inclinacoes por causa somam a inclinacao total.

Correcao de ruido: o nivel inicial tem erro de sorte (obitos ~ Poisson), que gera
regressao a media. Subtrai-se, de cada covariancia, a covariancia produzida so pelo ruido
(simulada por Poisson) e, da variancia do nivel inicial, a variancia do ruido.

Uso:  python convergencia_por_causa.py [periodo_base] [arquivo_saida]
      (padrao: 2015-2019  saida/convergencia_por_causa_2015-2019.csv)
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import recuperacao_lib as R

SEMENTE = 20261205
S_RUIDO = 150          # simulacoes Poisson
B_BOOT = 1000          # reamostragens de microrregioes (IC 95%)


def analisa(periodo_base):
    causas = R.carrega_causas((periodo_base, R.PER_PAND, R.PER_POS))
    taxas = R.carrega_taxas()
    rng = np.random.default_rng(SEMENTE)
    linhas = []
    for sexo in (1, 2):
        cod = R.microrregioes_estaveis(sexo, (periodo_base, R.PER_PAND, R.PER_POS))
        n = len(cod)
        D0, P0 = R.monta(sexo, causas, taxas, periodo_base, cod)
        D1, P1 = R.monta(sexo, causas, taxas, R.PER_POS, cod)
        x = R.e080(D0.sum(-1) / P0, sexo)
        C, dtot = R.arriaga_por_causa(D0, D1, P0, P1, sexo)
        assert np.abs(C.sum(-1) - dtot).max() < 1e-9, "decomposicao nao fecha"
        # covariancia e variancia produzidas so pelo ruido
        sx = np.zeros(n); sxx = np.zeros(n)
        sc = np.zeros((n, len(R.GRUPOS))); sxc = np.zeros((n, len(R.GRUPOS)))
        for _ in range(S_RUIDO):
            d0 = rng.poisson(D0).astype(float); d1 = rng.poisson(D1).astype(float)
            xs = R.e080(d0.sum(-1) / P0, sexo)
            cs, _ = R.arriaga_por_causa(d0, d1, P0, P1, sexo)
            sx += xs; sxx += xs * xs; sc += cs; sxc += xs[:, None] * cs
        var_ruido = (sxx - sx ** 2 / S_RUIDO) / (S_RUIDO - 1)
        cov_ruido = (sxc - sx[:, None] * sc / S_RUIDO) / (S_RUIDO - 1)

        def inclinacoes(i):
            xi = x[i]; vx = xi.var(ddof=1); xc = xi - xi.mean()
            cov = (xc[:, None] * (C[i] - C[i].mean(0))).sum(0) / (len(i) - 1)
            return cov / vx, (cov - cov_ruido[i].mean(0)) / (vx - var_ruido[i].mean())

        ing, cor = inclinacoes(np.arange(n))
        boot = np.array([inclinacoes(rng.integers(0, n, n)) for _ in range(B_BOOT)])
        for j, g in enumerate(R.GRUPOS):
            linhas.append(dict(sexo=sexo, n=n, grupo=g, contrib_media=C[:, j].mean(),
                               inclinacao_ingenua=ing[j], inclinacao_corrigida=cor[j],
                               IC_inf=np.percentile(boot[:, 1, j], 2.5), IC_sup=np.percentile(boot[:, 1, j], 97.5)))
        tot = boot[:, 1, :].sum(-1)
        linhas.append(dict(sexo=sexo, n=n, grupo="TOTAL", contrib_media=C.sum(-1).mean(),
                           inclinacao_ingenua=ing.sum(), inclinacao_corrigida=cor.sum(),
                           IC_inf=np.percentile(tot, 2.5), IC_sup=np.percentile(tot, 97.5)))
    return pd.DataFrame(linhas).round(3)


if __name__ == "__main__":
    base = sys.argv[1] if len(sys.argv) > 1 else R.PER_PRE
    saida = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parent / "saida" / f"convergencia_por_causa_{base}.csv"
    saida.parent.mkdir(exist_ok=True)
    res = analisa(base)
    res.to_csv(saida, index=False)
    print(res.to_string(index=False))
