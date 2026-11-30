
<template>
  <div class="dashboard">

    <!-- ENCABEZADO -->
    <header class="topbar">
      <div>
        <span class="eyebrow">CLARA IA · SEGURIDAD Y CUMPLIMIENTO</span>
        <h1>Panel de control</h1>
        <p>Supervisa los activos, riesgos y tratamientos de tu organización.</p>
      </div>

      <button class="refresh-button" @click="cargarDashboard" :disabled="cargando">
        <span>{{ cargando ? 'Actualizando...' : '↻ Actualizar' }}</span>
      </button>
    </header>

    <!-- BIENVENIDA -->
    <section class="welcome-card">
      <div class="welcome-content">
        <span class="welcome-label">GESTIÓN INTELIGENTE DE RIESGOS</span>
        <h2>Identifica tus activos. Anticipa los riesgos.</h2>
        <p>
          CLARA IA te ayuda a conocer el estado de seguridad de tu
          infraestructura tecnológica y gestionar los riesgos identificados.
        </p>
      </div>

      <div class="welcome-decoration">
        <div class="shield">✦</div>
        <span>CLARA IA</span>
        <small>Security Analyst</small>
      </div>
    </section>

    <!-- INDICADORES -->
    <section class="stats-grid">

      <article class="stat-card">
        <div class="stat-top">
          <span>Activos registrados</span>
          <div class="stat-icon green">▣</div>
        </div>
        <strong>{{ activos.length }}</strong>
        <small>Recursos tecnológicos registrados</small>
      </article>

      <article class="stat-card">
        <div class="stat-top">
          <span>Evaluaciones de riesgo</span>
          <div class="stat-icon purple">◈</div>
        </div>
        <strong>{{ evaluaciones.length }}</strong>
        <small>Análisis realizados por CLARA IA</small>
      </article>

      <article class="stat-card">
        <div class="stat-top">
          <span>Tratamientos pendientes</span>
          <div class="stat-icon orange">◷</div>
        </div>
        <strong>{{ totalPendientes }}</strong>
        <small>Pendientes y asignados</small>
      </article>

      <article class="stat-card">
        <div class="stat-top">
          <span>Tratamientos completados</span>
          <div class="stat-icon blue">✓</div>
        </div>
        <strong>{{ totalCompletados }}</strong>
        <small>Acciones finalizadas</small>
      </article>

    </section>

    <!-- DISTRIBUCIÓN Y TRATAMIENTOS -->
    <section class="middle-grid">

      <!-- DISTRIBUCIÓN DE RIESGOS -->
      <article class="panel">
        <div class="panel-heading">
          <div>
            <h3>Distribución de riesgos</h3>
            <p>Niveles identificados en las evaluaciones</p>
          </div>
          <span class="panel-icon">◈</span>
        </div>

        <div class="risk-content">
          <div class="donut-container">
            <div
              class="donut"
              :style="{ background: graficaRiesgos }"
            >
              <div class="donut-center">
                <strong>{{ totalRiesgos }}</strong>
                <span>Riesgos</span>
              </div>
            </div>
          </div>

          <div class="risk-legend">
            <div class="legend-item">
              <span class="legend-color critical"></span>
              <span>Crítico</span>
              <strong>{{ distribucion.critico }}</strong>
            </div>

            <div class="legend-item">
              <span class="legend-color high"></span>
              <span>Alto</span>
              <strong>{{ distribucion.alto }}</strong>
            </div>

            <div class="legend-item">
              <span class="legend-color medium"></span>
              <span>Medio</span>
              <strong>{{ distribucion.medio }}</strong>
            </div>

            <div class="legend-item">
              <span class="legend-color low"></span>
              <span>Bajo</span>
              <strong>{{ distribucion.bajo }}</strong>
            </div>
          </div>
        </div>

        <div v-if="totalRiesgos === 0" class="empty-message">
          No se encontraron niveles de riesgo reconocibles en las evaluaciones.
        </div>

        <div class="panel-footer">
          Total de evaluaciones: <strong>{{ evaluaciones.length }}</strong>
        </div>
      </article>

      <!-- ESTADO DE TRATAMIENTOS -->
      <article class="panel">
        <div class="panel-heading">
          <div>
            <h3>Estado de los tratamientos</h3>
            <p>Seguimiento de las acciones de seguridad</p>
          </div>
          <span class="panel-icon">◎</span>
        </div>

        <div class="treatment-summary">

          <div class="treatment-row">
            <div class="treatment-label">
              <span class="status-dot pending"></span>
              <span>Pendientes</span>
              <strong>{{ tratamientosPendientes.length }}</strong>
            </div>
            <div class="progress-track">
              <div
                class="progress-fill pending-fill"
                :style="{ width: porcentaje(tratamientosPendientes.length) + '%' }"
              ></div>
            </div>
          </div>

          <div class="treatment-row">
            <div class="treatment-label">
              <span class="status-dot assigned"></span>
              <span>Asignados</span>
              <strong>{{ tratamientosAsignados.length }}</strong>
            </div>
            <div class="progress-track">
              <div
                class="progress-fill assigned-fill"
                :style="{ width: porcentaje(tratamientosAsignados.length) + '%' }"
              ></div>
            </div>
          </div>

          <div class="treatment-row">
            <div class="treatment-label">
              <span class="status-dot progress"></span>
              <span>En ejecución</span>
              <strong>{{ tratamientosEnEjecucion.length }}</strong>
            </div>
            <div class="progress-track">
              <div
                class="progress-fill progress-fill-blue"
                :style="{ width: porcentaje(tratamientosEnEjecucion.length) + '%' }"
              ></div>
            </div>
          </div>

          <div class="treatment-row">
            <div class="treatment-label">
              <span class="status-dot completed"></span>
              <span>Completados</span>
              <strong>{{ tratamientosCompletados.length }}</strong>
            </div>
            <div class="progress-track">
              <div
                class="progress-fill completed-fill"
                :style="{ width: porcentaje(tratamientosCompletados.length) + '%' }"
              ></div>
            </div>
          </div>

        </div>

        <div class="panel-footer">
          Total de tratamientos: <strong>{{ tratamientos.length }}</strong>
        </div>
      </article>

    </section>

    <!-- ACTIVOS RECIENTES Y TRATAMIENTOS -->
    <section class="bottom-grid">

      <article class="panel">
        <div class="panel-heading">
          <div>
            <h3>Activos registrados</h3>
            <p>Últimos recursos tecnológicos registrados</p>
          </div>
          <span class="panel-icon">▣</span>
        </div>

        <div v-if="activosRecientes.length" class="table-wrapper">
          <table>
            <thead>
              <tr>
                <th>Activo</th>
                <th>Tipo</th>
                <th>Área</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="activo in activosRecientes" :key="activo.id">
                <td>
                  <strong>{{ activo.nombre_activo || 'Sin nombre' }}</strong>
                </td>
                <td>{{ activo.tipo_activo || 'No especificado' }}</td>
                <td>{{ activo.area || 'No especificada' }}</td>
              </tr>
            </tbody>
          </table>
        </div>

        <div v-else class="empty-message">
          Todavía no hay activos registrados.
        </div>
      </article>

      <!-- TRATAMIENTOS PENDIENTES -->
      <article class="panel">
        <div class="panel-heading">
          <div>
            <h3>Tratamientos pendientes</h3>
            <p>Acciones que requieren seguimiento</p>
          </div>
          <span class="panel-icon">◷</span>
        </div>

        <div v-if="tratamientosPorAtender.length" class="pending-list">
          <div
            v-for="tratamiento in tratamientosPorAtender"
            :key="tratamiento.id || tratamiento.tratamiento_clave"
            class="pending-item"
          >
            <div class="pending-item-info">
              <strong>{{ tratamiento.titulo || tratamiento.riesgo_nombre || 'Tratamiento sin título' }}</strong>
              <span>{{ tratamiento.riesgo_nombre || 'Riesgo no especificado' }}</span>
              <small>
                Responsable: {{ tratamiento.responsable || 'Sin asignar' }}
              </small>
            </div>

            <span
              class="state-badge"
              :class="claseEstado(tratamiento)"
            >
              {{ tratamiento.estado || 'Sin estado' }}
            </span>
          </div>
        </div>

        <div v-else class="empty-message">
          No hay tratamientos pendientes por atender.
        </div>
      </article>

    </section>

    <!-- CLARA IA -->
    <section class="assistant-card">
      <div class="assistant-icon">✦</div>
      <div>
        <span class="eyebrow">ASISTENTE INTELIGENTE</span>
        <h3>CLARA IA Security Analyst</h3>
        <p>
          Analiza los activos tecnológicos, identifica escenarios de riesgo
          y facilita la gestión de los tratamientos de seguridad.
        </p>
      </div>
      <div class="assistant-status">
        <span></span>
        Panel actualizado
      </div>
    </section>

    <footer class="dashboard-footer">
      GRC IA · Gestión inteligente de riesgos de ciberseguridad
    </footer>

  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';

