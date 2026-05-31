/**
 * Helpers de validación reutilizables.
 *
 * Estrategia:
 * - Cada input tiene `pattern` HTML5 que el navegador valida solo.
 * - Adicionalmente atachamos `validar()` para feedback visual en tiempo real:
 *   borde verde si OK, rojo si mal, normal si vacío.
 * - Submit del form se bloquea si algo está mal (HTML5 lo hace solo via `required`).
 */

(function () {
  'use strict';

  // ---------- Patterns reutilizables ----------
  const PATTERNS = {
    // Teléfono México: exactamente 10 dígitos
    telefono: /^\d{10}$/,
    // Nombre: letras (incl. acentos y ñ), espacios, mínimo 2 caracteres
    nombre: /^[A-Za-zÁÉÍÓÚáéíóúÑñÜü ]{2,80}$/,
    // Email: simple pero efectivo
    email: /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/,
    // CP México: 5 dígitos
    cp: /^\d{5}$/,
    // IMEI: 14 a 17 dígitos (algunos vienen con dígito verificador)
    imei: /^\d{14,17}$/,
    // Serie Apple: 10-12 alfanuméricos (mayúsculas)
    serieApple: /^[A-Z0-9]{10,12}$/,
    // RFC México (persona física 13, moral 12)
    rfc: /^[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3}$/,
    // Dinero: número positivo con hasta 2 decimales
    dinero: /^\d{1,9}(\.\d{1,2})?$/,
  };

  window.MANZANITA_VALIDATORS = {
    pattern: (regex) => (v) => !v || regex.test(v),
    requerido: (v) => !!v && v.trim().length > 0,

    telefono: (v) => PATTERNS.telefono.test(v),
    nombre: (v) => PATTERNS.nombre.test(v),
    email: (v) => PATTERNS.email.test(v),
    cp: (v) => PATTERNS.cp.test(v),
    imei: (v) => PATTERNS.imei.test(v),
    serieApple: (v) => PATTERNS.serieApple.test(v),
    rfc: (v) => PATTERNS.rfc.test((v || '').toUpperCase()),
    dinero: (v) => PATTERNS.dinero.test(v) && parseFloat(v) >= 0,
  };

  // ---------- Aplicar feedback visual ----------
  // El input recibe la clase `field-input--ok` o `field-input--bad`
  // dependiendo del resultado de la validación.

  function attachValidacion(input, validador, opciones = {}) {
    const { obligatorio = false, msgInvalido = 'Formato inválido' } = opciones;

    const helpId = input.id + '-error';
    let helpEl = document.getElementById(helpId);
    if (!helpEl) {
      helpEl = document.createElement('div');
      helpEl.id = helpId;
      helpEl.className = 'field-error-msg';
      input.parentNode.appendChild(helpEl);
    }

    function evaluar() {
      const v = input.value;
      // Vacío + obligatorio = mal
      if (!v || v.trim().length === 0) {
        input.classList.remove('field-input--ok', 'field-input--bad');
        helpEl.textContent = obligatorio ? 'Este campo es obligatorio' : '';
        helpEl.style.display = obligatorio ? 'block' : 'none';
        return !obligatorio;
      }
      // Vacío + no obligatorio = neutral
      const ok = validador(v);
      input.classList.toggle('field-input--ok', ok);
      input.classList.toggle('field-input--bad', !ok);
      helpEl.textContent = ok ? '' : msgInvalido;
      helpEl.style.display = ok ? 'none' : 'block';
      return ok;
    }

    input.addEventListener('input', evaluar);
    input.addEventListener('blur', evaluar);
    return evaluar;
  }

  // ---------- Filtros de entrada (no permite teclear basura) ----------

  function soloDigitos(input, maxLength = null) {
    input.addEventListener('input', () => {
      let v = input.value.replace(/\D/g, '');
      if (maxLength) v = v.slice(0, maxLength);
      if (v !== input.value) input.value = v;
    });
  }

  function soloLetras(input) {
    input.addEventListener('input', () => {
      const v = input.value.replace(/[^A-Za-zÁÉÍÓÚáéíóúÑñÜü ]/g, '');
      if (v !== input.value) input.value = v;
    });
  }

  function soloAlfanumericoMayus(input) {
    input.addEventListener('input', () => {
      const v = input.value.toUpperCase().replace(/[^A-Z0-9]/g, '');
      if (v !== input.value) input.value = v;
    });
  }

  // Exportar
  window.MANZANITA_VALIDATORS.attach = attachValidacion;
  window.MANZANITA_VALIDATORS.soloDigitos = soloDigitos;
  window.MANZANITA_VALIDATORS.soloLetras = soloLetras;
  window.MANZANITA_VALIDATORS.soloAlfanumericoMayus = soloAlfanumericoMayus;
})();
