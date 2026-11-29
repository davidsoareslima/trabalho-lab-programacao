
(load "~/quicklisp/setup.lisp")

(let ((*standard-output* *error-output*))
  (ql:quickload :yason))

;; Cria uma resposta padronizada para informar erros ao Python.
;; O hash-table permite organizar os campos da resposta em JSON.
(defun criar-resposta-erro (codigo mensagem)
  (let ((resposta (make-hash-table :test 'equal)))
    (setf (gethash "status" resposta) "erro")
    (setf (gethash "codigo" resposta) codigo)
    (setf (gethash "mensagem" resposta) mensagem)
    resposta))

;; Verifica se todos os elementos da lista são números inteiros.
;; O remove-if-not funciona como filtro, mantendo apenas os IDs válidos.
(defun lista-de-inteiros-p (lista)
  (and (listp lista)
       (= (length lista)
          (length (remove-if-not #'integerp lista)))))

;; Percorre a primeira lista e guarda os elementos que também estão na segunda.
;; A recursão com car e cdr substitui a necessidade de utilizar laços de repetição.
(defun intersecao-recursiva (lista-a lista-b)
  (if (null lista-a)
      nil
      (if (member (car lista-a) lista-b)
          (cons (car lista-a)
                (intersecao-recursiva (cdr lista-a) lista-b))
          (intersecao-recursiva (cdr lista-a) lista-b))))

;; Insere um número na posição correta de uma lista ordenada.
;; Se o número já existir, ele não será inserido novamente.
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
;; O reduce utiliza inserir-ordenado para construir uma nova lista sem repetidos.
(defun amigos-em-comum (lista-a lista-b)
  (reduce
    (lambda (acumulador amigo)
      (inserir-ordenado amigo acumulador))
    (intersecao-recursiva lista-a lista-b)
    :initial-value nil))

;; Processa um candidato e calcula suas conexões em comum com o usuário.
;; O resultado é armazenado em um hash-table para facilitar a conversão para JSON.
(defun processar-candidato (amigos-usuario candidato)
  (let* ((id (gethash "id" candidato))
         (amigos (gethash "amigos" candidato))
         (em-comum (amigos-em-comum amigos-usuario amigos))
         (quantidade (length em-comum))
         (resultado (make-hash-table :test 'equal)))

    (setf (gethash "id" resultado) id)
    (setf (gethash "em_comum" resultado)
          (if em-comum em-comum #()))
    (setf (gethash "quantidade" resultado) quantidade)

    resultado))

;; Calcula os dados de todos os candidatos e organiza o ranking.
;; O mapcar cria uma lista de resultados sem modificar a lista original de candidatos.
(defun ranquear-sugestoes (amigos-usuario candidatos)
  (let ((ranking
          (mapcar
            (lambda (candidato)
              (processar-candidato amigos-usuario candidato))
            candidatos)))

    ;; O stable-sort ordena pela quantidade e usa o ID para desempatar.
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
;; O segundo valor de gethash permite diferenciar um campo ausente de um campo existente.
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
                     (length em-comum))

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
;; O handler-case evita que uma entrada malformada interrompa a execução do módulo.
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
;; Isso mantém a comunicação com o módulo Python no formato definido pelo contrato.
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