const API = 'http://localhost:4000/activos';

const activos = ref([]);
const evaluaciones = ref([]);
const tratamientos = ref([]);
const cargando = ref(false);

// ============================================
// TOKEN Y CONSULTAS
// ============================================

function obtenerToken() {
  return (
    localStorage.getItem('token') ||
    localStorage.getItem('accessToken') ||
    localStorage.getItem('access_token') ||
    localStorage.getItem('jwt') ||
    localStorage.getItem('authToken')
  );
}

async function obtenerDatos(ruta) {
  const token = obtenerToken();

  if (!token) {
    throw new Error('No se encontró el token de autenticación.');
  }

  const respuesta = await fetch(`${API}${ruta}`, {
    method: 'GET',
    headers: {
      Authorization: `Bearer ${token}`,
      'Content-Type': 'application/json'
    }
  });

  const texto = await respuesta.text();

  if (!respuesta.ok) {
    throw new Error(`Error ${respuesta.status} en ${ruta}: ${texto}`);
  }

  try {
    return texto ? JSON.parse(texto) : [];
  } catch {
    throw new Error(`La respuesta de ${ruta} no contiene JSON válido.`);
  }
}

// ============================================
// EXTRAER ARRAYS DE LAS RESPUESTAS
// ============================================

function extraerLista(data, propiedades = []) {
  if (Array.isArray(data)) return data;

  if (!data || typeof data !== 'object') return [];

  for (const propiedad of propiedades) {
    if (Array.isArray(data[propiedad])) {
      return data[propiedad];
    }
  }

  const envoltorios = [
    'data',
    'datos',
    'resultado',
    'resultados',
    'respuesta',
    'contenido'
  ];

  for (const propiedad of envoltorios) {
    if (data[propiedad] && typeof data[propiedad] === 'object') {
      const resultado = extraerLista(
        data[propiedad],
        propiedades
      );

      if (resultado.length) return resultado;
    }
  }

  return [];
}

