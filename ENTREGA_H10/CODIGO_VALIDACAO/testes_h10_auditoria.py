"""
Testes de auditoria da decomposicao H10. Executar (sem gravar .pyc):

    cd C:\\EXPVIDA\\ENTREGA_H10\\CODIGO_VALIDACAO
    C:\\Python314\\python.exe -B -m unittest -v testes_h10_auditoria

Comparam o modulo original (C:\\EXPVIDA\\h10_shapley.py, so leitura) com a reimplementacao independente
(h10_independente.py) e verificam as propriedades do valor de Shapley.
"""
import os
import sys
import unittest

import numpy as np
import pandas as pd

sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, r"C:\EXPVIDA")

import h10_independente as ind            # noqa: E402
import h10_shapley as orig                # noqa: E402

RNG = np.random.default_rng(20261205)


def tensor_sintetico(n=30, k=5, escala=1.0, semente=1):
    r = np.random.default_rng(semente)
    py = r.uniform(5e4, 3e5, size=(n, 18))
    base = np.array([0.012, 0.0006, 0.0003, 0.0003, 0.0006, 0.0010, 0.0013, 0.0017, 0.0023, 0.0033,
                     0.0050, 0.0080, 0.0120, 0.0190, 0.0300, 0.0480, 0.0700, 0.1500])
    pesos = r.dirichlet(np.ones(k))
    d = np.zeros((n, 18, k))
    for j in range(k):
        mult = r.lognormal(0, 0.25, size=(n, 1))
        d[:, :, j] = np.round(py * base[None, :] * pesos[j] * mult * escala)
    return d, py


class TestTabuaDeVida(unittest.TestCase):
    def test_vetorizada_igual_escalar(self):
        for sexo in (1, 2):
            m = RNG.uniform(0.0001, 0.2, size=(40, 17)) * np.linspace(1, 3, 17)
            vet = ind.e0_80(m, sexo)
            esc = np.array([ind.e0_80_escalar(l, sexo) for l in m])
            np.testing.assert_allclose(vet, esc, rtol=1e-13)
            np.testing.assert_allclose(ind.e1_80(m[:, 1:]), [ind.e1_80_escalar(l[1:]) for l in m], rtol=1e-13)

    def test_original_igual_independente(self):
        for sexo in (1, 2):
            m = RNG.uniform(0.0001, 0.15, size=(60, 17)) * np.linspace(1, 4, 17)
            np.testing.assert_allclose(orig._life_e0_80(m, sexo), ind.e0_80(m, sexo), rtol=1e-12)
            np.testing.assert_allclose(orig._life_e1_80(m[:, 1:]), ind.e1_80(m[:, 1:]), rtol=1e-12)

    def test_ramo_de_mortalidade_infantil_alta(self):
        """m0 >= 0,107 muda as constantes a0/a1: original e independente devem concordar nos dois lados do limiar."""
        for sexo in (1, 2):
            m = np.full((3, 17), 0.01)
            m[:, 0] = [0.106999, 0.107, 0.30]
            np.testing.assert_allclose(orig._life_e0_80(m, sexo), ind.e0_80(m, sexo), rtol=1e-13)

    def test_sem_mortalidade(self):
        np.testing.assert_allclose(ind.e0_80(np.zeros((2, 17)), 1), [80.0, 80.0])
        np.testing.assert_allclose(ind.e1_80(np.zeros((2, 16))), [79.0, 79.0])

    def test_monotonia_taxas_maiores_reduzem_e(self):
        m = np.tile(np.linspace(0.001, 0.1, 17), (4, 1)) * np.array([[1], [1.5], [2], [3]])
        e = ind.e0_80(m, 2)
        self.assertTrue(np.all(np.diff(e) < 0))

    def test_e_dentro_dos_limites(self):
        m = RNG.uniform(0, 5, size=(50, 17))     # taxas absurdas
        e = ind.e0_80(m, 1)
        self.assertTrue(np.all((e > 0) & (e <= 80)))


