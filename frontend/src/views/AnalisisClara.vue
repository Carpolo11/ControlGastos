<template>
  <div class="risks-page">

    <!-- ENCABEZADO -->
    <header class="page-heading">
      <div>
        <span class="eyebrow">SEGURIDAD Y CUMPLIMIENTO</span>
        <h1>Centro de gestión de riesgos</h1>
        <p>
          Identifica, evalúa y trata los riesgos tecnológicos de tu organización
          con inteligencia artificial.
        </p>
      </div>

      <div class="clara-brand">
        <div class="clara-icon">✦</div>
        <div>
          <strong>CLARA IA</strong>
          <small>SECURITY ANALYST</small>
        </div>
      </div>
    </header>

    <!-- SELECCIÓN DEL ACTIVO -->
    <section class="panel selection-panel">
      <div class="panel-heading">
        <div>
          <span class="eyebrow">EVALUACIÓN INTELIGENTE</span>
          <h2>Analizar activo tecnológico</h2>
          <p>
            Selecciona un activo del inventario para realizar su evaluación
            de riesgos.
          </p>
        </div>
        <div class="heading-icon">✦</div>
      </div>

      <div v-if="cargandoActivos" class="loading-state">
        <span class="spinner dark-spinner"></span>
        Cargando activos registrados...
      </div>

      <div v-else-if="errorActivos" class="notice notice-error">
        {{ errorActivos }}
        <button class="text-button" @click="cargarActivos">
          Reintentar
        </button>
      </div>

      <div v-else-if="!activos.length" class="empty-state">
        No tienes activos registrados en el inventario.
      </div>

      <div v-else class="selection-controls">
        <label class="asset-select">
          <span>Activo tecnológico</span>
          <select
            v-model="activoSeleccionado"
            @change="limpiarResultado"
          >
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
          class="primary-button"
          type="button"
          :disabled="!activoSeleccionado || analizando"
          @click="analizarActivo"
        >
          <span v-if="analizando" class="spinner"></span>
          <span v-else>✦</span>
          {{ analizando ? 'Analizando activo...' : 'Analizar con CLARA IA' }}
        </button>
      </div>
    </section>

    <!-- ACTIVO SELECCIONADO -->
    <section v-if="activoActual" class="panel asset-panel">
      <div class="asset-heading">
        <div class="asset-main">
          <div class="asset-icon">▣</div>
          <div>
            <span class="eyebrow">ACTIVO SELECCIONADO</span>
            <h2>{{ activoActual.nombre_activo }}</h2>
            <p>{{ activoActual.uso || 'Sin descripción registrada' }}</p>
          </div>
        </div>

        <span class="asset-type">
          {{ activoActual.tipo_activo || 'Activo tecnológico' }}
        </span>
      </div>

      <div class="asset-details">
        <div class="detail-item">
          <span>Área responsable</span>
          <strong>{{ activoActual.area || 'No especificada' }}</strong>
        </div>

        <div class="detail-item">
          <span>Responsable</span>
          <strong>{{ activoActual.responsable || 'No especificado' }}</strong>
        </div>

        <div class="detail-item">
          <span>Identificador</span>
          <strong>#{{ activoActual.id }}</strong>
        </div>

        <div class="detail-item">
          <span>Clasificación</span>
          <strong>{{ activoActual.clasificacion || 'No especificada' }}</strong>
        </div>
      </div>
    </section>

    <!-- PROCESANDO -->
    <section v-if="analizando" class="panel processing-panel">
      <div class="processing-icon">✦</div>
      <h2>CLARA IA está analizando el activo</h2>
      <p>
        Evaluando amenazas, vulnerabilidades, impactos y posibles escenarios
        de riesgo.
      </p>
      <div class="progress-track">
        <div class="progress-bar"></div>
      </div>
      <small>
        El análisis puede tardar algunos minutos dependiendo del modelo de IA.
      </small>
    </section>

    <!-- ERROR -->
    <div v-if="errorAnalisis" class="notice notice-error">
      {{ errorAnalisis }}
    </div>

    <!-- RESULTADOS -->
    <template v-if="resultado && !analizando">

      <!-- ENCABEZADO RESULTADOS -->
      <section class="results-header">
        <div>
          <span class="eyebrow">RESULTADOS DEL ANÁLISIS</span>
          <h2>Diagnóstico de seguridad</h2>
          <p>
            {{ analisis.resumen || 'Análisis del activo completado por CLARA IA.' }}
          </p>
        </div>

        <div class="status-badge">
          <span></span>
          Evaluación completada
        </div>
      </section>

      <div class="analysis-meta">
        <span>
          <strong>Modelo:</strong>
          {{ resultado.modelo || 'Ollama' }}
        </span>
        <span>
          <strong>Metodología:</strong>
          {{ resultado.metodologia || 'ISO/IEC 27005' }}
        </span>
        <span v-if="resultado.evaluacion_id">
          <strong>Evaluación:</strong>
          #{{ resultado.evaluacion_id }}
        </span>
        <span class="temporary-badge">Vista temporal</span>
      </div>

      <!-- INDICADORES -->
      <section class="metrics-grid">

        <article class="metric-card">
          <div class="metric-top">
            <span class="metric-icon purple">⚠</span>
            <span class="metric-caption">IDENTIFICACIÓN</span>
          </div>
          <strong>{{ amenazas.length }}</strong>
          <p>Amenazas identificadas</p>
        </article>

        <article class="metric-card">
          <div class="metric-top">
            <span class="metric-icon orange">⌕</span>
            <span class="metric-caption">DEBILIDADES</span>
          </div>
          <strong>{{ vulnerabilidades.length }}</strong>
          <p>Vulnerabilidades detectadas</p>
        </article>

        <article class="metric-card">
          <div class="metric-top">
            <span class="metric-icon green">◈</span>
            <span class="metric-caption">EVALUACIÓN</span>
          </div>
          <strong>{{ riesgos.length }}</strong>
          <p>Escenarios de riesgo</p>
        </article>

        <article class="metric-card">
          <div class="metric-top">
            <span class="metric-icon red">!</span>
            <span class="metric-caption">NIVEL CRÍTICO</span>
          </div>
          <strong>{{ contarNivel('Crítico') }}</strong>
          <p>Riesgos críticos</p>
        </article>
      </section>

      <!-- DISTRIBUCIÓN DE RIESGOS -->
      <section class="panel distribution-panel">
        <div class="section-title">
          <div>
            <span class="eyebrow">ESTADO DE SEGURIDAD</span>
            <h2>Distribución de riesgos</h2>
            <p>Clasificación de los escenarios según su nivel de riesgo.</p>
          </div>
        </div>

        <div class="distribution-grid">
          <div
            v-for="nivel in niveles"
            :key="nivel"
            class="distribution-item"
          >
            <div class="distribution-label">
              <span class="level-indicator" :class="`indicator-${claseNivel(nivel)}`"></span>
              <span>{{ nivel }}</span>
            </div>

            <strong>{{ contarNivel(nivel) }}</strong>

            <div class="distribution-track">
              <div
                class="distribution-fill"
                :class="`fill-${claseNivel(nivel)}`"
                :style="{ width: porcentajeNivel(nivel) + '%' }"
              ></div>
            </div>

            <small>{{ porcentajeNivel(nivel) }}% de los riesgos</small>
          </div>
        </div>
      </section>

      <!-- MATRIZ 5 X 5 -->
      <section class="panel matrix-panel">
        <div class="section-title matrix-heading">
          <div>
            <span class="eyebrow">EVALUACIÓN CUANTITATIVA</span>
            <h2>Matriz de riesgos 5 × 5</h2>
            <p>
              Relación entre la probabilidad de ocurrencia y el impacto
              potencial de cada escenario.
            </p>
          </div>

          <div class="matrix-total">
            <strong>{{ riesgos.length }}</strong>
            <span>Riesgos evaluados</span>
          </div>
        </div>

        <div class="matrix-legend">
          <div><span class="legend-box bajo"></span> Bajo (1–4)</div>
          <div><span class="legend-box medio"></span> Medio (5–9)</div>
          <div><span class="legend-box alto"></span> Alto (10–16)</div>
          <div><span class="legend-box critico"></span> Crítico (17–25)</div>
        </div>

        <div class="matrix-layout">
          <div class="matrix-y-title">
            PROBABILIDAD
          </div>

          <div class="matrix-content">
            <div class="matrix-x-title">
              IMPACTO
            </div>

            <div class="matrix-scroll">
              <div class="risk-matrix">

                <div class="matrix-corner">
                  P / I
                </div>

                <div
                  v-for="impacto in [1, 2, 3, 4, 5]"
                  :key="'head-' + impacto"
                  class="matrix-axis"
                >
                  {{ impacto }}
                </div>

                <template
                  v-for="probabilidad in [5, 4, 3, 2, 1]"
                  :key="'row-' + probabilidad"
                >
                  <div class="matrix-axis probability-axis">
                    {{ probabilidad }}
                  </div>

                  <div
                    v-for="impacto in [1, 2, 3, 4, 5]"
                    :key="`${probabilidad}-${impacto}`"
                    class="matrix-cell"
                    :class="[
                      claseNivel(calcularResultado(probabilidad, impacto)),
                      {
                        'cell-selected': riesgosEnCelda(probabilidad, impacto).length > 0
                      }
                    ]"
                    :title="`Probabilidad ${probabilidad}, impacto ${impacto}, resultado ${probabilidad * impacto}`"
                  >
                    <span class="cell-score">
                      {{ probabilidad * impacto }}
                    </span>

                    <span
                      v-if="riesgosEnCelda(probabilidad, impacto).length"
                      class="cell-count"
                    >
                      {{ riesgosEnCelda(probabilidad, impacto).length }}
                      {{ riesgosEnCelda(probabilidad, impacto).length === 1 ? 'riesgo' : 'riesgos' }}
                    </span>

                    <div
                      v-if="riesgosEnCelda(probabilidad, impacto).length"
                      class="cell-risk-names"
                    >
                      <span
                        v-for="(riesgo, index) in riesgosEnCelda(probabilidad, impacto)"
                        :key="index"
                      >
                        {{ riesgo.nombre || riesgo.escenario_riesgo || `Riesgo ${index + 1}` }}
                      </span>
                    </div>
                  </div>
                </template>

              </div>
            </div>

            <div class="matrix-scale">
              <span>Menor impacto</span>
              <span>Mayor impacto</span>
            </div>
          </div>
        </div>

        <div class="matrix-explanation">
          <div class="formula-icon">ƒ</div>
          <div>
            <strong>Fórmula de evaluación</strong>
            <p>
              Riesgo = Probabilidad × Impacto. Python calcula el resultado
              y determina el nivel de riesgo mediante la matriz definida.
            </p>
          </div>
        </div>
      </section>

      <!-- TABLA DE RIESGOS -->
      <section class="panel">
        <div class="section-title">
          <div>
            <span class="eyebrow">RESULTADOS DE EVALUACIÓN</span>
            <h2>Escenarios de riesgo identificados</h2>
            <p>Detalle de los escenarios y sus valores de evaluación.</p>
          </div>
          <span class="record-count">{{ riesgos.length }} escenarios</span>
        </div>

        <div v-if="riesgos.length" class="table-scroll">
          <table>
            <thead>
              <tr>
                <th>Escenario de riesgo</th>
                <th>Probabilidad</th>
                <th>Impacto</th>
                <th>Resultado</th>
                <th>Nivel de riesgo</th>
              </tr>
            </thead>

            <tbody>
              <tr v-for="(riesgo, index) in riesgos" :key="index">
                <td class="risk-name-cell">
                  <strong>
                    {{ riesgo.nombre || riesgo.escenario_riesgo || 'Escenario de riesgo' }}
                  </strong>
                  <small>
                    {{ riesgo.descripcion || 'Sin descripción adicional.' }}
                  </small>
                </td>

                <td>
                  <span class="score-value">
                    {{ mostrarValor(riesgo.probabilidad) }} / 5
                  </span>
                </td>

                <td>
                  <span class="score-value">
                    {{ mostrarValor(riesgo.impacto) }} / 5
                  </span>
                </td>

                <td>
                  <strong class="result-number">
                    {{ resultadoRiesgo(riesgo) }}
                  </strong>
                </td>

                <td>
                  <span
                    class="level-badge"
                    :class="`level-${claseNivel(nivelRiesgo(riesgo))}`"
                  >
                    {{ nivelRiesgo(riesgo) }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <div v-else class="empty-state">
          No se generaron escenarios de riesgo.
        </div>
      </section>

      <!-- AMENAZAS Y VULNERABILIDADES -->
      <div class="two-columns">

        <section class="panel">
          <div class="section-title">
            <div>
              <span class="eyebrow">IDENTIFICACIÓN</span>
              <h2>Amenazas identificadas</h2>
              <p>Eventos que podrían afectar al activo.</p>
            </div>
            <span class="count-badge purple-count">{{ amenazas.length }}</span>
          </div>

          <div v-if="amenazas.length" class="result-list">
            <article
              v-for="(item, index) in amenazas"
              :key="index"
              class="result-item"
            >
              <div class="result-marker threat-marker">!</div>
              <div class="result-content">
                <strong>{{ tituloItem(item, 'Amenaza') }}</strong>
                <p>{{ descripcionItem(item) }}</p>
                <small v-if="evidenciaItem(item)">
                  Evidencia: {{ evidenciaItem(item) }}
                </small>
              </div>
            </article>
          </div>

          <div v-else class="empty-state">
            No se identificaron amenazas.
          </div>
        </section>

        <section class="panel">
          <div class="section-title">
            <div>
              <span class="eyebrow">IDENTIFICACIÓN</span>
              <h2>Vulnerabilidades identificadas</h2>
              <p>Debilidades que podrían ser aprovechadas.</p>
            </div>
            <span class="count-badge orange-count">
              {{ vulnerabilidades.length }}
            </span>
          </div>

          <div v-if="vulnerabilidades.length" class="result-list">
            <article
              v-for="(item, index) in vulnerabilidades"
              :key="index"
              class="result-item"
            >
              <div class="result-marker vulnerability-marker">⌕</div>
              <div class="result-content">
                <strong>{{ tituloItem(item, 'Vulnerabilidad') }}</strong>
                <p>{{ descripcionItem(item) }}</p>
                <small v-if="evidenciaItem(item)">
                  Evidencia: {{ evidenciaItem(item) }}
                </small>
              </div>
            </article>
          </div>

          <div v-else class="empty-state">
            No se identificaron vulnerabilidades.
          </div>
        </section>
      </div>

      <!-- IMPACTO CIA -->
      <section class="panel">
        <div class="section-title">
          <div>
            <span class="eyebrow">ANÁLISIS DE IMPACTO</span>
            <h2>Evaluación de la tríada CIA</h2>
            <p>
              Impactos potenciales sobre la confidencialidad, integridad
              y disponibilidad de la información.
            </p>
          </div>
        </div>

        <div class="cia-grid">
          <article
            v-for="dimension in dimensionesCIA"
            :key="dimension.key"
            class="cia-card"
          >
            <div class="cia-symbol">{{ dimension.letter }}</div>
            <div class="cia-content">
              <strong>{{ dimension.label }}</strong>
              <div class="cia-score">
                <span>
                  {{ valorCIA(dimension.key) !== null ? valorCIA(dimension.key) + ' / 5' : 'Sin valor' }}
                </span>
                <span
                  v-if="valorCIA(dimension.key) !== null"
                  class="cia-level"
                  :class="`level-${claseNivel(calcularResultado(1, valorCIA(dimension.key)))}`"
                >
                  {{ etiquetaImpacto(valorCIA(dimension.key)) }}
                </span>
              </div>

              <div
                v-if="valorCIA(dimension.key) !== null"
                class="cia-track"
              >
                <div
                  class="cia-fill"
                  :style="{ width: (valorCIA(dimension.key) * 20) + '%' }"
                ></div>
              </div>

              <p>{{ justificacionCIA(dimension.key) }}</p>
            </div>
          </article>
        </div>
      </section>

      <!-- RECOMENDACIONES -->
      <section class="panel">
        <div class="section-title">
          <div>
            <span class="eyebrow">TRATAMIENTO DE RIESGOS</span>
            <h2>Recomendaciones de CLARA IA</h2>
            <p>
              Acciones propuestas para reducir, evitar, transferir o aceptar
              los riesgos identificados.
            </p>
          </div>
          <span class="count-badge green-count">
            {{ recomendaciones.length }}
          </span>
        </div>

        <div v-if="recomendaciones.length" class="recommendation-list">
          <article
            v-for="(item, index) in recomendaciones"
            :key="index"
            class="recommendation-item"
          >
            <div class="recommendation-check">✓</div>

            <div class="recommendation-content">
              <strong>
                {{ typeof item === 'string'
                  ? item
                  : item.accion || item.nombre || 'Recomendación'
                }}
              </strong>

              <p v-if="typeof item !== 'string'">
                {{ item.descripcion || item.objetivo || item.riesgo_relacionado || '' }}
              </p>

              <div v-if="typeof item !== 'string'" class="recommendation-meta">
                <span v-if="item.prioridad">
                  Prioridad: <strong>{{ item.prioridad }}</strong>
                </span>

                <span v-if="item.tipo_accion">
                  Acción: <strong>{{ item.tipo_accion }}</strong>
                </span>
              </div>

              <div
                v-if="item.control_iso"
                class="iso-control"
              >
                <span>CONTROL ISO</span>
                <strong>
                  {{ item.control_iso.codigo || 'Pendiente de validar' }}
                  — {{ item.control_iso.nombre || 'Control por validar' }}
                </strong>
                <small>
                  {{ item.control_iso.justificacion || '' }}
                </small>
              </div>
            </div>
          </article>
        </div>

        <div v-else class="empty-state">
          No se recibieron recomendaciones.
        </div>
      </section>

      <!-- INFORMACIÓN FALTANTE -->
      <section
        v-if="informacionFaltante.length"
        class="panel missing-panel"
      >
        <div class="section-title">
          <div>
            <span class="eyebrow">MEJORA DE LA EVALUACIÓN</span>
            <h2>Información pendiente</h2>
            <p>
              Datos adicionales que permitirían mejorar la precisión
              de la evaluación.
            </p>
          </div>
          <span class="count-badge orange-count">
            {{ informacionFaltante.length }}
          </span>
        </div>

        <div class="missing-list">
          <article
            v-for="(item, index) in informacionFaltante"
            :key="index"
            class="missing-item"
          >
            <span class="missing-number">{{ index + 1 }}</span>
            <div>
              <strong>
                {{ typeof item === 'string'
                  ? item
                  : item.dato_requerido || item.pregunta || 'Información pendiente'
                }}
              </strong>
              <p v-if="typeof item !== 'string'">
                {{ item.motivo || item.pregunta || '' }}
              </p>
            </div>
          </article>
        </div>
      </section>

      <!-- CONCLUSIÓN -->
      <section v-if="analisis.conclusion" class="conclusion-panel">
        <div class="conclusion-icon">✦</div>
        <div>
          <span class="eyebrow">CONCLUSIÓN DEL ANÁLISIS</span>
          <h2>Diagnóstico de CLARA IA</h2>
          <p>{{ analisis.conclusion }}</p>
        </div>
      </section>

      <!-- DETALLE TÉCNICO -->
      <details class="technical-details">
        <summary>Consultar respuesta técnica completa de CLARA IA</summary>
        <pre>{{ JSON.stringify(analisis, null, 2) }}</pre>
      </details>

    </template>

    <!-- ESTADO INICIAL -->
    <section
      v-if="!resultado && !analizando && !errorAnalisis"
      class="welcome-panel"
    >
      <div class="welcome-icon">✦</div>
      <span class="eyebrow">CLARA IA SECURITY ANALYST</span>
      <h2>Comienza la evaluación de riesgos</h2>
      <p>
        Selecciona un activo tecnológico de tu inventario para que CLARA IA
        analice sus características, identifique amenazas y vulnerabilidades,
        y evalúe sus posibles escenarios de riesgo.
      </p>
    </section>

  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

const API_URL = 'http://localhost:4000'

const niveles = ['Crítico', 'Alto', 'Medio', 'Bajo']

const dimensionesCIA = [
  { key: 'confidencialidad', label: 'Confidencialidad', letter: 'C' },
  { key: 'integridad', label: 'Integridad', letter: 'I' },
  { key: 'disponibilidad', label: 'Disponibilidad', letter: 'D' }
]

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

const analisis = computed(() =>
  resultado.value?.analisis || {}
)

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

// ========================================
// AUTENTICACIÓN
// ========================================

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

// ========================================
// CARGAR ACTIVOS
// ========================================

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

// ========================================
// ANALIZAR ACTIVO
// ========================================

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
      throw new Error(
        datos.error || 'CLARA IA no pudo realizar el análisis.'
      )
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

// ========================================
// MATRIZ DE RIESGOS 5 X 5
// ========================================

function calcularResultado(probabilidad, impacto) {
  const p = Number(probabilidad)
  const i = Number(impacto)

  if (
    !Number.isInteger(p) ||
    !Number.isInteger(i) ||
    p < 1 || p > 5 ||
    i < 1 || i > 5
  ) {
    return 0
  }

  return p * i
}

function nivelPorResultado(resultado) {
  if (resultado <= 0) return 'Sin clasificar'
  if (resultado <= 4) return 'Bajo'
  if (resultado <= 9) return 'Medio'
  if (resultado <= 16) return 'Alto'
  return 'Crítico'
}

function resultadoRiesgo(riesgo) {
  const resultadoCalculado = calcularResultado(
    riesgo.probabilidad,
    riesgo.impacto
  )

  // Se prioriza el cálculo de Python cuando está disponible.
  const resultadoBackend = Number(riesgo.resultado_riesgo)

  if (
    Number.isFinite(resultadoBackend) &&
    resultadoBackend > 0
  ) {
    return resultadoBackend
  }

  return resultadoCalculado || '—'
}

function nivelRiesgo(riesgo) {
  const resultadoCalculado = calcularResultado(
    riesgo.probabilidad,
    riesgo.impacto
  )

  // Python es la fuente del nivel definitivo.
  if (riesgo.nivel_riesgo) {
    return riesgo.nivel_riesgo
  }

  return nivelPorResultado(resultadoCalculado)
}

function riesgosEnCelda(probabilidad, impacto) {
  return riesgos.value.filter(riesgo => {
    return (
      Number(riesgo.probabilidad) === probabilidad &&
      Number(riesgo.impacto) === impacto
    )
  })
}

function contarNivel(nivel) {
  return riesgos.value.filter(riesgo =>
    normalizarNivel(nivelRiesgo(riesgo)) === normalizarNivel(nivel)
  ).length
}

function porcentajeNivel(nivel) {
  if (!riesgos.value.length) return 0

  return Math.round(
    (contarNivel(nivel) / riesgos.value.length) * 100
  )
}

// ========================================
// CLASIFICACIÓN VISUAL
// ========================================

function normalizarNivel(valor) {
  return String(valor || '')
    .toLowerCase()
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
}

function claseNivel(valor) {
  const nivel = typeof valor === 'number'
    ? nivelPorResultado(valor)
    : String(valor || '')

  const normalizado = normalizarNivel(nivel)

  if (normalizado.includes('critico')) return 'critico'
  if (normalizado.includes('alto')) return 'alto'
  if (normalizado.includes('medio')) return 'medio'
  if (normalizado.includes('bajo')) return 'bajo'

  return 'sin-clasificar'
}

// ========================================
// IMPACTO CIA
// ========================================

function obtenerImpactoCIA(dimension) {
  const impactos = analisis.value.impactos || {}
  const valor = impactos[dimension]

  if (valor !== undefined && valor !== null) {
    return valor
  }

  // Si el backend no proporciona impactos globales,
  // se obtiene el valor más alto de los escenarios.
  const valores = riesgos.value
    .map(riesgo => riesgo.impacto_cia?.[dimension])
    .map(item => {
      if (item && typeof item === 'object') {
        return Number(item.valor)
      }

      return Number(item)
    })
    .filter(item => Number.isFinite(item) && item >= 1 && item <= 5)

  return valores.length ? Math.max(...valores) : null
}

function valorCIA(dimension) {
  const valor = obtenerImpactoCIA(dimension)

  if (valor === null || valor === undefined) {
    return null
  }

  if (typeof valor === 'object') {
    const numero = Number(valor.valor)
    return Number.isFinite(numero) ? numero : null
  }

  const numero = Number(valor)

  return Number.isFinite(numero) ? numero : null
}

function justificacionCIA(dimension) {
  const impacto = analisis.value.impactos?.[dimension]

  if (impacto && typeof impacto === 'object' && impacto.justificacion) {
    return impacto.justificacion
  }

  const escenario = riesgos.value.find(riesgo =>
    riesgo.impacto_cia?.[dimension]
  )

  const dato = escenario?.impacto_cia?.[dimension]

  if (dato && typeof dato === 'object') {
    return dato.justificacion || 'Sin justificación registrada.'
  }

  return 'Impacto identificado a partir de la información del activo.'
}

function etiquetaImpacto(valor) {
  const etiquetas = {
    1: 'Insignificante',
    2: 'Menor',
    3: 'Moderado',
    4: 'Mayor',
    5: 'Crítico'
  }

  return etiquetas[valor] || 'Sin clasificar'
}

// ========================================
// UTILIDADES DE VISUALIZACIÓN
// ========================================

function mostrarValor(valor) {
  if (valor === null || valor === undefined || valor === '') {
    return 'No especificado'
  }

  if (typeof valor === 'object') {
    return JSON.stringify(valor)
  }

  return String(valor)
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

function evidenciaItem(item) {
  if (!item || typeof item !== 'object') return ''

  if (Array.isArray(item.evidencia)) {
    return item.evidencia.join(', ')
  }

  return item.evidencia || ''
}

onMounted(cargarActivos)
</script>

<style scoped>
/* ========================================
   CONFIGURACIÓN GENERAL
======================================== */

.risks-page {
  min-height: 100vh;
  padding: 32px 38px 50px;
  background: #f4f7f5;
  color: #263a30;
  font-family: 'Segoe UI', Arial, sans-serif;
}

.risks-page * {
  box-sizing: border-box;
}

/* ========================================
   ENCABEZADOS
======================================== */

.page-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  margin-bottom: 27px;
}

.eyebrow {
  display: block;
  color: #16875e;
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 1.3px;
}

.page-heading h1 {
  margin: 8px 0 7px;
  color: #20382c;
  font-size: 29px;
  font-weight: 750;
  letter-spacing: -.6px;
}

.page-heading p,
.panel-heading p,
.section-title p,
.results-header p {
  margin: 0;
  color: #7b8981;
  font-size: 12px;
  line-height: 1.7;
}

.clara-brand {
  display: flex;
  align-items: center;
  gap: 11px;
}

.clara-icon {
  display: grid;
  width: 45px;
  height: 45px;
  place-items: center;
  border-radius: 13px;
  background: #e2f3e9;
  color: #16875e;
  font-size: 26px;
}

.clara-brand strong,
.clara-brand small {
  display: block;
}

.clara-brand strong {
  color: #24533e;
  font-size: 14px;
}

.clara-brand small {
  margin-top: 4px;
  color: #85938a;
  font-size: 9px;
  letter-spacing: 1.2px;
}

/* ========================================
   PANELES
======================================== */

.panel {
  margin-bottom: 19px;
  padding: 23px 25px;
  border: 1px solid #e5ece7;
  border-radius: 13px;
  background: #fff;
  box-shadow: 0 4px 15px rgba(35, 60, 44, .035);
}

.selection-panel {
  border-top: 3px solid #16875e;
}

.panel-heading,
.section-title {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 17px;
}

.panel-heading {
  margin-bottom: 20px;
}

.panel-heading h2,
.section-title h2 {
  margin: 6px 0 5px;
  color: #263b30;
  font-size: 17px;
  font-weight: 750;
}

.heading-icon {
  display: grid;
  width: 42px;
  height: 42px;
  place-items: center;
  border-radius: 12px;
  background: #eaf5ee;
  color: #16875e;
  font-size: 24px;
}

/* ========================================
   SELECCIÓN DE ACTIVO
======================================== */

.selection-controls {
  display: flex;
  align-items: flex-end;
  gap: 14px;
}

.asset-select {
  display: flex;
  flex: 1;
  flex-direction: column;
  gap: 8px;
}

.asset-select span {
  color: #506157;
  font-size: 11px;
  font-weight: 700;
}

.asset-select select {
  width: 100%;
  min-height: 44px;
  padding: 10px 13px;
  border: 1px solid #dfe8e2;
  border-radius: 8px;
  outline: none;
  background: #fff;
  color: #34483b;
  font: inherit;
  font-size: 12px;
}

.asset-select select:focus {
  border-color: #16875e;
  box-shadow: 0 0 0 3px rgba(22, 135, 94, .09);
}

.primary-button {
  display: inline-flex;
  min-height: 44px;
  align-items: center;
  justify-content: center;
  gap: 9px;
  padding: 11px 19px;
  border: 0;
  border-radius: 8px;
  background: #16875e;
  color: #fff;
  font: inherit;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
  transition: .2s ease;
}

.primary-button:hover {
  background: #106d4b;
  transform: translateY(-1px);
}

.primary-button:disabled {
  opacity: .55;
  cursor: not-allowed;
  transform: none;
}

/* ========================================
   ACTIVO SELECCIONADO
======================================== */

.asset-panel {
  padding: 20px 24px;
}

.asset-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 15px;
}

