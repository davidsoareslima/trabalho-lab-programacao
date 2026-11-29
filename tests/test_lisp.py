"""Testes do modulo Lisp real, executado pelo SBCL.

Rodar na raiz do projeto:
python -m unittest tests.test_lisp -v
"""

import json
import shutil
import subprocess
import unittest
from pathlib import Path


RAIZ = Path(__file__).resolve().parent.parent
ARQUIVO_LISP = RAIZ / "lisp" / "modulo.lisp"


@unittest.skipUnless(shutil.which("sbcl"), "SBCL nao esta instalado")
class TestModuloLispReal(unittest.TestCase):

    def executar_lisp(self, entrada):
        processo = subprocess.run(
            ["sbcl", "--script", str(ARQUIVO_LISP)],
            input=entrada + "\n",
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=15,
            cwd=RAIZ,
        )

        self.assertEqual(processo.returncode, 0, processo.stderr)

        linhas = processo.stdout.strip().splitlines()
        self.assertEqual(len(linhas), 1, processo.stdout)

        return json.loads(linhas[0])

    def test_amigos_em_comum(self):
        entrada = json.dumps({
            "operacao": "amigos_em_comum",
            "amigos_a": [4, 2, 3, 3],
            "amigos_b": [3, 4]
        })

        resposta = self.executar_lisp(entrada)

        self.assertEqual(resposta["status"], "ok")
        self.assertEqual(resposta["resultado"]["em_comum"], [3, 4])
        self.assertEqual(resposta["resultado"]["quantidade"], 2)

    def test_listas_vazias(self):
        entrada = json.dumps({
            "operacao": "amigos_em_comum",
            "amigos_a": [],
            "amigos_b": []
        })

        resposta = self.executar_lisp(entrada)

        self.assertEqual(resposta["status"], "ok")
        self.assertEqual(resposta["resultado"]["em_comum"], [])
        self.assertEqual(resposta["resultado"]["quantidade"], 0)

    def test_ranquear_sugestoes(self):
        entrada = json.dumps({
            "operacao": "ranquear_sugestoes",
            "amigos_usuario": [2, 3],
            "candidatos": [
                {"id": 4, "amigos": [2]},
                {"id": 5, "amigos": [3, 2]},
                {"id": 6, "amigos": [9]}
            ]
        })

        resposta = self.executar_lisp(entrada)
        ranking = resposta["resultado"]["ranking"]

        self.assertEqual(resposta["status"], "ok")
        self.assertEqual([item["id"] for item in ranking], [5, 4, 6])
        self.assertEqual(ranking[0]["em_comum"], [2, 3])
        self.assertEqual(ranking[0]["quantidade"], 2)
        self.assertEqual(ranking[2]["quantidade"], 0)

    def test_empate_desempata_por_id(self):
        entrada = json.dumps({
            "operacao": "ranquear_sugestoes",
            "amigos_usuario": [2],
            "candidatos": [
                {"id": 9, "amigos": [2]},
                {"id": 7, "amigos": [2]}
            ]
        })

        resposta = self.executar_lisp(entrada)
        ranking = resposta["resultado"]["ranking"]

        self.assertEqual([item["id"] for item in ranking], [7, 9])

    def test_ranking_sem_candidatos(self):
        entrada = json.dumps({
            "operacao": "ranquear_sugestoes",
            "amigos_usuario": [2, 3],
            "candidatos": []
        })

        resposta = self.executar_lisp(entrada)

        self.assertEqual(resposta["status"], "ok")
        self.assertEqual(resposta["resultado"]["ranking"], [])

    def test_json_invalido(self):
        resposta = self.executar_lisp("{json invalido")

        self.assertEqual(resposta["status"], "erro")
        self.assertEqual(resposta["codigo"], "JSON_INVALIDO")

    def test_operacao_desconhecida(self):
        entrada = json.dumps({"operacao": "operacao_inexistente"})

        resposta = self.executar_lisp(entrada)

        self.assertEqual(resposta["status"], "erro")
        self.assertEqual(resposta["codigo"], "OPERACAO_DESCONHECIDA")

    def test_entrada_incompleta(self):
        entrada = json.dumps({
            "operacao": "amigos_em_comum",
            "amigos_a": [1, 2]
        })

        resposta = self.executar_lisp(entrada)

        self.assertEqual(resposta["status"], "erro")
        self.assertEqual(resposta["codigo"], "ENTRADA_INCOMPLETA")


    def test_listas_sem_amigos_em_comum(self):
        entrada = json.dumps({"operacao": "amigos_em_comum", "amigos_a": [1, 2], "amigos_b": [3, 4]})
        resposta = self.executar_lisp(entrada)
        self.assertEqual(resposta["resultado"]["em_comum"], [])
        self.assertEqual(resposta["resultado"]["quantidade"], 0)

    def test_exemplo_oficial_intersecao(self):
        entrada = json.dumps({"operacao": "amigos_em_comum", "amigos_a": [2, 3, 4], "amigos_b": [3, 4, 9]})
        resposta = self.executar_lisp(entrada)
        self.assertEqual(resposta["resultado"]["em_comum"], [3, 4])
        self.assertEqual(resposta["resultado"]["quantidade"], 2)

    def test_operacao_ausente(self):
        resposta = self.executar_lisp("{}")
        self.assertEqual(resposta["status"], "erro")
        self.assertEqual(resposta["codigo"], "OPERACAO_DESCONHECIDA")

    def test_tipo_errado_na_lista(self):
        entrada = json.dumps({"operacao": "amigos_em_comum", "amigos_a": "oi", "amigos_b": [1, 2]})
        resposta = self.executar_lisp(entrada)
        self.assertEqual(resposta["status"], "erro")
        self.assertEqual(resposta["codigo"], "ENTRADA_INCOMPLETA")


if __name__ == "__main__":
    unittest.main()
