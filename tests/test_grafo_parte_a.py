
import unittest

from python.grafo import Usuario, Grafo


class TestGrafo(unittest.TestCase):

    def setUp(self):
        self.grafo = Grafo()

        for i in range(1, 7):
            self.grafo.adicionar_usuario(
                Usuario(i, f"Pessoa {i}")
            )

        conexoes = [
            (1, 2),
            (1, 3),
            (2, 4),
            (3, 5),
            (4, 5)
        ]

        for a, b in conexoes:
            self.grafo.conectar(a, b)

    def test_adicionar_usuario(self):
        self.assertTrue(self.grafo.existe(1))
        self.assertFalse(self.grafo.existe(99))

    def test_consultar_nome(self):
        self.assertEqual(self.grafo.nome(1), "Pessoa 1")

    def test_conexao_bidirecional(self):
        self.assertIn(2, self.grafo.amigos(1))
        self.assertIn(1, self.grafo.amigos(2))

    def test_conexao_duplicada(self):
        self.grafo.conectar(1, 2)
        self.assertEqual(self.grafo.amigos(1).count(2), 1)

    def test_conexao_invalida(self):
        with self.assertRaises(ValueError):
            self.grafo.conectar(1, 99)

    def test_autoconexao_invalida(self):
        with self.assertRaises(ValueError):
            self.grafo.conectar(1, 1)

    def test_listar_amigos(self):
        self.assertEqual(self.grafo.amigos(1), [2, 3])

    def test_listar_conexoes(self):
        self.assertEqual(
            self.grafo.conexoes(),
            [
                [1, 2],
                [1, 3],
                [2, 4],
                [3, 5],
                [4, 5]
            ]
        )

    def test_grau_direto(self):
        self.assertEqual(
            self.grafo.grau_separacao(1, 2), 1
        )

    def test_grau_dois_passos(self):
        self.assertEqual(
            self.grafo.grau_separacao(1, 4), 2
        )

    def test_menor_caminho_bfs(self):
        self.assertEqual(
            self.grafo.grau_separacao(1, 5), 2
        )

    def test_mesmo_usuario(self):
        self.assertEqual(
            self.grafo.grau_separacao(1, 1), 0
        )

    def test_usuario_sem_caminho(self):
        self.assertIsNone(
            self.grafo.grau_separacao(1, 6)
        )


if __name__ == "__main__":
    unittest.main()