.asset-main {
  display: flex;
  align-items: center;
  gap: 13px;
}

.asset-icon {
  display: grid;
  width: 42px;
  height: 42px;
  flex: 0 0 42px;
  place-items: center;
  border-radius: 11px;
  background: #e9f5ee;
  color: #16875e;
  font-size: 20px;
}

.asset-heading h2 {
  margin: 5px 0;
  color: #263b30;
  font-size: 16px;
}

.asset-heading p {
  margin: 0;
  color: #849188;
  font-size: 11px;
}

.asset-type {
  padding: 7px 12px;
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
  margin-top: 19px;
}

.detail-item {
  min-width: 0;
  padding: 12px;
  border-radius: 8px;
  background: #f7f9f7;
}

.detail-item span,
.detail-item strong {
  display: block;
  overflow-wrap: anywhere;
}

.detail-item span {
  margin-bottom: 6px;
  color: #87948c;
  font-size: 10px;
}

.detail-item strong {
  color: #34483b;
  font-size: 11px;
}

/* ========================================
   RESULTADOS
======================================== */

.results-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 17px;
  margin: 29px 0 13px;
}

.results-header h2 {
  margin: 6px 0;
  color: #263b30;
  font-size: 22px;
}

.status-badge {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 9px 12px;
  border-radius: 20px;
  background: #eaf6ef;
  color: #287c58;
  font-size: 10px;
  font-weight: 700;
  white-space: nowrap;
}

