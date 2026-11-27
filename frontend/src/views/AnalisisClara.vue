
<template>
  <div class="risks-page">

    <!-- ENCABEZADO -->
    <header class="page-heading">
      <div>
        <span class="eyebrow">SEGURIDAD Y CUMPLIMIENTO</span>
        <h1>Gestión de riesgos</h1>
        <p>Identifica, evalúa y analiza los riesgos de seguridad de tu organización con CLARA IA.</p>
      </div>

      <div class="clara-brand">
        <span class="clara-icon">✦</span>
        <div>
          <strong>CLARA IA</strong>
          <small>SECURITY ANALYST</small>
        </div>
      </div>
    </header>

    <!-- SELECCIÓN DEL ACTIVO -->
    <section class="selection-card">
      <div class="section-heading">
        <div>
          <span class="eyebrow">EVALUACIÓN INTELIGENTE</span>
          <h2>Analizar activo tecnológico</h2>
          <p>Selecciona un activo registrado para identificar amenazas, vulnerabilidades y escenarios de riesgo.</p>
        </div>
        <span class="selection-icon">✦</span>
      </div>

      <div v-if="cargandoActivos" class="loading-state">
        Cargando activos registrados...
      </div>

      <div v-else-if="errorActivos" class="notice notice-error">
        {{ errorActivos }}
        <button class="text-button" @click="cargarActivos">Reintentar</button>
      </div>

      <div v-else-if="!activos.length" class="empty-selection">
        No tienes activos registrados. Primero registra un activo en el inventario.
      </div>

      <div v-else class="selection-controls">
        <label class="asset-select">
          <span>Activo tecnológico</span>
          <select v-model="activoSeleccionado" @change="limpiarResultado">
            <option value="">Selecciona un activo</option>
            <option
              v-for="activo in activos"
              :key="activo.id"
              :value="String(activo.id)"
            >
              {{ activo.nombre_activo }} — {{ activo.tipo_activo }}
            </option>
          </select>
        </label>

        <button
          class="primary-button analyze-button"
          type="button"
          :disabled="!activoSeleccionado || analizando"
          @click="analizarActivo"
        >
          <span v-if="analizando" class="spinner"></span>
          <span v-else>✦</span>
          {{ analizando ? 'Analizando...' : 'Analizar con CLARA IA' }}
        </button>
      </div>
    </section>

    <!-- INFORMACIÓN DEL ACTIVO -->
    <section v-if="activoActual" class="asset-card">
      <div class="asset-heading">
        <div>
          <span class="eyebrow">ACTIVO SELECCIONADO</span>
          <h2>{{ activoActual.nombre_activo }}</h2>
        </div>
        <span class="asset-type">{{ activoActual.tipo_activo || 'Activo tecnológico' }}</span>
      </div>

      <div class="asset-details">
        <div>
          <span>Área</span>
          <strong>{{ activoActual.area || 'No especificada' }}</strong>
        </div>
        <div>
          <span>Responsable</span>
          <strong>{{ activoActual.responsable || 'No especificado' }}</strong>
        </div>
        <div>
          <span>Propietario</span>
          <strong>{{ activoActual.propietario || 'No especificado' }}</strong>
        </div>
        <div>
          <span>Identificador</span>
          <strong>#{{ activoActual.id }}</strong>
        </div>
      </div>
    </section>

    <!-- CARGANDO ANÁLISIS -->
    <section v-if="analizando" class="processing-card">
      <div class="processing-icon">✦</div>
      <h2>CLARA IA está analizando el activo</h2>
      <p>Evaluando la información disponible para identificar amenazas, vulnerabilidades y escenarios de riesgo.</p>
      <div class="progress-track"><div class="progress-bar"></div></div>
      <small>Este proceso puede tardar unos momentos.</small>
    </section>

    <!-- ERROR DEL ANÁLISIS -->
    <div v-if="errorAnalisis" class="notice notice-error">
      {{ errorAnalisis }}
    </div>

    <!-- RESULTADOS -->
    <template v-if="resultado && !analizando">

      <div class="results-heading">
        <div>
          <span class="eyebrow">RESULTADOS DE CLARA IA</span>
          <h2>Evaluación de seguridad</h2>
          <p>{{ analisis.resumen || 'Análisis del activo completado.' }}</p>
        </div>
        <span class="completed-badge">
          <span></span> Análisis completado
        </span>
      </div>

      <div class="analysis-meta">
        <span>Modelo: {{ resultado.modelo || 'Ollama' }}</span>
        <span>Metodología: {{ resultado.metodologia || 'ISO 27005' }}</span>
        <span v-if="resultado.evaluacion_id">Evaluación #{{ resultado.evaluacion_id }}</span>
        <span class="temporary-badge">Vista temporal</span>
      </div>

      <!-- TARJETAS DE RESUMEN -->
      <section class="summary-grid">
        <article class="summary-card">
          <div class="summary-icon icon-purple">⚠</div>
          <div>
            <span class="summary-label">Amenazas</span>
            <strong class="summary-number">{{ amenazas.length }}</strong>
            <span class="summary-note">identificadas por IA</span>
          </div>
        </article>

        <article class="summary-card">
          <div class="summary-icon icon-orange">⌕</div>
          <div>
            <span class="summary-label">Vulnerabilidades</span>
            <strong class="summary-number">{{ vulnerabilidades.length }}</strong>
            <span class="summary-note">detectadas por IA</span>
          </div>
        </article>

        <article class="summary-card">
          <div class="summary-icon icon-green">◈</div>
          <div>
            <span class="summary-label">Riesgos identificados</span>
            <strong class="summary-number">{{ riesgos.length }}</strong>
            <span class="summary-note">escenarios generados</span>
          </div>
        </article>

        <article
          v-for="nivel in niveles"
          :key="nivel"
          class="summary-card severity-card"
        >
          <span class="severity-dot" :class="`dot-${claseNivel(nivel)}`"></span>
          <div>
            <span class="summary-label">{{ nivel }}</span>
            <strong class="summary-number">{{ contarNivel(nivel) }}</strong>
            <span class="summary-note">riesgos</span>
          </div>
        </article>
      </section>

      <!-- REGISTRO DE RIESGOS -->
      <section class="content-card">
        <div class="list-heading">
          <div>
            <h2>Escenarios de riesgo identificados</h2>
            <p>Resultados generados a partir de la información del activo seleccionado.</p>
          </div>
          <span class="record-count">{{ riesgos.length }} escenarios</span>
        </div>

        <div v-if="riesgos.length" class="table-scroll">
          <table>
            <thead>
              <tr>
                <th>Riesgo identificado</th>
                <th>Nivel</th>
                <th>Probabilidad</th>
                <th>Impacto</th>
                <th>Amenaza</th>
                <th>Vulnerabilidad</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(riesgo, index) in riesgos" :key="index">
                <td class="risk-cell">
                  <strong>{{ riesgo.nombre || riesgo.escenario_riesgo || 'Escenario de riesgo' }}</strong>
                  <span>{{ riesgo.descripcion || 'Sin descripción adicional.' }}</span>
                </td>
                <td>
                  <span class="level-badge" :class="`level-${claseNivel(riesgo.nivel_riesgo)}`">
                    <span class="severity-dot"></span>
                    {{ riesgo.nivel_riesgo || 'Sin clasificar' }}
                  </span>
                </td>
                <td>
                  <span class="score">{{ mostrarValor(riesgo.probabilidad) }} / 5</span>
                </td>
                <td>
                  <span class="score">{{ mostrarValor(riesgo.impacto) }} / 5</span>
                </td>
                <td>{{ mostrarValor(riesgo.amenaza) }}</td>
                <td>{{ mostrarValor(riesgo.vulnerabilidad) }}</td>
              </tr>
            </tbody>
          </table>
        </div>

        <div v-else class="empty-state">
          No se generaron escenarios de riesgo en esta evaluación.
        </div>
      </section>

      <!-- AMENAZAS Y VULNERABILIDADES -->
      <div class="two-columns">

        <section class="content-card">
          <div class="list-heading">
            <div>
              <h2>Amenazas identificadas</h2>
              <p>Eventos que podrían afectar al activo.</p>
            </div>
            <span class="small-count">{{ amenazas.length }}</span>
          </div>

          <div v-if="amenazas.length" class="result-list">
            <article v-for="(item, index) in amenazas" :key="index" class="result-item">
              <div class="result-marker threat-marker">!</div>
              <div>
                <strong>{{ tituloItem(item, 'Amenaza') }}</strong>
                <p>{{ descripcionItem(item) }}</p>
                <small v-if="item.evidencia">Evidencia: {{ item.evidencia }}</small>
              </div>
            </article>
          </div>
          <div v-else class="empty-state">No se identificaron amenazas.</div>
        </section>

        <section class="content-card">
          <div class="list-heading">
            <div>
              <h2>Vulnerabilidades identificadas</h2>
              <p>Debilidades que podrían ser aprovechadas.</p>
            </div>
            <span class="small-count">{{ vulnerabilidades.length }}</span>
          </div>

          <div v-if="vulnerabilidades.length" class="result-list">
            <article v-for="(item, index) in vulnerabilidades" :key="index" class="result-item">
              <div class="result-marker vulnerability-marker">⌕</div>
              <div>
                <strong>{{ tituloItem(item, 'Vulnerabilidad') }}</strong>
                <p>{{ descripcionItem(item) }}</p>
                <small v-if="item.evidencia">Evidencia: {{ item.evidencia }}</small>
              </div>
            </article>
          </div>
          <div v-else class="empty-state">No se identificaron vulnerabilidades.</div>
        </section>
      </div>

      <!-- IMPACTO CIA -->
      <section class="content-card">
        <div class="list-heading">
          <div>
            <h2>Evaluación de impacto — Triada CIA</h2>
            <p>Impactos identificados sobre la confidencialidad, integridad y disponibilidad.</p>
          </div>
        </div>

        <div class="cia-grid">
          <article class="cia-card">
            <div class="cia-symbol">C</div>
            <div>
              <strong>Confidencialidad</strong>
              <p>{{ mostrarValor(analisis.impactos?.confidencialidad) }}</p>
            </div>
          </article>
          <article class="cia-card">
            <div class="cia-symbol">I</div>
            <div>
              <strong>Integridad</strong>
              <p>{{ mostrarValor(analisis.impactos?.integridad) }}</p>
            </div>
          </article>
          <article class="cia-card">
            <div class="cia-symbol">D</div>
            <div>
              <strong>Disponibilidad</strong>
              <p>{{ mostrarValor(analisis.impactos?.disponibilidad) }}</p>
            </div>
          </article>
        </div>
      </section>

      <!-- RECOMENDACIONES -->
      <section class="content-card">
        <div class="list-heading">
          <div>
            <h2>Recomendaciones de CLARA IA</h2>
            <p>Acciones sugeridas para tratar los riesgos identificados.</p>
          </div>
          <span class="small-count">{{ recomendaciones.length }}</span>
        </div>

        <div v-if="recomendaciones.length" class="recommendation-list">
          <article v-for="(item, index) in recomendaciones" :key="index" class="recommendation-item">
            <span class="recommendation-check">✓</span>
            <div>
              <strong>{{ typeof item === 'string' ? item : item.accion || item.nombre || 'Recomendación' }}</strong>
              <p v-if="typeof item !== 'string'">
                {{ item.descripcion || item.riesgo_relacionado || '' }}
              </p>
              <span v-if="item.prioridad" class="priority-label">
                Prioridad: {{ item.prioridad }}
              </span>
            </div>
          </article>
        </div>
        <div v-else class="empty-state">No se recibieron recomendaciones.</div>
      </section>

      <!-- INFORMACIÓN FALTANTE -->
      <section v-if="informacionFaltante.length" class="content-card">
        <div class="list-heading">
          <div>
            <h2>Información pendiente</h2>
            <p>Datos que podrían ayudar a mejorar la evaluación del activo.</p>
          </div>
        </div>
        <ul class="missing-list">
          <li v-for="(item, index) in informacionFaltante" :key="index">
            {{ typeof item === 'string' ? item : JSON.stringify(item) }}
          </li>
        </ul>
      </section>

      <!-- DETALLE TÉCNICO -->
      <details class="technical-details">
        <summary>Consultar respuesta técnica completa de CLARA IA</summary>
        <pre>{{ JSON.stringify(analisis, null, 2) }}</pre>
      </details>

    </template>

    <!-- ESTADO INICIAL -->
    <section v-if="!resultado && !analizando && !errorAnalisis" class="welcome-card">
      <div class="welcome-icon">✦</div>
      <h2>Bienvenido al análisis inteligente de riesgos</h2>
      <p>Selecciona un activo de tu inventario y permite que CLARA IA analice su información para identificar amenazas, vulnerabilidades y escenarios de riesgo.</p>
    </section>

  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