// ============================================
// NORMALIZAR TEXTO
// ============================================

function normalizarTexto(valor) {
  return String(valor ?? '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .trim()
    .toLowerCase();
}

function obtenerValor(objeto, campos, defecto = '') {
  if (!objeto || typeof objeto !== 'object') return defecto;

  for (const campo of campos) {
    const valor = objeto[campo];

    if (valor !== undefined && valor !== null && valor !== '') {
      return valor;
    }
  }

  return defecto;
}

// ============================================
// BUSCAR ARRAYS DENTRO DE OBJETOS
// ============================================

function buscarArray(objeto, nombres, profundidad = 0) {
  if (!objeto || typeof objeto !== 'object' || profundidad > 6) {
    return [];
  }

  if (Array.isArray(objeto)) return [];

  for (const nombre of nombres) {
    if (Array.isArray(objeto[nombre])) {
      return objeto[nombre];
    }
  }

  for (const valor of Object.values(objeto)) {
    if (valor && typeof valor === 'object' && !Array.isArray(valor)) {
      const encontrado = buscarArray(
        valor,
        nombres,
        profundidad + 1
      );

      if (encontrado.length) return encontrado;
    }
  }

  return [];
}

// ============================================
// OBTENER CONTENIDO DE LA EVALUACIÓN IA
// ============================================

function obtenerContenidoIA(evaluacion) {
  return obtenerValor(evaluacion, [
    'analisis',
    'resultado_ia',
    'resultado',
    'evaluacion',
    'respuesta_ia',
    'contenido',
    'resultados_ia',
    'datos_ia'
  ], evaluacion);
}

// ============================================
// EXTRAER ESCENARIOS DE RIESGO
// ============================================

function obtenerEscenarios(evaluacion) {
  const contenido = obtenerContenidoIA(evaluacion);

  const nombres = [
    'escenarios_de_riesgo',
    'escenarios_riesgo',
    'riesgos_identificados',
    'riesgos',
    'escenarios',
    'risk_scenarios'
  ];

  let escenarios = buscarArray(contenido, nombres);

  if (!escenarios.length) {
    escenarios = buscarArray(evaluacion, nombres);
  }

  if (
    !escenarios.length &&
    contenido &&
    typeof contenido === 'object' &&
    !Array.isArray(contenido)
  ) {
    const tieneDatosRiesgo = [
      'nombre',
      'riesgo',
      'escenario',
      'descripcion',
      'amenaza',
      'vulnerabilidad'
    ].some(campo => contenido[campo] !== undefined);

    if (tieneDatosRiesgo) {
      escenarios = [contenido];
    }
  }

  return escenarios;
}

// ============================================
// EXTRAER RECOMENDACIONES DE LA EVALUACIÓN
// ============================================

function obtenerRecomendaciones(evaluacion) {
  const contenido = obtenerContenidoIA(evaluacion);

  const nombres = [
    'recomendaciones_de_tratamiento',
    'recomendaciones_tratamiento',
    'recomendaciones',
    'tratamientos_recomendados',
    'acciones_recomendadas',
    'plan_tratamiento'
  ];

  for (const nombre of nombres) {
    if (Array.isArray(contenido?.[nombre])) {
      return contenido[nombre];
    }
  }

  return buscarArray(contenido, nombres);
}

// ============================================
// RELACIONAR RECOMENDACIÓN CON SU ESCENARIO
// ============================================

function relacionarRiesgo(recomendacion, escenarios) {
  const vulnerabilidadRecomendacion = normalizarTexto(
    recomendacion.vulnerabilidad
  );

  if (!vulnerabilidadRecomendacion) return null;

  return escenarios.find(riesgo => {
    const vulnerabilidadRiesgo = normalizarTexto(
      riesgo.vulnerabilidad
    );

    return vulnerabilidadRiesgo === vulnerabilidadRecomendacion;
  }) || null;
}

// ============================================
// NORMALIZAR ESTADOS
// ============================================

function normalizarEstado(tratamiento) {
  const valor = typeof tratamiento === 'string'
    ? tratamiento
    : obtenerValor(tratamiento, [
        'estado',
        'estado_tratamiento',
        'estado_tarea'
      ], 'Pendiente');

  const estado = normalizarTexto(valor);

  if (estado === 'pendiente') return 'Pendiente';

  if (estado === 'asignado') return 'Asignado';

  if (
    estado === 'en ejecucion' ||
    estado === 'en progreso' ||
    estado === 'en curso'
  ) {
    return 'En ejecución';
  }

  if (
    estado === 'completado' ||
    estado === 'finalizado'
  ) {
    return 'Completado';
  }

  // No modificar estados desconocidos de los registros guardados.
  return valor || 'Pendiente';
}

// ============================================
// NORMALIZAR RECOMENDACIONES GENERADAS POR IA
// ============================================

function normalizarRecomendacionesIA(evaluacion, escenarios) {
  const evaluacionId = obtenerValor(evaluacion, [
    'id',
    'evaluacion_riesgo_id',
    'evaluacion_id'
  ]);

  const recomendaciones = obtenerRecomendaciones(evaluacion);
  const resultado = [];

  recomendaciones.forEach((recomendacion, indice) => {
    if (!recomendacion || typeof recomendacion !== 'object') {
      return;
    }

    const solucion = obtenerValor(recomendacion, [
      'solucion',
      'titulo',
      'nombre',
      'accion',
      'recomendacion',
      'tratamiento'
    ], 'Tratamiento recomendado por CLARA IA');

    const vulnerabilidad = obtenerValor(recomendacion, [
      'vulnerabilidad'
    ]);

    const riesgo = relacionarRiesgo(
      recomendacion,
      escenarios
    );

    const riesgoNombre = riesgo
      ? obtenerValor(riesgo, [
          'nombre_escenario',
          'riesgo_nombre',
          'nombre',
          'titulo'
        ], 'Riesgo sin nombre')
      : 'Recomendación general';

    const riesgoClave = riesgo
      ? obtenerValor(riesgo, [
          'riesgo_clave',
          'codigo',
          'codigo_riesgo',
          'clave'
        ], `RIESGO-${evaluacionId}-${escenarios.indexOf(riesgo) + 1}`)
      : `RIESGO-${evaluacionId}-GENERAL`;

    // Clave determinista para identificar la recomendación.
    const tratamientoClave = obtenerValor(recomendacion, [
      'tratamiento_clave',
      'clave',
      'codigo',
      'codigo_tratamiento'
    ], `TRAT-${evaluacionId}-${indice + 1}`);

    resultado.push({
      id: null,

      evaluacion_riesgo_id: evaluacionId,
      evaluacionRiesgoId: evaluacionId,

      riesgo_clave: riesgoClave,
      riesgoClave,

      riesgo_nombre: riesgoNombre,
      riesgoNombre,

      tratamiento_clave: tratamientoClave,
      tratamientoClave,

      titulo: solucion,
      descripcion: solucion,

      vulnerabilidad,

      responsable: obtenerValor(recomendacion, [
        'responsable'
      ], 'Sin asignar'),

      cargo: obtenerValor(recomendacion, [
        'cargo'
      ]),

      prioridad: riesgo
        ? obtenerValor(riesgo, [
            'nivel_riesgo',
            'prioridad'
          ], 'Media')
        : 'Media',

      estado: 'Pendiente',
      origen: 'IA'
    });
  });

  return resultado;
}

// ============================================
// NORMALIZAR TRATAMIENTOS GUARDADOS EN BD
// ============================================

function normalizarTratamientoGuardado(registro) {
  return {
    ...registro,

    id: registro.id,

    evaluacion_riesgo_id:
      registro.evaluacion_riesgo_id ??
      registro.evaluacionRiesgoId,

    evaluacionRiesgoId:
      registro.evaluacion_riesgo_id ??
      registro.evaluacionRiesgoId,

    riesgo_clave:
      registro.riesgo_clave ??
      registro.riesgoClave,

    riesgoClave:
      registro.riesgo_clave ??
      registro.riesgoClave,

    riesgo_nombre:
      registro.riesgo_nombre ??
      registro.riesgoNombre ??
      'Riesgo no especificado',

    tratamiento_clave:
      registro.tratamiento_clave ??
      registro.tratamientoClave,

    tratamientoClave:
      registro.tratamiento_clave ??
      registro.tratamientoClave,

    titulo:
      registro.titulo ??
      registro.nombre ??
      'Tratamiento sin título',

    descripcion: registro.descripcion ?? '',

    responsable:
      registro.responsable ??
      'Sin asignar',

    prioridad:
      registro.prioridad ??
      'Media',

    estado: normalizarEstado(registro),

    origen: registro.origen ?? 'Manual'
  };
}

// ============================================
// COMPARAR TRATAMIENTOS
// ============================================

function mismoTratamiento(ia, guardado) {
  const mismaEvaluacion =
    ia.evaluacionRiesgoId != null &&
    guardado.evaluacionRiesgoId != null &&
    String(ia.evaluacionRiesgoId) ===
    String(guardado.evaluacionRiesgoId);

  if (!mismaEvaluacion) return false;

  const claveIA = normalizarTexto(ia.tratamientoClave);
  const claveGuardada = normalizarTexto(guardado.tratamientoClave);

  // Primero se comparan las claves, cuando existen en ambos registros.
  if (claveIA && claveGuardada && claveIA === claveGuardada) {
    return true;
  }

  // Como alternativa, se comparan vulnerabilidad y solución.
  const mismaVulnerabilidad =
    normalizarTexto(ia.vulnerabilidad) !== '' &&
    normalizarTexto(ia.vulnerabilidad) ===
    normalizarTexto(guardado.vulnerabilidad);

  const mismoTitulo =
    normalizarTexto(ia.titulo) !== '' &&
    normalizarTexto(ia.titulo) ===
    normalizarTexto(guardado.titulo);

  return mismaVulnerabilidad && mismoTitulo;
}

// ============================================
// FUSIONAR RECOMENDACIONES IA CON BD
// ============================================

function fusionarTratamientos(recomendacionesIA, registrosGuardados) {
  const guardados = registrosGuardados.map(
    normalizarTratamientoGuardado
  );

  const utilizados = new Set();

  const fusionados = recomendacionesIA.map(recomendacion => {
    const indiceEncontrado = guardados.findIndex((registro, indice) => {
      return (
        !utilizados.has(indice) &&
        mismoTratamiento(recomendacion, registro)
      );
    });

    if (indiceEncontrado === -1) {
      return recomendacion;
    }

    utilizados.add(indiceEncontrado);

    const encontrado = guardados[indiceEncontrado];

    // Los datos persistidos prevalecen sobre la recomendación de IA.
    return {
      ...recomendacion,
      ...encontrado,
      estado: normalizarEstado(encontrado)
    };
  });

  // Conservar también los tratamientos manuales o adicionales.
  const tratamientosAdicionales = guardados.filter(
    (registro, indice) => !utilizados.has(indice)
  );

  return [...fusionados, ...tratamientosAdicionales];
}

// ============================================
// CARGAR INFORMACIÓN DEL DASHBOARD
// ============================================

async function cargarDashboard() {
  cargando.value = true;

  try {
    const resultados = await Promise.allSettled([
      obtenerDatos('/'),
      obtenerDatos('/evaluaciones-riesgos'),
      obtenerDatos('/tratamientos')
    ]);

    // ACTIVOS
    if (resultados[0].status === 'fulfilled') {
      activos.value = extraerLista(resultados[0].value, [
        'activos'
      ]);

      console.log('Activos cargados:', activos.value);
    } else {
      console.error(
        'Error cargando activos:',
        resultados[0].reason
      );
    }

    // EVALUACIONES
    if (resultados[1].status === 'fulfilled') {
      evaluaciones.value = extraerLista(resultados[1].value, [
        'evaluaciones',
        'resultados',
        'evaluaciones_riesgos'
      ]);

      console.log('Evaluaciones cargadas:', evaluaciones.value);
    } else {
      console.error(
        'Error cargando evaluaciones:',
        resultados[1].reason
      );

      evaluaciones.value = [];
    }

    // TRATAMIENTOS GUARDADOS
    let tratamientosGuardados = [];

    if (resultados[2].status === 'fulfilled') {
      tratamientosGuardados = extraerLista(resultados[2].value, [
        'tratamientos',
        'datosTratamientos',
        'datos_tratamientos',
        'registros'
      ]);

      console.log(
        'Tratamientos guardados:',
        tratamientosGuardados
      );
    } else {
      console.error(
        'Error cargando tratamientos:',
        resultados[2].reason
      );
    }

    // EXTRAER RECOMENDACIONES DE CLARA IA
    const recomendacionesIA = [];

    evaluaciones.value.forEach(evaluacion => {
      const escenarios = obtenerEscenarios(evaluacion);

      const recomendaciones = normalizarRecomendacionesIA(
        evaluacion,
        escenarios
      );

      recomendacionesIA.push(...recomendaciones);
    });

    console.log(
      'Recomendaciones extraídas de IA:',
      recomendacionesIA
    );

    // FUSIONAR IA + POSTGRESQL
    tratamientos.value = fusionarTratamientos(
      recomendacionesIA,
      tratamientosGuardados
    );

    console.log(
      'Tratamientos finales del Dashboard:',
      tratamientos.value
    );

    console.log('Pendientes:', tratamientosPendientes.value);
    console.log('Asignados:', tratamientosAsignados.value);
    console.log('En ejecución:', tratamientosEnEjecucion.value);
    console.log('Completados:', tratamientosCompletados.value);

  } catch (error) {
    console.error('Error general del Dashboard:', error);
  } finally {
    cargando.value = false;
  }
}

// ============================================
// RECONOCER NIVEL DE RIESGO
// ============================================

function normalizarNivel(valor) {
  const nivel = normalizarTexto(valor);

  if (nivel.includes('critico') || nivel.includes('critical')) {
    return 'critico';
  }

  if (nivel === 'alto' || nivel.includes('high')) {
    return 'alto';
  }

  if (
    nivel === 'medio' ||
    nivel.includes('moderado') ||
    nivel.includes('medium')
  ) {
    return 'medio';
  }

  if (nivel === 'bajo' || nivel.includes('low')) {
    return 'bajo';
  }

  return null;
}

// ============================================
// BUSCAR NIVELES EN OBJETOS ANIDADOS
// ============================================

function buscarNiveles(objeto, resultados = [], visitados = new WeakSet()) {
  if (!objeto || typeof objeto !== 'object') return resultados;

  if (visitados.has(objeto)) return resultados;
  visitados.add(objeto);

  if (Array.isArray(objeto)) {
    objeto.forEach(elemento => {
      buscarNiveles(elemento, resultados, visitados);
    });

    return resultados;
  }

  const camposNivel = [
    'nivel_riesgo',
    'nivel',
    'nivel_residual',
    'nivel_inherente',
    'clasificacion_riesgo',
    'nivel_prioridad',
    'prioridad'
  ];

  for (const campo of camposNivel) {
    if (objeto[campo] !== undefined && objeto[campo] !== null) {
      const nivel = normalizarNivel(objeto[campo]);

      if (nivel) {
        resultados.push(nivel);
        break;
      }
    }
  }

  for (const valor of Object.values(objeto)) {
    if (valor && typeof valor === 'object') {
      buscarNiveles(valor, resultados, visitados);
    }
  }

  return resultados;
}

// ============================================
// DISTRIBUCIÓN DE RIESGOS
// ============================================

const nivelesEncontrados = computed(() => {
  const niveles = [];

  evaluaciones.value.forEach(evaluacion => {
    const escenarios = obtenerEscenarios(evaluacion);

    escenarios.forEach(riesgo => {
      const nivel = normalizarNivel(
        obtenerValor(riesgo, [
          'nivel_riesgo',
          'nivel',
          'clasificacion_riesgo'
        ])
      );

      if (nivel) {
        niveles.push(nivel);
      }
    });
  });

  return niveles;
});

const distribucion = computed(() => ({
  critico: nivelesEncontrados.value.filter(n => n === 'critico').length,
  alto: nivelesEncontrados.value.filter(n => n === 'alto').length,
  medio: nivelesEncontrados.value.filter(n => n === 'medio').length,
  bajo: nivelesEncontrados.value.filter(n => n === 'bajo').length
}));

const totalRiesgos = computed(() =>
  Object.values(distribucion.value).reduce(
    (total, cantidad) => total + cantidad,
    0
  )
);

const graficaRiesgos = computed(() => {
  const total = totalRiesgos.value;

  if (!total) return '#e9eeeb';

  const valores = [
    { valor: distribucion.value.critico, color: '#dc4545' },
    { valor: distribucion.value.alto, color: '#ef9144' },
    { valor: distribucion.value.medio, color: '#e8bd45' },
    { valor: distribucion.value.bajo, color: '#28a879' }
  ];

  let inicio = 0;

  const segmentos = valores.map(item => {
    const porcentaje = (item.valor / total) * 100;
    const fin = inicio + porcentaje;
    const segmento = `${item.color} ${inicio}% ${fin}%`;

    inicio = fin;

    return segmento;
  });

  return `conic-gradient(${segmentos.join(', ')})`;
});

// ============================================
// TRATAMIENTOS POR ESTADO
// ============================================

const tratamientosPendientes = computed(() =>
  tratamientos.value.filter(
    t => normalizarTexto(normalizarEstado(t)) === 'pendiente'
  )
);

const tratamientosAsignados = computed(() =>
  tratamientos.value.filter(
    t => normalizarTexto(normalizarEstado(t)) === 'asignado'
  )
);

const tratamientosEnEjecucion = computed(() =>
  tratamientos.value.filter(
    t => normalizarTexto(normalizarEstado(t)) === 'en ejecucion'
  )
);

const tratamientosCompletados = computed(() =>
  tratamientos.value.filter(
    t => normalizarTexto(normalizarEstado(t)) === 'completado'
  )
);

const totalPendientes = computed(() =>
  tratamientosPendientes.value.length +
  tratamientosAsignados.value.length
);

const totalCompletados = computed(() =>
  tratamientosCompletados.value.length
);

const tratamientosPorAtender = computed(() => [
  ...tratamientosPendientes.value,
  ...tratamientosAsignados.value
].slice(0, 5));

// ============================================
// PORCENTAJES
// ============================================

function porcentaje(cantidad) {
  if (!tratamientos.value.length) return 0;

  return Math.round(
    (cantidad / tratamientos.value.length) * 100
  );
}

// ============================================
// CLASE VISUAL DEL ESTADO
// ============================================

function claseEstado(tratamiento) {
  return normalizarTexto(normalizarEstado(tratamiento))
    .replace(/\s+/g, '_');
}

// ============================================
// ACTIVOS RECIENTES
// ============================================

const activosRecientes = computed(() => {
  return [...activos.value]
    .sort((a, b) => {
      const fechaA = new Date(
        a.created_at || a.fecha_registro || 0
      );

      const fechaB = new Date(
        b.created_at || b.fecha_registro || 0
      );

      return fechaB - fechaA;
    })
    .slice(0, 5);
});

// ============================================
// INICIALIZAR
// ============================================

onMounted(() => {
  cargarDashboard();
});
</script>

<style scoped>
* {
  box-sizing: border-box;
}

.dashboard {
  min-height: 100vh;
  padding: 32px;
  background: #f4f7f5;
  color: #24352d;
  font-family: "Segoe UI", Arial, sans-serif;
}

.topbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
  margin-bottom: 25px;
}

