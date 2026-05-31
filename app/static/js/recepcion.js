/**
 * Lógica del formulario de nueva orden (recepción) — Fase 3.2.
 *
 * Features:
 * - Combos jerárquicos (tipo → marca → modelo → número de modelo)
 * - Combo de fallas comunes + descripción libre
 * - Detección de equipo recurrente (al teclear serie/IMEI, busca en BD)
 * - Alerta automática de garantía vigente
 * - Memoria de últimas selecciones (localStorage)
 * - Validaciones en tiempo real
 * - Panel fiscal condicional
 */

(function () {
  'use strict';

  const cat = window.CATALOGO_DISPOSITIVOS;
  const numerosApple = window.NUMEROS_MODELO_APPLE;
  const capacidades = window.CATALOGO_CAPACIDADES;
  const fallasComunes = window.FALLAS_COMUNES;
  const V = window.MANZANITA_VALIDATORS;

  // Memoria de últimas selecciones
  const MEM_KEY = 'manzanita_ultimas_selecciones';

  function leerMemoria() {
    try {
      const raw = localStorage.getItem(MEM_KEY);
      return raw ? JSON.parse(raw) : {};
    } catch (e) {
      return {};
    }
  }

  function guardarMemoria(datos) {
    try {
      localStorage.setItem(MEM_KEY, JSON.stringify(datos));
    } catch (e) {
      // localStorage puede no estar disponible (modo incógnito, etc.)
    }
  }

  // --- Helpers DOM ---
  function setOpciones(select, lista, placeholder = '— Selecciona —') {
    select.innerHTML = '';
    const def = document.createElement('option');
    def.value = '';
    def.textContent = placeholder;
    select.appendChild(def);
    lista.forEach(item => {
      const o = document.createElement('option');
      o.value = item;
      o.textContent = item;
      select.appendChild(o);
    });
  }

  function toggleInputLibre(triggerSelect, libreInput, condicion) {
    function evaluar() {
      const mostrar = condicion(triggerSelect.value);
      libreInput.style.display = mostrar ? '' : 'none';
      libreInput.required = mostrar;
      if (!mostrar) libreInput.value = '';
    }
    triggerSelect.addEventListener('change', evaluar);
    evaluar();
  }

  document.addEventListener('DOMContentLoaded', function () {
    const tipoSel = document.getElementById('tipo');
    const marcaSel = document.getElementById('marca');
    const marcaLibre = document.getElementById('marca_libre');
    const modeloSel = document.getElementById('modelo');
    const modeloLibre = document.getElementById('modelo_libre');
    const capacidadSel = document.getElementById('capacidad');

    const numModeloSelect = document.getElementById('numero_modelo_select');
    const numModeloInput = document.getElementById('numero_modelo_input');
    const numModeloLibre = document.getElementById('numero_modelo_libre');

    const fallaComunSel = document.getElementById('falla_comun');

    // --- Cargar opciones estáticas ---
    setOpciones(capacidadSel, capacidades, '— Selecciona capacidad —');

    if (fallaComunSel && fallasComunes) {
      setOpciones(fallaComunSel, fallasComunes, '— Selecciona falla común —');
    }

    // --- Aplicar memoria de últimas selecciones ---
    const memoria = leerMemoria();
    if (memoria.tipo && !tipoSel.value) {
      tipoSel.value = memoria.tipo;
      tipoSel.dispatchEvent(new Event('change'));
    }

    // --- Cascada de combos ---
    tipoSel.addEventListener('change', function () {
      const tipo = tipoSel.value;
      if (!tipo || !cat[tipo]) {
        setOpciones(marcaSel, [], '— Primero selecciona tipo —');
        setOpciones(modeloSel, [], '— Primero selecciona marca —');
        return;
      }
      const marcas = cat[tipo].marcas;
      if (marcas.length === 1) {
        setOpciones(marcaSel, marcas, marcas[0]);
        marcaSel.value = marcas[0];
        marcaSel.dispatchEvent(new Event('change'));
      } else {
        setOpciones(marcaSel, marcas, '— Selecciona marca —');
        // Aplicar memoria de marca si coincide con el tipo
        if (memoria.marca && marcas.includes(memoria.marca)) {
          marcaSel.value = memoria.marca;
          marcaSel.dispatchEvent(new Event('change'));
        }
      }
    });

    marcaSel.addEventListener('change', function () {
      const tipo = tipoSel.value;
      const marca = marcaSel.value;
      if (!tipo || !marca || !cat[tipo] || !cat[tipo].modelos[marca]) {
        setOpciones(modeloSel, [], '— Selecciona marca —');
        return;
      }
      setOpciones(modeloSel, cat[tipo].modelos[marca], '— Selecciona modelo —');
    });

    function actualizarNumeroModelo() {
      const marca = marcaSel.value;
      const modelo = modeloSel.value;

      if (numModeloSelect) numModeloSelect.style.display = 'none';
      if (numModeloInput) numModeloInput.style.display = 'none';
      if (numModeloLibre) {
        numModeloLibre.style.display = 'none';
        numModeloLibre.required = false;
      }

      if (marca === 'Apple' && modelo && numerosApple[modelo]) {
        const numeros = numerosApple[modelo].concat(['Otro número (especificar)']);
        setOpciones(numModeloSelect, numeros, '— Selecciona variante —');
        numModeloSelect.style.display = '';
        return;
      }

      if (numModeloInput) {
        numModeloInput.style.display = '';
        numModeloSelect.value = '';
      }
    }

    modeloSel.addEventListener('change', actualizarNumeroModelo);

    if (numModeloSelect && numModeloLibre) {
      numModeloSelect.addEventListener('change', function () {
        const esOtro = numModeloSelect.value.toLowerCase().startsWith('otro');
        numModeloLibre.style.display = esOtro ? '' : 'none';
        numModeloLibre.required = esOtro;
        if (!esOtro) numModeloLibre.value = '';
      });
    }

    toggleInputLibre(marcaSel, marcaLibre, v => v === 'Otro');
    toggleInputLibre(modeloSel, modeloLibre,
                     v => v && v.toLowerCase().startsWith('otro'));

    if (modeloLibre) {
      modeloLibre.addEventListener('input', actualizarNumeroModelo);
    }

    // --- Combo de fallas comunes ---
    if (fallaComunSel) {
      const fallaLibre = document.getElementById('falla_descripcion');
      const fallaLibreLabel = document.getElementById('falla_descripcion_label');

      fallaComunSel.addEventListener('change', function () {
        const esOtra = fallaComunSel.value.toLowerCase().startsWith('otra');
        if (fallaLibreLabel) {
          fallaLibreLabel.textContent = esOtra
            ? 'Describe la falla *'
            : 'Detalles adicionales (opcional)';
        }
        if (fallaLibre) {
          fallaLibre.required = esOtra;
        }
      });
    }

    // --- Validaciones ---
    const serie = document.getElementById('serie');
    const imei = document.getElementById('imei');
    if (serie) {
      V.soloAlfanumericoMayus(serie);
      V.attach(serie, V.serieApple, {
        msgInvalido: 'Serie Apple: 10-12 alfanuméricos (mayúsculas).',
      });
    }
    if (imei) {
      V.soloDigitos(imei, 17);
      V.attach(imei, V.imei, { msgInvalido: 'IMEI: 14 a 17 dígitos.' });
    }

    const costo = document.getElementById('costo_total');
    const anticipo = document.getElementById('anticipo');
    if (costo) V.attach(costo, V.dinero, { msgInvalido: 'Monto inválido.' });
    if (anticipo) {
      V.attach(anticipo, V.dinero, { msgInvalido: 'Monto inválido.' });
      function validarAnticipo() {
        const c = parseFloat(costo.value || 0);
        const a = parseFloat(anticipo.value || 0);
        const ok = a <= c;
        anticipo.classList.toggle('field-input--bad', !ok && a > 0);
        const help = document.getElementById('anticipo-help');
        if (help) {
          help.textContent = ok ? '' : '⚠ El anticipo no puede ser mayor al costo total.';
          help.style.color = ok ? '' : 'var(--danger)';
        }
      }
      anticipo.addEventListener('input', validarAnticipo);
      costo.addEventListener('input', validarAnticipo);
    }

    // --- Panel fiscal ---
    const quiereFactura = document.getElementById('quiere_factura');
    const panelFiscal = document.getElementById('panel_fiscal');
    if (quiereFactura && panelFiscal) {
      function evaluarFiscal() {
        panelFiscal.style.display = quiereFactura.checked ? '' : 'none';
      }
      quiereFactura.addEventListener('change', evaluarFiscal);
      evaluarFiscal();
    }
    const rfc = document.getElementById('rfc');
    if (rfc) {
      rfc.addEventListener('input', () => { rfc.value = rfc.value.toUpperCase(); });
      V.attach(rfc, V.rfc, { msgInvalido: 'RFC inválido.' });
    }

    // --- Equipo recurrente (al teclear serie/IMEI) ---
    let recurrentTimeoutId = null;
    function checarRecurrente() {
      const q = (serie?.value || imei?.value || '').trim();
      if (q.length < 8) return;

      fetch('/api/equipo-por-identificador?q=' + encodeURIComponent(q))
        .then(r => r.json())
        .then(data => {
          const aviso = document.getElementById('equipo-recurrente');
          if (!aviso) return;

          if (!data.found) {
            aviso.innerHTML = '';
            aviso.style.display = 'none';
            return;
          }

          // Mostrar tarjeta con el equipo y opción de usarlo
          let html = '<div class="alert alert-info">';
          html += '<strong>📱 Equipo ya registrado en nuestra BD</strong><br>';
          html += data.equipo.marca + ' ' + data.equipo.modelo;
          if (data.equipo.numero_modelo) html += ' (' + data.equipo.numero_modelo + ')';
          if (data.equipo.capacidad) html += ', ' + data.equipo.capacidad;
          html += '<br><small>Propietario registrado: ' + data.cliente.nombre_completo + '</small>';
          html += '<br><button type="button" class="btn btn-primary btn-sm" onclick="usarEquipoPrevio(' + data.equipo.id + ', ' + JSON.stringify(data.equipo).replace(/"/g, '&quot;') + ')">Usar este equipo</button>';
          html += '</div>';

          // Si hay garantía vigente
          if (data.garantia) {
            html += '<div class="alert alert-warning"><strong>🛡 GARANTÍA VIGENTE</strong><br>';
            html += 'Folio anterior: <strong>#' + data.garantia.folio + '</strong><br>';
            html += 'Vence: ' + data.garantia.vence + ' (' + data.garantia.dias_restantes + ' días restantes)<br>';
            html += 'Falla anterior: <em>' + data.garantia.falla_anterior + '</em>';
            if (data.garantia.solucion_anterior) {
              html += '<br>Solución: <em>' + data.garantia.solucion_anterior + '</em>';
            }
            html += '<br><small>Si la falla está relacionada, la reparación es <strong>sin costo</strong>.</small>';
            html += '</div>';
          }

          aviso.innerHTML = html;
          aviso.style.display = 'block';
        })
        .catch(() => {});
    }

    function programarRecurrente() {
      clearTimeout(recurrentTimeoutId);
      recurrentTimeoutId = setTimeout(checarRecurrente, 500);
    }

    if (serie) serie.addEventListener('input', programarRecurrente);
    if (imei) imei.addEventListener('input', programarRecurrente);

    // --- Exponer función para usar equipo previo ---
    window.usarEquipoPrevio = function (equipoId, equipoData) {
      // Crear input hidden con el ID del equipo
      let hidden = document.getElementById('equipo_previo_id');
      if (!hidden) {
        hidden = document.createElement('input');
        hidden.type = 'hidden';
        hidden.id = 'equipo_previo_id';
        hidden.name = 'equipo_previo_id';
        document.getElementById('orden-form').appendChild(hidden);
      }
      hidden.value = equipoId;

      // Llenar los campos para mostrar (aunque no se usen al guardar)
      if (equipoData.tipo) tipoSel.value = equipoData.tipo;
      tipoSel.dispatchEvent(new Event('change'));
      if (equipoData.modelo) modeloSel.value = equipoData.modelo;
      modeloSel.dispatchEvent(new Event('change'));

      alert('✓ Se usará el equipo previamente registrado.');
    };

    // --- Lookup serial (API IMEI) ---
    const btnLookup = document.getElementById('btn-lookup');
    const feedback = document.getElementById('lookup-feedback');

    if (btnLookup) {
      btnLookup.addEventListener('click', async function () {
        const q = (serie.value || imei.value || '').trim();
        if (!q) {
          feedback.textContent = 'Captura primero serie o IMEI.';
          feedback.style.color = 'var(--warning)';
          return;
        }
        btnLookup.disabled = true;
        const txtOriginal = btnLookup.textContent;
        btnLookup.textContent = 'Buscando...';
        feedback.textContent = 'Consultando API...';
        feedback.style.color = 'var(--text-subtle)';

        try {
          const url = btnLookup.dataset.endpoint + '?q=' + encodeURIComponent(q);
          const resp = await fetch(url);
          const data = await resp.json();
          if (data.found) {
            const d = data.data;
            if (d.tipo && !tipoSel.value) {
              tipoSel.value = d.tipo;
              tipoSel.dispatchEvent(new Event('change'));
            }
            if (d.es_apple && !marcaSel.value) {
              marcaSel.value = 'Apple';
              marcaSel.dispatchEvent(new Event('change'));
            }
            setTimeout(() => {
              if (d.modelo && !modeloSel.value) {
                for (const opt of modeloSel.options) {
                  if (opt.value.toLowerCase().includes(d.modelo.toLowerCase())) {
                    modeloSel.value = opt.value;
                    modeloSel.dispatchEvent(new Event('change'));
                    break;
                  }
                }
              }
              if (d.numero_modelo && numModeloSelect) {
                for (const opt of numModeloSelect.options) {
                  if (opt.value === d.numero_modelo) {
                    numModeloSelect.value = d.numero_modelo;
                    break;
                  }
                }
              }
              if (d.capacidad) capacidadSel.value = d.capacidad;
            }, 50);
            feedback.textContent = '✓ Identificado: ' + (d.modelo || '?') +
                                   ' (fuente: ' + d.fuente + ')';
            feedback.style.color = 'var(--accent)';
          } else {
            feedback.textContent = 'No encontrado. Captura manual.';
            feedback.style.color = 'var(--text-muted)';
          }
        } catch (e) {
          feedback.textContent = 'Error consultando. Captura manual.';
          feedback.style.color = 'var(--danger)';
        } finally {
          btnLookup.disabled = false;
          btnLookup.textContent = txtOriginal;
        }
      });
    }

    // --- Guardar selecciones al enviar form ---
    const form = document.getElementById('orden-form');
    if (form) {
      form.addEventListener('submit', function () {
        guardarMemoria({
          tipo: tipoSel.value || '',
          marca: marcaSel.value || '',
          metodo_anticipo: document.getElementById('metodo_anticipo')?.value || '',
        });
      });
    }
  });
})();
