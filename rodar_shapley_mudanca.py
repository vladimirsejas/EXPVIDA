from __future__ import annotations

import argparse
from pathlib import Path
import numpy as np
import pandas as pd

import divergencia_modelo as dm
from h10_shapley import CAUSE_GROUP_VIOLENCIA_DETALHADA, agrupar_categorias_causa
from h10_shapley_mudanca import shapley_mudanca_variancia, tabela_contribuicoes

EXPVIDA = Path(r"C:\EXPVIDA")
MOSAICO = Path(r"C:\mosaico-sus")
INICIO, FIM = "2000-2004", "2022-2024"
GRUPOS_12 = tuple(dict.fromkeys(CAUSE_GROUP_VIOLENCIA_DETALHADA.values()))


def cod(x):
    return str(x).strip().split(".")[0].zfill(5)


def carregar_causas(versao_causas="v2"):
    c1 = pd.read_csv(
        EXPVIDA / f"CAUSAS_OBITOS_2015_2019_{versao_causas.upper()}.csv",
        sep=";",
        dtype={"microrregiao": str},
        low_memory=False,
    )
    c2 = pd.read_csv(
        EXPVIDA / f"CAUSAS_OBITOS_OUTROS_PERIODOS_{versao_causas.upper()}.csv",
        sep=";",
        dtype={"microrregiao": str},
        low_memory=False,
    )
    if "periodo" not in c1.columns:
        c1["periodo"] = "2015-2019"
    df = pd.concat([c1, c2], ignore_index=True)
    df["microrregiao"] = df["microrregiao"].map(cod)
    df["sexo"] = df["sexo"].astype(int)
    df["idade_inicio"] = df["idade_inicio"].astype(int)
    df["obitos"] = pd.to_numeric(df["obitos"], errors="coerce").fillna(0.0)
    return df


def montar_tensor(causas_df, periodo, sexo, codigos, idx_terr):
    parte = causas_df[(causas_df["periodo"] == periodo) & (causas_df["sexo"] == sexo)].copy()
    agrupado = agrupar_categorias_causa(parte, agrupamento="violencia_detalhada")
    tensor = np.zeros((len(codigos), 18, len(GRUPOS_12)), dtype=float)
    idx_grupo = {g: k for k, g in enumerate(GRUPOS_12)}
    idx_idade = {idade: j for j, idade in enumerate(dm.IDADES)}
    for row in agrupado.itertuples(index=False):
        i = idx_terr.get(cod(row.microrregiao))
        j = idx_idade.get(int(row.idade_inicio))
        k = idx_grupo.get(row.grupo_h10)
        if i is not None and j is not None and k is not None:
            tensor[i, j, k] += float(row.obitos)
    return tensor


def main(versao_causas="v2"):
    _, PY, codigos_raw = dm.carregar()
    codigos = [cod(c) for c in codigos_raw]
    idx_terr = {c: i for i, c in enumerate(codigos)}

    imp = pd.read_csv(MOSAICO / "implausiveis_85_90.csv", sep=";", dtype={"codigo": str})
    excluidos = set(imp["codigo"].map(cod))
    mascara_sem_impl = np.array([c not in excluidos for c in codigos], dtype=bool)

    causas = carregar_causas(versao_causas)
    linhas = []

    for sexo, nome_sexo in ((1, "homens"), (2, "mulheres")):
        d0 = montar_tensor(causas, INICIO, sexo, codigos, idx_terr)
        d1 = montar_tensor(causas, FIM, sexo, codigos, idx_terr)
        py0 = np.asarray(PY[(INICIO, sexo)], dtype=float)
        py1 = np.asarray(PY[(FIM, sexo)], dtype=float)

        for amostra, mask in (("todos", None), ("sem_implausiveis", mascara_sem_impl)):
            resultado = shapley_mudanca_variancia(
                d0,
                py0,
                d1,
                py1,
                group_names=list(GRUPOS_12),
                territorios=mask,
            )
            if isinstance(resultado, dict):
                res = tabela_contribuicoes(resultado)
                res["n_territorios"] = resultado["n_territorios"]
                res["variance_start"] = resultado["variance_start"]
                res["variance_end"] = resultado["variance_end"]
                res["variance_change"] = resultado["variance_change"]
                res["closure_error"] = resultado["closure_error"]
                if abs(resultado["closure_error"]) > 1e-10:
                    raise AssertionError(
                        f"Falha de fechamento: {nome_sexo} / {amostra}: "
                        f"{resultado['closure_error']}"
                    )
            else:
                res = resultado

            res["sexo"] = nome_sexo
            res["amostra"] = amostra
            linhas.append(res)

            col_c = next(c for c in ("contribuicao", "shapley", "phi", "valor") if c in res.columns)
            col_g = next(c for c in ("grupo", "causa", "grupo_causa", "nome") if c in res.columns)
            soma = float(res[col_c].sum())
            print(f"\n{nome_sexo.upper()} | {amostra} | colunas={list(res.columns)} | soma={soma:+.4f}")
            for _, r in res.sort_values(col_c).iterrows():
                print(f"  {str(r[col_g]):<28} {float(r[col_c]):+.4f}")

    saida = EXPVIDA / f"shapley_mudanca_resultados_{versao_causas.upper()}.csv"
    pd.concat(linhas, ignore_index=True).to_csv(
        saida,
        sep=";",
        decimal=".",
        index=False,
        encoding="utf-8-sig",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--versao-causas", choices=("v2", "v3"), default="v2")
    main(parser.parse_args().versao_causas)
```[cite: 1]