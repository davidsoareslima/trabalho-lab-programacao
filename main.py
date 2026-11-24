#!/usr/bin/env python3
"""Ponto de entrada unico do sistema de rede social (Python + Prolog + Lisp).

Uso:
    python main.py grau 1 9       # grau de separacao (so Python: BFS)
    python main.py comuns 1 2     # amigos em comum (Python + Lisp)
    python main.py sugerir 1      # sugestoes de conexao (Python + Prolog + Lisp)

    Opcoes (valem para os tres comandos):
    --mock        usa modulos de mentira em Python em vez de Prolog/Lisp reais
    --dados ARQ   arquivo da rede (padrao: data/rede.json)
    --timeout S   limite de tempo por chamada a modulo externo (padrao: 10s)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from integracao import RAIZ, TIMEOUT_PADRAO, ErroIntegracao, ModuloLisp, ModuloProlog
from python.grafo import Grafo, Usuario


def carregar_rede(caminho: Path) -> Grafo:
    """Le o JSON da rede e monta o Grafo, validando o formato."""
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8"))
        grafo = Grafo()
        for u in dados["usuarios"]:
            grafo.adicionar_usuario(Usuario(int(u["id"]), str(u["nome"])))
        for a, b in dados["conexoes"]:
            grafo.conectar(int(a), int(b))
    except OSError as e:
        raise ErroIntegracao("DADOS_INVALIDOS", f"nao foi possivel ler {caminho}: {e}") from None
    except (json.JSONDecodeError, KeyError, TypeError, ValueError) as e:
        raise ErroIntegracao("DADOS_INVALIDOS", f"formato invalido em {caminho}: {e!r}") from None
    return grafo


class Orquestrador:
    """Coordena o fluxo: decide qual paradigma resolve cada passo.

    O estado da aplicacao (o grafo) fica aqui, em Python/OO. Prolog e Lisp
    recebem so os dados de que precisam e devolvem respostas, sem estado
    compartilhado: e isso que mantem o nucleo funcional livre de efeitos
    colaterais e o modulo logico independente.
    """

    def __init__(self, grafo: Grafo, prolog: ModuloProlog, lisp: ModuloLisp) -> None:
        self._grafo = grafo
        self._prolog = prolog
        self._lisp = lisp

    def _exigir_usuario(self, id: int) -> None:
        # USUARIO_INEXISTENTE e responsabilidade do Python: o Prolog so ve as
        # conexoes e nao tem como distinguir "sem amigos" de "nao existe".
        if not self._grafo.existe(id):
            raise ErroIntegracao("USUARIO_INEXISTENTE", f"nao existe usuario com id {id}")

    def grau(self, origem: int, destino: int) -> int | None:
        self._exigir_usuario(origem)
        self._exigir_usuario(destino)
        return self._grafo.grau_separacao(origem, destino)

    def comuns(self, a: int, b: int) -> list[int]:
        self._exigir_usuario(a)
        self._exigir_usuario(b)
        return self._lisp.amigos_em_comum(self._grafo.amigos(a), self._grafo.amigos(b))

    def sugerir(self, usuario: int) -> list[dict[str, Any]]:
        self._exigir_usuario(usuario)
        # 1) Prolog: quem e "amigo de amigo" e ainda nao e amigo direto.
        candidatos = self._prolog.amigos_de_amigos(usuario, self._grafo.conexoes())
        # 2) Python monta, para cada candidato, a lista de amigos dele.
        detalhados = [{"id": c, "amigos": self._grafo.amigos(c)} for c in candidatos]
        # 3) Lisp: ranqueia pelos amigos em comum (transformacao pura de listas).
        return self._lisp.ranquear_sugestoes(self._grafo.amigos(usuario), detalhados)

    def nome(self, id: int) -> str:
        return self._grafo.nome(id)


def _nomes(orq: Orquestrador, ids: list[int]) -> str:
    return ", ".join(orq.nome(i) for i in ids) if ids else "ninguem"


def executar(args: argparse.Namespace) -> None:
    grafo = carregar_rede(Path(args.dados))
    if args.mock:
        from mocks import ModuloLispMock, ModuloPrologMock

        prolog: ModuloProlog = ModuloPrologMock(args.timeout)
        lisp: ModuloLisp = ModuloLispMock(args.timeout)
    else:
        prolog, lisp = ModuloProlog(args.timeout), ModuloLisp(args.timeout)
    orq = Orquestrador(grafo, prolog, lisp)

    if args.comando == "grau":
        grau = orq.grau(args.origem, args.destino)
        de, para = f"{orq.nome(args.origem)} ({args.origem})", f"{orq.nome(args.destino)} ({args.destino})"
        if grau is None:
            print(f"Nao ha caminho entre {de} e {para}.")
        else:
            print(f"Grau de separacao entre {de} e {para}: {grau}")
    elif args.comando == "comuns":
        comuns = orq.comuns(args.usuario_a, args.usuario_b)
        print(f"Amigos em comum entre {orq.nome(args.usuario_a)} e {orq.nome(args.usuario_b)}: "
              f"{len(comuns)}")
        if comuns:
            print("  " + _nomes(orq, comuns))
    else:
        ranking = orq.sugerir(args.usuario)
        print(f"Sugestoes de conexao para {orq.nome(args.usuario)} (id {args.usuario}):")
        if not ranking:
            print("  nenhuma sugestao")
        for pos, item in enumerate(ranking, start=1):
            print(f"  {pos}. {orq.nome(item['id'])} (id {item['id']}) - "
                  f"{item['quantidade']} em comum: {_nomes(orq, item['em_comum'])}")


def montar_parser() -> argparse.ArgumentParser:
    # 'comum' e pai dos subcomandos para --mock etc. poderem vir depois do comando.
    comum = argparse.ArgumentParser(add_help=False)
    comum.add_argument("--mock", action="store_true", help="usa modulos de mentira em Python")
    comum.add_argument("--dados", default=str(RAIZ / "data" / "rede.json"), help="arquivo da rede")
    comum.add_argument("--timeout", type=float, default=TIMEOUT_PADRAO, help="segundos por chamada")

    parser = argparse.ArgumentParser(description="Rede social: Python + Prolog + Lisp")
    sub = parser.add_subparsers(dest="comando", required=True)
    g = sub.add_parser("grau", parents=[comum], help="grau de separacao entre dois usuarios")
    g.add_argument("origem", type=int)
    g.add_argument("destino", type=int)
    c = sub.add_parser("comuns", parents=[comum], help="amigos em comum entre dois usuarios")
    c.add_argument("usuario_a", type=int)
    c.add_argument("usuario_b", type=int)
    s = sub.add_parser("sugerir", parents=[comum], help="sugestoes de conexao para um usuario")
    s.add_argument("usuario", type=int)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = montar_parser().parse_args(argv)
    try:
        executar(args)
    except ErroIntegracao as e:
        print(f"ERRO {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