class TestShapleyAbstrato(unittest.TestCase):
    """Propriedades do valor de Shapley sobre funcoes de valor arbitrarias."""

    def valores(self, k, semente=0):
        return np.random.default_rng(semente).normal(size=1 << k)

    def test_subconjuntos_igual_permutacoes(self):
        for k in (2, 3, 5, 6):
            v = self.valores(k, k)
            np.testing.assert_allclose(ind.shapley_de_valores(v, k), ind.shapley_permutacoes(v, k), atol=1e-12)

    def test_eficiencia(self):
        k = 7
        v = self.valores(k, 11)
        self.assertAlmostEqual(ind.shapley_de_valores(v, k).sum(), v[0] - v[-1], places=12)

    def test_linearidade(self):
        k = 5
        v1, v2 = self.valores(k, 1), self.valores(k, 2)
        a, b = 2.5, -0.7
        np.testing.assert_allclose(ind.shapley_de_valores(a * v1 + b * v2, k),
                                   a * ind.shapley_de_valores(v1, k) + b * ind.shapley_de_valores(v2, k), atol=1e-12)

    def test_simetria(self):
        k = 4
        base = self.valores(k, 3)
        v = np.empty(1 << k)
        for m in range(1 << k):          # V depende de m apenas pelo numero de bits em {0,1} e pelos bits 2,3
            b0, b1 = m & 1, (m >> 1) & 1
            v[m] = (b0 + b1) ** 2 + base[m & 0b1100]
        phi = ind.shapley_de_valores(v, k)
        self.assertAlmostEqual(phi[0], phi[1], places=12)

    def test_jogador_nulo(self):
        k = 4
        v = np.empty(1 << k)
        rng = np.random.default_rng(5)
        tab = rng.normal(size=1 << (k - 1))
        for m in range(1 << k):
            v[m] = tab[(m & 0b0111)]     # bit 3 nao influencia V
        self.assertAlmostEqual(ind.shapley_de_valores(v, k)[3], 0.0, places=12)

    def test_pesos_somam_um(self):
        for k in (1, 2, 5, 12):
            w = ind.pesos_shapley(k)
            from math import comb
            self.assertAlmostEqual(sum(w[s] * comb(k - 1, s) for s in range(k)), 1.0, places=12)

    def test_monte_carlo_converge_para_exato_k12(self):
        k = 12
        v = self.valores(k, 99)
        ex = ind.shapley_de_valores(v, k)
        mc = ind.shapley_monte_carlo(v, k, 100000)    # a 1a execucao com 20000 permutacoes deu erro de 5,7% (> 5%)
        self.assertLess(np.max(np.abs(mc - ex)) / np.max(np.abs(ex)), 0.05)


