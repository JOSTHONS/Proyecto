/**
 * Sistema de tooltips de ayuda.
 *
 * Uso:
 *   <label>Campo X <span class="help-icon" data-help="texto explicativo">?</span></label>
 *
 * Al pasar el mouse sobre el (?) aparece un tooltip con el texto.
 * En móvil, se activa con tap.
 */
(function () {
  'use strict';

  let tooltipEl = null;

  function crearTooltip() {
    if (tooltipEl) return tooltipEl;
    tooltipEl = document.createElement('div');
    tooltipEl.className = 'help-tooltip';
    tooltipEl.style.display = 'none';
    document.body.appendChild(tooltipEl);
    return tooltipEl;
  }

  function mostrarTooltip(icon) {
    const texto = icon.dataset.help;
    if (!texto) return;
    const tip = crearTooltip();
    tip.textContent = texto;
    tip.style.display = 'block';

    // Posicionar a la derecha del icon
    const rect = icon.getBoundingClientRect();
    const tipRect = tip.getBoundingClientRect();

    let left = rect.right + 8;
    let top = rect.top + (rect.height - tipRect.height) / 2;

    // Si no cabe a la derecha, ponerlo a la izquierda
    if (left + tipRect.width > window.innerWidth - 10) {
      left = rect.left - tipRect.width - 8;
    }
    // Si se sale por arriba/abajo, ajustar
    if (top < 8) top = 8;
    if (top + tipRect.height > window.innerHeight - 8) {
      top = window.innerHeight - tipRect.height - 8;
    }

    tip.style.left = (left + window.scrollX) + 'px';
    tip.style.top = (top + window.scrollY) + 'px';
  }

  function ocultarTooltip() {
    if (tooltipEl) tooltipEl.style.display = 'none';
  }

  document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('.help-icon').forEach(function (icon) {
      icon.addEventListener('mouseenter', () => mostrarTooltip(icon));
      icon.addEventListener('mouseleave', ocultarTooltip);
      icon.addEventListener('focus', () => mostrarTooltip(icon));
      icon.addEventListener('blur', ocultarTooltip);
      // Para móvil: tap toggle
      icon.addEventListener('click', function (e) {
        e.preventDefault();
        if (tooltipEl && tooltipEl.style.display === 'block') {
          ocultarTooltip();
        } else {
          mostrarTooltip(icon);
        }
      });
      icon.setAttribute('tabindex', '0');
      icon.setAttribute('role', 'button');
      icon.setAttribute('aria-label', 'Ayuda: ' + (icon.dataset.help || ''));
    });
  });
})();