const API_URL = 'http://localhost:4000'

const niveles = ['Crítico', 'Alto', 'Medio', 'Bajo']

const activos = ref([])
const activoSeleccionado = ref('')
const cargandoActivos = ref(false)
const analizando = ref(false)
const errorActivos = ref('')
const errorAnalisis = ref('')
const resultado = ref(null)

const activoActual = computed(() =>
  activos.value.find(
    activo => String(activo.id) === String(activoSeleccionado.value)
  )
)

const analisis = computed(() => resultado.value?.analisis || {})

function listaAnalisis(nombres) {
  for (const nombre of nombres) {
    if (Array.isArray(analisis.value[nombre])) {
      return analisis.value[nombre]
    }
  }
  return []
}

const amenazas = computed(() =>
  listaAnalisis(['amenazas', 'amenazas_identificadas'])
)

const vulnerabilidades = computed(() =>
  listaAnalisis(['vulnerabilidades', 'vulnerabilidades_identificadas'])
)

const riesgos = computed(() =>
  listaAnalisis([
    'escenarios_de_riesgo',
    'escenarios_riesgo',
    'escenarios_identificados',
    'riesgos_identificados',
    'riesgos'
  ])
)

const recomendaciones = computed(() =>
  listaAnalisis([
    'recomendaciones_de_tratamiento',
    'recomendaciones',
    'tratamientos',
    'acciones_recomendadas'
  ])
)