.status-badge span {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #319a6e;
}

.analysis-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 17px;
}

.analysis-meta span {
  padding: 7px 10px;
  border: 1px solid #e5ece7;
  border-radius: 7px;
  background: #fff;
  color: #78877e;
  font-size: 10px;
}

.analysis-meta strong {
  color: #45594c;
}

.analysis-meta .temporary-badge {
  border-color: #f2e3bd;
  background: #fff8e9;
  color: #99751f;
}

/* ========================================
   TARJETAS DE INDICADORES
======================================== */

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 13px;
  margin-bottom: 19px;
}

.metric-card {
  min-width: 0;
  padding: 17px;
  border: 1px solid #e5ece7;
  border-radius: 11px;
  background: #fff;
  box-shadow: 0 3px 12px rgba(35, 60, 44, .025);
}

.metric-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 13px;
}

.metric-icon {
  display: grid;
  width: 34px;
  height: 34px;
  place-items: center;
  border-radius: 9px;
  font-size: 17px;
}

.metric-icon.purple {
  background: #f0ebfa;
  color: #8060b4;
}

.metric-icon.orange {
  background: #fff1e5;
  color: #c67c35;
}

.metric-icon.green {
  background: #e8f5ed;
  color: #16875e;
}

.metric-icon.red {
  background: #fff0ef;
  color: #c94d4d;
}

