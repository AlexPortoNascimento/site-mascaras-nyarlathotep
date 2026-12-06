(function () {
  'use strict';

  // A data da próxima sessão vem do banco: o template home.html a coloca no
  // atributo data-proxima do elemento #countdown (formato AAAA-MM-DDTHH:MM:SS).

  function pad(n) {
    return String(n).padStart(2, '0');
  }

  function calcularDiferenca(alvo) {
    const diff = alvo.getTime() - Date.now();

    if (diff <= 0) {
      return { dias: 0, horas: 0, minutos: 0, segundos: 0, expirou: true };
    }

    const total    = Math.floor(diff / 1000);
    const dias     = Math.floor(total / 86400);
    const horas    = Math.floor((total % 86400) / 3600);
    const minutos  = Math.floor((total % 3600) / 60);
    const segundos = total % 60;

    return { dias, horas, minutos, segundos, expirou: false };
  }

  function atualizarDOM(dados) {
    const elDias     = document.getElementById('countdown-dias');
    const elHoras    = document.getElementById('countdown-horas');
    const elMinutos  = document.getElementById('countdown-minutos');
    const elSegundos = document.getElementById('countdown-segundos');
    const elMensagem = document.getElementById('countdown-mensagem');
    const elWidget   = document.getElementById('countdown');

    if (!elDias) return;

    if (dados.expirou) {
      elDias.textContent     = '00';
      elHoras.textContent    = '00';
      elMinutos.textContent  = '00';
      elSegundos.textContent = '00';

      if (elWidget) elWidget.classList.add('countdown--expirado');

      if (elMensagem) {
        elMensagem.textContent = '⚠ A sessão já ocorreu ou está em andamento.';
        elMensagem.style.color = 'var(--cor-sangue)';
      }

      return;
    }

    elDias.textContent     = pad(dados.dias);
    elHoras.textContent    = pad(dados.horas);
    elMinutos.textContent  = pad(dados.minutos);
    elSegundos.textContent = pad(dados.segundos);

    if (elWidget)   elWidget.classList.remove('countdown--expirado');
    if (elMensagem) elMensagem.textContent = '';
  }

  function iniciarContagem() {
    const elWidget = document.getElementById('countdown');
    if (!elWidget || !document.getElementById('countdown-dias')) return;

    const proxima = elWidget.getAttribute('data-proxima');
    if (!proxima) {
      const elMensagem = document.getElementById('countdown-mensagem');
      if (elMensagem) {
        elMensagem.textContent = 'Cadastre a próxima sessão em Crônicas para iniciar a contagem.';
      }
      return;
    }

    const dataAlvo = new Date(proxima);

    if (isNaN(dataAlvo.getTime())) {
      console.error('[countdown.js] Data inválida em data-proxima:', proxima);
      return;
    }

    atualizarDOM(calcularDiferenca(dataAlvo));

    const intervalo = setInterval(function () {
      const dados = calcularDiferenca(dataAlvo);
      atualizarDOM(dados);

      if (dados.expirou) {
        clearInterval(intervalo);
      }
    }, 1000);
  }

  document.addEventListener('DOMContentLoaded', iniciarContagem);
})();
