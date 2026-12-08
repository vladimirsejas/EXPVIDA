"""Testes do bootstrap pareado por UF do H10 (bootstrap_h10.py). Dados sinteticos; rodam em segundos.

    python -m unittest test_bootstrap_h10 -v
"""
import unittest

import numpy as np
import pandas as pd

import bootstrap_h10 as bh
from h10_shapley import shapley_variance

# 3 UFs: 11 (2 micros), 12 (3 micros), 13 (1 micro)
CODIGOS = ["11001", "11002", "12001", "12002", "12003", "13001"]


def dados_sinteticos(semente=1, k=3, compensacao=False):
    rng = np.random.default_rng(semente)
    n = len(CODIGOS)
    py = rng.uniform(5e4, 2e5, size=(n, 18))
    base = np.linspace(0.002, 0.06, 18)
    risco = rng.uniform(0.5, 1.6, size=(n, 1, k))
    taxa = base[None, :, None] * risco / k
    if compensacao:
        # grupo 0 alto onde grupo 1 e baixo (artefato de registro): gera phi negativo
        taxa[:, :, 1] = base[None, :] * (2.2 - risco[:, :, 0]) / k
    d = np.round(py[:, :, None] * taxa)
    return d, py, [f"g{j}" for j in range(k)]


class TestReamostragem(unittest.TestCase):
    def test_blocos_por_uf(self):
        lista, pos = bh.blocos_por_uf(CODIGOS)
        self.assertEqual(lista, ["11", "12", "13"])
        np.testing.assert_array_equal(pos["12"], [2, 3, 4])

    def test_multiplicidade_preservada(self):
        lista, sorteios, idxs = bh.sortear_indices(CODIGOS, 50, semente=7)
        _, pos = bh.blocos_por_uf(CODIGOS)
        for s, idx in zip(sorteios, idxs):
            esperado = np.concatenate([pos[lista[j]] for j in s])
            np.testing.assert_array_equal(idx, esperado)
            self.assertEqual(len(idx), sum(len(pos[lista[j]]) for j in s))
        # alguma replica sorteia a mesma UF duas vezes e repete suas linhas
        rep = [i for i, s in enumerate(sorteios) if len(set(s)) < len(s)]
        self.assertTrue(rep)
        idx = idxs[rep[0]]
        self.assertLess(len(set(idx.tolist())), len(idx))

    def test_reprodutivel_e_mesmos_sorteios_do_bootstrap_existente(self):
        a = bh.sortear_indices(CODIGOS, 20, semente=bh.SEMENTE)[1]
        b = bh.sortear_indices(CODIGOS, 20, semente=bh.SEMENTE)[1]
        np.testing.assert_array_equal(a, b)
        rng = np.random.default_rng(bh.SEMENTE)                      # regra de analises_auditoria.a7
        ref = np.array([rng.integers(0, 3, size=3) for _ in range(20)])
        np.testing.assert_array_equal(a, ref)
        self.assertFalse(np.array_equal(a, bh.sortear_indices(CODIGOS, 20, semente=1)[1]))

    def test_taxa_nacional_conta_a_multiplicidade(self):
        d, py, g = dados_sinteticos()
        idx = np.array([0, 1, 0, 1, 5])                              # UF 11 duas vezes, UF 13 uma
        r_bh = bh.decompor(d, py, 1, g, idx)
        r_manual = shapley_variance(np.concatenate([d[[0, 1]], d[[0, 1]], d[[5]]]),
                                    np.concatenate([py[[0, 1]], py[[0, 1]], py[[5]]]), 1, g, idade_inicial=1)
        np.testing.assert_allclose(r_bh[0], r_manual["contributions"], atol=1e-14)
        r_sem = bh.decompor(d, py, 1, g, np.array([0, 1, 5]))     # sem repeticao muda o resultado
        self.assertGreater(np.abs(r_sem[0] - r_bh[0]).max(), 1e-8)


