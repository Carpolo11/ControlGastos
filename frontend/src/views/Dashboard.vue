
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
// TOKEN
// ============================================

function obtenerToken() {
  return (
    localStorage.getItem('token') ||
    localStorage.getItem('accessToken') ||
    localStorage.getItem('jwt')
  );
}

// ============================================
// EXTRAER LISTAS DE LAS RESPUESTAS
// ============================================

function extraerLista(data, propiedades = []) {
  if (Array.isArray(data)) return data;

  if (!data || typeof data !== 'object') return [];

  for (const propiedad of propiedades) {
    if (Array.isArray(data[propiedad])) {
      return data[propiedad];
    }
  }

  return [];
}

// ============================================
// CONSULTAR API
// ============================================

async function obtenerDatos(ruta, propiedades = []) {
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

  if (!respuesta.ok) {
    const detalle = await respuesta.text();
    throw new Error(`Error ${respuesta.status}: ${detalle}`);
  }

  const data = await respuesta.json();

  console.log(`Respuesta de ${ruta}:`, data);

  return extraerLista(data, propiedades);
}

// ============================================
// CARGAR INFORMACIÓN DEL DASHBOARD
// ============================================

async function cargarDashboard() {
  cargando.value = true;

  try {
    const resultados = await Promise.allSettled([
      obtenerDatos('/', ['activos']),
      obtenerDatos('/evaluaciones-riesgos', ['evaluaciones']),
      obtenerDatos('/tratamientos', ['tratamientos'])
    ]);

    if (resultados[0].status === 'fulfilled') {
      activos.value = resultados[0].value;
    } else {
      console.error('Error cargando activos:', resultados[0].reason);
    }

    if (resultados[1].status === 'fulfilled') {
      evaluaciones.value = resultados[1].value;
    } else {
      console.error('Error cargando evaluaciones:', resultados[1].reason);
    }

    if (resultados[2].status === 'fulfilled') {
      tratamientos.value = resultados[2].value;
    } else {
      console.error('Error cargando tratamientos:', resultados[2].reason);
    }

  } catch (error) {
    console.error('Error general del dashboard:', error);
  } finally {
    cargando.value = false;
  }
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

// ============================================
// RECONOCER NIVEL DE RIESGO
// ============================================

function normalizarNivel(valor) {
  const nivel = normalizarTexto(valor);

  if (
    nivel.includes('critico') ||
    nivel.includes('critical')
  ) {
    return 'critico';
  }

  if (
    nivel === 'alto' ||
    nivel.includes('high')
  ) {
    return 'alto';
  }

  if (
    nivel === 'medio' ||
    nivel.includes('moderado') ||
    nivel.includes('medium')
  ) {
    return 'medio';
  }

  if (
    nivel === 'bajo' ||
    nivel.includes('low')
  ) {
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

  for (const [clave, valor] of Object.entries(objeto)) {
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
    const encontrados = buscarNiveles(evaluacion);
    niveles.push(...encontrados);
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
  Object.values(distribucion.value).reduce((total, cantidad) => total + cantidad, 0)
);

const graficaRiesgos = computed(() => {
  const total = totalRiesgos.value;

  if (!total) {
    return '#e9eeeb';
  }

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
// NORMALIZAR ESTADO DE TRATAMIENTOS
// ============================================

function normalizarEstado(tratamiento) {
  const estado = normalizarTexto(
    tratamiento.estado ??
    tratamiento.estado_tratamiento ??
    tratamiento.estado_tarea ??
    ''
  );

  if (estado === 'pendiente') return 'pendiente';

  if (estado === 'asignado') return 'asignado';

  if (
    estado === 'en ejecucion' ||
    estado === 'en progreso' ||
    estado === 'en curso'
  ) {
    return 'en_ejecucion';
  }

  if (
    estado === 'completado' ||
    estado === 'finalizado'
  ) {
    return 'completado';
  }

  return 'desconocido';
}

// ============================================
// FILTRAR TRATAMIENTOS POR ESTADO
// ============================================

const tratamientosPendientes = computed(() =>
  tratamientos.value.filter(t =>
    normalizarEstado(t) === 'pendiente'
  )
);

const tratamientosAsignados = computed(() =>
  tratamientos.value.filter(t =>
    normalizarEstado(t) === 'asignado'
  )
);

const tratamientosEnEjecucion = computed(() =>
  tratamientos.value.filter(t =>
    normalizarEstado(t) === 'en_ejecucion'
  )
);

const tratamientosCompletados = computed(() =>
  tratamientos.value.filter(t =>
    normalizarEstado(t) === 'completado'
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
  return normalizarEstado(tratamiento);
}

// ============================================
// ACTIVOS RECIENTES
// ============================================

const activosRecientes = computed(() => {
  return [...activos.value]
    .sort((a, b) => {
      const fechaA = new Date(a.created_at || a.fecha_registro || 0);
      const fechaB = new Date(b.created_at || b.fecha_registro || 0);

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
