import os
import re
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def contar_linhas(caminho: Path, prefixo_comentario: str) -> tuple[int, int]:
    total = 0
    codigo = 0
    with caminho.open(encoding="utf-8") as f:
        for linha in f:
            total += 1
            limpa = linha.strip()
            if limpa and not limpa.startswith(prefixo_comentario):
                codigo += 1
    return total, codigo


def contar_padrao(caminho: Path, padrao: str) -> int:
    texto = caminho.read_text(encoding="utf-8")
    return len(re.findall(padrao, texto, flags=re.MULTILINE))


def medir_comando(args: list[str], repeticoes: int = 3) -> float:
    tempos = []
    for _ in range(repeticoes):
        inicio = time.perf_counter()
        res = subprocess.run(
            [sys.executable, str(RAIZ / "main.py"), *args],
            cwd=RAIZ,
            capture_output=True,
            text=True,
        )
        fim = time.perf_counter()
        if res.returncode != 0:
            raise RuntimeError(f"Falha ao rodar {args}: {res.stderr}")
        tempos.append((fim - inicio) * 1000)
    return sum(tempos) / len(tempos)


def main() -> None:
    arquivos = [
        ("Python (nucleo OO)", RAIZ / "python/grafo.py", "#", r"^\s*def\s+"),
        ("Python (orquestrador)", RAIZ / "main.py", "#", r"^\s*def\s+"),
        ("Python (integracao)", RAIZ / "integracao.py", "#", r"^\s*def\s+"),
        ("Prolog (nucleo)", RAIZ / "prolog/nucleo.pl", "%", r"^[a-z_][a-zA-Z0-9_]*\("),
        ("Prolog (camada JSON)", RAIZ / "prolog/modulo.pl", "%", r"^[a-z_][a-zA-Z0-9_]*\("),
        ("Common Lisp (modulo)", RAIZ / "lisp/modulo.lisp", ";", r"^\s*\(defun\s+"),
    ]

    print("=== 1. LINHAS DE CODIGO E FUNCOES/PREDICADOS ===")
    print(f"{'Modulo':<25} | {'Total':>6} | {'Codigo':>6} | {'Funcoes/Regras':>14}")
    print("-" * 62)
    for nome, arq, comm, regex in arquivos:
        if arq.exists():
            tot, cod = contar_linhas(arq, comm)
            qtd = contar_padrao(arq, regex)
            print(f"{nome:<25} | {tot:>6} | {cod:>6} | {qtd:>14}")

    print("\n=== 2. QUANTIDADE DE TESTES ===")
    testes_py = 0
    for arq in sorted((RAIZ / "tests").glob("test_*.py")):
        n = contar_padrao(arq, r"^\s*def\s+test_")
        testes_py += n
        print(f"  {arq.name}: {n} testes")
    testes_pl = contar_padrao(RAIZ / "prolog/testes.pl", r"^\s*test\(")
    print(f"  prolog/testes.pl: {testes_pl} testes")
    print(f"  TOTAL: {testes_py + testes_pl} testes")

    print("\n=== 3. TEMPO MEDIO DE EXECUCAO (5 CASOS POR COMANDO, 3 REPETICOES CADA) ===")
    casos = {
        "grau (Python)": [
            ["grau", "1", "9"],
            ["grau", "1", "48"],
            ["grau", "2", "15"],
            ["grau", "5", "30"],
            ["grau", "10", "60"],
        ],
        "comuns (Python + Lisp)": [
            ["comuns", "1", "2"],
            ["comuns", "1", "48"],
            ["comuns", "3", "10"],
            ["comuns", "5", "20"],
            ["comuns", "12", "35"],
        ],
        "sugerir (Python + Prolog + Lisp)": [
            ["sugerir", "1"],
            ["sugerir", "2"],
            ["sugerir", "5"],
            ["sugerir", "10"],
            ["sugerir", "20"],
        ],
    }

    for titulo, lista_casos in casos.items():
        medias = []
        print(f"\n{titulo}:")
        for c in lista_casos:
            ms = medir_comando(c, repeticoes=3)
            medias.append(ms)
            print(f"  {' '.join(c):<16} -> {ms:7.1f} ms")
        media_geral = sum(medias) / len(medias)
        print(f"  Media dos 5 casos -> {media_geral:7.1f} ms")


if __name__ == "__main__":
    main()
