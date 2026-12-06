(function () {
  'use strict';
  document.addEventListener('submit', function (evento) {
    const form = evento.target;
    const mensagem = form.getAttribute('data-confirmar');
    if (mensagem && !window.confirm(mensagem)) {
      evento.preventDefault();
    }
  });
})();
