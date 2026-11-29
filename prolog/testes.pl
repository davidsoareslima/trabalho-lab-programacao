%%%% testes.pl -- testes do nucleo (plunit).
%%%% Rodar (na raiz do projeto): swipl -q -g run_tests -t halt prolog/testes.pl

:- use_module(library(plunit)).
:- consult(nucleo).

:- begin_tests(nucleo).

test(amizade_vale_nos_dois_sentidos, [nondet]) :-
    amigo(1, 2, [[1,2]]),
    amigo(2, 1, [[1,2]]).

test(nao_sao_amigos, [fail]) :-
    amigo(1, 3, [[1,2]]).

test(exemplo_do_contrato) :-
    candidatos([[1,2],[1,3],[2,4],[3,5]], 1, L),
    L == [4,5].

test(nao_sugere_amigo_direto) :-
    candidatos([[1,2],[1,3],[2,3]], 1, L),
    L == [].

test(nao_sugere_o_proprio_usuario) :-
    candidatos([[1,2]], 1, L),
    L == [].

test(usuario_sem_amigos_da_lista_vazia) :-
    candidatos([[1,2]], 9, L),
    L == [].

test(sem_repeticao) :-
    % 4 e alcancavel por dois caminhos (via 2 e via 3), mas aparece uma vez.
    candidatos([[1,2],[1,3],[2,4],[3,4]], 1, L),
    L == [4].

test(ordem_crescente_mesmo_com_conexoes_fora_de_ordem) :-
    candidatos([[1,9],[1,3],[9,7],[3,5]], 1, L),
    L == [5,7].

test(alcanca_por_caminho_longo, [nondet]) :-
    alcanca(1, 4, [[1,2],[2,3],[3,4]]).

test(alcanca_sem_caminho, [fail]) :-
    alcanca(1, 4, [[1,2],[3,4]]).

test(alcanca_termina_com_ciclo, [nondet]) :-
    % Ciclo 1-2-3-1: sem a lista de visitados isto nunca terminaria.
    alcanca(1, 3, [[1,2],[2,3],[3,1],[4,5]]),
    \+ alcanca(1, 5, [[1,2],[2,3],[3,1],[4,5]]).

:- end_tests(nucleo).