.eyebrow {
  color: #16875e;
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 1.5px;
}

.topbar h1 {
  margin: 7px 0 5px;
  font-size: 29px;
  font-weight: 750;
}

.topbar p,
.panel-heading p {
  margin: 0;
  color: #829087;
  font-size: 13px;
}

.refresh-button {
  border: 1px solid #dce8e0;
  background: white;
  color: #16875e;
  border-radius: 9px;
  padding: 11px 17px;
  font-size: 13px;
  font-weight: 700;
  cursor: pointer;
}

.refresh-button:disabled {
  opacity: .6;
  cursor: wait;
}

.welcome-card {
  min-height: 190px;
  padding: 30px 35px;
  border-radius: 17px;
  background: linear-gradient(115deg, #116b4b, #16875e 65%, #25a477);
  color: white;
  display: flex;
  align-items: center;
  justify-content: space-between;
  overflow: hidden;
  margin-bottom: 23px;
}

.welcome-content {
  max-width: 650px;
}

.welcome-label {
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 1.5px;
  opacity: .8;
}

.welcome-card h2 {
  margin: 12px 0 10px;
  font-size: 27px;
}

.welcome-card p {
  margin: 0;
  max-width: 570px;
  color: #e2f3eb;
  font-size: 13px;
  line-height: 1.7;
}

.welcome-decoration {
  min-width: 150px;
  text-align: center;
  opacity: .95;
}

.shield {
  width: 65px;
  height: 65px;
  border: 2px solid rgba(255,255,255,.65);
  border-radius: 20px;
  display: grid;
  place-items: center;
  font-size: 30px;
  margin: 0 auto 10px;
}

.welcome-decoration span {
  display: block;
  font-weight: 800;
  letter-spacing: 2px;
  font-size: 12px;
}

.welcome-decoration small {
  font-size: 10px;
  opacity: .75;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 17px;
  margin-bottom: 22px;
}

.stat-card,
.panel {
  background: white;
  border: 1px solid #e8eee9;
  border-radius: 14px;
  box-shadow: 0 3px 12px rgba(30, 70, 48, .035);
}

.stat-card {
  padding: 20px;
}

.stat-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  color: #75847b;
  font-size: 12px;
  font-weight: 600;
  gap: 8px;
}

