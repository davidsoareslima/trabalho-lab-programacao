"""Testes da integracao (D): contrato dos mocks, orquestrador e erros de fronteira.

Rodar na raiz do projeto:  python -m unittest discover -s tests -v
(ou: pytest tests)
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from integracao import ErroIntegracao, ModuloExterno, ModuloLisp, ModuloProlog  # noqa: E402
from main import Orquestrador, carregar_rede, main  # noqa: E402
from mocks import ModuloLispMock, ModuloPrologMock  # noqa: E402
from python.grafo import Grafo, Usuario  # noqa: E402

PY = sys.executable


def rede_pequena() -> Grafo:
    # 1-2, 1-3, 2-4, 3-5, 4-5, 6 isolado
    g = Grafo()
    for i in range(1, 7):
        g.adicionar_usuario(Usuario(i, f"U{i}"))
    for a, b in [(1, 2), (1, 3), (2, 4), (3, 5), (4, 5)]:
        g.conectar(a, b)
    return g


class TestExemplosDoContrato(unittest.TestCase):
    """Os exemplos do CONTRATO.md precisam ser reproduzidos exatamente."""

    def test_prolog_amigos_de_amigos(self):
        r = ModuloPrologMock().amigos_de_amigos(1, [[1, 2], [1, 3], [2, 4], [3, 5]])
        self.assertEqual(r, [4, 5])

    def test_lisp_amigos_em_comum(self):
        r = ModuloLispMock().amigos_em_comum([2, 3, 4], [3, 4, 9])
        self.assertEqual(r, [3, 4])

    def test_lisp_ranquear(self):
        r = ModuloLispMock().ranquear_sugestoes(
            [2, 3], [{"id": 4, "amigos": [2]}, {"id": 5, "amigos": [3, 2]}]
        )
        self.assertEqual(
            r,
            [
                {"id": 5, "em_comum": [2, 3], "quantidade": 2},
                {"id": 4, "em_comum": [2], "quantidade": 1},
            ],
        )

    def test_ranking_empate_desempata_por_id(self):
        r = ModuloLispMock().ranquear_sugestoes(
            [2], [{"id": 9, "amigos": [2]}, {"id": 7, "amigos": [2]}]
        )
        self.assertEqual([x["id"] for x in r], [7, 9])

    def test_listas_vazias(self):
        self.assertEqual(ModuloLispMock().amigos_em_comum([], []), [])
        self.assertEqual(ModuloPrologMock().amigos_de_amigos(6, [[1, 2]]), [])


class TestOrquestrador(unittest.TestCase):
    def setUp(self):
        self.orq = Orquestrador(rede_pequena(), ModuloPrologMock(), ModuloLispMock())

    def test_grau(self):
        self.assertEqual(self.orq.grau(1, 4), 2)
        self.assertEqual(self.orq.grau(1, 1), 0)
        self.assertIsNone(self.orq.grau(1, 6))  # 6 e isolado

    def test_comuns(self):
        # amigos de 2: {1,4}; amigos de 3: {1,5}
        self.assertEqual(self.orq.comuns(2, 3), [1])

    def test_sugerir(self):
        # amigos de 1: {2,3}; candidatos: 4 (via 2) e 5 (via 3)
        ranking = self.orq.sugerir(1)
        self.assertEqual([r["id"] for r in ranking], [4, 5])

    def test_usuario_sem_amigos_nao_quebra(self):
        self.assertEqual(self.orq.sugerir(6), [])

    def test_usuario_inexistente(self):
        with self.assertRaises(ErroIntegracao) as ctx:
            self.orq.sugerir(999)
        self.assertEqual(ctx.exception.codigo, "USUARIO_INEXISTENTE")


class TestErrosDeFronteira(unittest.TestCase):
    """Usa processos reais (python -c) para simular modulos que se comportam mal."""

    def chamar(self, codigo: str, timeout: float = 5.0):
        mod = ModuloExterno("teste", [PY, "-c", codigo], timeout)
        return mod.chamar({"operacao": "x"})

    def codigo_do_erro(self, codigo: str, timeout: float = 5.0) -> str:
        with self.assertRaises(ErroIntegracao) as ctx:
            self.chamar(codigo, timeout)
        return ctx.exception.codigo

    def test_resposta_ok(self):
        r = self.chamar("print('{\"status\": \"ok\", \"resultado\": {\"a\": 1}}')")
        self.assertEqual(r, {"a": 1})

    def test_saida_nao_json(self):
        self.assertEqual(self.codigo_do_erro("print('isto nao e json')"), "RESPOSTA_INVALIDA")

    def test_saida_vazia(self):
        self.assertEqual(self.codigo_do_erro("pass"), "RESPOSTA_INVALIDA")

    def test_lixo_alem_do_json(self):
        self.assertEqual(
            self.codigo_do_erro("print('debug'); print('{\"status\": \"ok\", \"resultado\": {}}')"),
            "RESPOSTA_INVALIDA",
        )

    def test_sem_campo_status(self):
        self.assertEqual(self.codigo_do_erro("print('{\"resultado\": {}}')"), "RESPOSTA_INVALIDA")

    def test_status_erro_propaga_codigo_do_modulo(self):
        cod = "print('{\"status\": \"erro\", \"codigo\": \"ENTRADA_INCOMPLETA\", \"mensagem\": \"m\"}')"
        self.assertEqual(self.codigo_do_erro(cod), "ENTRADA_INCOMPLETA")

    def test_codigo_de_saida_diferente_de_zero(self):
        self.assertEqual(self.codigo_do_erro("import sys; sys.exit(3)"), "MODULO_FALHOU")

    def test_timeout(self):
        self.assertEqual(self.codigo_do_erro("import time; time.sleep(5)", timeout=0.5), "MODULO_TIMEOUT")

    def test_executavel_inexistente(self):
        with self.assertRaises(ErroIntegracao) as ctx:
            ModuloExterno("teste", ["programa-que-nao-existe-xyz"]).chamar({})
        self.assertEqual(ctx.exception.codigo, "MODULO_INDISPONIVEL")

    def test_resposta_que_viola_o_contrato_de_tipos(self):
        # Prolog devolvendo candidatos como texto em vez de lista de inteiros.
        cmd = [PY, "-c", "print('{\"status\": \"ok\", \"resultado\": {\"candidatos\": \"4,5\"}}')"]
        with self.assertRaises(ErroIntegracao) as ctx:
            ModuloProlog(comando=cmd).amigos_de_amigos(1, [[1, 2]])
        self.assertEqual(ctx.exception.codigo, "RESPOSTA_INVALIDA")


class TestDatasetECLI(unittest.TestCase):
    def test_dataset_tem_pelo_menos_50_usuarios(self):
        g = carregar_rede(Path(__file__).resolve().parent.parent / "data" / "rede.json")
        self.assertGreaterEqual(sum(1 for i in range(1, 1000) if g.existe(i)), 50)

    def test_dataset_invalido(self):
        with self.assertRaises(ErroIntegracao) as ctx:
            carregar_rede(Path("/nao/existe.json"))
        self.assertEqual(ctx.exception.codigo, "DADOS_INVALIDOS")

    def test_cli_mock_retorna_zero_e_usuario_inexistente_retorna_um(self):
        self.assertEqual(main(["sugerir", "1", "--mock"]), 0)
        self.assertEqual(main(["sugerir", "999", "--mock"]), 1)


if __name__ == "__main__":
    unittest.main()
