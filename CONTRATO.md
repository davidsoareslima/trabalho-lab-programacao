# Contrato JSON entre os módulos — versão 1.0

Este é o combinado oficial entre os módulos Python, Prolog e Lisp. **Não mude nada aqui sem avisar a equipe toda**: se um campo muda, o módulo dos outros quebra.

Responsável pela manutenção deste arquivo: D (integração).

## 1. Regras gerais

- **Codificação:** UTF-8.
- **Entrada:** o módulo lê **uma linha** de JSON no stdin.
- **Saída:** o módulo escreve **uma linha** de JSON no stdout, **e nada mais**. Qualquer `print` de depuração vai para o **stderr**. Se o stdout tiver algo além do JSON, o Python rejeita a resposta (`RESPOSTA_INVALIDA`).
- **Identificadores:** usuários são identificados por `id` **inteiro** (1, 2, 3, ...).
- **Amizade é simétrica:** a conexão `[1, 2]` significa que 1 é amigo de 2 e 2 é amigo de 1. A lista `conexoes` traz cada par **uma vez só**, com o menor id primeiro.
- **Listas de ids sempre em ordem crescente**, na entrada e na saída (exceto o `ranking`, que tem ordem própria, descrita abaixo). Isso deixa as respostas previsíveis e testáveis.
- **Todo módulo responde com `status`:**
  - sucesso: `{"status": "ok", "resultado": {...}}`
  - erro: `{"status": "erro", "codigo": "...", "mensagem": "..."}`
- **Código de saída (exit code):** `0` sempre que o módulo conseguiu responder, **inclusive quando responde `status: "erro"`**. Código diferente de zero só para falha inesperada (crash). O Python trata os dois casos.

## 2. Como cada módulo é executado

A partir da raiz do projeto:

| Módulo | Arquivo | Comando |
|---|---|---|
| Prolog | `prolog/modulo.pl` | `swipl -q -g main -t halt prolog/modulo.pl` |
| Lisp | `lisp/modulo.lisp` | `sbcl --script lisp/modulo.lisp` |

- O arquivo Prolog precisa definir o predicado `main/0`, que lê a linha do stdin, processa e escreve a resposta.
- No Lisp, `--script` **não carrega o Quicklisp sozinho**. Quem fizer o módulo precisa carregar `~/quicklisp/setup.lisp` no começo do arquivo antes de usar uma lib de JSON.

**Testar seu módulo sozinho, sem o Python** (exemplo com o Prolog):

```
echo '{"operacao": "amigos_de_amigos", "usuario": 1, "conexoes": [[1,2],[1,3],[2,4],[3,5]]}' | swipl -q -g main -t halt prolog/modulo.pl
```

A resposta tem que ser exatamente a do exemplo da seção 3.1.

## 3. Operações

### 3.1 Prolog: `amigos_de_amigos`

Devolve os amigos de amigos do usuário que **não** são amigos diretos dele e **não** são ele mesmo. Usado no comando `sugerir`.

Entrada:
```json
{"operacao": "amigos_de_amigos", "usuario": 1, "conexoes": [[1,2],[1,3],[2,4],[3,5]]}
```
Saída:
```json
{"status": "ok", "resultado": {"usuario": 1, "candidatos": [4, 5]}}
```
- `candidatos` em ordem crescente, sem repetição.
- Usuário sem amigos (ou que não aparece em `conexoes`) **não é erro**: devolve `"candidatos": []`.

### 3.2 Lisp: `amigos_em_comum`

Interseção de duas listas de amigos. Usado no comando `comuns`.

Entrada:
```json
{"operacao": "amigos_em_comum", "amigos_a": [2,3,4], "amigos_b": [3,4,9]}
```
Saída:
```json
{"status": "ok", "resultado": {"em_comum": [3,4], "quantidade": 2}}
```
- `em_comum` em ordem crescente, sem repetição; `quantidade` é o tamanho de `em_comum` (o Python confere).
- Listas vazias não são erro: devolve `"em_comum": []` e `"quantidade": 0`.

### 3.3 Lisp: `ranquear_sugestoes`

Ordena os candidatos pelo número de amigos em comum com o usuário. Usado no comando `sugerir`.

Entrada:
```json
{"operacao": "ranquear_sugestoes",
 "amigos_usuario": [2,3],
 "candidatos": [{"id": 4, "amigos": [2]},
                {"id": 5, "amigos": [3,2]}]}
```
Saída:
```json
{"status": "ok", "resultado": {"ranking": [
  {"id": 5, "em_comum": [2,3], "quantidade": 2},
  {"id": 4, "em_comum": [2],   "quantidade": 1}]}}
```
- **Ordem do `ranking`:** maior `quantidade` primeiro; em empate, **menor `id` primeiro**.
- `em_comum` de cada item em ordem crescente (note que na entrada `amigos` pode vir fora de ordem; a saída não).
- Todos os candidatos da entrada aparecem no ranking, mesmo com `quantidade` 0.

## 4. Erros

```json
{"status": "erro", "codigo": "OPERACAO_DESCONHECIDA", "mensagem": "texto livre para humanos"}
```

**Códigos que os módulos (Prolog e Lisp) devem devolver:**

| Código | Quando |
|---|---|
| `JSON_INVALIDO` | a linha de entrada não é um JSON válido |
| `OPERACAO_DESCONHECIDA` | campo `operacao` ausente ou que o módulo não conhece |
| `ENTRADA_INCOMPLETA` | falta algum campo obrigatório da operação, ou ele tem tipo errado |

**Códigos que só o orquestrador Python gera** (os módulos nunca devolvem estes):

| Código | Quando |
|---|---|
| `USUARIO_INEXISTENTE` | o id pedido na linha de comando não existe no dataset |
| `DADOS_INVALIDOS` | `data/rede.json` ilegível ou com formato errado |
| `MODULO_INDISPONIVEL` | `swipl` ou `sbcl` não encontrado |
| `MODULO_TIMEOUT` | o módulo não respondeu dentro do limite (padrão: 10 s) |
| `MODULO_FALHOU` | o processo terminou com código de saída diferente de zero |
| `RESPOSTA_INVALIDA` | saída vazia, não é JSON, tem lixo além do JSON, sem `status`, ou com tipos que violam este contrato |

## 5. Fluxo dos comandos

| Comando | Fluxo |
|---|---|
| `grau A B` | Python (BFS no `Grafo`). Não usa Prolog nem Lisp. |
| `comuns A B` | Python pega os amigos de A e de B → Lisp `amigos_em_comum` → Python imprime. |
| `sugerir U` | Python manda as conexões → Prolog `amigos_de_amigos` → Python monta os amigos de cada candidato → Lisp `ranquear_sugestoes` → Python imprime. |

## 6. Histórico de mudanças

- **1.0** — versão inicial.
