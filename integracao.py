"""Fronteira entre o orquestrador Python e os modulos Prolog e Lisp.

Cada modulo e um processo externo que segue o CONTRATO.md:
  - recebe UMA linha de JSON no stdin;
  - escreve UMA linha de JSON no stdout (e nada mais);
  - responde {"status": "ok", "resultado": {...}} ou {"status": "erro", ...}.

Toda falha possivel na fronteira vira ErroIntegracao com um codigo, em vez de
estourar uma excecao generica no meio do orquestrador. Isso e o "tratamento de
erros nas fronteiras" que o enunciado cobra.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parent
TIMEOUT_PADRAO = 10.0

# Linhas de comando oficiais (ver CONTRATO.md, secao 2). Sao relativas a RAIZ.
COMANDO_PROLOG = ["swipl", "-q", "-g", "main", "-t", "halt", "prolog/modulo.pl"]
COMANDO_LISP = ["sbcl", "--script", "lisp/modulo.lisp"]


class ErroIntegracao(Exception):
    """Falha na fronteira entre paradigmas (ou no carregamento dos dados)."""

    def __init__(self, codigo: str, mensagem: str, modulo: str | None = None) -> None:
        super().__init__(mensagem)
        self.codigo = codigo
        self.mensagem = mensagem
        self.modulo = modulo

    def __str__(self) -> str:
        origem = f"{self.modulo}: " if self.modulo else ""
        return f"[{self.codigo}] {origem}{self.mensagem}"


class ModuloExterno:
    """Chama um modulo como processo externo, falando o contrato JSON."""

    def __init__(self, nome: str, comando: list[str], timeout: float = TIMEOUT_PADRAO) -> None:
        self._nome = nome
        self._comando = list(comando)
        self._timeout = timeout

    @property
    def nome(self) -> str:
        return self._nome

    def chamar(self, requisicao: dict[str, Any]) -> dict[str, Any]:
        """Envia a requisicao e devolve o campo 'resultado' ja validado."""
        return self._validar(self._executar(requisicao))

    # Separado de chamar() para os mocks trocarem so a execucao e continuarem
    # passando pela mesma validacao do contrato.
    def _executar(self, requisicao: dict[str, Any]) -> Any:
        entrada = json.dumps(requisicao, ensure_ascii=False) + "\n"
        try:
            proc = subprocess.run(
                self._comando,
                input=entrada,
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=self._timeout,
                cwd=RAIZ,
            )
        except FileNotFoundError:
            raise ErroIntegracao(
                "MODULO_INDISPONIVEL",
                f"executavel '{self._comando[0]}' nao encontrado (instalado? no PATH?)",
                self._nome,
            ) from None
        except subprocess.TimeoutExpired:
            raise ErroIntegracao(
                "MODULO_TIMEOUT", f"sem resposta em {self._timeout:g}s", self._nome
            ) from None
        except OSError as e:
            raise ErroIntegracao("MODULO_INDISPONIVEL", str(e), self._nome) from None

        if proc.returncode != 0:
            detalhe = proc.stderr.strip()[:300]
            raise ErroIntegracao(
                "MODULO_FALHOU", f"saiu com codigo {proc.returncode}. stderr: {detalhe}", self._nome
            )
        linha = proc.stdout.strip()
        if not linha:
            raise ErroIntegracao("RESPOSTA_INVALIDA", "saida vazia", self._nome)
        try:
            return json.loads(linha)
        except json.JSONDecodeError as e:
            # Tambem pega o caso de o modulo imprimir lixo alem do JSON.
            raise ErroIntegracao("RESPOSTA_INVALIDA", f"saida nao e JSON valido ({e})", self._nome) from None

    def _validar(self, resposta: Any) -> dict[str, Any]:
        if not isinstance(resposta, dict) or resposta.get("status") not in ("ok", "erro"):
            raise ErroIntegracao("RESPOSTA_INVALIDA", "campo 'status' ausente ou invalido", self._nome)
        if resposta["status"] == "erro":
            raise ErroIntegracao(
                str(resposta.get("codigo", "ERRO_DESCONHECIDO")),
                str(resposta.get("mensagem", "sem mensagem")),
                self._nome,
            )
        resultado = resposta.get("resultado")
        if not isinstance(resultado, dict):
            raise ErroIntegracao("RESPOSTA_INVALIDA", "campo 'resultado' ausente", self._nome)
        return resultado


def _inteiro(valor: Any) -> bool:
    return isinstance(valor, int) and not isinstance(valor, bool)


def _lista_de_ints(valor: Any, campo: str, modulo: str) -> list[int]:
    if not isinstance(valor, list) or not all(_inteiro(x) for x in valor):
        raise ErroIntegracao("RESPOSTA_INVALIDA", f"'{campo}' deveria ser lista de inteiros", modulo)
    return valor


class ModuloProlog(ModuloExterno):
    def __init__(self, timeout: float = TIMEOUT_PADRAO, comando: list[str] | None = None) -> None:
        super().__init__("prolog", comando or COMANDO_PROLOG, timeout)

    def amigos_de_amigos(self, usuario: int, conexoes: list[list[int]]) -> list[int]:
        resultado = self.chamar(
            {"operacao": "amigos_de_amigos", "usuario": usuario, "conexoes": conexoes}
        )
        return _lista_de_ints(resultado.get("candidatos"), "candidatos", self.nome)


class ModuloLisp(ModuloExterno):
    def __init__(self, timeout: float = TIMEOUT_PADRAO, comando: list[str] | None = None) -> None:
        super().__init__("lisp", comando or COMANDO_LISP, timeout)

    def amigos_em_comum(self, amigos_a: list[int], amigos_b: list[int]) -> list[int]:
        resultado = self.chamar(
            {"operacao": "amigos_em_comum", "amigos_a": amigos_a, "amigos_b": amigos_b}
        )
        em_comum = _lista_de_ints(resultado.get("em_comum"), "em_comum", self.nome)
        if resultado.get("quantidade") != len(em_comum):
            raise ErroIntegracao("RESPOSTA_INVALIDA", "'quantidade' diferente do tamanho de 'em_comum'", self.nome)
        return em_comum

    def ranquear_sugestoes(
        self, amigos_usuario: list[int], candidatos: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        resultado = self.chamar(
            {
                "operacao": "ranquear_sugestoes",
                "amigos_usuario": amigos_usuario,
                "candidatos": candidatos,
            }
        )
        ranking = resultado.get("ranking")
        if not isinstance(ranking, list):
            raise ErroIntegracao("RESPOSTA_INVALIDA", "'ranking' deveria ser lista", self.nome)
        for item in ranking:
            if not (
                isinstance(item, dict)
                and _inteiro(item.get("id"))
                and _inteiro(item.get("quantidade"))
            ):
                raise ErroIntegracao("RESPOSTA_INVALIDA", "item de 'ranking' malformado", self.nome)
            _lista_de_ints(item.get("em_comum"), "em_comum", self.nome)
        return ranking
