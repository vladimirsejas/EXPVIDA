"""Testes da classificacao de causas v3 (Y36 fora de intervencao legal; Y22-Y24 em grupo proprio) e da v2 inalterada.

So usa codigos CID-10 de exemplo; nenhum dado real. Executar com: python -m unittest test_classificacao_v3
"""
import unittest

from causas_municipio import causa as causa_mun
from causas_sim import GRUPOS, GRUPOS_V3, grupo_causa as grupo_sim


def cid(letra, n):
    return ("%s%02d" % (letra, n)).encode()


Y_TODOS = [("Y", n) for n in range(0, 37)]
X_AGRESSAO = [("X", n) for n in range(85, 100)]


class TestV3Sim(unittest.TestCase):
    def g(self, letra, n, versao="v3"):
        return grupo_sim(cid(letra, n), versao_causas=versao)

    def test_homicidio_continua_agressoes(self):
        for letra, n in X_AGRESSAO + [("Y", k) for k in range(0, 10)]:
            self.assertEqual(self.g(letra, n), "agressoes", (letra, n))

    def test_y35_intervencao_legal(self):
        self.assertEqual(self.g("Y", 35), "intervencao_legal")

    def test_y36_vai_para_externas_outras(self):
        self.assertEqual(self.g("Y", 36), "externas_outras")

    def test_y22_y23_y24_grupo_proprio(self):
        for n in (22, 23, 24):
            self.assertEqual(self.g("Y", n), "indeterminada_arma_fogo")

    def test_resto_indeterminada_continua(self):
        for n in list(range(10, 22)) + list(range(25, 35)):
            self.assertEqual(self.g("Y", n), "intencao_indeterminada", n)

    def test_numero_de_grupos(self):
        self.assertEqual(len(GRUPOS), 19)
        self.assertEqual(len(GRUPOS_V3), 20)
        self.assertEqual(set(GRUPOS_V3) - set(GRUPOS), {"indeterminada_arma_fogo"})
        self.assertEqual(set(GRUPOS) - set(GRUPOS_V3), set())

    def test_v3_so_difere_da_v2_em_y22_a_y24_e_y36(self):
        for letra, n in Y_TODOS + X_AGRESSAO + [("V", 1), ("W", 10), ("X", 60), ("I", 21), ("R", 99), ("C", 50), ("U", 71)]:
            a, b = self.g(letra, n, "v2"), self.g(letra, n, "v3")
            if letra == "Y" and (22 <= n <= 24 or n == 36):
                self.assertNotEqual(a, b, (letra, n))
            else:
                self.assertEqual(a, b, (letra, n))

    def test_covid_inalterada_na_v3(self):
        self.assertEqual(grupo_sim(b"B342", [b"B342 U071"], versao_causas="v3"), "covid19")
        self.assertEqual(grupo_sim(b"U071", versao_causas="v3"), "covid19")
        self.assertEqual(grupo_sim(b"", versao_causas="v3"), "sem_causa")

    def test_versao_invalida(self):
        with self.assertRaises(ValueError):
            grupo_sim(b"Y36", versao_causas="v9")


class TestV2SimInalterada(unittest.TestCase):
    def test_v2_igual_ao_comportamento_anterior(self):
        esperado = {}
        for n in range(0, 10):
            esperado[("Y", n)] = "agressoes"
        for n in range(10, 35):
            esperado[("Y", n)] = "intencao_indeterminada"
        esperado[("Y", 35)] = "intervencao_legal"
        esperado[("Y", 36)] = "intervencao_legal"
        for n in range(85, 100):
            esperado[("X", n)] = "agressoes"
        for (letra, n), grupo in esperado.items():
            self.assertEqual(grupo_sim(cid(letra, n)), grupo, (letra, n))
            self.assertEqual(grupo_sim(cid(letra, n), versao_causas="v2"), grupo, (letra, n))


class TestMunicipio(unittest.TestCase):
    def c(self, letra, n, versao="v3"):
        return causa_mun(cid(letra, n), versao_causas=versao)

    def test_v3(self):
        self.assertEqual(self.c("X", 95), "agressao_arma_fogo")
        self.assertEqual(self.c("X", 99), "agressao_arma_branca")
        self.assertEqual(self.c("X", 85), "agressao_outros")
        self.assertEqual(self.c("Y", 9), "agressao_outros")
        self.assertEqual(self.c("Y", 35), "intervencao_legal")
        self.assertEqual(self.c("Y", 36), "externas_outras")
        for n in (22, 23, 24):
            self.assertEqual(self.c("Y", n), "indeterminada_arma_fogo")
        for n in list(range(10, 22)) + list(range(25, 35)):
            self.assertEqual(self.c("Y", n), "indeterminada_outros", n)

    def test_v2_inalterada(self):
        self.assertEqual(self.c("Y", 35, "v2"), "intervencao_legal")
        self.assertEqual(self.c("Y", 36, "v2"), "intervencao_legal")
        for n in (22, 23, 24):
            self.assertEqual(self.c("Y", n, "v2"), "indeterminada_arma_fogo")
        self.assertEqual(self.c("Y", 10, "v2"), "indeterminada_outros")
        self.assertEqual(causa_mun(b"Y36"), "intervencao_legal")  # padrao = v2

    def test_so_y36_muda_entre_versoes(self):
        for letra, n in Y_TODOS + X_AGRESSAO + [("V", 1), ("W", 70), ("X", 70), ("E", 11), ("U", 71)]:
            a, b = self.c(letra, n, "v2"), self.c(letra, n, "v3")
            if (letra, n) == ("Y", 36):
                self.assertNotEqual(a, b)
            else:
                self.assertEqual(a, b, (letra, n))

    def test_versao_invalida(self):
        with self.assertRaises(ValueError):
            causa_mun(b"Y36", versao_causas="v9")


class TestCoerenciaSimMunicipio(unittest.TestCase):
    """As duas classificacoes concordam sobre o destino de cada codigo (mapeadas ao nivel do grupo amplo do SIM)."""
    PONTE = {
        "agressao_arma_fogo": "agressoes", "agressao_arma_branca": "agressoes", "agressao_outros": "agressoes",
        "intervencao_legal": "intervencao_legal", "externas_outras": "externas_outras",
        "indeterminada_arma_fogo": "indeterminada_arma_fogo", "indeterminada_outros": "intencao_indeterminada",
    }

    def test_coerente_em_y_e_x85_x99(self):
        for letra, n in Y_TODOS + X_AGRESSAO:
            sim = grupo_sim(cid(letra, n), versao_causas="v3")
            mun = self.PONTE[causa_mun(cid(letra, n), versao_causas="v3")]
            self.assertEqual(sim, mun, (letra, n))


if __name__ == "__main__":
    unittest.main()
