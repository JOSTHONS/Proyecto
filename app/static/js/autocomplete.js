/**
 * Autocomplete reutilizable.
 *
 * Uso:
 *   crearAutocomplete({
 *     input: document.getElementById('busqueda'),
 *     endpoint: '/api/buscar-cliente',
 *     resultsContainer: document.getElementById('resultados'),
 *     minLength: 2,
 *     debounceMs: 300,
 *     renderItem: (item) => `<div>${item.nombre_completo}</div>`,
 *     onSelect: (item) => { ... },
 *   });
 */
(function () {
  'use strict';

  window.crearAutocomplete = function ({
    input, endpoint, resultsContainer,
    minLength = 2, debounceMs = 300,
    renderItem, onSelect, queryParam = 'q',
  }) {
    let timeoutId = null;
    let currentRequest = null;
    let activeIndex = -1;
    let items = [];

    function ocultar() {
      resultsContainer.innerHTML = '';
      resultsContainer.style.display = 'none';
      activeIndex = -1;
    }

    function mostrar(resultados) {
      items = resultados || [];
      if (!items.length) {
        resultsContainer.innerHTML =
          '<div class="autocomplete-empty">Sin resultados</div>';
        resultsContainer.style.display = 'block';
        return;
      }

      resultsContainer.innerHTML = items.map((item, idx) => {
        return `<div class="autocomplete-item" data-idx="${idx}">${renderItem(item)}</div>`;
      }).join('');
      resultsContainer.style.display = 'block';

      // Click handlers
      resultsContainer.querySelectorAll('.autocomplete-item').forEach(el => {
        el.addEventListener('mousedown', function (e) {
          e.preventDefault();
          const idx = parseInt(el.dataset.idx, 10);
          if (!isNaN(idx) && items[idx]) {
            onSelect(items[idx]);
            ocultar();
          }
        });
      });
    }

    async function buscar() {
      const q = input.value.trim();
      if (q.length < minLength) {
        ocultar();
        return;
      }

      if (currentRequest) {
        currentRequest.abort();
      }

      currentRequest = new AbortController();
      try {
        const url = endpoint + '?' + queryParam + '=' + encodeURIComponent(q);
        const resp = await fetch(url, { signal: currentRequest.signal });
        const data = await resp.json();
        mostrar(data.results || []);
      } catch (e) {
        if (e.name !== 'AbortError') {
          console.warn('Autocomplete error:', e);
        }
      }
    }

    input.addEventListener('input', function () {
      clearTimeout(timeoutId);
      timeoutId = setTimeout(buscar, debounceMs);
    });

    input.addEventListener('blur', function () {
      // Pequeño delay para que el click en el item funcione antes
      setTimeout(ocultar, 150);
    });

    input.addEventListener('keydown', function (e) {
      if (resultsContainer.style.display !== 'block') return;
      const itemEls = resultsContainer.querySelectorAll('.autocomplete-item');
      if (!itemEls.length) return;

      if (e.key === 'ArrowDown') {
        e.preventDefault();
        activeIndex = (activeIndex + 1) % itemEls.length;
        actualizarActivo(itemEls);
      } else if (e.key === 'ArrowUp') {
        e.preventDefault();
        activeIndex = (activeIndex - 1 + itemEls.length) % itemEls.length;
        actualizarActivo(itemEls);
      } else if (e.key === 'Enter') {
        if (activeIndex >= 0 && items[activeIndex]) {
          e.preventDefault();
          onSelect(items[activeIndex]);
          ocultar();
        }
      } else if (e.key === 'Escape') {
        ocultar();
      }
    });

    function actualizarActivo(itemEls) {
      itemEls.forEach((el, idx) => {
        el.classList.toggle('autocomplete-item--active', idx === activeIndex);
      });
    }
  };
})();