.stat-icon {
  width: 35px;
  height: 35px;
  display: grid;
  place-items: center;
  border-radius: 10px;
  font-size: 17px;
}

.green {
  background: #e7f6ee;
  color: #16875e;
}

.purple {
  background: #f0ebfb;
  color: #8061bc;
}

.orange {
  background: #fff2e7;
  color: #df873b;
}

.blue {
  background: #e8f2fc;
  color: #4689c9;
}

.stat-card > strong {
  display: block;
  margin: 13px 0 4px;
  color: #24352d;
  font-size: 29px;
  font-weight: 750;
}

.stat-card > small {
  color: #9aa69e;
  font-size: 11px;
}

.middle-grid,
.bottom-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 20px;
  margin-bottom: 22px;
}

.panel {
  padding: 22px;
  min-width: 0;
}

.panel-heading {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 22px;
}

.panel-heading h3 {
  margin: 0 0 6px;
  font-size: 15px;
  font-weight: 750;
}

.panel-icon {
  color: #16875e;
  background: #eaf6ef;
  width: 34px;
  height: 34px;
  display: grid;
  place-items: center;
  border-radius: 9px;
  font-size: 17px;
}

.risk-content {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 45px;
  min-height: 190px;
}

.donut-container {
  display: flex;
  justify-content: center;
}