class TestDecomposicao(unittest.TestCase):
    def test_idade_inicial_1_e_identidade(self):
        d, py, g = dados_sinteticos()
        phi, V, red, err = bh.decompor(d, py, 2, g, np.arange(len(CODIGOS)))
        ref = shapley_variance(d, py, 2, g, idade_inicial=1)
        np.testing.assert_allclose(phi, ref["contributions"], atol=1e-14)
        self.assertAlmostEqual(V, ref["variance_observed"], places=14)
        ref0 = shapley_variance(d, py, 2, g, idade_inicial=0)
        self.assertGreater(abs(V - ref0["variance_observed"]), 1e-10)   # nao e e0-80

    def test_fechamento_em_cada_replica(self):
        d, py, g = dados_sinteticos()
        _, _, idxs = bh.sortear_indices(CODIGOS, 30, semente=3)
        for idx in idxs:
            phi, V, red, err = bh.decompor(d, py, 1, g, idx)
            self.assertLess(abs(err), 1e-10)
            self.assertAlmostEqual(phi.sum(), red, places=10)

    def test_contribuicoes_negativas_preservadas(self):
        d, py, g = dados_sinteticos(compensacao=True)
        phi = bh.decompor(d, py, 1, g)[0]
        self.assertTrue((phi < 0).any(), "o caso sintetico deveria ter uma contribuicao negativa")
        _, _, idxs = bh.sortear_indices(CODIGOS, 20, semente=5)
        negativos = [bh.decompor(d, py, 1, g, idx)[0].min() for idx in idxs]
        self.assertTrue(any(x < 0 for x in negativos))


class TestResumo(unittest.TestCase):
    def _replicas(self):
        rows = []
        rng = np.random.default_rng(0)
        comum = rng.normal(0, 1, 200)                                 # componente comum da replica (pareamento)
        for b in range(200):
            rows.append(("P1", "homens", b, "g0", 1.0 + comum[b]))
            rows.append(("P2", "homens", b, "g0", 0.8 + comum[b] + rng.normal(0, 0.01)))
        return pd.DataFrame(rows, columns=["periodo", "sexo", "rep", "grupo", "phi_anos2"])

    def test_ic_do_contraste_e_percentil_das_diferencas_pareadas(self):
        rep = self._replicas()
        pontos = pd.DataFrame([("P1", "homens", "g0", 1.0), ("P2", "homens", "g0", 0.8)],
                              columns=["periodo", "sexo", "grupo", "phi_ponto"])
        ct = bh.contrastes_pareados(rep, pontos, pares=(("P1", "P2"),)).iloc[0]
        dif = rep[rep.periodo == "P2"].phi_anos2.to_numpy() - rep[rep.periodo == "P1"].phi_anos2.to_numpy()
        self.assertAlmostEqual(ct.dif_ic95_inf, np.quantile(dif, 0.025), places=12)
        self.assertAlmostEqual(ct.dif_ic95_sup, np.quantile(dif, 0.975), places=12)
        self.assertAlmostEqual(ct.dif_B_menos_A, -0.2, places=12)
        self.assertLess(ct.dif_ic95_sup, 0)                           # pareado: IC estreito e negativo
        # sem pareamento (diferenca de percentis) o intervalo seria muito mais largo e cruzaria zero
        q1 = rep[rep.periodo == "P1"].phi_anos2.quantile([0.025, 0.975]).to_numpy()
        q2 = rep[rep.periodo == "P2"].phi_anos2.quantile([0.025, 0.975]).to_numpy()
        self.assertGreater(q2[1] - q1[0], 0)
        self.assertEqual(ct.B, 200)

    def test_ic_phi(self):
        rep = self._replicas()
        pontos = pd.DataFrame([("P1", "homens", "g0", 1.0, 50.0, 2.0)],
                              columns=["periodo", "sexo", "grupo", "phi_ponto", "pct_ponto", "V_ponto"])
        ic = bh.ic95_phi(rep, pontos).iloc[0]
        v = rep[rep.periodo == "P1"].phi_anos2
        self.assertAlmostEqual(ic.phi_ic95_inf, v.quantile(0.025), places=12)
        self.assertAlmostEqual(ic.phi_ic95_sup, v.quantile(0.975), places=12)


if __name__ == "__main__":
    unittest.main()
