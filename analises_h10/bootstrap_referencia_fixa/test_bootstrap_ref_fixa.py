"""Testes do bootstrap H10 com referência nacional fixa.

Na raiz do repositório (C:\\EXPVIDA):
    python -m unittest discover -s analises_h10\\bootstrap_referencia_fixa -p "test_*.py" -v

Os testes sintéticos rodam em segundos. Os testes com dados reais (classe TestDadosReais) leem os CSV do
EXPVIDA e são pulados se os arquivos não existirem.
"""
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

sys.dont_write_bytecode = True
_PASTA = Path(__file__).resolve().parent
sys.path.insert(0, str(_PASTA))
sys.path.insert(1, str(_PASTA.parent.parent))

import bootstrap_ref_fixa as bf  # noqa: E402
import h10_shapley as hs  # noqa: E402
import parametros as P  # noqa: E402

# 3 UFs: 11 (2 micros), 12 (3 micros), 13 (1 micro)
CODIGOS = ["11001", "11002", "12001", "12002", "12003", "13001"]


def sinteticos(semente=1, k=4, n=None):
    rng = np.random.default_rng(semente)
    n = n or len(CODIGOS)
    py = rng.uniform(5e4, 2e5, size=(n, 18))
    base = np.linspace(0.002, 0.06, 18)
    risco = rng.uniform(0.5, 1.6, size=(n, 1, k))
    d = np.round(py[:, :, None] * base[None, :, None] * risco / k)
    return d, py, [f"g{j}" for j in range(k)]


class TestTabuaEShapley(unittest.TestCase):
    def test_tabua_rapida_igual_a_original(self):
        m = np.random.default_rng(3).uniform(1e-5, 0.4, size=(2000, 16))
        m[0, 5] = 50.0                                             # força q truncado em 1
        np.testing.assert_allclose(bf._e1_80_rapido(m), hs._life_e1_80(m), rtol=0, atol=1e-12)

    def test_igual_a_implementacao_validada_com_referencia_da_amostra(self):
        d, py, g = sinteticos(k=5)
        ref = bf.referencia_nacional(d, py)
        r = hs.shapley_variance(d, py, 1, g, idade_inicial=1)
        vals = bf.valores_cenarios(d, py, ref, 1)
        np.testing.assert_allclose(vals, r["scenario_variances"], rtol=0, atol=1e-12)
        phi, V, Vc, err = bf.decompor(d, py, ref, 1)
        np.testing.assert_allclose(phi, r["contributions"], rtol=0, atol=1e-12)

    def test_fechamento_shapley_com_referencia_externa(self):
        d, py, g = sinteticos(k=6)
        ref = bf.referencia_nacional(d, py) * np.random.default_rng(9).uniform(0.7, 1.3, size=(18, 6))
        phi, V, Vc, err = bf.decompor(d, py, ref, 1)
        self.assertLess(abs(err), 1e-12)
        self.assertLess(abs(Vc), 1e-20)                            # todas equalizadas => territórios iguais
        self.assertAlmostEqual(phi.sum(), V, places=12)

    def test_jogador_nulo_e_simetria(self):
        d, py, g = sinteticos(k=3)
        ref = bf.referencia_nacional(d, py)
        d2 = d.copy()
        d2[:, :, 2] = np.round(py * ref[:, 2][None, :])           # causa 2 já igual à referência (quase nula)
        ref2 = ref.copy()
        ref2[:, 2] = d2[:, :, 2].sum(0) / py.sum(0)
        d3 = d2.copy()
        d3[:, :, 2] = py * ref2[:, 2][None, :]                     # exatamente igual: jogador nulo
        phi = bf.decompor(d3, py, ref2, 1)[0]
        self.assertLess(abs(phi[2]), 1e-12)
        # simetria: duas causas idênticas recebem a mesma contribuição
        d4 = d.copy()
        d4[:, :, 1] = d4[:, :, 0]
        ref4 = bf.referencia_nacional(d4, py)
        phi4 = bf.decompor(d4, py, ref4, 1)[0]
        self.assertAlmostEqual(phi4[0], phi4[1], places=12)

    def test_rejeita_nan_negativos_e_zeros(self):
        d, py, g = sinteticos()
        ref = bf.referencia_nacional(d, py)
        for dd, pp, rr in ((np.where(d == d.max(), np.nan, d), py, ref), (d, py, np.full_like(ref, np.nan)),
                           (-d, py, ref), (d, np.zeros_like(py), ref)):
            with self.assertRaises(ValueError):
                bf.valores_cenarios(dd, pp, rr, 1)


