"""Testes de h10_shapley_mudanca.py com dados sintéticos de resposta conhecida."""
import unittest

import numpy as np

from h10_shapley import _life_e1_80
from h10_shapley_mudanca import shapley_mudanca_variancia, tabela_contribuicoes

TAXA_BASE = np.array([0.01, 0.0005, 0.0003, 0.0004, 0.0008, 0.001, 0.0012, 0.0015, 0.002,
                      0.003, 0.005, 0.008, 0.012, 0.019, 0.03, 0.045, 0.07, 0.15])


def cenario(n=30, k=4, seed=0):
    """Óbitos [n, 18, k] e pessoas-ano [n, 18] sintéticos e positivos."""
    rng = np.random.default_rng(seed)
    py = rng.uniform(5e4, 2e5, size=(n, 18))
    fator = rng.uniform(0.7, 1.4, size=(n, 1, 1))
    partes = rng.dirichlet(np.ones(k), size=(n, 18))
    taxas = TAXA_BASE[None, :, None] * fator * partes
    return taxas * py[:, :, None], py


def variancia_e1_80(deaths, py):
    taxas = (deaths / py[:, :, None]).sum(axis=2)
    return float(np.var(_life_e1_80(taxas[:, 1:17]), ddof=0))


class TestMudancaVariancia(unittest.TestCase):
    def test_sem_mudanca_contribuicoes_zero(self):
        d, py = cenario()
        r = shapley_mudanca_variancia(d, py, d.copy(), py.copy())
        self.assertAlmostEqual(r["variance_change"], 0.0, places=12)
        np.testing.assert_allclose(r["contributions"], 0.0, atol=1e-12)

    def test_so_uma_causa_muda_recebe_toda_a_mudanca(self):
        d0, py = cenario()
        d1 = d0.copy()
        d1[:, :, 2] *= 1.0 + np.linspace(0.0, 1.5, d0.shape[0])[:, None]
        r = shapley_mudanca_variancia(d0, py, d1, py.copy())
        self.assertNotAlmostEqual(r["variance_change"], 0.0, places=9)
        for j in (0, 1, 3):
            self.assertAlmostEqual(r["contributions"][j], 0.0, places=12)
        self.assertAlmostEqual(r["contributions"][2], r["variance_change"], places=12)

    def test_soma_fecha_com_a_mudanca_total(self):
        d0, py0 = cenario(seed=1)
        d1, py1 = cenario(seed=2)
        r = shapley_mudanca_variancia(d0, py0, d1, py1)
        self.assertAlmostEqual(r["contributions"].sum(), r["variance_change"], places=12)
        self.assertLess(abs(r["closure_error"]), 1e-12)

    def test_extremos_reproduzem_cada_periodo(self):
        d0, py0 = cenario(seed=3)
        d1, py1 = cenario(seed=4)
        r = shapley_mudanca_variancia(d0, py0, d1, py1)
        self.assertAlmostEqual(r["variance_start"], variancia_e1_80(d0, py0), places=12)
        self.assertAlmostEqual(r["variance_end"], variancia_e1_80(d1, py1), places=12)
        self.assertEqual(r["scenario_variances"][0], r["variance_start"])
        self.assertEqual(r["scenario_variances"][-1], r["variance_end"])

    def test_causas_identicas_tem_contribuicoes_iguais(self):
        d0, py = cenario(k=3, seed=5)
        d1 = d0.copy()
        d1[:, :, 0] *= 1.3
        d1[:, :, 1] = d0[:, :, 1] * 1.3
        d0 = d0.copy()
        d0[:, :, 1] = d0[:, :, 0]
        d1[:, :, 1] = d1[:, :, 0]
        r = shapley_mudanca_variancia(d0, py, d1, py.copy())
        self.assertAlmostEqual(r["contributions"][0], r["contributions"][1], places=12)

    def test_mascara_de_territorios_equivale_ao_subconjunto(self):
        d0, py0 = cenario(n=20, seed=6)
        d1, py1 = cenario(n=20, seed=7)
        keep = np.ones(20, dtype=bool)
        keep[[3, 11]] = False
        a = shapley_mudanca_variancia(d0, py0, d1, py1, territorios=keep)
        b = shapley_mudanca_variancia(d0[keep], py0[keep], d1[keep], py1[keep])
        np.testing.assert_allclose(a["contributions"], b["contributions"], atol=1e-14)
        self.assertEqual(a["n_territorios"], 18)

    def test_tabela_parcelas_somam_um(self):
        d0, py0 = cenario(seed=8)
        d1, py1 = cenario(seed=9)
        t = tabela_contribuicoes(shapley_mudanca_variancia(d0, py0, d1, py1, group_names=list("abcd")))
        self.assertEqual(list(t["causa"]), list("abcd"))
        self.assertAlmostEqual(t["parcela_da_mudanca"].sum(), 1.0, places=10)

    def test_validacoes(self):
        d, py = cenario(k=3)
        with self.assertRaises(ValueError):
            shapley_mudanca_variancia(d[:, :17], py[:, :17], d[:, :17], py[:, :17])
        with self.assertRaises(ValueError):
            shapley_mudanca_variancia(d, py, d[:5], py[:5])
        ruim = py.copy()
        ruim[0, 5] = 0.0
        with self.assertRaises(ValueError):
            shapley_mudanca_variancia(d, ruim, d, py)
        with self.assertRaises(ValueError):
            shapley_mudanca_variancia(d, py, d, py, max_groups=2)
        with self.assertRaises(ValueError):
            shapley_mudanca_variancia(d, py, d, py, group_names=["a"])
        with self.assertRaises(ValueError):
            shapley_mudanca_variancia(d, py, d, py, territorios=np.zeros(30, dtype=bool))


if __name__ == "__main__":
    unittest.main()