class TestShapleyVarianciaTerritorial(unittest.TestCase):
    def setUp(self):
        self.d, self.py = tensor_sintetico()
        self.nomes = ["a", "b", "c", "d", "e"]

    def test_original_igual_independente(self):
        for sexo in (1, 2):
            for ini in (0, 1):
                o = orig.shapley_variance(self.d, self.py, sexo, self.nomes, idade_inicial=ini)
                i = ind.decompor(self.d, self.py, sexo, ini)
                np.testing.assert_allclose(o["contributions"], i["phi"], rtol=1e-9, atol=1e-13)
                self.assertAlmostEqual(o["variance_observed"], i["V0"], places=11)

    def test_fechamento_exato(self):
        for ini in (0, 1):
            o = orig.shapley_variance(self.d, self.py, 1, self.nomes, idade_inicial=ini)
            self.assertLess(abs(o["closure_error"]), 1e-12)
            self.assertAlmostEqual(o["variance_all_causes_equalized"], 0.0, places=20)

    def test_equalizar_tudo_zera_variancia(self):
        i = ind.decompor(self.d, self.py, 2, 1)
        self.assertLess(i["Vtodas"], 1e-24)

    def test_invariancia_ordem_dos_territorios(self):
        perm = np.random.default_rng(3).permutation(self.d.shape[0])
        a = orig.shapley_variance(self.d, self.py, 1, self.nomes, idade_inicial=1)["contributions"]
        b = orig.shapley_variance(self.d[perm], self.py[perm], 1, self.nomes, idade_inicial=1)["contributions"]
        np.testing.assert_allclose(a, b, rtol=1e-10, atol=1e-14)

    def test_invariancia_ordem_dos_grupos(self):
        perm = np.random.default_rng(4).permutation(5)
        a = orig.shapley_variance(self.d, self.py, 1, self.nomes)["contributions"]
        b = orig.shapley_variance(self.d[:, :, perm], self.py, 1, [self.nomes[j] for j in perm])["contributions"]
        np.testing.assert_allclose(a[perm], b, rtol=1e-10, atol=1e-14)

    def test_invariancia_escala_de_exposicao(self):
        """Multiplicar obitos e pessoas-ano pela mesma constante nao altera taxas nem Shapley."""
        a = orig.shapley_variance(self.d, self.py, 1, self.nomes)["contributions"]
        b = orig.shapley_variance(self.d * 7.0, self.py * 7.0, 1, self.nomes)["contributions"]
        np.testing.assert_allclose(a, b, rtol=1e-10, atol=1e-14)

    def test_simetria_de_grupos_identicos(self):
        d = self.d.copy()
        d[:, :, 1] = d[:, :, 0]
        phi = orig.shapley_variance(d, self.py, 2, self.nomes)["contributions"]
        self.assertAlmostEqual(phi[0], phi[1], places=12)

    def test_grupo_sem_heterogeneidade_tem_phi_zero(self):
        d = self.d.copy()
        d[:, :, 4] = d[:, :, 4].mean(axis=0, keepdims=True) * np.ones((d.shape[0], 1)) * 0 + self.py * 0.0002
        # taxa do grupo 4 = 0,0002 em todas as idades e territorios (exatamente igual a taxa nacional)
        phi = orig.shapley_variance(d, self.py, 1, self.nomes)["contributions"]
        self.assertAlmostEqual(phi[4], 0.0, places=12)

    def test_um_grupo_apenas(self):
        d = self.d.sum(axis=2, keepdims=True)
        r = orig.shapley_variance(d, self.py, 1, ["tudo"])
        self.assertAlmostEqual(r["contributions"][0], r["variance_observed"], places=12)

    def test_sem_obitos_variancia_zero(self):
        r = orig.shapley_variance(np.zeros_like(self.d), self.py, 1, self.nomes)
        self.assertEqual(r["variance_observed"], 0.0)
        np.testing.assert_array_equal(r["contributions"], np.zeros(5))

    def test_pessoas_ano_zero_rejeitado(self):
        py = self.py.copy()
        py[0, 3] = 0
        with self.assertRaises(ValueError):
            orig.shapley_variance(self.d, py, 1)

    def test_obitos_negativos_rejeitados(self):
        d = self.d.copy()
        d[0, 0, 0] = -1
        with self.assertRaises(ValueError):
            orig.shapley_variance(d, self.py, 1)

    def test_nan_nao_e_detectado_pelo_original(self):
        """ACHADO DE AUDITORIA: NaN em obitos passa pelas validacoes e produz resultado NaN sem erro.
        O teste DOCUMENTA o comportamento atual (nao o aprova): a validacao `np.any(d < 0)` nao pega NaN."""
        d = self.d.copy()
        d[0, 0, 0] = np.nan
        r = orig.shapley_variance(d, self.py, 1)
        self.assertTrue(np.isnan(r["variance_observed"]))

    def test_sensibilidade_arredondamento_de_obitos(self):
        """Perturbar obitos em +-1 em celulas aleatorias muda os percentuais por menos de 0,5 p.p."""
        d, py = tensor_sintetico(n=60, k=5, escala=20.0, semente=7)
        base = ind.decompor(d, py, 1, 1)
        rng = np.random.default_rng(8)
        d2 = np.clip(d + rng.integers(-1, 2, size=d.shape), 0, None)
        pert = ind.decompor(d2, py, 1, 1)
        p0, p1 = 100 * base["phi"] / base["reducao"], 100 * pert["phi"] / pert["reducao"]
        self.assertLess(np.max(np.abs(p0 - p1)), 0.5)