class TestReferenciaFixa(unittest.TestCase):
    def setUp(self):
        self.d, self.py, self.g = sinteticos(k=4)
        self.ref = bf.referencia_nacional(self.d, self.py)
        self.ref.setflags(write=False)
        self.lista, self.pos = bf.blocos_por_uf(CODIGOS)
        # réplica com UF 12 três vezes: a taxa da amostra muda, a fixa não
        self.idx = bf.indice_replica(np.array([1, 1, 1]), self.lista, self.pos)

    def test_replica_usa_a_referencia_completa_e_nao_a_da_amostra(self):
        bf._iniciar({("p", 1): {"deaths": self.d, "py": self.py, "grupos": self.g, "refs": {"completa": self.ref}}})
        antes = self.ref.copy()
        (per, sx, nome, b, phi, V, Vc, err), = bf._replica((0, self.idx))
        np.testing.assert_array_equal(self.ref, antes)            # inalterada depois da réplica
        esperado = bf.decompor(self.d[self.idx], self.py[self.idx], self.ref, 1)[0]
        np.testing.assert_allclose(phi, esperado, rtol=0, atol=1e-14)
        antigo = hs.shapley_variance(self.d[self.idx], self.py[self.idx], 1, self.g, idade_inicial=1)["contributions"]
        self.assertGreater(np.abs(phi - antigo).max(), 1e-6)      # o método antigo (taxa da amostra) difere
        ref_amostra = bf.referencia_nacional(self.d[self.idx], self.py[self.idx])
        self.assertGreater(np.abs(ref_amostra - self.ref).max(), 0)

    def test_referencia_congelada_nao_pode_ser_alterada(self):
        with self.assertRaises(ValueError):
            self.ref[0, 0] = 1.0

    def test_referencia_identica_em_todas_as_replicas(self):
        bf._iniciar({("p", 1): {"deaths": self.d, "py": self.py, "grupos": self.g, "refs": {"completa": self.ref}}})
        lista, sorteios = bf.sortear(CODIGOS, 30, semente=5)
        for b, s in enumerate(sorteios):
            idx = bf.indice_replica(s, lista, self.pos)
            phi = bf._replica((b, idx))[0][4]
            np.testing.assert_allclose(phi, bf.decompor(self.d[idx], self.py[idx], self.ref, 1)[0], atol=1e-14)
        self.assertEqual(bf._D[("p", 1)]["refs"]["completa"] is self.ref, True)


class TestNaoAtribuidos(unittest.TestCase):
    def causas(self, extra_codigo="11000"):
        linhas = [("2000-2004", c, 1, 15, "agressoes", 10) for c in CODIGOS]
        linhas += [("2000-2004", extra_codigo, 1, 15, "agressoes", 7), ("2000-2004", extra_codigo, 1, 20, "suicidio", 3),
                   ("2000-2004", extra_codigo, 2, 15, "agressoes", 100), ("2005-2009", extra_codigo, 1, 15, "agressoes", 50)]
        return pd.DataFrame(linhas, columns=["periodo", "microrregiao", "sexo", "idade_inicio", "causa", "obitos"])

    def test_obitos_sem_microrregiao_somam_so_na_referencia(self):
        grupos = list(hs.CAUSE_GROUPS_BY_NAME[P.AGRUPAMENTO])
        u, cods = bf.obitos_nao_atribuidos(self.causas(), CODIGOS, "2000-2004", 1, grupos)
        self.assertEqual(cods, ["11000"])
        self.assertEqual(u.sum(), 10)                              # só período e sexo pedidos
        self.assertEqual(u[4, grupos.index("agressoes_intervencao_legal")], 7)
        self.assertEqual(u[5, grupos.index("suicidio")], 3)
        d, py, _ = sinteticos(k=len(grupos))
        r_sem, r_com = bf.referencia_nacional(d, py), bf.referencia_nacional(d, py, u)
        np.testing.assert_allclose((r_com - r_sem) * py.sum(0)[:, None], u, atol=1e-9)
        # não viram território: V observada (cenário vazio) não depende deles
        _, V_sem, _, _ = bf.decompor(d, py, r_sem, 1)
        _, V_com, _, _ = bf.decompor(d, py, r_com, 1)
        self.assertAlmostEqual(V_sem, V_com, places=14)

    def test_codigo_desconhecido_interrompe(self):
        grupos = list(hs.CAUSE_GROUPS_BY_NAME[P.AGRUPAMENTO])
        with self.assertRaises(ValueError):
            bf.obitos_nao_atribuidos(self.causas("99999"), CODIGOS, "2000-2004", 1, grupos)