.donut {
  width: 165px;
  height: 165px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  position: relative;
}

.donut-center {
  background: white;
  border-radius: 50%;
  width: 112px;
  height: 112px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.donut-center strong {
  font-size: 28px;
}

.donut-center span {
  color: #89968e;
  font-size: 11px;
}

.risk-legend {
  display: flex;
  flex-direction: column;
  gap: 15px;
  min-width: 115px;
}

.legend-item {
  display: grid;
  grid-template-columns: 10px 1fr auto;
  gap: 9px;
  align-items: center;
  color: #78857d;
  font-size: 12px;
}

.legend-item strong {
  color: #34443a;
}

.legend-color {
  width: 9px;
  height: 9px;
  border-radius: 50%;
}

.critical {
  background: #dc4545;
}

.high {
  background: #ef9144;
}

.medium {
  background: #e8bd45;
}

.low {
  background: #28a879;
}

.panel-footer {
  border-top: 1px solid #edf1ee;
  margin-top: 18px;
  padding-top: 14px;
  color: #8b978f;
  font-size: 11px;
}

.panel-footer strong {
  color: #34443a;
}

.treatment-summary {
  display: flex;
  flex-direction: column;
  gap: 21px;
  padding: 8px 0;
}

.treatment-label {
  display: flex;
  align-items: center;
  gap: 9px;
  margin-bottom: 9px;
  font-size: 12px;
  color: #68776e;
}

.treatment-label strong {
  margin-left: auto;
  color: #34443a;
}

.status-dot {
  width: 9px;
  height: 9px;
  border-radius: 50%;
}

.pending {
  background: #e6a34c;
}

.assigned {
  background: #9c83d1;
}

.progress {
  background: #4a91d0;
}

.completed {
  background: #28a879;
}

.progress-track {
  height: 7px;
  width: 100%;
  border-radius: 10px;
  background: #edf1ee;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  border-radius: 10px;
  transition: width .3s ease;
}

.pending-fill {
  background: #e6a34c;
}

.assigned-fill {
  background: #9c83d1;
}

.progress-fill-blue {
  background: #4a91d0;
}

.completed-fill {
  background: #28a879;
}

.table-wrapper {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
  text-align: left;
}

th {
  padding: 12px 9px;
  color: #98a49c;
  font-size: 10px;
  text-transform: uppercase;
  letter-spacing: .5px;
  border-bottom: 1px solid #edf1ee;
}

td {
  padding: 14px 9px;
  color: #77847b;
  font-size: 11px;
  border-bottom: 1px solid #f0f3f1;
}

td strong {
  color: #34443a;
  font-size: 12px;
}

.pending-list {
  display: flex;
  flex-direction: column;
}

.pending-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  padding: 13px 0;
  border-bottom: 1px solid #eff2f0;
}

