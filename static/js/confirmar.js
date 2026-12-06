(function () {
  'use strict';

  // Pede confirmação antes de enviar formulários com o atributo data-confirmar
  // (usado nos botões de remover). Se o usuário cancelar, o POST não é enviado.
  document.addEventListener('submit', function (evento) {
    const form = evento.target;
    const mensagem = form.getAttribute('data-confirmar');
    if (mensagem && !window.confirm(mensagem)) {
      evento.preventDefault();
    }
  });
})();