class TestReamostragem(unittest.TestCase):
    def test_multiplicidade_preservada(self):
        lista, pos = bf.blocos_por_uf(CODIGOS)
        lista, sorteios = bf.sortear(CODIGOS, 60, semente=7)
        algum = False
        for s in sorteios:
            idx = bf.indice_replica(s, lista, pos)
            self.assertEqual(len(idx), sum(len(pos[lista[j]]) for j in s))
            for j in set(s):
                for linha in pos[lista[j]]:
                    self.assertEqual(int((idx == linha).sum()), int((s == j).sum()))
            algum |= len(set(s)) < len(s)
        self.assertTrue(algum)

    def test_semente_reproduz_e_prefixo_estavel(self):
        a = bf.sortear(CODIGOS, 50, semente=P.SEMENTE)[1]
        np.testing.assert_array_equal(a, bf.sortear(CODIGOS, 50, semente=P.SEMENTE)[1])
        np.testing.assert_array_equal(a[:20], bf.sortear(CODIGOS, 20, semente=P.SEMENTE)[1])
        self.assertFalse(np.array_equal(a, bf.sortear(CODIGOS, 50, semente=1)[1]))
        rng = np.random.default_rng(P.SEMENTE)                    # regra do bootstrap antigo
        np.testing.assert_array_equal(a, np.array([rng.integers(0, 3, size=3) for _ in range(50)]))

    def test_mesmo_sorteio_em_todos_os_periodos_e_sexos(self):
        dados = {}
        for c, sem in ((("A", 1), 1), (("A", 2), 2), (("B", 1), 3)):
            d, py, g = sinteticos(semente=sem)
            dados[c] = {"deaths": d, "py": py, "grupos": g, "refs": {"completa": bf.referencia_nacional(d, py)}}
        bf._iniciar(dados)
        lista, pos = bf.blocos_por_uf(CODIGOS)
        idx = bf.indice_replica(np.array([2, 0, 0]), lista, pos)
        saida = bf._replica((0, idx))
        self.assertEqual(len(saida), 3)
        for per, sx, nome, b, phi, V, Vc, err in saida:
            c = dados[(per, sx)]
            np.testing.assert_allclose(phi, bf.decompor(c["deaths"][idx], c["py"][idx], c["refs"]["completa"], sx)[0],
                                       atol=1e-14)


