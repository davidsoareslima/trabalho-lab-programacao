"""Modulos de MENTIRA para desenvolver e testar a integracao antes de o
Prolog e o Lisp de verdade ficarem prontos.

Eles implementam o CONTRATO.md em Python puro e passam pela mesma validacao
dos modulos reais (so a execucao do processo e trocada). Usados com --mock e
nos testes. Servem tambem de "gabarito": B e C podem comparar a saida dos seus
modulos com a destes.
"""
from __future__ import annotations

from typing import Any

from integracao import ModuloLisp, ModuloProlog


def _erro(codigo: str, mensagem: str) -> dict[str, Any]:
    return {"status": "erro", "codigo": codigo, "mensagem": mensagem}


class ModuloPrologMock(ModuloProlog):
    def _executar(self, requisicao: dict[str, Any]) -> Any:
        if requisicao.get("operacao") != "amigos_de_amigos":
            return _erro("OPERACAO_DESCONHECIDA", str(requisicao.get("operacao")))
        if "usuario" not in requisicao or "conexoes" not in requisicao:
            return _erro("ENTRADA_INCOMPLETA", "faltam 'usuario' e/ou 'conexoes'")
        amigos: dict[int, set[int]] = {}
        for a, b in requisicao["conexoes"]:
            amigos.setdefault(a, set()).add(b)
            amigos.setdefault(b, set()).add(a)
        u = requisicao["usuario"]
        diretos = amigos.get(u, set())
        candidatos = {fof for f in diretos for fof in amigos[f]} - diretos - {u}
        return {"status": "ok", "resultado": {"usuario": u, "candidatos": sorted(candidatos)}}


class ModuloLispMock(ModuloLisp):
    def _executar(self, requisicao: dict[str, Any]) -> Any:
        op = requisicao.get("operacao")
        if op == "amigos_em_comum":
            if "amigos_a" not in requisicao or "amigos_b" not in requisicao:
                return _erro("ENTRADA_INCOMPLETA", "faltam 'amigos_a' e/ou 'amigos_b'")
            comum = sorted(set(requisicao["amigos_a"]) & set(requisicao["amigos_b"]))
            return {"status": "ok", "resultado": {"em_comum": comum, "quantidade": len(comum)}}
        if op == "ranquear_sugestoes":
            if "amigos_usuario" not in requisicao or "candidatos" not in requisicao:
                return _erro("ENTRADA_INCOMPLETA", "faltam 'amigos_usuario' e/ou 'candidatos'")
            meus = set(requisicao["amigos_usuario"])
            ranking = []
            for c in requisicao["candidatos"]:
                comum = sorted(meus & set(c["amigos"]))
                ranking.append({"id": c["id"], "em_comum": comum, "quantidade": len(comum)})
            # Mais amigos em comum primeiro; empate: menor id primeiro.
            ranking.sort(key=lambda r: (-r["quantidade"], r["id"]))
            return {"status": "ok", "resultado": {"ranking": ranking}}
        return _erro("OPERACAO_DESCONHECIDA", str(op))
