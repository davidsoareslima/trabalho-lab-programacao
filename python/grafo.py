"""Grafo da rede social (PLACEHOLDER).

Escrito pelo D so para o main.py rodar de ponta a ponta desde o primeiro dia.
O A substitui/expande este arquivo (heranca ou composicao justificada, mais
testes), mantendo a MESMA interface publica usada pelo orquestrador:

    Usuario(id, nome)
    Grafo.adicionar_usuario(usuario) / Grafo.conectar(a, b)
    Grafo.existe(id) / Grafo.nome(id) / Grafo.amigos(id) / Grafo.conexoes()
    Grafo.grau_separacao(origem, destino) -> int | None   (BFS)
"""
from __future__ import annotations

from collections import deque


class Usuario:
    def __init__(self, id: int, nome: str) -> None:
        self._id = id
        self._nome = nome

    @property
    def id(self) -> int:
        return self._id

    @property
    def nome(self) -> str:
        return self._nome


class Grafo:
    def __init__(self) -> None:
        # Dicionario de conjuntos: amizade e nos dois sentidos e sem repeticao.
        self._usuarios: dict[int, Usuario] = {}
        self._amigos: dict[int, set[int]] = {}

    def adicionar_usuario(self, usuario: Usuario) -> None:
        self._usuarios[usuario.id] = usuario
        self._amigos.setdefault(usuario.id, set())

    def conectar(self, a: int, b: int) -> None:
        if a == b or a not in self._amigos or b not in self._amigos:
            raise ValueError(f"conexao invalida: {a}-{b}")
        self._amigos[a].add(b)
        self._amigos[b].add(a)

    def existe(self, id: int) -> bool:
        return id in self._usuarios

    def nome(self, id: int) -> str:
        return self._usuarios[id].nome

    def amigos(self, id: int) -> list[int]:
        # Ordenado: o contrato JSON exige listas em ordem crescente.
        return sorted(self._amigos[id])

    def conexoes(self) -> list[list[int]]:
        return sorted([a, b] for a, vizinhos in self._amigos.items() for b in vizinhos if a < b)

    def grau_separacao(self, origem: int, destino: int) -> int | None:
        """BFS: menor numero de conexoes entre dois usuarios (None se nao ha caminho)."""
        if origem == destino:
            return 0
        visitados = {origem}
        fila: deque[tuple[int, int]] = deque([(origem, 0)])
        while fila:
            atual, dist = fila.popleft()
            for vizinho in self._amigos[atual]:
                if vizinho == destino:
                    return dist + 1
                if vizinho not in visitados:
                    visitados.add(vizinho)
                    fila.append((vizinho, dist + 1))
        return None
