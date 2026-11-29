%%%% modulo.pl -- CAMADA DE ENTRADA E SAIDA do modulo Prolog.
%%%%
%%%% Esta parte so LE o JSON, chama o nucleo (nucleo.pl) e ESCREVE o JSON.
%%%% Ela ja vem pronta. Quem escreve a logica (fatos, regras, recursao) e voce,
%%%% em nucleo.pl.
%%%%
%%%% Rodar (a partir da raiz do projeto):
%%%%   swipl -q -g main -t halt prolog/modulo.pl < entrada.json
%%%%
%%%% Contrato (ver CONTRATO.md, secao 3.1):
%%%%   entrada: {"operacao":"amigos_de_amigos","usuario":1,"conexoes":[[1,2],[1,3]]}
%%%%   saida:   {"status":"ok","resultado":{"usuario":1,"candidatos":[...]}}
%%%%
%%%% Obs.: so caracteres ASCII (sem acentos) nos arquivos .pl deste modulo.

% A biblioteca de JSON mudou de nome entre versoes do SWI-Prolog:
% as novas tem library(json); as antigas, library(http/json).
:- if(exists_source(library(json))).
:- use_module(library(json)).
:- else.
:- use_module(library(http/json)).
:- endif.

% O nucleo fica no mesmo diretorio deste arquivo.
:- consult(nucleo).

%% main
%  Le UMA entrada JSON do stdin, processa e escreve UMA resposta JSON no stdout.
%  Nada alem do JSON pode ir para o stdout: mensagens de depuracao vao para
%  user_error (use format(user_error, ...)).
main :-
    (   catch(json_read_dict(user_input, Entrada), _, fail)
    ->  processar(Entrada, Resposta)
    ;   erro('JSON_INVALIDO', "entrada nao e um JSON valido", Resposta)
    ),
    json_write_dict(current_output, Resposta, [width(0)]),
    nl.

%% erro(+Codigo, +Mensagem, -Resposta)
%  Monta a resposta de erro do contrato. Mensagens sem acento nem aspas.
erro(Codigo, Mensagem, _{status: "erro", codigo: Codigo, mensagem: Mensagem}).

%% processar(+Entrada, -Resposta)
processar(Entrada, Resposta) :-
    (   \+ is_dict(Entrada)
    ->  erro('ENTRADA_INCOMPLETA', "a entrada deve ser um objeto JSON", Resposta)
    ;   get_dict(operacao, Entrada, Operacao)
    ->  executar(Operacao, Entrada, Resposta)
    ;   erro('OPERACAO_DESCONHECIDA', "operacao ausente ou desconhecida", Resposta)
    ).

% A operacao chega como string do JSON ("..."), por isso comparamos com string.
executar("amigos_de_amigos", Entrada, Resposta) :-
    !,
    op_amigos_de_amigos(Entrada, Resposta).
executar(_, _, Resposta) :-
    erro('OPERACAO_DESCONHECIDA', "operacao ausente ou desconhecida", Resposta).

%% op_amigos_de_amigos(+Entrada, -Resposta)
%  Valida os campos e chama candidatos/3 do nucleo. Usuario sem amigos NAO e
%  erro: devolve lista vazia.
op_amigos_de_amigos(Entrada, Resposta) :-
    (   get_dict(usuario, Entrada, Usuario), integer(Usuario),
        get_dict(conexoes, Entrada, Conexoes), conexoes_validas(Conexoes)
    ->  candidatos(Conexoes, Usuario, Lista),
        Resposta = _{status: "ok",
                     resultado: _{usuario: Usuario, candidatos: Lista}}
    ;   erro('ENTRADA_INCOMPLETA',
             "faltam usuario (inteiro) e/ou conexoes (lista de pares)", Resposta)
    ).

%% conexoes_validas(+Conexoes)
%  Verdadeiro se Conexoes e uma lista de pares [Inteiro, Inteiro].
conexoes_validas(Conexoes) :-
    is_list(Conexoes),
    forall(member(Par, Conexoes), (Par = [A, B], integer(A), integer(B))).
