import json
import math
import os
import sys
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from robotica import __version__
from robotica.cli import main
from robotica.core import (GRADE_DEMO, alcance, astar, cinematica_direta,
                           cinematica_inversa, demo, desenhar_rota,
                           simular_pid)
from robotica.grafico import grafico_svg
from robotica.server import Manipulador


class TestBraco(unittest.TestCase):
    def test_estendido(self):
        pose = cinematica_direta(3, 2, 0, 0)
        self.assertAlmostEqual(pose.cotovelo[0], 3)
        self.assertAlmostEqual(pose.ponta[0], 5)
        self.assertAlmostEqual(pose.ponta[1], 0)

    def test_vertical(self):
        pose = cinematica_direta(3, 2, 90, 0)
        self.assertAlmostEqual(pose.ponta[0], 0, places=9)
        self.assertAlmostEqual(pose.ponta[1], 5)

    def test_dobrado(self):
        pose = cinematica_direta(1, 1, 0, 90)
        self.assertAlmostEqual(pose.ponta[0], 1)
        self.assertAlmostEqual(pose.ponta[1], 1)

    def test_inversa_ida_e_volta(self):
        for alvo in [(3, 2), (1, 1), (-2, 3), (4.9, 0)]:
            for cima in (True, False):
                ang = cinematica_inversa(3, 2, *alvo, cotovelo_para_cima=cima)
                self.assertIsNotNone(ang)
                pose = cinematica_direta(3, 2, *ang)
                self.assertAlmostEqual(pose.ponta[0], alvo[0], places=9)
                self.assertAlmostEqual(pose.ponta[1], alvo[1], places=9)

    def test_inversa_sinal_do_cotovelo(self):
        cima = cinematica_inversa(3, 2, 3, 2, cotovelo_para_cima=True)
        baixo = cinematica_inversa(3, 2, 3, 2, cotovelo_para_cima=False)
        self.assertGreater(cima[1], 0)
        self.assertLess(baixo[1], 0)

    def test_inalcancavel(self):
        self.assertIsNone(cinematica_inversa(3, 2, 6, 0))
        self.assertIsNone(cinematica_inversa(3, 2, 0.5, 0))  # dentro do raio morto

    def test_alcance_e_erros(self):
        self.assertEqual(alcance(3, 2), (1, 5))
        with self.assertRaises(ValueError):
            cinematica_direta(0, 2, 0, 0)


class TestAStar(unittest.TestCase):
    def test_demo_custo(self):
        rota = astar(GRADE_DEMO)
        self.assertTrue(rota["encontrado"])
        self.assertEqual(rota["custo"], len(rota["caminho"]) - 1)
        self.assertEqual(rota["caminho"][0], (0, 0))
        self.assertEqual(rota["caminho"][-1], (6, 7))

    def test_caminho_valido(self):
        rota = astar(GRADE_DEMO)
        for (r1, c1), (r2, c2) in zip(rota["caminho"], rota["caminho"][1:]):
            self.assertEqual(abs(r1 - r2) + abs(c1 - c2), 1)
            self.assertNotEqual(GRADE_DEMO[r2][c2], "#")

    def test_linha_reta(self):
        rota = astar(["S..G"])
        self.assertEqual(rota["custo"], 3)

    def test_sem_rota(self):
        rota = astar(["S#G", "###", "..."])
        self.assertFalse(rota["encontrado"])
        self.assertIsNone(rota["custo"])

    def test_grade_invalida(self):
        with self.assertRaises(ValueError):
            astar(["S..", ".."])  # sem G
        with self.assertRaises(ValueError):
            astar(["SxG"])

    def test_desenho(self):
        rota = astar(["S.G"])
        self.assertEqual(desenhar_rota(["S.G"], rota["caminho"]), ["S*G"])


class TestPid(unittest.TestCase):
    def test_converge(self):
        r = simular_pid()
        self.assertAlmostEqual(r["final"], 10, delta=0.05)
        self.assertEqual(len(r["serie"]), 101)
        self.assertEqual(r["serie"][0], 0)

    def test_sem_integral_sobra_erro(self):
        # só P sobre planta de 1ª ordem deixa erro estacionário
        r = simular_pid(kp=1.2, ki=0.0, kd=0.0)
        self.assertGreater(r["erro_final"], 1.0)

    def test_deterministico(self):
        self.assertEqual(simular_pid()["serie"], simular_pid()["serie"])

    def test_erros(self):
        with self.assertRaises(ValueError):
            simular_pid(dt=0)


class TestDemoCliGrafico(unittest.TestCase):
    def test_demo_valores(self):
        d = demo()
        self.assertIn("brinquedo", d["rotulo"])
        self.assertAlmostEqual(d["braco"]["ponta"][0], 4.337, delta=0.001)
        self.assertAlmostEqual(d["braco"]["ponta"][1], 1.037, delta=0.001)
        self.assertEqual(d["rota"]["custo"], astar(GRADE_DEMO)["custo"])

    def test_cli_demo_e_braco(self):
        self.assertEqual(main(["demo"]), 0)
        self.assertEqual(main(["braco", "--alvo", "3", "2"]), 0)
        self.assertEqual(main(["braco", "--alvo", "9", "9"]), 1)
        self.assertEqual(main(["pid", "--json"]), 0)

    def test_grafico_deterministico(self):
        svg = grafico_svg()
        self.assertEqual(svg, grafico_svg())
        self.assertIn("ARA 906", svg)
        self.assertIn("brinquedo", svg)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), Manipulador)
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{caminho}",
                                    timeout=5) as r:
            return r.status, r.read().decode("utf-8")

    def test_health(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        dados = json.loads(corpo)
        self.assertTrue(dados["ok"])
        self.assertEqual(dados["versao"], __version__)

    def test_pagina_e_api(self):
        _, pagina = self._get("/")
        self.assertIn("Bancada", pagina.lower().replace("bancada", "Bancada"))
        self.assertIn("SIMULADO", pagina)
        _, corpo = self._get("/api/braco?t1=0&t2=0")
        self.assertAlmostEqual(json.loads(corpo)["ponta"][0], 5)
        _, corpo = self._get("/api/demo")
        self.assertEqual(json.loads(corpo)["rota"]["custo"], demo()["rota"]["custo"])


if __name__ == "__main__":
    unittest.main()
