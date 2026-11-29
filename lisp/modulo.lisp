
;; Execução a partir da raiz do projeto:
;; sbcl --script lisp/modulo.lisp

(load "~/quicklisp/setup.lisp")

(let ((*standard-output* *error-output*))
  (ql:quickload :yason))

;; Cria respostas de erro em uma tabela hash porque o Yason
;; consegue converter essa estrutura diretamente para JSON.
(defun criar-resposta-erro (codigo mensagem)
  (let ((resposta (make-hash-table :test 'equal)))
    (setf (gethash "status" resposta) "erro")
    (setf (gethash "codigo" resposta) codigo)
    (setf (gethash "mensagem" resposta) mensagem)
    resposta))

;; Verifica se a lista contém somente inteiros antes das operações.
;; O filtro permite rejeitar IDs inválidos antes de realizar comparações numéricas.
(defun lista-de-inteiros-p (lista)
  (and (listp lista)
       (equal lista (remove-if-not #'integerp lista))))

;; Conta os elementos sem utilizar laços ou alterar a lista recebida.
;; A recursão termina quando não existem mais elementos para percorrer.
(defun contar-elementos-recursivo (lista)
  (if (null lista)
      0
      (+ 1 (contar-elementos-recursivo (cdr lista)))))

;; Percorre a primeira lista e guarda os elementos que também estão na segunda.
;; A recursão com car e cdr permite percorrer as listas sem modificar seus conteúdos.
(defun intersecao-recursiva (lista-a lista-b)
  (if (null lista-a)
      nil
      (if (member (car lista-a) lista-b)
          (cons (car lista-a)
                (intersecao-recursiva (cdr lista-a) lista-b))
          (intersecao-recursiva (cdr lista-a) lista-b))))

;; Insere um número na posição correta de uma lista ordenada.
;; O uso de cons cria uma nova lista, evitando modificar o acumulador recebido.
(defun inserir-ordenado (numero lista)
  (cond
    ((null lista)
     (list numero))

    ((= numero (car lista))
     lista)

    ((< numero (car lista))
     (cons numero lista))

    (t
     (cons (car lista)
           (inserir-ordenado numero (cdr lista))))))

;; Encontra os amigos em comum e organiza os IDs em ordem crescente.
;; O reduce acumula os resultados usando inserir-ordenado, sem precisar de sort destrutivo.
(defun amigos-em-comum (lista-a lista-b)
  (reduce
    (lambda (acumulador amigo)
      (inserir-ordenado amigo acumulador))
    (intersecao-recursiva lista-a lista-b)
    :initial-value nil))

;; Processa um candidato e calcula suas conexões em comum com o usuário.
;; A contagem recursiva mantém a mesma lógica funcional utilizada na interseção.
(defun processar-candidato (amigos-usuario candidato)
  (let* ((id (gethash "id" candidato))
         (amigos (gethash "amigos" candidato))
         (em-comum (amigos-em-comum amigos-usuario amigos))
         (quantidade (contar-elementos-recursivo em-comum))
         (resultado (make-hash-table :test 'equal)))

    (setf (gethash "id" resultado) id)
    (setf (gethash "em_comum" resultado)
          (if em-comum em-comum #()))
    (setf (gethash "quantidade" resultado) quantidade)

    resultado))

;; Calcula os dados de todos os candidatos e organiza o ranking.
;; O mapcar cria uma lista nova, permitindo usar stable-sort sem alterar a entrada original.
(defun ranquear-sugestoes (amigos-usuario candidatos)
  (let ((ranking
          (mapcar
            (lambda (candidato)
              (processar-candidato amigos-usuario candidato))
            candidatos)))

    ;; Primeiro ficam os candidatos com mais amigos em comum.
    ;; Em caso de empate, o menor ID vem primeiro.
    (stable-sort
      ranking
      (lambda (a b)
        (if (= (gethash "quantidade" a)
               (gethash "quantidade" b))
            (< (gethash "id" a)
               (gethash "id" b))
            (> (gethash "quantidade" a)
               (gethash "quantidade" b)))))))

;; Identifica a operação solicitada e verifica os dados recebidos.
;; O segundo valor de gethash diferencia um campo ausente de uma lista vazia válida.
(defun executar-operacao (dados)
  (let ((operacao (gethash "operacao" dados)))

    (cond
      ((null operacao)
       (criar-resposta-erro
         "OPERACAO_DESCONHECIDA"
         "A operacao nao foi informada."))

      ((equal operacao "amigos_em_comum")
       (let ((lista-a (gethash "amigos_a" dados))
             (lista-b (gethash "amigos_b" dados)))

         (if (and (nth-value 1 (gethash "amigos_a" dados))
                  (nth-value 1 (gethash "amigos_b" dados))
                  (lista-de-inteiros-p lista-a)
                  (lista-de-inteiros-p lista-b))

             (let* ((em-comum (amigos-em-comum lista-a lista-b))
                    (resultado (make-hash-table :test 'equal))
                    (resposta (make-hash-table :test 'equal)))

               (setf (gethash "em_comum" resultado)
                     (if em-comum em-comum #()))

               (setf (gethash "quantidade" resultado)
                     (contar-elementos-recursivo em-comum))

               (setf (gethash "status" resposta) "ok")
               (setf (gethash "resultado" resposta) resultado)

               resposta)

             (criar-resposta-erro
               "ENTRADA_INCOMPLETA"
               "As listas amigos_a e amigos_b devem ser informadas."))))

      ((equal operacao "ranquear_sugestoes")
       (let ((amigos-usuario (gethash "amigos_usuario" dados))
             (candidatos (gethash "candidatos" dados)))

         (if (and (nth-value 1 (gethash "amigos_usuario" dados))
                  (nth-value 1 (gethash "candidatos" dados))
                  (lista-de-inteiros-p amigos-usuario)
                  (listp candidatos)
                  (every
                    (lambda (candidato)
                      (and (hash-table-p candidato)
                           (integerp (gethash "id" candidato))
                           (nth-value 1 (gethash "amigos" candidato))
                           (lista-de-inteiros-p
                             (gethash "amigos" candidato))))
                    candidatos))

             (let* ((ranking (ranquear-sugestoes amigos-usuario candidatos))
                    (resultado (make-hash-table :test 'equal))
                    (resposta (make-hash-table :test 'equal)))

               (setf (gethash "ranking" resultado)
                     (if ranking ranking #()))

               (setf (gethash "status" resposta) "ok")
               (setf (gethash "resultado" resposta) resultado)

               resposta)

             (criar-resposta-erro
               "ENTRADA_INCOMPLETA"
               "Informe amigos_usuario e candidatos com dados validos."))))

      (t
       (criar-resposta-erro
         "OPERACAO_DESCONHECIDA"
         "A operacao informada nao e reconhecida.")))))

;; Interpreta o JSON recebido e encaminha os dados para a operação correspondente.
;; O handler-case transforma erros de interpretação em respostas JSON, evitando crashes.
(defun processar-entrada (entrada)
  (handler-case
      (let ((dados (yason:parse entrada)))
        (if (hash-table-p dados)
            (executar-operacao dados)
            (criar-resposta-erro
              "JSON_INVALIDO"
              "A entrada deve ser um objeto JSON.")))

    (error ()
      (criar-resposta-erro
        "JSON_INVALIDO"
        "Nao foi possivel interpretar o JSON informado."))))

;; Lê uma linha de entrada e escreve somente uma resposta JSON.
;; A separação da saída evita que mensagens de depuração interfiram na comunicação com Python.
(let ((entrada (read-line nil nil)))
  (let ((resposta
          (if entrada
              (processar-entrada entrada)
              (criar-resposta-erro
                "JSON_INVALIDO"
                "Nenhuma entrada foi informada."))))

    (format t "~a~%"
            (yason:with-output-to-string* ()
              (yason:encode resposta)))))
