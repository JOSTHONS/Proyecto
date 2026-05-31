/**
 * Autollenado de dirección desde Código Postal.
 *
 * Llama a nuestro endpoint local /api/cp/<cp>, que internamente consulta
 * SEPOMEX vía Nitrostudio. Esto evita problemas de CORS y nos permite
 * cambiar de proveedor sin tocar el frontend.
 *
 * Uso:
 *   sepomexAutollenado({
 *     cpInput: document.getElementById('codigo_postal'),
 *     coloniaInput: document.getElementById('colonia'),
 *     ciudadInput: document.getElementById('ciudad'),
 *     feedbackEl: document.getElementById('cp-feedback'),
 *   });
 */

(function () {
  'use strict';

  async function consultarCP(cp) {
    const resp = await fetch('/api/cp/' + cp, {
      headers: { 'Accept': 'application/json' },
    });
    if (!resp.ok && resp.status !== 404) {
      throw new Error('HTTP ' + resp.status);
    }
    const data = await resp.json();
    if (!data.found) {
      throw new Error(data.mensaje || 'CP no encontrado');
    }
    return data;
  }

  function convertirEnSelect(input, opciones) {
    let select = input;
    if (input.tagName !== 'SELECT') {
      select = document.createElement('select');
      select.id = input.id;
      select.name = input.name;
      select.className = input.className;
      input.parentNode.replaceChild(select, input);
    }
    select.innerHTML = '';

    const def = document.createElement('option');
    def.value = '';
    def.textContent = '— Selecciona colonia —';
    select.appendChild(def);

    opciones.forEach(opt => {
      const o = document.createElement('option');
      o.value = opt;
      o.textContent = opt;
      select.appendChild(o);
    });

    const otra = document.createElement('option');
    otra.value = '__otra__';
    otra.textContent = 'Otra (escribir manualmente)';
    select.appendChild(otra);

    select.addEventListener('change', function () {
      if (select.value === '__otra__') {
        const inp = document.createElement('input');
        inp.type = 'text';
        inp.id = select.id;
        inp.name = select.name;
        inp.className = select.className;
        inp.placeholder = 'Captura la colonia';
        select.parentNode.replaceChild(inp, select);
        inp.focus();
      }
    });

    return select;
  }

  window.sepomexAutollenado = function ({
    cpInput, coloniaInput, ciudadInput, estadoInput, feedbackEl,
  }) {
    let lastCP = '';
    let timeoutId = null;

    async function intentar() {
      const cp = (cpInput.value || '').trim();
      if (cp.length !== 5 || cp === lastCP) return;
      if (!/^\d{5}$/.test(cp)) return;
      lastCP = cp;

      if (feedbackEl) {
        feedbackEl.textContent = 'Buscando CP...';
        feedbackEl.style.color = 'var(--text-subtle)';
      }

      try {
        const data = await consultarCP(cp);

        if (ciudadInput && !ciudadInput.value) {
          ciudadInput.value = data.ciudad || data.municipio || '';
        }
        if (estadoInput && !estadoInput.value) {
          estadoInput.value = data.estado || '';
        }

        if (coloniaInput && data.colonias && data.colonias.length) {
          coloniaInput = convertirEnSelect(coloniaInput, data.colonias);
        }

        if (feedbackEl) {
          feedbackEl.textContent = '✓ ' + (data.ciudad || data.municipio) +
                                   ', ' + data.estado +
                                   ' — ' + data.colonias.length +
                                   ' colonia(s)';
          feedbackEl.style.color = 'var(--accent)';
        }
      } catch (e) {
        if (feedbackEl) {
          feedbackEl.textContent = 'CP no encontrado. Captura manual.';
          feedbackEl.style.color = 'var(--text-muted)';
        }
      }
    }

    cpInput.addEventListener('input', () => {
      clearTimeout(timeoutId);
      timeoutId = setTimeout(intentar, 400);
    });
  };
})();
