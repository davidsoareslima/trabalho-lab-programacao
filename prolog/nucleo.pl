% ============================================================
% nucleo.pl - Lógica do paradigma lógico
% ============================================================

% 1) amigo/3 (A amizade vale nos dois sentidos)
amigo(U1, U2, Conexoes) :- member([U1, U2], Conexoes).
amigo(U1, U2, Conexoes) :- member([U2, U1], Conexoes).

% 2) amigo_de_amigo/3
amigo_de_amigo(Usuario, Candidato, Conexoes) :-
    amigo(Usuario, Intermediario, Conexoes),
    amigo(Intermediario, Candidato, Conexoes),
    Candidato \= Usuario,
    \+ amigo(Usuario, Candidato, Conexoes).

% 3) candidatos/3 (Conexoes, Usuario, Lista)
%    Ordem dos argumentos conforme CONTRATO.md secao 3.1 e chamada em modulo.pl:
%    candidatos(Conexoes, Usuario, Lista)
candidatos(Conexoes, Usuario, Lista) :-
    findall(C, amigo_de_amigo(Usuario, C, Conexoes), Candidatos),
    sort(Candidatos, Lista).

% 4) alcanca/3 (Busca caminho com proteção contra loops/cycles)
alcanca(Origem, Destino, Conexoes) :-
    alcanca_aux(Origem, Destino, Conexoes, [Origem]).

alcanca_aux(Origem, Destino, Conexoes, _) :-
    amigo(Origem, Destino, Conexoes).

alcanca_aux(Origem, Destino, Conexoes, Visitados) :-
    amigo(Origem, Intermediario, Conexoes),
    \+ member(Intermediario, Visitados),
    alcanca_aux(Intermediario, Destino, Conexoes, [Intermediario|Visitados]).