const informacionFaltante = computed(() =>
  listaAnalisis(['informacion_faltante', 'datos_faltantes'])
)

function obtenerToken() {
  return (
    localStorage.getItem('token') ||
    localStorage.getItem('accessToken') ||
    localStorage.getItem('authToken')
  )
}

function obtenerHeaders() {
  const token = obtenerToken()

  if (!token) {
    throw new Error('No se encontró el token. Inicia sesión nuevamente.')
  }

  return {
    'Content-Type': 'application/json',
    Authorization: `Bearer ${token}`
  }
}

async function cargarActivos() {
  cargandoActivos.value = true
  errorActivos.value = ''

  try {
    const respuesta = await fetch(`${API_URL}/activos`, {
      method: 'GET',
      headers: obtenerHeaders()
    })

    const datos = await respuesta.json()

    if (!respuesta.ok) {
      throw new Error(datos.error || 'No fue posible cargar los activos.')
    }

    const lista = Array.isArray(datos)
      ? datos
      : datos.activos || datos.data || []

    if (!Array.isArray(lista)) {
      throw new Error('El servidor no devolvió una lista válida.')
    }

    activos.value = lista
  } catch (error) {
    console.error('Error cargando activos:', error)
    errorActivos.value = error.message
  } finally {
    cargandoActivos.value = false
  }
}

