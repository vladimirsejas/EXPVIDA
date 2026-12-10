from pathlib import Path
import sys
import warnings
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

# Reutiliza exatamente a reconstrução de dados do primeiro script.
EXPVIDA = Path(r"C:\EXPVIDA")
MOSAICO = Path(r"C:\mosaico-sus")
sys.path.insert(0, str(EXPVIDA))

import analise_homicidios_e1_80 as base

SAIDA = MOSAICO / "teste_homicidios_sem_agressoes.csv"
RESULTADO_ANTERIOR = MOSAICO / "resultado_homicidios_e1_80.csv"


def correlacao(x, y):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 3:
        return np.nan
    return float(spearmanr(x[ok], y[ok]).statistic)


def analisar(sexo, nome, amostra, resultados, homicidios, excluidos):
    ini = resultados[(base.INICIO, sexo)].copy()
    fim = resultados[(base.FIM, sexo)].copy()

    d = ini.merge(fim, on="codigo", suffixes=("_ini", "_fim"),
                  validate="one_to_one")
    d = d[d.valido_ini & d.valido_fim].copy()

    if amostra == "sem_implausiveis":
        d = d[~d.codigo.isin(excluidos)].copy()

    h = homicidios[homicidios.sexo == sexo]
    hi = h[h.periodo == base.INICIO][["codigo", "taxa_bruta"]].rename(
        columns={"taxa_bruta": "h_ini"})
    hf = h[h.periodo == base.FIM][["codigo", "taxa_bruta"]].rename(
        columns={"taxa_bruta": "h_fim"})

    d = d.merge(hi, on="codigo", how="left").merge(hf, on="codigo", how="left")
    d["delta_homicidio"] = d.h_fim - d.h_ini

    # Desfecho principal: e1-80 recalculada sem os óbitos por agressões X85-Y09.
    d["e_ini"] = d.e1_80_sem_agressoes_ini
    d["e_fim"] = d.e1_80_sem_agressoes_fim

    v = d[
        np.isfinite(d.delta_homicidio) &
        np.isfinite(d.e_ini) &
        np.isfinite(d.e_fim)
    ].copy()

    v["uf"] = v.codigo.str[:2]
    delta_posto_sem = (
        base.posto(v.e_fim.to_numpy()) -
        base.posto(v.e_ini.to_numpy())
    )
    rho_sem = correlacao(delta_posto_sem, v.delta_homicidio)

    # Bootstrap em blocos de UF, com a mesma rotina e semente do primeiro teste.
    lo, hi, nboot = base.bootstrap_uf(v)

    # Comparação pareada: correlação usando e1-80 total, na mesma amostra.
    delta_posto_total = (
        base.posto(v.e1_80_fim.to_numpy()) -
        base.posto(v.e1_80_ini.to_numpy())
    )
    rho_total_mesma_amostra = correlacao(
        delta_posto_total, v.delta_homicidio
    )

    return {
        "sexo": nome,
        "amostra": amostra,
        "n_microrregioes_com_dados": len(v),
        "n_ufs": int(v.uf.nunique()),
        "rho_e1_80_sem_agressoes": rho_sem,
        "ic95_inferior_bootstrap_uf": lo,
        "ic95_superior_bootstrap_uf": hi,
        "bootstrap_validos": nboot,
        "rho_e1_80_total_mesma_amostra": rho_total_mesma_amostra,
        "diferenca_rho_sem_agressoes_menos_total":
            rho_sem - rho_total_mesma_amostra
            if np.isfinite(rho_sem) and np.isfinite(rho_total_mesma_amostra)
            else np.nan
    }


def main():
    print("TESTE DE ROBUSTEZ: e1-80 SEM AGRESSÕES X85-Y09")
    print("Reconstruindo as duas versões de e1-80...")
    base.exigir_arquivos()
    resultados = base.carregar_e1_80()
    homicidios = base.carregar_homicidios()

    imp = base.read(base.IMPLAUSIVEIS)
    excluidos = set(imp.codigo.map(base.cod))

    saidas = []
    for sexo, nome in ((1, "homens"), (2, "mulheres")):
        for amostra in ("todos", "sem_implausiveis"):
            r = analisar(sexo, nome, amostra, resultados, homicidios, excluidos)
            saidas.append(r)
            print(f"\n{nome.upper()} | {amostra}")
            for chave, valor in r.items():
                if chave not in ("sexo", "amostra"):
                    print(f"  {chave}: {valor}")

    df = pd.DataFrame(saidas)

    # Anexa os resultados do primeiro teste, se o CSV ainda estiver disponível.
    if RESULTADO_ANTERIOR.exists():
        anterior = pd.read_csv(RESULTADO_ANTERIOR, sep=";", decimal=",")
        colunas = ["sexo", "amostra", "rho_rank_homicidio",
                   "ic95_inferior", "ic95_superior"]
        anterior = anterior[[c for c in colunas if c in anterior.columns]]
        anterior = anterior.rename(columns={
            "rho_rank_homicidio": "rho_e1_80_total_teste_anterior",
            "ic95_inferior": "ic95_total_inferior_teste_anterior",
            "ic95_superior": "ic95_total_superior_teste_anterior"
        })
        df = df.merge(anterior, on=["sexo", "amostra"], how="left")

    df.to_csv(SAIDA, sep=";", decimal=",", index=False, encoding="utf-8-sig")
    print(f"\nCONCLUÍDO. Arquivo salvo em: {SAIDA}")
    print("Interpretação: associação persistente após retirar X85-Y09 reduz")
    print("a preocupação com acoplamento matemático, mas não prova causalidade.")


if __name__ == "__main__":
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    main()
