"""Gera data/rede.json: 60 usuarios ficticios e suas conexoes.

Semente fixa, entao todo mundo gera exatamente o mesmo arquivo.
Uso: python data/gerar_dataset.py
"""
import json
import random
from pathlib import Path

PRIMEIROS = ["Ana", "Bruno", "Carla", "Davi", "Elisa", "Felipe", "Gabriela", "Heitor",
             "Isabela", "Joao", "Karen", "Lucas", "Marina", "Nicolas", "Olivia",
             "Paulo", "Quiteria", "Rafael", "Sofia", "Tiago"]
SOBRENOMES = ["Silva", "Souza", "Lima"]
N_USUARIOS = 60


def main() -> None:
    rng = random.Random(42)
    # Nome completo unico: 20 primeiros nomes x 3 sobrenomes = 60.
    usuarios = [
        {"id": i + 1, "nome": f"{PRIMEIROS[i % 20]} {SOBRENOMES[i // 20]}"}
        for i in range(N_USUARIOS)
    ]
    pares: set[tuple[int, int]] = set()
    # Anel: garante que a rede e conexa (todo mundo alcanca todo mundo).
    for i in range(1, N_USUARIOS + 1):
        j = i % N_USUARIOS + 1
        pares.add((min(i, j), max(i, j)))
    # Conexoes aleatorias extras para a rede ficar realista.
    while len(pares) < 150:
        a, b = rng.sample(range(1, N_USUARIOS + 1), 2)
        pares.add((min(a, b), max(a, b)))
    dados = {"usuarios": usuarios, "conexoes": [list(p) for p in sorted(pares)]}
    destino = Path(__file__).resolve().parent / "rede.json"
    destino.write_text(json.dumps(dados, ensure_ascii=False), encoding="utf-8")
    print(f"{len(usuarios)} usuarios, {len(pares)} conexoes -> {destino}")


if __name__ == "__main__":
    main()