function limpiarResultado() {
  resultado.value = null
  errorAnalisis.value = ''
}

async function analizarActivo() {
  if (!activoSeleccionado.value) {
    errorAnalisis.value = 'Selecciona un activo antes de analizar.'
    return
  }

  analizando.value = true
  resultado.value = null
  errorAnalisis.value = ''

  try {
    const respuesta = await fetch(
      `${API_URL}/activos/${activoSeleccionado.value}/evaluar-riesgo`,
      {
        method: 'POST',
        headers: obtenerHeaders()
      }
    )

    const datos = await respuesta.json()

    if (!respuesta.ok) {
      throw new Error(datos.error || 'CLARA IA no pudo realizar el análisis.')
    }

    if (!datos.analisis) {
      throw new Error('El servidor no devolvió un análisis válido.')
    }

    resultado.value = datos
  } catch (error) {
    console.error('Error analizando activo:', error)
    errorAnalisis.value = error.message
  } finally {
    analizando.value = false
  }
}

function contarNivel(nivel) {
  return riesgos.value.filter(
    riesgo => normalizarNivel(riesgo.nivel_riesgo || riesgo.nivel) === normalizarNivel(nivel)
  ).length
}

function normalizarNivel(valor) {
  return String(valor || '')
    .toLowerCase()
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
}

