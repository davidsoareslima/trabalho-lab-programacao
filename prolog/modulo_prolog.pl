:- use_module(library(http/json)).

amigo(ana,      bruno).
amigo(ana,      carla).
amigo(bruno,    carla).
amigo(bruno,    diego).
amigo(carla,    diego).
amigo(carla,    elena).
amigo(diego,    elena).
amigo(diego,    fabio).
amigo(elena,    fabio).
amigo(elena,    gabriela).
amigo(fabio,    gabriela).
amigo(fabio,    heitor).
amigo(gabriela, heitor).
amigo(gabriela, igor).
amigo(heitor,   igor).
amigo(heitor,   julia).
amigo(igor,     julia).
amigo(igor,     kaique).
amigo(julia,    kaique).
amigo(julia,    larissa).
amigo(kaique,   larissa).
amigo(kaique,   marcos).
amigo(larissa,  marcos).
amigo(larissa,  nina).
amigo(marcos,   nina).
amigo(marcos,   otavio).
amigo(nina,     otavio).
amigo(nina,     paula).
amigo(otavio,   paula).
amigo(otavio,   quiteria).
amigo(paula,    quiteria).
amigo(ana,      carla).
amigo(bruno,    gil).
amigo(gil,      ana).
amigo(carla,    nina).
amigo(gil,      elena).
amigo(diego,    sofia).
amigo(sofia,    fabio).
amigo(elena,    sofia).
amigo(calebe,   ana).
amigo(gil,      heitor).
amigo(gabriela, calebe).
amigo(gil,      igor).
amigo(heitor,   sofia).
amigo(bruna,    julia).
amigo(caio,     ana).
amigo(luan,     kaique).
amigo(ana,      kaique).
amigo(julia,    caio).
amigo(luan,     larissa).
amigo(kaique,   bel).
amigo(cris,     marcos).
amigo(luan,     nina).
amigo(ana,      nina).
amigo(cris,     otavio).
amigo(nina,     luan).
amigo(luan,     paula).
amigo(caio,     paula).
amigo(otavio,   cris).
amigo(cris,     quiteria).


% amigo_de_amigo(+Usuario, ?Candidato)
% Candidato é amigo de um amigo de Usuario, não é o próprio
% Usuario e ainda não é amigo direto.
amigo_de_amigo(Usuario, Candidato) :-
    amigo(Usuario, Amigo),
    amigo(Amigo, Candidato),
    Candidato \= Usuario,
    \+ amigo(Usuario, Candidato).

% sugestao(+Usuario, -ListaOrdenada)
% Usa findall/3 (coleta soluções) + sort/2 (remove duplicatas e ordena).
sugestao(Usuario, ListaOrdenada) :-
    findall(C, amigo_de_amigo(Usuario, C), Lista),
    sort(Lista, ListaOrdenada).

% PONTO DE ENTRADA: JSON via stdin/stdout
main :-
    json_read_dict(current_input, Comando, [value_string_as(atom)]),
    (  get_dict(comando, Comando, sugerir),
       get_dict(usuario, Comando, Usuario) ->
        sugestao(Usuario, Sugestoes),
        Resposta = _{status: ok, usuario: Usuario, sugestoes: Sugestoes}
    ;  Resposta = _{status: erro, mensagem: "Comando desconhecido"}
    ),
    json_write_dict(current_output, Resposta),
    nl,
    halt.