.pending-item-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
  min-width: 0;
}

.pending-item-info strong {
  color: #34443a;
  font-size: 12px;
}

.pending-item-info span,
.pending-item-info small {
  color: #89958d;
  font-size: 10px;
}

.state-badge {
  white-space: nowrap;
  border-radius: 20px;
  padding: 6px 9px;
  font-size: 10px;
  font-weight: 700;
  background: #f1f3f2;
  color: #78847c;
}

.state-badge.pendiente {
  background: #fff3e4;
  color: #bd792c;
}

.state-badge.asignado {
  background: #f0ebfb;
  color: #8061bc;
}

.state-badge.en_ejecucion {
  background: #e8f2fc;
  color: #4689c9;
}

.state-badge.completado {
  background: #e7f6ee;
  color: #16875e;
}

.empty-message {
  padding: 25px 10px;
  text-align: center;
  color: #9aa69e;
  font-size: 12px;
}

.assistant-card {
  display: flex;
  align-items: center;
  gap: 18px;
  padding: 22px 25px;
  background: white;
  border: 1px solid #e8eee9;
  border-radius: 14px;
}

.assistant-icon {
  flex-shrink: 0;
  width: 48px;
  height: 48px;
  display: grid;
  place-items: center;
  border-radius: 14px;
  background: #e7f6ee;
  color: #16875e;
  font-size: 24px;
}

