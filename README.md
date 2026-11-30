# Rede social: Python (OO) + Prolog (lógico) + Common Lisp (funcional)

Trabalho Final de Laboratório de Programação 2026/2 (UFMA) — Opção 3 (redes sociais).

## Comandos

    python3 main.py grau 1 9       # grau de separação entre dois usuários (Python)
    python3 main.py comuns 1 2     # amigos em comum (Python + Lisp)
    python3 main.py sugerir 1      # sugestões de novas conexões (Python + Prolog + Lisp)

Opções: `--mock` (módulos de mentira em Python, usados como gabarito), `--dados ARQ`, `--timeout S`.

Exemplo com gabarito:

    python3 main.py sugerir 1 --mock

## Execução isolada dos módulos

A partir da raiz do projeto:

    # Prolog
    echo '{"operacao": "amigos_de_amigos", "usuario": 1, "conexoes": [[1,2],[1,3],[2,4],[3,5]]}' | swipl -q -g main -t halt prolog/modulo.pl

    # Common Lisp
    echo '{"operacao": "amigos_em_comum", "amigos_a": [2,3,4], "amigos_b": [3,4,9]}' | sbcl --script lisp/modulo.lisp

## Estrutura

    main.py                 ponto de entrada único e Orquestrador
    integracao.py           fronteira com os módulos externos (subprocess, validação, erros)
    mocks.py                módulos de mentira que seguem o contrato (gabarito)
    CONTRATO.md             contrato JSON v1.0 entre os módulos
    python/grafo.py         classes Usuario e Grafo + BFS (Parte A)
    prolog/modulo.pl        camada de entrada/saída JSON do Prolog
    prolog/nucleo.pl        regras lógicas de amizade, candidatos e alcance (Parte B)
    prolog/testes.pl        testes unitários em plunit (Parte B)
    lisp/modulo.lisp        funções puras de interseção e ranking + camada JSON (Parte C)
    data/rede.json          dataset fictício: 60 usuários, 150 conexões
    data/gerar_dataset.py   regenera o dataset (semente fixa)
    tests/                  testes automatizados (Python, Lisp e integração)
    metricas/               scripts e resultados de métricas

## Testes

    python3 -m unittest discover -s tests -v

## Versões das ferramentas

Ambiente de integração e testes (macOS Apple Silicon):

| Ferramenta | Versão |
|---|---|
| Python | 3.15.2 |
| SWI-Prolog | 11.0.1 (arm64-darwin) |
| SBCL | 2.6.10 |
| Gerenciador / Lib JSON (Lisp) | Quicklisp + Yason |

## Divisão da equipe

- **Parte A (Python — OO):** `martinscarloseduardo26-lab` — `python/grafo.py` e `tests/test_grafo_parte_a.py`.
- **Parte B (Prolog — Lógico):** Samira Araujo — `prolog/nucleo.pl` e `prolog/testes.pl`.
- **Parte C (Common Lisp — Funcional):** `annaaires-make` — `lisp/modulo.lisp` e `tests/test_lisp.py`.
- **Parte D (Integração e Orquestração):** David Soares Lima — `main.py`, `integracao.py`, `mocks.py`, `CONTRATO.md`, `data/rede.json`, `README.md`, `metricas/` e testes de integração.

## Declaração de uso de IA

Ferramentas de inteligência artificial foram utilizadas apenas como apoio pontual para tirar dúvidas, revisar documentação e auxiliar na estruturação inicial. Todo o código, a integração e os testes foram desenvolvidos, revisados, editados e validados pela equipe no ambiente local.
