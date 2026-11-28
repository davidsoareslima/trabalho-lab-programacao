
"""
Modulo de gerenciamento da rede social.

Parte A - Programacao Orientada a Objetos.

Implementa usuarios, conexoes bidirecionais e busca do
menor caminho entre usuarios utilizando BFS.
"""

from collections import deque


class Usuario:
    """Representa um usuario da rede social."""

    def __init__(self, id: int, nome: str) -> None:
        self._id = id
        self._nome = nome

    @property
    def id(self) -> int:
        return self._id

    @property
    def nome(self) -> str:
        return self._nome

    def __repr__(self) -> str:
        return f"Usuario(id={self.id}, nome='{self.nome}')"


class Grafo:
    """
    Representa a rede social por meio de um grafo nao direcionado.

    Os usuarios sao armazenados em um dicionario e suas
    conexoes em conjuntos de adjacencia.
    """

    def __init__(self) -> None:
        self._usuarios: dict[int, Usuario] = {}
        self._amigos: dict[int, set[int]] = {}

    def adicionar_usuario(self, usuario: Usuario) -> None:
        """Adiciona um usuario a rede social."""

        self._usuarios[usuario.id] = usuario
        self._amigos.setdefault(usuario.id, set())

    def conectar(self, a: int, b: int) -> None:
        """
        Cria uma conexao bidirecional entre dois usuarios.

        Impede conexoes invalidas, usuarios inexistentes
        e conexoes de um usuario consigo mesmo.
        """

        if a == b:
            raise ValueError("Um usuario nao pode conectar a si mesmo.")

        if a not in self._usuarios or b not in self._usuarios:
            raise ValueError("Nao e possivel conectar usuarios inexistentes.")

        self._amigos[a].add(b)
        self._amigos[b].add(a)

    def existe(self, id: int) -> bool:
        """Verifica se determinado usuario esta cadastrado."""

        return id in self._usuarios

    def nome(self, id: int) -> str:
        """Retorna o nome de um usuario."""

        return self._usuarios[id].nome

    def amigos(self, id: int) -> list[int]:
        """Retorna os identificadores dos amigos em ordem crescente."""

        return sorted(self._amigos[id])

    def conexoes(self) -> list[list[int]]:
        """
        Retorna todas as conexoes sem duplicidade.

        Cada conexao aparece apenas uma vez, com os
        identificadores em ordem crescente.
        """

        resultado = []

        for usuario, vizinhos in self._amigos.items():
            for amigo in vizinhos:
                if usuario < amigo:
                    resultado.append([usuario, amigo])

        return sorted(resultado)

    def grau_separacao(
        self,
        origem: int,
        destino: int
    ) -> int | None:
        """
        Calcula o menor numero de conexoes entre dois usuarios.

        Utiliza Busca em Largura (BFS - Breadth-First Search).

        Retorna:
            0: se origem e destino forem o mesmo usuario.
            int: menor distancia entre os usuarios.
            None: se nao existir caminho entre eles.
        """

        if origem == destino:
            return 0

        visitados = {origem}
        fila = deque([(origem, 0)])

        while fila:
            atual, distancia = fila.popleft()

            for vizinho in sorted(self._amigos[atual]):

                if vizinho == destino:
                    return distancia + 1

                if vizinho not in visitados:
                    visitados.add(vizinho)
                    fila.append((vizinho, distancia + 1))

        return None
