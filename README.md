# Rede social: Python (OO) + Prolog (lógico) + Common Lisp (funcional)

Trabalho Final de Laboratório de Programação 2026/2 — Opção 3 (redes sociais).

## Comandos

```
python main.py grau 1 9       # grau de separação entre dois usuários
python main.py comuns 1 2     # amigos em comum
python main.py sugerir 1      # sugestões de novas conexões
```

Opções: `--mock` (módulos de mentira em Python), `--dados ARQ`, `--timeout S`.

Sem `--mock`, o sistema chama o Prolog e o Lisp de verdade. Enquanto os módulos não existirem, use `--mock`:

```
python main.py sugerir 1 --mock
```

## Estrutura

```
main.py            ponto de entrada único e Orquestrador
integracao.py      fronteira com os módulos externos (subprocess, validação, erros)
mocks.py           módulos de mentira que seguem o contrato
CONTRATO.md        contrato JSON (leitura obrigatória para A, B e C)
python/grafo.py    Grafo, Usuario e BFS (PLACEHOLDER: o A substitui/expande)
prolog/modulo.pl   módulo lógico (B)
lisp/modulo.lisp   módulo funcional (C)
data/rede.json     dataset fictício: 60 usuários, 150 conexões
data/gerar_dataset.py   regenera o dataset (semente fixa)
tests/             testes da integração
metricas/          scripts de métricas
```

## Testes

```
python -m unittest discover -s tests -v
```

## Versões das ferramentas

Versões registradas conforme o ambiente utilizado para desenvolver e testar cada módulo.

| Ferramenta | Versão |
|---|---|
| Python | 3.14.2 |
| SWI-Prolog | Não instalado neste ambiente |
| SBCL | 2.2.9.debian |
| Lib JSON (Lisp) | Yason 0.8.3 |

## Divisão da equipe

_Preencher: quem é responsável por qual módulo (consta no relatório)._

## Declaração de uso de IA

_Obrigatória no relatório. Registrar aqui as partes que tiveram apoio de IA e o papel da equipe na revisão._