class TestResumos(unittest.TestCase):
    def tabela(self):
        rng = np.random.default_rng(11)
        B = 400
        linhas, pontos = [], []
        comum_sexo = {sx: rng.normal(0, 1, B) for sx in ("homens", "mulheres")}   # o mesmo em todos os períodos
        for per in P.PERIODOS:
            for sx in ("homens", "mulheres"):
                comum = comum_sexo[sx]                             # componente comum: correlação pareada
                for g in ("g0", "g1"):
                    nivel = {"2000-2004": 5.0, "2022-2024": 4.0}.get(per, 4.5) + (1.0 if sx == "homens" else 0.0)
                    phi = nivel + comum + rng.normal(0, 0.1, B) + (0.5 if g == "g1" else 0.0)
                    V = 2 * nivel + 2 * comum
                    for b in range(B):
                        linhas.append(("completa", per, sx, b, g, phi[b], 100 * phi[b] / V[b], V[b]))
                    pontos.append({"referencia": "completa", "periodo": per, "sexo": sx, "grupo": g,
                                   "phi": nivel, "pct": 50.0, "V": 2 * nivel})
        rep = pd.DataFrame(linhas, columns=["referencia", "periodo", "sexo", "rep", "grupo", "phi", "pct", "V"])
        return rep, pd.DataFrame(pontos)

    def test_contraste_e_percentil_das_diferencas_pareadas(self):
        rep, pontos = self.tabela()
        ct = bf.contrastes(rep, pontos)
        c = ct[(ct.tipo == "periodo") & (ct.A == "2000-2004") & (ct.B == "2022-2024") & (ct.sexo == "homens")
               & (ct.grupo == "g0") & (ct.medida == "phi")].iloc[0]
        a = rep[(rep.periodo == "2000-2004") & (rep.sexo == "homens") & (rep.grupo == "g0")].sort_values("rep").phi.to_numpy()
        b = rep[(rep.periodo == "2022-2024") & (rep.sexo == "homens") & (rep.grupo == "g0")].sort_values("rep").phi.to_numpy()
        lo, hi = np.quantile(b - a, [0.025, 0.975])
        self.assertAlmostEqual(c.dif_ic95_inf, lo, places=12)
        self.assertAlmostEqual(c.dif_ic95_sup, hi, places=12)
        self.assertAlmostEqual(c.dif_B_menos_A, -1.0, places=12)
        # pareamento estreita o intervalo frente à diferença de percentis independentes
        ingenuo = (np.quantile(b, 0.975) - np.quantile(a, 0.025)) - (np.quantile(b, 0.025) - np.quantile(a, 0.975))
        self.assertLess(hi - lo, ingenuo / 3)
        s = ct[(ct.tipo == "sexo") & (ct.periodo == "2015-2019") & (ct.grupo == "g1") & (ct.medida == "phi")].iloc[0]
        self.assertEqual((s.A, s.B), ("mulheres", "homens"))
        self.assertAlmostEqual(s.dif_B_menos_A, 1.0, places=12)

    def test_ic_percentil_e_prefixo_de_replicas(self):
        rep, pontos = self.tabela()
        ic = bf.resumir(rep, pontos, B=100)
        r = ic[(ic.periodo == "2010-2014") & (ic.sexo == "mulheres") & (ic.grupo == "g1")].iloc[0]
        v = rep[(rep.periodo == "2010-2014") & (rep.sexo == "mulheres") & (rep.grupo == "g1") & (rep.rep < 100)].phi
        self.assertEqual(r.B, 100)
        self.assertAlmostEqual(r.phi_ic95_inf, np.quantile(v, 0.025), places=12)
        self.assertAlmostEqual(r.phi_ic95_sup, np.quantile(v, 0.975), places=12)


_TEM_DADOS = all((P.RAIZ / f).exists() for f in ("BRASIL_taxas_por_idade.csv", *hs.arquivos_causas("v2")))


@unittest.skipUnless(_TEM_DADOS, "dados do EXPVIDA ausentes")
class TestDadosReais(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d, cls.py, cls.g, _ = bf.carregar_celula("2000-2004", 1)
        import divergencia_modelo as dm
        cls.codigos = [str(c) for c in dm.carregar()[2]]

    def test_reproduz_resultados_validados_h10(self):
        r = pd.read_csv(P.RAIZ / "H10_RESULTADOS_V2.csv", sep=";")
        r = r[(r.periodo == "2000-2004") & (r.sexo == 1) & (r.fracao_indeterminada == 0.0)].set_index("grupo")
        phi, V, Vc, err = bf.decompor(self.d, self.py, bf.referencia_nacional(self.d, self.py), 1)
        np.testing.assert_allclose(phi, r.loc[self.g, "contribuicao"].to_numpy(), rtol=0, atol=1e-12)
        self.assertAlmostEqual(V, r.variancia_observada.iloc[0], places=12)

    def test_reproduz_replica_do_bootstrap_antigo_e_mostra_a_diferenca(self):
        arq = P.RAIZ / "H10_BOOTSTRAP_UF_REPLICAS.csv"
        if not arq.exists():
            self.skipTest("resultados do bootstrap antigo ausentes")
        antigo = pd.read_csv(arq, sep=";")
        antigo = antigo[(antigo.periodo == "2000-2004") & (antigo.sexo == "homens") & (antigo.rep == 0)].set_index("grupo")
        lista, sorteios = bf.sortear(self.codigos, 1)
        _, pos = bf.blocos_por_uf(self.codigos)
        idx = bf.indice_replica(sorteios[0], lista, pos)
        d, py = self.d[idx], self.py[idx]
        phi_antigo = bf.decompor(d, py, bf.referencia_nacional(d, py), 1)[0]   # taxa recalculada na amostra
        np.testing.assert_allclose(phi_antigo, antigo.loc[self.g, "phi_anos2"].to_numpy(), rtol=0, atol=1e-12)
        phi_fixo = bf.decompor(d, py, bf.referencia_nacional(self.d, self.py), 1)[0]
        self.assertGreater(np.abs(phi_fixo - phi_antigo).max(), 1e-6)
        self.assertAlmostEqual(phi_fixo.sum(), phi_antigo.sum(), places=10)    # V da réplica é a mesma


if __name__ == "__main__":
    unittest.main()