function claseNivel(nivel) {
  const valor = normalizarNivel(nivel)

  if (valor.includes('critico')) return 'critico'
  if (valor.includes('alto')) return 'alto'
  if (valor.includes('medio')) return 'medio'
  if (valor.includes('bajo')) return 'bajo'

  return 'sin-clasificar'
}

function tituloItem(item, defecto) {
  if (typeof item === 'string') return item

  return (
    item?.nombre ||
    item?.titulo ||
    item?.amenaza ||
    item?.vulnerabilidad ||
    defecto
  )
}

function descripcionItem(item) {
  if (typeof item === 'string') return item

  return (
    item?.descripcion ||
    item?.detalle ||
    item?.justificacion ||
    'Sin descripción adicional.'
  )
}

function mostrarValor(valor) {
  if (valor === null || valor === undefined || valor === '') {
    return 'No especificado'
  }

  if (typeof valor === 'object') {
    return JSON.stringify(valor)
  }

  return String(valor)
}

onMounted(cargarActivos)
</script>

<style scoped>
.risks-page {
  min-height: 100vh;
  padding: 30px 36px 45px;
  background: #f4f7f5;
  color: #24352d;
  font-family: 'Segoe UI', Arial, sans-serif;
}

.risks-page * { box-sizing: border-box; }

.page-heading, .section-heading, .list-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
}