.assistant-card h3 {
  margin: 5px 0;
  font-size: 15px;
}

.assistant-card p {
  margin: 0;
  color: #89958d;
  font-size: 11px;
  line-height: 1.6;
}

.assistant-status {
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: 7px;
  color: #16875e;
  font-size: 11px;
  white-space: nowrap;
}

.assistant-status span {
  width: 8px;
  height: 8px;
  background: #28a879;
  border-radius: 50%;
}

.dashboard-footer {
  padding: 25px 0 5px;
  text-align: center;
  color: #a1aca4;
  font-size: 10px;
}

@media (max-width: 1050px) {
  .stats-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 750px) {
  .dashboard {
    padding: 18px;
  }

  .middle-grid,
  .bottom-grid {
    grid-template-columns: 1fr;
  }

  .welcome-decoration {
    display: none;
  }

  .risk-content {
    gap: 20px;
  }

  .assistant-card {
    flex-wrap: wrap;
  }

  .assistant-status {
    margin-left: 0;
    width: 100%;
  }
}

@media (max-width: 480px) {
  .stats-grid {
    grid-template-columns: 1fr;
  }

  .topbar {
    align-items: flex-start;
    flex-direction: column;
  }

  .risk-content {
    flex-direction: column;
  }

  .risk-legend {
    width: 100%;
  }

  .welcome-card {
    padding: 24px;
  }

  .welcome-card h2 {
    font-size: 22px;
  }
}
</style>
