:- use_module(library(plunit)).
:- consult('modulo_prolog.pl').

:- begin_tests(sugestoes).

test(sugestao_ana_nao_inclui_amigos_diretos) :-
    sugestao(ana, S),
    assertion(\+ member(bruno,  S)),
    assertion(\+ member(carla,  S)).

test(sugestao_ana_inclui_diego) :-
    sugestao(ana, S),
    assertion(member(diego, S)).

test(usuario_inexistente_retorna_lista_vazia) :-
    sugestao(usuario_inexistente, S),
    assertion(S == []).

:- end_tests(sugestoes).