class TestReproducaoDosResultadosV2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base, cls.codigos = ind.carregar_base()
        cls.causas = ind.carregar_causas("v2")
        cls.h10 = pd.read_csv(r"C:\EXPVIDA\H10_RESULTADOS_V2.csv", sep=";")
        cls.diag = pd.read_csv(r"C:\EXPVIDA\H10_DIAGNOSTICOS_V2.csv", sep=";")

    def test_tensor_igual_ao_do_modulo_original(self):
        for per in ind.PERIODOS:
            for sx in (1, 2):
                d_o, py_o, grupos, _ = orig.load_period_sex(r"C:\EXPVIDA", per, sx, agrupamento="violencia_detalhada",
                                                            versao_causas="v2")
                self.assertEqual(list(grupos), ind.GRUPOS_12)
                d_i, py_i = ind.tensor_causas(self.causas, self.base, self.codigos, per, sx)
                np.testing.assert_array_equal(d_o, d_i)
                np.testing.assert_array_equal(py_o, py_i)

    def test_fechamento_dos_dados(self):
        """Soma das causas = obitos gerais em todas as celulas, exceto 2000-2004 (37 obitos, microrregiao 43016)."""
        for per in ind.PERIODOS:
            for sx in (1, 2):
                d_i, _ = ind.tensor_causas(self.causas, self.base, self.codigos, per, sx)
                dif = d_i.sum(axis=2) - self.base[(per, sx)][0]
                if per == "2000-2004":
                    linhas = np.nonzero(np.abs(dif).sum(axis=1))[0]
                    self.assertEqual([self.codigos[i] for i in linhas], ["43016"])
                    self.assertEqual(dif.sum(), {1: 22.0, 2: 15.0}[sx])
                else:
                    self.assertEqual(np.count_nonzero(dif), 0, (per, sx))

    def test_eficiencia_nos_arquivos_originais(self):
        res = self.h10
        for (per, sx, fr), g in res.groupby(["periodo", "sexo", "fracao_indeterminada"]):
            fecha = g.contribuicao.sum() - (g.variancia_observada.iloc[0] - g.variancia_todas_equalizadas.iloc[0])
            self.assertLess(abs(fecha), 1e-9, (per, sx, fr))
            self.assertAlmostEqual(g.percentual_da_reducao.sum(), 100.0, places=8)

    def test_reproducao_independente_dos_36_conjuntos(self):
        maxdif = 0.0
        for per in ind.PERIODOS:
            for sx in (1, 2):
                for fr in (0.0, 0.5, 1.0):
                    d_i, py = ind.tensor_causas(self.causas, self.base, self.codigos, per, sx, fracao_indet=fr)
                    r = ind.decompor(d_i, py, sx, 1)
                    g = self.h10[(self.h10.periodo == per) & (self.h10.sexo == sx) & (self.h10.fracao_indeterminada == fr)]
                    g = g.set_index("grupo").loc[ind.GRUPOS_12]
                    dif = np.max(np.abs(g.contribuicao.to_numpy() - r["phi"]))
                    maxdif = max(maxdif, dif)
                    self.assertLess(dif, 1e-9, (per, sx, fr))
                    self.assertLess(abs(r["erro_fechamento"]), 1e-12)
                    self.assertAlmostEqual(g.variancia_observada.iloc[0], r["V0"], places=10)
        print("\n  maior diferenca absoluta de contribuicao entre original e independente (36 conjuntos): %.3e" % maxdif)


if __name__ == "__main__":
    unittest.main(verbosity=2)