.metric-caption {
  color: #9aa59f;
  font-size: 8px;
  font-weight: 800;
  letter-spacing: .8px;
}

.metric-card > strong {
  display: block;
  color: #263b30;
  font-size: 27px;
  line-height: 1;
}

.metric-card > p {
  margin: 7px 0 0;
  color: #7e8b83;
  font-size: 10px;
}

/* ========================================
   DISTRIBUCIÓN DE RIESGOS
======================================== */

.distribution-panel {
  padding-bottom: 25px;
}

.distribution-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
  margin-top: 20px;
}

.distribution-item {
  padding: 14px;
  border: 1px solid #edf1ee;
  border-radius: 9px;
  background: #fbfcfb;
}

.distribution-label {
  display: flex;
  align-items: center;
  gap: 7px;
  color: #627268;
  font-size: 11px;
  font-weight: 700;
}

.level-indicator {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.indicator-bajo { background: #319a6e; }
.indicator-medio { background: #d0a52e; }
.indicator-alto { background: #df8536; }
.indicator-critico { background: #c94d4d; }

.distribution-item > strong {
  display: block;
  margin: 12px 0;
  color: #263b30;
  font-size: 23px;
}

.distribution-track {
  height: 6px;
  overflow: hidden;
  border-radius: 6px;
  background: #edf1ee;
}

.distribution-fill {
  height: 100%;
  border-radius: 6px;
  transition: width .3s ease;
}

.fill-bajo { background: #319a6e; }
.fill-medio { background: #d0a52e; }
.fill-alto { background: #df8536; }
.fill-critico { background: #c94d4d; }

.distribution-item small {
  display: block;
  margin-top: 8px;
  color: #9aa59f;
  font-size: 9px;
}

/* ========================================
   MATRIZ DE RIESGOS
======================================== */

.matrix-panel {
  padding: 25px;
}

.matrix-heading {
  align-items: flex-start;
}

.matrix-total {
  display: flex;
  min-width: 105px;
  flex-direction: column;
  align-items: center;
  padding: 11px 14px;
  border: 1px solid #e5ece7;
  border-radius: 9px;
  background: #f8faf8;
}

.matrix-total strong {
  color: #263b30;
  font-size: 23px;
}

.matrix-total span {
  margin-top: 3px;
  color: #849188;
  font-size: 9px;
}

.matrix-legend {
  display: flex;
  flex-wrap: wrap;
  gap: 17px;
  margin: 20px 0 24px;
  padding: 13px 15px;
  border-radius: 8px;
  background: #f8faf8;
}

.matrix-legend > div {
  display: flex;
  align-items: center;
  gap: 7px;
  color: #637268;
  font-size: 10px;
  font-weight: 600;
}

.legend-box {
  width: 12px;
  height: 12px;
  border-radius: 3px;
}

.legend-box.bajo { background: #bde7cf; }
.legend-box.medio { background: #f6e5a9; }
.legend-box.alto { background: #f6c99f; }
.legend-box.critico { background: #efb1ae; }

.matrix-layout {
  display: flex;
  align-items: stretch;
  gap: 12px;
}

.matrix-y-title {
  display: flex;
  width: 22px;
  flex: 0 0 22px;
  align-items: center;
  justify-content: center;
  color: #6b7a70;
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 1px;
  writing-mode: vertical-rl;
  transform: rotate(180deg);
}

.matrix-content {
  min-width: 0;
  flex: 1;
}

.matrix-x-title {
  margin-bottom: 9px;
  color: #6b7a70;
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 1px;
  text-align: center;
}

.matrix-scroll {
  width: 100%;
  overflow-x: auto;
  padding: 2px 2px 8px;
}

.risk-matrix {
  display: grid;
  min-width: 490px;
  grid-template-columns: 45px repeat(5, minmax(65px, 1fr));
  grid-template-rows: 35px repeat(5, minmax(86px, auto));
  gap: 5px;
}

.matrix-corner,
.matrix-axis {
  display: grid;
  place-items: center;
  border-radius: 6px;
  background: #f0f4f1;
  color: #68776e;
  font-size: 11px;
  font-weight: 800;
}

.probability-axis {
  background: #edf3ef;
}

.matrix-cell {
  position: relative;
  display: flex;
  min-width: 0;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 5px;
  padding: 8px 5px;
  overflow: hidden;
  border: 1px solid rgba(0, 0, 0, .035);
  border-radius: 7px;
  text-align: center;
  transition: transform .15s ease, box-shadow .15s ease;
}

.matrix-cell:hover {
  z-index: 2;
  transform: scale(1.035);
  box-shadow: 0 4px 12px rgba(30, 50, 38, .13);
}

.matrix-cell.bajo {
  background: #d9f1e3;
  color: #246c49;
}

.matrix-cell.medio {
  background: #fff1c8;
  color: #8a6a17;
}

.matrix-cell.alto {
  background: #ffdfc1;
  color: #a85c20;
}

.matrix-cell.critico {
  background: #f9d1cf;
  color: #a33f3b;
}

.matrix-cell.cell-selected {
  border: 2px solid #263b30;
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, .6);
}

.cell-score {
  font-size: 19px;
  font-weight: 850;
}

.cell-count {
  display: inline-block;
  padding: 3px 6px;
  border-radius: 10px;
  background: rgba(255, 255, 255, .72);
  font-size: 8px;
  font-weight: 800;
}

.cell-risk-names {
  display: flex;
  width: 100%;
  flex-direction: column;
  gap: 2px;
}

.cell-risk-names span {
  display: block;
  overflow: hidden;
  max-width: 100%;
  color: inherit;
  font-size: 8px;
  line-height: 1.3;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.matrix-scale {
  display: flex;
  justify-content: space-between;
  margin-top: 8px;
  color: #8b978f;
  font-size: 9px;
}

.matrix-explanation {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  margin-top: 23px;
  padding: 15px;
  border: 1px solid #e3eee7;
  border-radius: 9px;
  background: #f4faf6;
}

.formula-icon {
  display: grid;
  width: 32px;
  height: 32px;
  flex: 0 0 32px;
  place-items: center;
  border-radius: 8px;
  background: #e0f0e6;
  color: #16875e;
  font-size: 17px;
  font-weight: 800;
}

.matrix-explanation strong {
  color: #345743;
  font-size: 11px;
}

.matrix-explanation p {
  margin: 5px 0 0;
  color: #718078;
  font-size: 10px;
  line-height: 1.6;
}

/* ========================================
   TABLA DE RIESGOS
======================================== */

.record-count,
.count-badge {
  padding: 7px 11px;
  border-radius: 20px;
  font-size: 10px;
  font-weight: 800;
  white-space: nowrap;
}

.record-count {
  background: #eaf5ee;
  color: #287c58;
}

.table-scroll {
  width: 100%;
  overflow-x: auto;
}

table {
  width: 100%;
  min-width: 700px;
  border-collapse: collapse;
  text-align: left;
}

thead {
  background: #f6f9f7;
}

th {
  padding: 13px;
  border-bottom: 1px solid #e8eee9;
  color: #78867e;
  font-size: 9px;
  font-weight: 800;
  letter-spacing: .5px;
  text-transform: uppercase;
}

td {
  padding: 14px 13px;
  border-bottom: 1px solid #edf1ee;
  color: #596a60;
  font-size: 10px;
  vertical-align: middle;
}

tbody tr:last-child td {
  border-bottom: 0;
}

tbody tr:hover {
  background: #fbfdfb;
}

.risk-name-cell {
  min-width: 230px;
}

.risk-name-cell strong,
.risk-name-cell small {
  display: block;
}

.risk-name-cell strong {
  margin-bottom: 5px;
  color: #34483b;
  font-size: 11px;
}

.risk-name-cell small {
  color: #87938b;
  line-height: 1.5;
}

.score-value {
  color: #34483b;
  font-weight: 750;
}

.result-number {
  color: #263b30;
  font-size: 14px;
}

.level-badge {
  display: inline-block;
  padding: 6px 10px;
  border-radius: 20px;
  font-size: 9px;
  font-weight: 800;
  white-space: nowrap;
}

.level-critico {
  background: #fff0ef;
  color: #b64343;
}

.level-alto {
  background: #fff2e5;
  color: #ba6a20;
}

.level-medio {
  background: #fff8e5;
  color: #967418;
}

.level-bajo {
  background: #eaf6ef;
  color: #287c58;
}

.level-sin-clasificar {
  background: #f0f2f1;
  color: #68776e;
}

/* ========================================
   AMENAZAS Y VULNERABILIDADES
======================================== */

.two-columns {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 17px;
}

.two-columns .panel {
  min-width: 0;
}

.result-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.result-item {
  display: flex;
  align-items: flex-start;
  gap: 11px;
  padding: 13px;
  border: 1px solid #edf1ee;
  border-radius: 9px;
  background: #fbfcfb;
}

.result-marker {
  display: grid;
  width: 29px;
  height: 29px;
  flex: 0 0 29px;
  place-items: center;
  border-radius: 8px;
  font-weight: 800;
}

.threat-marker {
  background: #fff0ef;
  color: #bd5650;
}

.vulnerability-marker {
  background: #fff4e9;
  color: #bd782e;
}

.result-content {
  min-width: 0;
}

.result-item strong {
  color: #34483b;
  font-size: 11px;
}

.result-item p {
  margin: 6px 0;
  color: #75837a;
  font-size: 10px;
  line-height: 1.6;
}

.result-item small {
  display: block;
  color: #9aa59f;
  font-size: 9px;
  line-height: 1.5;
}

/* ========================================
   TRÍADA CIA
======================================== */

.cia-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 13px;
}

.cia-card {
  display: flex;
  align-items: flex-start;
  gap: 13px;
  min-width: 0;
  padding: 16px;
  border: 1px solid #e7eee9;
  border-radius: 10px;
  background: #fbfcfb;
}

.cia-symbol {
  display: grid;
  width: 39px;
  height: 39px;
  flex: 0 0 39px;
  place-items: center;
  border-radius: 10px;
  background: #e8f5ed;
  color: #16875e;
  font-size: 17px;
  font-weight: 850;
}

.cia-content {
  flex: 1;
  min-width: 0;
}

.cia-content > strong {
  color: #34483b;
  font-size: 11px;
}

.cia-score {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 7px;
  margin-top: 9px;
  color: #34483b;
  font-size: 11px;
  font-weight: 800;
}

.cia-level {
  padding: 4px 7px;
  border-radius: 10px;
  font-size: 8px;
}

.cia-track {
  height: 5px;
  margin-top: 9px;
  overflow: hidden;
  border-radius: 5px;
  background: #e8eee9;
}

.cia-fill {
  height: 100%;
  border-radius: 5px;
  background: #16875e;
}

.cia-content p {
  margin: 9px 0 0;
  color: #7d8b82;
  font-size: 9px;
  line-height: 1.6;
}

/* ========================================
   RECOMENDACIONES
======================================== */

.green-count {
  background: #e8f5ed;
  color: #287c58;
}

.purple-count {
  background: #f0ebfa;
  color: #8060b4;
}

.orange-count {
  background: #fff1e5;
  color: #bd782e;
}

.recommendation-list {
  display: flex;
  flex-direction: column;
  gap: 11px;
}

.recommendation-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 14px;
  border: 1px solid #e8eee9;
  border-radius: 9px;
  background: #fbfcfb;
}

.recommendation-check {
  display: grid;
  width: 28px;
  height: 28px;
  flex: 0 0 28px;
  place-items: center;
  border-radius: 50%;
  background: #e8f5ed;
  color: #16875e;
  font-weight: 850;
}

.recommendation-content {
  min-width: 0;
  flex: 1;
}

.recommendation-item strong {
  color: #34483b;
  font-size: 11px;
}

.recommendation-item p {
  margin: 6px 0;
  color: #75837a;
  font-size: 10px;
  line-height: 1.6;
}

.recommendation-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 13px;
  margin-top: 8px;
  color: #8a958e;
  font-size: 9px;
}

.recommendation-meta strong {
  color: #a77b23;
}

.iso-control {
  display: flex;
  flex-direction: column;
  gap: 5px;
  margin-top: 12px;
  padding: 11px;
  border-left: 3px solid #16875e;
  border-radius: 5px;
  background: #f0f7f2;
}

.iso-control > span {
  color: #16875e;
  font-size: 8px;
  font-weight: 850;
  letter-spacing: .8px;
}

.iso-control > strong {
  color: #3b6049;
  font-size: 10px;
}

.iso-control small {
  color: #7a897f;
  font-size: 9px;
  line-height: 1.5;
}

/* ========================================
   INFORMACIÓN PENDIENTE
======================================== */

.missing-panel {
  border-left: 3px solid #e1b14a;
}

.missing-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.missing-item {
  display: flex;
  align-items: flex-start;
  gap: 11px;
  padding: 12px;
  border: 1px solid #f0eadb;
  border-radius: 8px;
  background: #fffdf8;
}

.missing-number {
  display: grid;
  width: 25px;
  height: 25px;
  flex: 0 0 25px;
  place-items: center;
  border-radius: 7px;
  background: #fff1cf;
  color: #a77b23;
  font-size: 10px;
  font-weight: 800;
}

.missing-item strong {
  color: #596a60;
  font-size: 10px;
}

.missing-item p {
  margin: 5px 0 0;
  color: #8b958e;
  font-size: 9px;
  line-height: 1.5;
}

/* ========================================
   CONCLUSIÓN
======================================== */

.conclusion-panel {
  display: flex;
  align-items: flex-start;
  gap: 14px;
  margin-bottom: 19px;
  padding: 21px;
  border: 1px solid #dcebe1;
  border-radius: 11px;
  background: #edf7f0;
}

.conclusion-icon {
  display: grid;
  width: 38px;
  height: 38px;
  flex: 0 0 38px;
  place-items: center;
  border-radius: 10px;
  background: #dcefe2;
  color: #16875e;
  font-size: 22px;
}

.conclusion-panel h2 {
  margin: 5px 0 7px;
  color: #315540;
  font-size: 15px;
}

.conclusion-panel p {
  margin: 0;
  color: #61796a;
  font-size: 11px;
  line-height: 1.7;
}

/* ========================================
   DETALLE TÉCNICO
======================================== */

.technical-details {
  margin: 18px 0;
  padding: 15px 18px;
  border: 1px solid #e5ece7;
  border-radius: 9px;
  background: #fff;
  color: #287c58;
  font-size: 11px;
  cursor: pointer;
}

.technical-details summary {
  font-weight: 700;
}

.technical-details pre {
  max-height: 450px;
  margin-top: 15px;
  padding: 15px;
  overflow: auto;
  border-radius: 7px;
  background: #f4f7f5;
  color: #34483b;
  font-size: 10px;
  line-height: 1.6;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

/* ========================================
   ESTADOS
======================================== */

.welcome-panel,
.processing-panel {
  margin-top: 20px;
  padding: 48px 25px;
  border: 1px solid #e5ece7;
  border-radius: 13px;
  background: #fff;
  text-align: center;
}

.welcome-icon,
.processing-icon {
  display: grid;
  width: 58px;
  height: 58px;
  margin: 0 auto 17px;
  place-items: center;
  border-radius: 17px;
  background: #e8f5ed;
  color: #16875e;
  font-size: 28px;
}

.welcome-panel h2,
.processing-panel h2 {
  margin: 9px 0;
  color: #34483b;
  font-size: 18px;
}

.welcome-panel p,
.processing-panel p {
  max-width: 610px;
  margin: 0 auto;
  color: #89958e;
  font-size: 11px;
  line-height: 1.8;
}

.processing-panel small {
  display: block;
  margin-top: 13px;
  color: #89958e;
  font-size: 10px;
}

.progress-track {
  width: min(360px, 90%);
  height: 6px;
  margin: 24px auto 0;
  overflow: hidden;
  border-radius: 6px;
  background: #e8eee9;
}

.progress-bar {
  width: 35%;
  height: 100%;
  border-radius: 6px;
  background: #16875e;
  animation: progress 1.5s ease-in-out infinite alternate;
}

@keyframes progress {
  from { width: 15%; }
  to { width: 90%; }
}

.spinner {
  width: 13px;
  height: 13px;
  border: 2px solid white;
  border-top-color: transparent;
  border-radius: 50%;
  animation: spin .7s linear infinite;
}

.dark-spinner {
  border-color: #16875e;
  border-top-color: transparent;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.loading-state {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  padding: 20px;
  color: #89958e;
  font-size: 11px;
}

.empty-state {
  padding: 25px 12px;
  color: #89958e;
  font-size: 11px;
  text-align: center;
}

.notice {
  margin-bottom: 15px;
  padding: 12px 14px;
  border: 1px solid;
  border-radius: 8px;
  font-size: 11px;
}

.notice-error {
  border-color: #f2d1cf;
  background: #fff3f2;
  color: #a93c35;
}

.text-button {
  margin-left: 8px;
  border: 0;
  background: transparent;
  color: inherit;
  font-weight: 700;
  cursor: pointer;
}

/* ========================================
   RESPONSIVE
======================================== */

@media (max-width: 1100px) {
  .metrics-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .asset-details {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 760px) {
  .risks-page {
    padding: 20px 15px 35px;
  }

  .page-heading {
    align-items: flex-start;
  }

  .clara-brand {
    display: none;
  }

  .selection-controls {
    align-items: stretch;
    flex-direction: column;
  }

  .primary-button {
    width: 100%;
  }

  .two-columns {
    grid-template-columns: 1fr;
  }

  .cia-grid {
    grid-template-columns: 1fr;
  }

  .distribution-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .results-header {
    align-items: flex-start;
    flex-direction: column;
  }

  .matrix-heading {
    align-items: flex-start;
  }

  .panel {
    padding: 18px;
  }
}

@media (max-width: 480px) {
  .page-heading h1 {
    font-size: 23px;
  }

  .metrics-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 9px;
  }

  .metric-card {
    padding: 12px;
  }

  .metric-card > strong {
    font-size: 23px;
  }

  .metric-caption {
    font-size: 7px;
  }

  .asset-details {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .asset-heading {
    align-items: flex-start;
    flex-direction: column;
  }

  .distribution-grid {
    grid-template-columns: 1fr 1fr;
  }

  .matrix-total {
    min-width: 75px;
  }

  .matrix-total span {
    font-size: 8px;
  }

  .matrix-legend {
    gap: 10px;
  }

  .matrix-legend > div {
    font-size: 9px;
  }

  .section-title {
    align-items: flex-start;
  }
}
</style>