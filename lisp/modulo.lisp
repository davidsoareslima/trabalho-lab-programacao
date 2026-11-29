
(load "~/quicklisp/setup.lisp")

(let ((*standard-output* *error-output*))
  (ql:quickload :yason))

(defun criar-resposta-erro (codigo mensagem)
  (let ((resposta (make-hash-table :test 'equal)))
    (setf (gethash "status" resposta) "erro")
    (setf (gethash "codigo" resposta) codigo)
    (setf (gethash "mensagem" resposta) mensagem)
    resposta))

(defun amigos-em-comum (lista-a lista-b)
  (sort
    (remove-duplicates
      (remove-if-not
        (lambda (amigo)
          (member amigo lista-b))
        (copy-list lista-a)))
    #'<))

(defun quantidade-em-comum (lista-a lista-b)
  (length (amigos-em-comum lista-a lista-b)))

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

(defun ranquear-sugestoes (amigos-usuario candidatos)
  (let ((ranking
          (mapcar
            (lambda (candidato)
              (processar-candidato amigos-usuario candidato))
            candidatos)))

    (stable-sort
      ranking
      (lambda (a b)
        (if (= (gethash "quantidade" a)
               (gethash "quantidade" b))
            (< (gethash "id" a)
               (gethash "id" b))
            (> (gethash "quantidade" a)
               (gethash "quantidade" b)))))))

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
         (listp lista-a)
         (listp lista-b))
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
         (listp amigos-usuario)
         (listp candidatos)
         (every
           (lambda (candidato)
             (and (hash-table-p candidato)
                  (integerp (gethash "id" candidato))
                  (nth-value 1 (gethash "amigos" candidato))
                  (listp (gethash "amigos" candidato))))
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

;; Leitura e processamento da entrada JSON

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