.page-heading { margin-bottom: 25px; }
.eyebrow { color: #16875e; font-size: 10px; font-weight: 800; letter-spacing: 1.3px; }
.page-heading h1 { margin: 8px 0 6px; color: #20352b; font-size: 29px; }
.page-heading p, .section-heading p, .list-heading p, .results-heading p {
  margin: 0;
  color: #7c8982;
  font-size: 12px;
  line-height: 1.6;
}

.clara-brand { display: flex; align-items: center; gap: 10px; }
.clara-icon {
  display: grid;
  width: 42px;
  height: 42px;
  place-items: center;
  border-radius: 12px;
  background: #e5f4eb;
  color: #16875e;
  font-size: 25px;
}
.clara-brand strong, .clara-brand small { display: block; }
.clara-brand strong { color: #24533e; font-size: 13px; }
.clara-brand small { margin-top: 3px; color: #829087; font-size: 9px; letter-spacing: 1px; }

.selection-card, .asset-card, .content-card, .welcome-card, .processing-card {
  margin-bottom: 19px;
  padding: 22px 24px;
  border: 1px solid #e6ece8;
  border-radius: 12px;
  background: #fff;
  box-shadow: 0 3px 12px rgba(33, 58, 44, .035);
}

.selection-card { border-top: 3px solid #16875e; }
.section-heading { margin-bottom: 20px; }
.section-heading h2, .asset-heading h2, .results-heading h2 {
  margin: 6px 0;
  color: #263b30;
  font-size: 18px;
}
.section-heading p { max-width: 620px; }
.selection-icon { color: #16875e; font-size: 30px; }

.selection-controls { display: flex; align-items: flex-end; gap: 14px; }
.asset-select { display: flex; flex: 1; flex-direction: column; gap: 7px; }
.asset-select span { color: #506157; font-size: 11px; font-weight: 700; }
.asset-select select {
  width: 100%;
  min-height: 42px;
  padding: 10px 12px;
  border: 1px solid #dfe8e2;
  border-radius: 7px;
  outline: 0;
  background: #fff;
  color: #34463b;
  font: inherit;
  font-size: 12px;
}
.asset-select select:focus { border-color: #16875e; box-shadow: 0 0 0 3px rgba(22, 135, 94, .08); }

.primary-button {
  display: inline-flex;
  min-height: 42px;
  align-items: center;
  justify-content: center;
  gap: 9px;
  padding: 10px 17px;
  border: 0;
  border-radius: 8px;
  background: #16875e;
  color: #fff;
  font: inherit;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
}
.primary-button:hover { background: #106d4b; }
.primary-button:disabled { opacity: .55; cursor: not-allowed; }
.analyze-button { min-width: 195px; }

.asset-card { padding: 20px 24px; }
.asset-heading { display: flex; justify-content: space-between; align-items: center; gap: 12px; }
.asset-heading h2 { font-size: 16px; }
.asset-type, .record-count, .small-count {
  padding: 6px 10px;
  border-radius: 20px;
  background: #eaf5ee;
  color: #287c58;
  font-size: 10px;
  font-weight: 700;
}
.asset-details {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
  margin-top: 17px;
}
.asset-details > div { padding: 12px; border-radius: 7px; background: #f7f9f7; min-width: 0; }
.asset-details span, .asset-details strong { display: block; overflow-wrap: anywhere; }
.asset-details span { margin-bottom: 6px; color: #829087; font-size: 10px; }
.asset-details strong { color: #34483b; font-size: 11px; }

.results-heading { display: flex; justify-content: space-between; align-items: center; gap: 15px; margin: 26px 0 12px; }
.results-heading h2 { font-size: 21px; }
.results-heading p { max-width: 750px; }
.completed-badge {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 8px 11px;
  border-radius: 20px;
  background: #eaf6ef;
  color: #287c58;
  font-size: 10px;
  font-weight: 700;
  white-space: nowrap;
}
.completed-badge span { width: 7px; height: 7px; border-radius: 50%; background: #319a6e; }

.analysis-meta { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 16px; }
.analysis-meta span { padding: 6px 9px; border-radius: 6px; background: #fff; border: 1px solid #e6ece8; color: #718078; font-size: 10px; }
.analysis-meta .temporary-badge { background: #fff8e9; border-color: #f2e3bd; color: #99751f; }

.summary-grid {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: 11px;
  margin-bottom: 19px;
}
.summary-card {
  display: flex;
  min-height: 96px;
  align-items: center;
  gap: 11px;
  padding: 14px 12px;
  border: 1px solid #e6ece8;
  border-radius: 10px;
  background: #fff;
  box-shadow: 0 3px 12px rgba(33, 58, 44, .025);
  min-width: 0;
}
.summary-icon { display: grid; width: 34px; height: 34px; flex: 0 0 34px; place-items: center; border-radius: 9px; font-size: 17px; }
.icon-purple { background: #f0ebfa; color: #8060b4; }
.icon-orange { background: #fff1e5; color: #c67c35; }
.icon-green { background: #e8f5ed; color: #16875e; }
.summary-label, .summary-note { display: block; color: #78877e; font-size: 9px; }
.summary-number { display: block; margin: 5px 0 3px; color: #24382d; font-size: 23px; line-height: 1; }
.summary-note { font-size: 8px; }
.severity-card { gap: 9px; }
.severity-dot { display: inline-block; width: 8px; height: 8px; flex: 0 0 8px; border-radius: 50%; background: #9aa59f; }
.dot-critico, .level-critico .severity-dot { background: #c94d4d; }
.dot-alto, .level-alto .severity-dot { background: #df8536; }
.dot-medio, .level-medio .severity-dot { background: #d0a52e; }
.dot-bajo, .level-bajo .severity-dot { background: #319a6e; }

.content-card { padding: 20px 22px; }
.list-heading { margin-bottom: 16px; }
.list-heading h2 { margin: 0 0 5px; color: #263b30; font-size: 15px; }
.list-heading p { font-size: 10px; }
.record-count, .small-count { white-space: nowrap; }

.table-scroll { width: 100%; overflow-x: auto; }
table { width: 100%; min-width: 850px; border-collapse: collapse; text-align: left; }
thead { background: #f7f9f7; }
th { padding: 12px; border-bottom: 1px solid #e8eee9; color: #718078; font-size: 9px; font-weight: 800; text-transform: uppercase; }
td { padding: 14px 12px; border-bottom: 1px solid #eef2ef; color: #596a60; font-size: 10px; vertical-align: middle; }
tbody tr:last-child td { border-bottom: 0; }
tbody tr:hover { background: #fbfdfb; }
.risk-cell { min-width: 190px; }
.risk-cell strong, .risk-cell span { display: block; }
.risk-cell strong { margin-bottom: 5px; color: #263b30; font-size: 11px; }
.risk-cell span { color: #7c8982; line-height: 1.5; }
.level-badge { display: inline-flex; align-items: center; gap: 6px; padding: 5px 8px; border-radius: 20px; background: #f2f4f3; color: #596a60; font-size: 9px; font-weight: 700; white-space: nowrap; }
.level-critico { background: #fff0ef; color: #b64343; }
.level-alto { background: #fff4e9; color: #ba6a20; }
.level-medio { background: #fff9e8; color: #967418; }
.level-bajo { background: #eaf6ef; color: #287c58; }
.score { color: #34483b; font-weight: 700; }

.two-columns { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 17px; }
.two-columns .content-card { min-width: 0; }
.result-list { display: flex; flex-direction: column; gap: 10px; }
.result-item { display: flex; gap: 11px; padding: 13px; border: 1px solid #edf1ee; border-radius: 8px; background: #fbfcfb; }
.result-marker { display: grid; width: 27px; height: 27px; flex: 0 0 27px; place-items: center; border-radius: 8px; font-weight: 800; }
.threat-marker { background: #fff0ef; color: #bd5650; }
.vulnerability-marker { background: #fff4e9; color: #bd782e; }
.result-item strong { color: #34483b; font-size: 11px; }
.result-item p { margin: 6px 0; color: #75837a; font-size: 10px; line-height: 1.6; }
.result-item small { color: #9aa59f; font-size: 9px; line-height: 1.5; }

.cia-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 13px; }
.cia-card { display: flex; align-items: center; gap: 13px; min-height: 85px; padding: 15px; border: 1px solid #e8eee9; border-radius: 9px; background: #fbfcfb; }
.cia-symbol { display: grid; width: 37px; height: 37px; flex: 0 0 37px; place-items: center; border-radius: 10px; background: #e8f5ed; color: #16875e; font-size: 16px; font-weight: 800; }
.cia-card strong { color: #34483b; font-size: 11px; }
.cia-card p { margin: 6px 0 0; color: #75837a; font-size: 10px; line-height: 1.5; overflow-wrap: anywhere; }

.recommendation-list { display: flex; flex-direction: column; gap: 10px; }
.recommendation-item { display: flex; gap: 12px; padding: 13px; border: 1px solid #e8eee9; border-radius: 8px; background: #fbfcfb; }
.recommendation-check { display: grid; width: 25px; height: 25px; flex: 0 0 25px; place-items: center; border-radius: 50%; background: #e8f5ed; color: #16875e; font-weight: 800; }
.recommendation-item strong { color: #34483b; font-size: 11px; }
.recommendation-item p { margin: 6px 0; color: #75837a; font-size: 10px; line-height: 1.5; }
.priority-label { display: inline-block; margin-top: 5px; color: #a77b23; font-size: 9px; font-weight: 700; }

.missing-list { padding-left: 20px; color: #718078; font-size: 11px; line-height: 1.8; }
.empty-state { padding: 24px 12px; color: #89958e; font-size: 11px; text-align: center; }

.welcome-card, .processing-card { padding: 42px 24px; text-align: center; }
.welcome-icon, .processing-icon { display: grid; width: 54px; height: 54px; margin: 0 auto 15px; place-items: center; border-radius: 16px; background: #e8f5ed; color: #16875e; font-size: 27px; }
.welcome-card h2, .processing-card h2 { margin: 0 0 9px; color: #34483b; font-size: 17px; }
.welcome-card p, .processing-card p { max-width: 580px; margin: 0 auto; color: #89958e; font-size: 11px; line-height: 1.7; }
.processing-card small { display: block; margin-top: 12px; color: #89958e; font-size: 10px; }
.progress-track { width: min(350px, 90%); height: 5px; margin: 22px auto 0; overflow: hidden; border-radius: 5px; background: #e8eee9; }
.progress-bar { width: 35%; height: 100%; border-radius: 5px; background: #16875e; animation: progress 1.5s ease-in-out infinite alternate; }
@keyframes progress { from { width: 15%; } to { width: 90%; } }

.technical-details { margin: 18px 0; padding: 15px 18px; border: 1px solid #e6ece8; border-radius: 9px; background: #fff; color: #287c58; font-size: 11px; cursor: pointer; }
.technical-details pre { max-height: 450px; margin-top: 15px; padding: 15px; overflow: auto; border-radius: 7px; background: #f4f7f5; color: #34483b; font-size: 10px; white-space: pre-wrap; overflow-wrap: anywhere; }

.notice { margin-bottom: 15px; padding: 11px 14px; border: 1px solid; border-radius: 8px; font-size: 11px; }
.notice-error { border-color: #f2d1cf; background: #fff3f2; color: #a93c35; }
.text-button { margin-left: 8px; border: 0; background: transparent; color: inherit; font-weight: 700; cursor: pointer; }
.loading-state, .empty-selection { padding: 18px; color: #89958e; font-size: 11px; text-align: center; }

.spinner { width: 13px; height: 13px; border: 2px solid white; border-top-color: transparent; border-radius: 50%; animation: spin .7s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }

@media (max-width: 1150px) {
  .summary-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
}
@media (max-width: 760px) {
  .risks-page { padding: 20px 15px 35px; }
  .page-heading { align-items: flex-start; }
  .clara-brand { display: none; }
  .selection-controls { align-items: stretch; flex-direction: column; }
  .analyze-button { width: 100%; }
  .asset-details { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .two-columns { grid-template-columns: 1fr; }
  .results-heading { align-items: flex-start; flex-direction: column; }
  .cia-grid { grid-template-columns: 1fr; }
}
@media (max-width: 480px) {
  .summary-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .summary-card { padding: 11px 9px; gap: 8px; }
  .summary-icon { width: 29px; height: 29px; flex-basis: 29px; }
  .summary-number { font-size: 20px; }
  .section-heading { align-items: flex-start; }
  .asset-details { grid-template-columns: 1fr 1fr; }
}
</style>
