r"""Compara o bootstrap corrigido (referência fixa) com o antigo e avalia a estabilidade em B.

Na raiz do repositório (C:\EXPVIDA):
    python analises_h10\bootstrap_referencia_fixa\comparar_e_estabilidade.py --validacao resultados\B200_semente20261205 --final resultados\B10000_semente20261205

Lê (sem alterar) os resultados antigos H10_BOOTSTRAP_UF_*.csv da raiz e grava em resultados\comparacao_antigo_B200\:
  COMPARACAO_IC95_ANTIGO_NOVO.csv        IC de phi: antigo x novo (ref. 558 e completa), mesmos sorteios (B=200)
  COMPARACAO_CONTRASTES_ANTIGO_NOVO.csv  contrastes de períodos (phi): antigo x novo, B=200
  COMPARACAO_REPLICA_A_REPLICA.csv       |phi novo - phi antigo| réplica a réplica; checagem de V idêntico
e em resultados\estabilidade_B\ (quando a execução final existe):
  ESTABILIDADE_B.csv                     IC (phi, %, V) e contrastes com B = 200, 2000, 5000, 10000 (prefixos)
  IC95_POR_B.csv, CONTRASTES_POR_B.csv   os intervalos de cada B
  CONFERENCIA_PREFIXO.csv                execução B=200 isolada = 200 primeiras réplicas da execução final
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.dont_write_bytecode = True
_PASTA = Path(__file__).resolve().parent
sys.path.insert(0, str(_PASTA))
sys.path.insert(1, str(_PASTA.parent.parent))
import parametros as P  # noqa: E402
import bootstrap_ref_fixa as bf  # noqa: E402

CHAVE = ["periodo", "sexo", "grupo"]


def ler_execucao(pasta):
    pasta = Path(pasta)
    rep = pd.read_csv(pasta / "REPLICAS.csv.gz", sep=";", float_precision="round_trip")
    pontos = pd.read_csv(pasta / "PONTOS.csv", sep=";", float_precision="round_trip")
    return rep, pontos


def comparar_antigo(rep200, pontos, saida):
    raiz = P.RAIZ
    ant_rep = pd.read_csv(raiz / "H10_BOOTSTRAP_UF_REPLICAS.csv", sep=";", float_precision="round_trip")
    ant_ic = pd.read_csv(raiz / "H10_BOOTSTRAP_UF_PHI_IC95.csv", sep=";", float_precision="round_trip")
    ant_ct = pd.read_csv(raiz / "H10_BOOTSTRAP_UF_CONTRASTES.csv", sep=";", float_precision="round_trip")
    novo_ic = bf.resumir(rep200, pontos)

    # ---- IC de phi
    t = ant_ic.rename(columns={"phi_ponto": "phi_ponto_antigo", "phi_ic95_inf": "antigo_inf", "phi_ic95_sup": "antigo_sup"})
    t = t[CHAVE + ["phi_ponto_antigo", "antigo_inf", "antigo_sup"]]
    for ref in P.REFERENCIAS:
        n = novo_ic[novo_ic.referencia == ref][CHAVE + ["phi_ponto", "phi_ic95_inf", "phi_ic95_sup"]]
        n = n.rename(columns={"phi_ponto": f"phi_ponto_ref{ref}", "phi_ic95_inf": f"ref{ref}_inf",
                              "phi_ic95_sup": f"ref{ref}_sup"})
        t = t.merge(n, on=CHAVE, how="outer")
    t["largura_antigo"] = t.antigo_sup - t.antigo_inf
    for ref in P.REFERENCIAS:
        t[f"largura_ref{ref}"] = t[f"ref{ref}_sup"] - t[f"ref{ref}_inf"]
        t[f"razao_largura_ref{ref}_antigo"] = t[f"largura_ref{ref}"] / t.largura_antigo
        t[f"zero_no_ic_antigo"] = (t.antigo_inf <= 0) & (t.antigo_sup >= 0)
        t[f"zero_no_ic_ref{ref}"] = (t[f"ref{ref}_inf"] <= 0) & (t[f"ref{ref}_sup"] >= 0)
        t[f"muda_inclusao_zero_ref{ref}"] = t[f"zero_no_ic_ref{ref}"] != t.zero_no_ic_antigo
    t.to_csv(saida / "COMPARACAO_IC95_ANTIGO_NOVO.csv", sep=";", index=False)

    # ---- contrastes de períodos (phi)
    ct = bf.contrastes(rep200, pontos)
    ct = ct[(ct.tipo == "periodo") & (ct.medida == "phi")]
    a = ant_ct.drop(columns=["B"], errors="ignore").rename(columns={"periodo_A": "A", "periodo_B": "B", "dif_B_menos_A": "dif_antigo",
                               "dif_ic95_inf": "antigo_inf", "dif_ic95_sup": "antigo_sup"})
    a = a[["sexo", "grupo", "A", "B", "dif_antigo", "antigo_inf", "antigo_sup"]]
    for ref in P.REFERENCIAS:
        n = ct[ct.referencia == ref][["sexo", "grupo", "A", "B", "dif_B_menos_A", "dif_ic95_inf", "dif_ic95_sup"]]
        n = n.rename(columns={"dif_B_menos_A": f"dif_ref{ref}", "dif_ic95_inf": f"ref{ref}_inf",
                              "dif_ic95_sup": f"ref{ref}_sup"})
        a = a.merge(n, on=["sexo", "grupo", "A", "B"], how="outer")
    a["zero_no_ic_antigo"] = (a.antigo_inf <= 0) & (a.antigo_sup >= 0)
    for ref in P.REFERENCIAS:
        a[f"zero_no_ic_ref{ref}"] = (a[f"ref{ref}_inf"] <= 0) & (a[f"ref{ref}_sup"] >= 0)
        a[f"muda_inclusao_zero_ref{ref}"] = a[f"zero_no_ic_ref{ref}"] != a.zero_no_ic_antigo
    a.to_csv(saida / "COMPARACAO_CONTRASTES_ANTIGO_NOVO.csv", sep=";", index=False)

    # ---- réplica a réplica (mesmos sorteios)
    ar = ant_rep.rename(columns={"phi_anos2": "phi_antigo", "V": "V_antigo"})[CHAVE + ["rep", "phi_antigo", "V_antigo"]]
    linhas = []
    for ref in P.REFERENCIAS:
        m = rep200[rep200.referencia == ref].merge(ar, on=CHAVE + ["rep"], how="inner")
        for (per, sx), g in m.groupby(["periodo", "sexo"], sort=False):
            d = (g.phi - g.phi_antigo).abs()
            linhas.append({"referencia": ref, "periodo": per, "sexo": sx, "n_pares": len(g),
                           "max_abs_dif_V": float((g.V - g.V_antigo).abs().max()),
                           "max_abs_dif_phi": float(d.max()), "mediana_abs_dif_phi": float(d.median()),
                           "media_V": float(g.V.mean())})
    pd.DataFrame(linhas).to_csv(saida / "COMPARACAO_REPLICA_A_REPLICA.csv", sep=";", index=False)
    return t, a


def estabilidade(rep, pontos, saida, Bs=P.B_SERIE):
    rep = rep[rep.referencia == P.REFERENCIA_PRINCIPAL]
    pontos = pontos[pontos.referencia == P.REFERENCIA_PRINCIPAL]
    Bmax = int(rep.rep.max()) + 1
    Bs = [b for b in Bs if b <= Bmax]
    ics = {B: bf.resumir(rep, pontos, B=B) for B in Bs}
    cts = {B: bf.contrastes(rep, pontos, B=B) for B in Bs}
    ref = Bs[-1]
    linhas = []
    for B in Bs:
        for med in ("phi", "pct", "V"):
            a, b = ics[B], ics[ref]
            larg = (b[f"{med}_ic95_sup"] - b[f"{med}_ic95_inf"]).to_numpy()
            dinf = (a[f"{med}_ic95_inf"] - b[f"{med}_ic95_inf"]).abs().to_numpy()
            dsup = (a[f"{med}_ic95_sup"] - b[f"{med}_ic95_sup"]).abs().to_numpy()
            rel = np.maximum(dinf, dsup) / np.where(larg > 0, larg, np.nan)
            linhas.append({"objeto": f"IC95 {med}", "B": B, "B_referencia": ref, "n_celulas": len(a),
                           "max_abs_dif_limites": float(np.nanmax(np.maximum(dinf, dsup))),
                           "max_dif_relativa_a_largura": float(np.nanmax(rel)),
                           "mediana_dif_relativa_a_largura": float(np.nanmedian(rel))})
        for med in ("phi", "pct", "V"):
            a = cts[B][cts[B].medida == med].reset_index(drop=True)
            b = cts[ref][cts[ref].medida == med].reset_index(drop=True)
            larg = (b.dif_ic95_sup - b.dif_ic95_inf).to_numpy()
            d = np.maximum((a.dif_ic95_inf - b.dif_ic95_inf).abs(), (a.dif_ic95_sup - b.dif_ic95_sup).abs()).to_numpy()
            zero_a = (a.dif_ic95_inf <= 0) & (a.dif_ic95_sup >= 0)
            zero_b = (b.dif_ic95_inf <= 0) & (b.dif_ic95_sup >= 0)
            linhas.append({"objeto": f"contrastes {med}", "B": B, "B_referencia": ref, "n_celulas": len(a),
                           "max_abs_dif_limites": float(d.max()),
                           "max_dif_relativa_a_largura": float(np.nanmax(d / np.where(larg > 0, larg, np.nan))),
                           "mediana_dif_relativa_a_largura": float(np.nanmedian(d / np.where(larg > 0, larg, np.nan))),
                           "contrastes_que_mudam_inclusao_do_zero": int((zero_a != zero_b).sum())})
    est = pd.DataFrame(linhas)
    est.to_csv(saida / "ESTABILIDADE_B.csv", sep=";", index=False)
    todos = []
    for B in Bs:
        todos.append(ics[B])
    pd.concat(todos).to_csv(saida / "IC95_POR_B.csv", sep=";", index=False)
    todos = []
    for B in Bs:
        c = cts[B].copy()
        c["B_execucao"] = B
        todos.append(c)
    pd.concat(todos).to_csv(saida / "CONTRASTES_POR_B.csv", sep=";", index=False)
    return est


def principal():
    ap = argparse.ArgumentParser()
    ap.add_argument("--validacao", default=str(P.RESULTADOS / f"B{P.B_VALIDACAO}_semente{P.SEMENTE}"))
    ap.add_argument("--final", default=str(P.RESULTADOS / f"B10000_semente{P.SEMENTE}"))
    ap.add_argument("--saida", default=str(P.RESULTADOS / "comparacao_antigo_B200"))
    ap.add_argument("--saida-estabilidade", default=str(P.RESULTADOS / "estabilidade_B"))
    args = ap.parse_args()
    saida = Path(args.saida)
    saida.mkdir(parents=True, exist_ok=True)
    rep200, pontos = ler_execucao(args.validacao)
    t, a = comparar_antigo(rep200, pontos, saida)
    print("IC de phi (B=200): células em que a inclusão do zero muda (antigo -> ref. completa):",
          int(t.muda_inclusao_zero_refcompleta.sum()), "de", len(t))
    print("Contrastes: mudam a inclusão do zero:", int(a.muda_inclusao_zero_refcompleta.sum()), "de", len(a))
    if Path(args.final).exists():
        repF, pontosF = ler_execucao(args.final)
        k = ["referencia", "periodo", "sexo", "rep", "grupo"]
        x = rep200.merge(repF[repF.rep < rep200.rep.max() + 1], on=k, suffixes=("_iso", "_final"))
        conf = pd.DataFrame([{"linhas_B200": len(rep200), "linhas_pareadas": len(x),
                              "max_abs_dif_phi": float((x.phi_iso - x.phi_final).abs().max()),
                              "max_abs_dif_V": float((x.V_iso - x.V_final).abs().max()),
                              "pontos_identicos": bool(pontos[pontos.referencia.isin(pontosF.referencia.unique())]
                                                       .reset_index(drop=True)[["phi", "V"]]
                                                       .equals(pontosF[["phi", "V"]]))}])
        se = Path(args.saida_estabilidade)
        se.mkdir(parents=True, exist_ok=True)
        conf.to_csv(se / "CONFERENCIA_PREFIXO.csv", sep=";", index=False)
        print(conf.to_string(index=False))
        print(estabilidade(repF, pontosF, se).to_string(index=False))


if __name__ == "__main__":
    principal()
