<template>
  <div class="risks-page">

    <!-- ENCABEZADO -->
    <header class="page-heading">
      <div>
        <span class="eyebrow">CLARA IA · SEGURIDAD Y CUMPLIMIENTO</span>
        <h1>Centro de resultados</h1>
        <p>Evaluaciones inteligentes de riesgos de ciberseguridad basadas en ISO 27005.</p>
      </div>

      <button class="primary-button" @click="cargarEvaluaciones" :disabled="cargando">
        ↻ Actualizar resultados
      </button>
    </header>

    <!-- MENSAJES -->
    <div v-if="error" class="notice notice-error">{{ error }}</div>
    <div v-if="mensaje" class="notice notice-success">{{ mensaje }}</div>

    <!-- CARGANDO -->
    <div v-if="cargando" class="loading-state">
      <div class="spinner"></div>
      <h3>CLARA IA está consultando los resultados</h3>
      <p>Recuperando las evaluaciones almacenadas en PostgreSQL...</p>
    </div>

    <template v-else>

      <!-- INDICADORES -->
      <section class="summary-grid">

        <article class="summary-card">
          <span class="summary-icon">◈</span>
          <div>
            <span class="summary-label">Evaluaciones realizadas</span>
            <strong class="summary-number">{{ evaluaciones.length }}</strong>
            <span class="summary-note">Análisis almacenados</span>
          </div>
        </article>

        <article class="summary-card threat-card">
          <span class="summary-icon">⚠</span>
          <div>
            <span class="summary-label">Amenazas identificadas</span>
            <strong class="summary-number">{{ totalAmenazas }}</strong>
            <span class="summary-note">Detectadas por CLARA IA</span>
          </div>
        </article>

        <article class="summary-card vulnerability-card">
          <span class="summary-icon">⌕</span>
          <div>
            <span class="summary-label">Vulnerabilidades</span>
            <strong class="summary-number">{{ totalVulnerabilidades }}</strong>
            <span class="summary-note">Debilidades identificadas</span>
          </div>
        </article>

        <article class="summary-card">
          <span class="summary-icon">▣</span>
          <div>
            <span class="summary-label">Activos evaluados</span>
            <strong class="summary-number">{{ activosEvaluados }}</strong>
            <span class="summary-note">Activos únicos</span>
          </div>
        </article>

      </section>

      <!-- DISTRIBUCIÓN DE RIESGOS -->
      <section class="risk-level-section">

        <div class="section-heading">
          <div>
            <h2>Distribución de riesgos</h2>
            <p>Clasificación de los escenarios identificados por CLARA IA.</p>
          </div>
        </div>

        <div class="level-grid">
          <article
            v-for="nivel in niveles"
            :key="nivel.key"
            class="level-card"
            :class="`level-${nivel.key}`"
          >
            <span class="level-indicator"></span>
            <div>
              <span class="level-name">{{ nivel.nombre }}</span>
              <strong>{{ conteoNivel(nivel.key) }}</strong>
              <small>Riesgos identificados</small>
            </div>
          </article>
        </div>

      </section>

      <!-- EVALUACIONES -->
      <section class="evaluation-section">

        <div class="section-heading">
          <div>
            <h2>Evaluaciones de CLARA IA</h2>
            <p>Historial de análisis realizados y guardados en PostgreSQL.</p>
          </div>

          <span class="results-count">
            {{ evaluacionesFiltradas.length }} resultados
          </span>
        </div>

        <!-- FILTROS -->
        <div class="filters">

          <label class="search-box">
            <span>⌕</span>
            <input
              v-model="busqueda"
              type="search"
              placeholder="Buscar por activo, área o modelo..."
            />
          </label>

          <select v-model="filtroNivel">
            <option value="">Todos los niveles</option>
            <option value="critico">Crítico</option>
            <option value="alto">Alto</option>
            <option value="medio">Medio</option>
            <option value="bajo">Bajo</option>
          </select>

        </div>

        <!-- LISTA DE EVALUACIONES -->
        <div v-if="evaluacionesFiltradas.length" class="evaluation-list">

          <article
            v-for="evaluacion in evaluacionesFiltradas"
            :key="evaluacion.id"
            class="evaluation-card"
          >

            <!-- INFORMACIÓN DEL ACTIVO -->
            <div class="evaluation-top">

              <div class="asset-information">
                <span class="asset-icon">▣</span>

                <div>
                  <span class="asset-label">ACTIVO ANALIZADO</span>
                  <h3>{{ evaluacion.nombre_activo }}</h3>

                  <p>
                    {{ evaluacion.tipo_activo || 'Tipo no especificado' }}
                    ·
                    {{ evaluacion.area || 'Área no especificada' }}
                  </p>
                </div>
              </div>

              <div class="evaluation-meta">
                <span class="completed-badge">
                  <span></span>
                  {{ evaluacion.estado || 'Completado' }}
                </span>

                <span class="evaluation-date">
                  {{ formatearFecha(evaluacion.fecha_evaluacion) }}
                </span>
              </div>

            </div>

            <!-- DATOS GENERALES -->
            <div class="evaluation-details">

              <div>
                <span>Modelo de IA</span>
                <strong>{{ evaluacion.modelo || 'No especificado' }}</strong>
              </div>

              <div>
                <span>Metodología</span>
                <strong>{{ evaluacion.metodologia || 'ISO 27005' }}</strong>
              </div>

              <div>
                <span>Amenazas</span>
                <strong>{{ evaluacion.amenazas.length }}</strong>
              </div>

              <div>
                <span>Vulnerabilidades</span>
                <strong>{{ evaluacion.vulnerabilidades.length }}</strong>
              </div>

              <div>
                <span>Escenarios de riesgo</span>
                <strong>{{ evaluacion.escenarios.length }}</strong>
              </div>

            </div>

            <!-- ================================= -->
            <!-- MATRIZ DE PROBABILIDAD E IMPACTO -->
            <!-- ================================= -->

            <div v-if="evaluacion.escenarios.length" class="matrix-section">

              <div class="matrix-heading">
                <div>
                  <h4>Matriz de probabilidad e impacto</h4>
                  <p>
                    Ubicación de los escenarios según su probabilidad de ocurrencia
                    y el impacto que podrían generar.
                  </p>
                </div>

                <span class="matrix-method">ISO 27005</span>
              </div>

              <div class="matrix-content">

                <div class="matrix-y-label">
                  PROBABILIDAD
                </div>

                <div class="matrix-table-container">

                  <table class="risk-matrix">

                    <thead>
                      <tr>
                        <th class="matrix-corner">
                          P / I
                        </th>

                        <th v-for="impacto in [1, 2, 3, 4, 5]" :key="impacto">
                          <strong>{{ impacto }}</strong>
                          <small>{{ nombreImpacto(impacto) }}</small>
                        </th>
                      </tr>
                    </thead>

                    <tbody>

                      <tr v-for="probabilidad in [5, 4, 3, 2, 1]" :key="probabilidad">

                        <th class="probability-header">
                          <strong>{{ probabilidad }}</strong>
                          <small>{{ nombreProbabilidad(probabilidad) }}</small>
                        </th>

                        <td
                          v-for="impacto in [1, 2, 3, 4, 5]"
                          :key="`${probabilidad}-${impacto}`"
                          :class="claseCelda(probabilidad, impacto)"
                        >

                          <div class="matrix-cell-content">

                            <strong class="matrix-score">
                              {{ probabilidad * impacto }}
                            </strong>

                            <div class="matrix-markers">

                              <span
                                v-for="item in escenariosEnCelda(
                                  evaluacion,
                                  probabilidad,
                                  impacto
                                )"
                                :key="item.index"
                                class="matrix-marker"
                                :title="obtenerNombreEscenario(item.escenario)"
                              >
                                E{{ item.index + 1 }}
                              </span>

                            </div>

                          </div>

                        </td>

                      </tr>

                    </tbody>

                  </table>

                </div>

              </div>

              <!-- LEYENDA -->
              <div class="matrix-legend">

                <span class="legend-title">Nivel de riesgo:</span>

                <span class="legend-item">
                  <i class="legend-color risk-low"></i>
                  Bajo (1–4)
                </span>

                <span class="legend-item">
                  <i class="legend-color risk-medium"></i>
                  Medio (5–9)
                </span>

                <span class="legend-item">
                  <i class="legend-color risk-high"></i>
                  Alto (10–16)
                </span>

                <span class="legend-item">
                  <i class="legend-color risk-critical"></i>
                  Crítico (17–25)
                </span>

              </div>

              <div class="matrix-explanation">
                <strong>¿Cómo se calcula?</strong>
                <p>
                  El resultado se obtiene multiplicando la probabilidad por el impacto.
                  Por ejemplo, una probabilidad de 4 y un impacto de 5 producen
                  un resultado de 20, que corresponde a un riesgo crítico según
                  los rangos representados en esta matriz.
                </p>
              </div>

              <!-- ESCENARIOS SIN VALORES NUMÉRICOS -->
              <div
                v-if="escenariosSinEscala(evaluacion).length"
                class="matrix-warning"
              >
                <strong>Escenarios pendientes de ubicar:</strong>
                {{ escenariosSinEscala(evaluacion).length }}
                escenario(s) no tienen valores numéricos reconocibles de
                probabilidad o impacto entre 1 y 5.
              </div>

            </div>

            <!-- ESCENARIOS DE RIESGO -->
            <div v-if="evaluacion.escenarios.length" class="analysis-block">

              <div class="block-heading">
                <h4>Escenarios de riesgo identificados</h4>
                <span>{{ evaluacion.escenarios.length }} escenarios</span>
              </div>

              <article
                v-for="(escenario, index) in evaluacion.escenarios"
                :key="index"
                class="scenario-card"
              >

                <div class="scenario-heading">
                  <div>
                    <span class="scenario-number">
                      ESCENARIO {{ index + 1 }}
                    </span>

                    <h5>{{ obtenerNombreEscenario(escenario) }}</h5>
                  </div>

                  <span
                    class="risk-badge"
                    :class="`risk-${normalizarNivel(obtenerNivel(escenario))}`"
                  >
                    {{ obtenerNivel(escenario) }}
                  </span>
                </div>

                <p class="scenario-description">
                  {{ obtenerDescripcionEscenario(escenario) }}
                </p>

                <div class="scenario-grid">

                  <div>
                    <span>Amenaza</span>
                    <p>
                      {{ mostrarCampo(escenario, [
                        'amenaza',
                        'amenaza_principal',
                        'amenaza_identificada'
                      ]) }}
                    </p>
                  </div>

                  <div>
                    <span>Vulnerabilidad</span>
                    <p>
                      {{ mostrarCampo(escenario, [
                        'vulnerabilidad',
                        'vulnerabilidad_principal',
                        'debilidad'
                      ]) }}
                    </p>
                  </div>

                  <div>
                    <span>Probabilidad</span>
                    <p>
                      {{ mostrarCampo(escenario, [
                        'probabilidad',
                        'nivel_probabilidad'
                      ]) }}
                      <small v-if="obtenerEscala(escenario.probabilidad)">
                        (Escala: {{ obtenerEscala(escenario.probabilidad) }}/5)
                      </small>
                    </p>
                  </div>

                  <div>
                    <span>Impacto</span>
                    <p>
                      {{ mostrarCampo(escenario, [
                        'impacto',
                        'nivel_impacto'
                      ]) }}
                      <small v-if="obtenerEscala(escenario.impacto)">
                        (Escala: {{ obtenerEscala(escenario.impacto) }}/5)
                      </small>
                    </p>
                  </div>

                  <div>
                    <span>Resultado de riesgo</span>
                    <p>
                      {{ calcularResultado(escenario) !== null
                        ? `${calcularResultado(escenario)} / 25`
                        : 'No disponible'
                      }}
                    </p>
                  </div>

                  <div class="scenario-consequence">
                    <span>Consecuencia</span>
                    <p>
                      {{ mostrarCampo(escenario, [
                        'consecuencia',
                        'consecuencias',
                        'efecto',
                        'descripcion_consecuencia'
                      ]) }}
                    </p>
                  </div>

                </div>

                <!-- IMPACTO CIA DEL ESCENARIO -->
                <div
                  v-if="escenario.impacto_cia"
                  class="scenario-cia"
                >
                  <span>Impacto CIA del escenario</span>

                  <div class="scenario-cia-values">
                    <small>
                      Confidencialidad:
                      <strong>
                        {{ obtenerTexto(escenario.impacto_cia.confidencialidad) }}
                      </strong>
                    </small>

                    <small>
                      Integridad:
                      <strong>
                        {{ obtenerTexto(escenario.impacto_cia.integridad) }}
                      </strong>
                    </small>

                    <small>
                      Disponibilidad:
                      <strong>
                        {{ obtenerTexto(escenario.impacto_cia.disponibilidad) }}
                      </strong>
                    </small>
                  </div>
                </div>

                <!-- UBICACIÓN EN MATRIZ -->
                <div
                  v-if="calcularResultado(escenario) !== null"
                  class="scenario-result"
                >
                  <span>Ubicación en la matriz:</span>

                  <strong>
                    Probabilidad {{ obtenerEscala(escenario.probabilidad) }}
                    ×
                    Impacto {{ obtenerEscala(escenario.impacto) }}
                    =
                    {{ calcularResultado(escenario) }}
                  </strong>

                  <span
                    class="risk-badge"
                    :class="`risk-${nivelPorResultado(calcularResultado(escenario))}`"
                  >
                    {{ nombreNivelPorResultado(calcularResultado(escenario)) }}
                  </span>
                </div>

              </article>

            </div>

            <!-- AMENAZAS Y VULNERABILIDADES -->
            <div class="analysis-block">

              <div class="two-columns">

                <div>
                  <div class="block-heading">
                    <h4>Amenazas identificadas</h4>
                  </div>

                  <ul v-if="evaluacion.amenazas.length" class="analysis-list">
                    <li
                      v-for="(amenaza, index) in evaluacion.amenazas"
                      :key="index"
                    >
                      <span class="list-dot threat-dot"></span>
                      {{ obtenerTexto(amenaza) }}
                    </li>
                  </ul>

                  <p v-else class="not-available">
                    No se registraron amenazas independientes.
                  </p>
                </div>

                <div>
                  <div class="block-heading">
                    <h4>Vulnerabilidades identificadas</h4>
                  </div>

                  <ul v-if="evaluacion.vulnerabilidades.length" class="analysis-list">
                    <li
                      v-for="(vulnerabilidad, index) in evaluacion.vulnerabilidades"
                      :key="index"
                    >
                      <span class="list-dot vulnerability-dot"></span>
                      {{ obtenerTexto(vulnerabilidad) }}
                    </li>
                  </ul>

                  <p v-else class="not-available">
                    No se registraron vulnerabilidades independientes.
                  </p>
                </div>

              </div>

            </div>

            <!-- IMPACTO CIA GLOBAL -->
            <div
              v-if="tieneDatosCIA(evaluacion.cia)"
              class="analysis-block"
            >

              <div class="block-heading">
                <h4>Impacto sobre la triada CIA</h4>
                <span>ISO 27005</span>
              </div>

              <div class="cia-grid">

                <div class="cia-card">
                  <span class="cia-letter">C</span>
                  <div>
                    <strong>Confidencialidad</strong>
                    <p>{{ obtenerTexto(evaluacion.cia.confidencialidad) }}</p>
                  </div>
                </div>

                <div class="cia-card">
                  <span class="cia-letter">I</span>
                  <div>
                    <strong>Integridad</strong>
                    <p>{{ obtenerTexto(evaluacion.cia.integridad) }}</p>
                  </div>
                </div>

                <div class="cia-card">
                  <span class="cia-letter">D</span>
                  <div>
                    <strong>Disponibilidad</strong>
                    <p>{{ obtenerTexto(evaluacion.cia.disponibilidad) }}</p>
                  </div>
                </div>

              </div>

            </div>

            <!-- RECOMENDACIONES -->
            <div
              v-if="evaluacion.recomendaciones.length"
              class="recommendation-block"
            >

              <div class="block-heading">
                <h4>Recomendaciones de tratamiento de CLARA IA</h4>
              </div>

              <ul class="recommendation-list">
                <li
                  v-for="(recomendacion, index) in evaluacion.recomendaciones"
                  :key="index"
                >
                  <span>✓</span>
                  {{ obtenerTexto(recomendacion) }}
                </li>
              </ul>

            </div>

            <!-- INFORMACIÓN FALTANTE -->
            <div
              v-if="evaluacion.informacionFaltante.length"
              class="missing-block"
            >

              <div class="block-heading">
                <h4>Información faltante detectada</h4>
              </div>

              <ul>
                <li
                  v-for="(dato, index) in evaluacion.informacionFaltante"
                  :key="index"
                >
                  {{ obtenerTexto(dato) }}
                </li>
              </ul>

            </div>

            <!-- SIN RESULTADOS DETALLADOS -->
            <div
              v-if="
                !evaluacion.escenarios.length &&
                !evaluacion.amenazas.length &&
                !evaluacion.vulnerabilidades.length &&
                !evaluacion.recomendaciones.length
              "
              class="not-available"
            >
              No se encontraron campos de análisis reconocibles en este resultado JSONB.
            </div>

            <!-- JSON ORIGINAL -->
            <details class="raw-details">
              <summary>Consultar análisis completo de CLARA IA</summary>
              <pre>{{ JSON.stringify(evaluacion.analisis, null, 2) }}</pre>
            </details>

          </article>

        </div>

        <!-- SIN EVALUACIONES -->
        <div v-else-if="!evaluaciones.length" class="empty-state">

          <span class="empty-icon">◈</span>

          <h3>Aún no hay evaluaciones de CLARA IA</h3>

          <p>
            Cuando registres un activo y CLARA IA complete su análisis,
            los resultados aparecerán automáticamente en este panel.
          </p>

          <button class="secondary-button" @click="cargarEvaluaciones">
            Consultar nuevamente
          </button>

        </div>

        <div v-else class="empty-state">
          <h3>No se encontraron resultados</h3>
          <p>Prueba con otro nombre de activo o cambia el filtro de riesgo.</p>
        </div>

      </section>

    </template>

  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'

// ============================================
// CONFIGURACIÓN
// ============================================

const API_URL = 'http://localhost:4000/activos/evaluaciones-riesgos'

const evaluaciones = ref([])
const cargando = ref(false)
const error = ref('')
const mensaje = ref('')
const busqueda = ref('')
const filtroNivel = ref('')

const niveles = [
  { key: 'critico', nombre: 'Críticos' },
  { key: 'alto', nombre: 'Altos' },
  { key: 'medio', nombre: 'Medios' },
  { key: 'bajo', nombre: 'Bajos' }
]

// ============================================
// TOKEN
// ============================================

function obtenerToken() {
  return (
    localStorage.getItem('token') ||
    localStorage.getItem('authToken') ||
    localStorage.getItem('accessToken')
  )
}

// ============================================
// CONSULTAR EVALUACIONES
// ============================================

async function cargarEvaluaciones() {

  cargando.value = true
  error.value = ''
  mensaje.value = ''

  try {

    const token = obtenerToken()

    if (!token) {
      throw new Error(
        'No se encontró el token de autenticación. Inicia sesión nuevamente.'
      )
    }

    const respuesta = await fetch(API_URL, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`
      }
    })

    const datos = await respuesta.json()

    console.log('RESPUESTA DEL BACKEND:', datos)

    if (!respuesta.ok) {
      throw new Error(
        datos.mensaje ||
        datos.error ||
        'No fue posible consultar las evaluaciones.'
      )
    }

    if (!Array.isArray(datos.evaluaciones)) {
      throw new Error(
        'El servidor no devolvió la propiedad evaluaciones como un arreglo.'
      )
    }

    evaluaciones.value = datos.evaluaciones.map(normalizarEvaluacion)

    console.log('EVALUACIONES NORMALIZADAS:', evaluaciones.value)

    console.log(
      'TOTAL DE ESCENARIOS:',
      todosLosEscenarios.value.length
    )

    mensaje.value =
      `${evaluaciones.value.length} evaluaciones consultadas correctamente.`

  } catch (err) {

    console.error('ERROR CONSULTANDO EVALUACIONES:', err)

    error.value = err.message ||
      'No fue posible conectar con el servidor.'

  } finally {

    cargando.value = false

  }

}

// ============================================
// NORMALIZAR EVALUACIONES
// ============================================

function normalizarEvaluacion(registro) {

  let analisis = registro.analisis || {}

  if (typeof analisis === 'string') {
    try {
      analisis = JSON.parse(analisis)
    } catch (error) {
      console.error('Error interpretando el JSON:', error)
      analisis = {}
    }
  }

  const amenazas = obtenerArray(analisis, [
    'amenazas',
    'amenazas_identificadas',
    'amenazas_detectadas'
  ])

  const vulnerabilidades = obtenerArray(analisis, [
    'vulnerabilidades',
    'vulnerabilidades_identificadas',
    'debilidades'
  ])

  const escenarios = obtenerArray(analisis, [
    'escenarios_de_riesgo',
    'escenarios_riesgo',
    'riesgos_identificados',
    'riesgos',
    'escenarios'
  ])

  const recomendaciones = obtenerArray(analisis, [
    'recomendaciones_de_tratamiento',
    'recomendaciones',
    'recomendaciones_tratamiento',
    'tratamiento_recomendado',
    'plan_tratamiento',
    'medidas_recomendadas'
  ])

  const informacionFaltante = obtenerArray(analisis, [
    'informacion_faltante',
    'datos_faltantes',
    'informacion_pendiente',
    'aspectos_por_completar'
  ])

  const cia = obtenerObjeto(analisis, [
    'impactos',
    'impacto_cia',
    'impactos_cia',
    'triada_cia',
    'cia'
  ])

  return {
    id: registro.id,
    activo_id: registro.activo_id,

    nombre_activo: registro.nombre_activo || 'Activo sin nombre',
    tipo_activo: registro.tipo_activo,
    area: registro.area,
    responsable: registro.responsable,

    fecha_evaluacion: registro.fecha_evaluacion,
    modelo: registro.modelo,
    metodologia: registro.metodologia,
    estado: registro.estado,

    analisis,

    amenazas,
    vulnerabilidades,
    escenarios,
    recomendaciones,
    informacionFaltante,

    cia: {
      confidencialidad: buscarPropiedad(cia, [
        'confidencialidad',
        'impacto_confidencialidad'
      ]),
      integridad: buscarPropiedad(cia, [
        'integridad',
        'impacto_integridad'
      ]),
      disponibilidad: buscarPropiedad(cia, [
        'disponibilidad',
        'impacto_disponibilidad'
      ])
    }
  }

}

// ============================================
// LEER JSONB
// ============================================

function obtenerArray(objeto, propiedades) {

  for (const propiedad of propiedades) {

    const valor = objeto?.[propiedad]

    if (Array.isArray(valor)) return valor

    if (typeof valor === 'string' && valor.trim()) {
      try {
        const convertido = JSON.parse(valor)

        if (Array.isArray(convertido)) return convertido

        return [valor]
      } catch {
        return [valor]
      }
    }

  }

  return []

}

function obtenerObjeto(objeto, propiedades) {

  for (const propiedad of propiedades) {

    const valor = objeto?.[propiedad]

    if (valor && typeof valor === 'object' && !Array.isArray(valor)) {
      return valor
    }

    if (typeof valor === 'string' && valor.trim()) {
      try {
        const convertido = JSON.parse(valor)

        if (
          convertido &&
          typeof convertido === 'object' &&
          !Array.isArray(convertido)
        ) {
          return convertido
        }
      } catch {
        // Continúa con la siguiente propiedad.
      }
    }

  }

  return {}

}

function buscarPropiedad(objeto, propiedades) {

  for (const propiedad of propiedades) {

    if (
      objeto?.[propiedad] !== undefined &&
      objeto?.[propiedad] !== null
    ) {
      return objeto[propiedad]
    }

  }

  return null

}

// ============================================
// EXTRAER TEXTO
// ============================================

function obtenerTexto(valor) {

  if (valor === null || valor === undefined || valor === '') {
    return 'No especificado'
  }

  if (typeof valor === 'object') {
    return (
      valor.descripcion ||
      valor.nombre ||
      valor.detalle ||
      valor.valor ||
      valor.nivel ||
      JSON.stringify(valor)
    )
  }

  return String(valor)

}

function mostrarCampo(objeto, propiedades) {

  for (const propiedad of propiedades) {

    if (
      objeto?.[propiedad] !== undefined &&
      objeto?.[propiedad] !== null &&
      objeto?.[propiedad] !== ''
    ) {
      return obtenerTexto(objeto[propiedad])
    }

  }

  return 'No especificado'

}

// ============================================
// ESCENARIOS
// ============================================

function obtenerNombreEscenario(escenario) {

  return (
    escenario.nombre ||
    escenario.titulo ||
    escenario.escenario ||
    escenario.escenario_riesgo ||
    escenario.resumen ||
    'Escenario de riesgo identificado'
  )

}

function obtenerDescripcionEscenario(escenario) {

  return (
    escenario.descripcion ||
    escenario.descripcion_riesgo ||
    escenario.resumen ||
    escenario.escenario_riesgo ||
    'Sin descripción adicional.'
  )

}

function obtenerNivel(escenario) {

  const nivel =
    escenario.nivel_riesgo ||
    escenario.nivel ||
    escenario.clasificacion ||
    escenario.prioridad

  return nivel !== undefined && nivel !== null
    ? obtenerTexto(nivel)
    : 'No clasificado'

}

function normalizarNivel(nivel) {

  const texto = String(nivel || '')
    .toLocaleLowerCase('es')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .trim()

  if (texto.includes('crit')) return 'critico'
  if (texto.includes('alto')) return 'alto'
  if (texto.includes('medio')) return 'medio'
  if (texto.includes('bajo')) return 'bajo'

  return 'sin-clasificar'

}

// ============================================
// MATRIZ DE RIESGOS
// ============================================

// Convierte los valores de probabilidad e impacto a una escala 1-5.
// Acepta números, textos como "Alta" o "Muy alta",
// y objetos que contengan valor, nivel o puntuacion.

function obtenerEscala(valor) {

  if (valor === null || valor === undefined || valor === '') {
    return null
  }

  if (typeof valor === 'object') {

    const posibleValor =
      valor.valor ??
      valor.nivel ??
      valor.puntuacion ??
      valor.valor_numerico ??
      valor.calificacion

    if (posibleValor !== undefined) {
      return obtenerEscala(posibleValor)
    }

    return null

  }

  const numero = Number(valor)

  if (Number.isFinite(numero) && numero >= 1 && numero <= 5) {
    return Math.round(numero)
  }

  const texto = String(valor)
    .toLocaleLowerCase('es')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .trim()

  // PROBABILIDAD
  if (
    texto.includes('muy baja') ||
    texto.includes('muy_baja')
  ) return 1

  if (texto === 'baja' || texto.includes('bajo')) return 2

  if (
    texto.includes('moderada') ||
    texto.includes('media') ||
    texto === 'medio'
  ) return 3

  if (texto.includes('muy alta')) return 5

  if (
    texto.includes('alta') ||
    texto.includes('alto')
  ) return 4

  // IMPACTO
  if (
    texto.includes('insignificante') ||
    texto.includes('muy bajo')
  ) return 1

  if (
    texto.includes('menor') ||
    texto.includes('bajo')
  ) return 2

  if (
    texto.includes('moderado') ||
    texto.includes('medio')
  ) return 3

  if (
    texto.includes('mayor') ||
    texto.includes('alto')
  ) return 4

  if (
    texto.includes('critico') ||
    texto.includes('crítico') ||
    texto.includes('muy alto')
  ) return 5

  // Por si llega "4 - Alta" o "3 (Media)".
  const coincidencia = texto.match(/\b([1-5])\b/)

  if (coincidencia) {
    return Number(coincidencia[1])
  }

  return null

}

// Obtiene probabilidad e impacto de un escenario.

function obtenerProbabilidad(escenario) {

  return obtenerEscala(
    escenario.probabilidad ??
    escenario.nivel_probabilidad
  )

}

function obtenerImpacto(escenario) {

  return obtenerEscala(
    escenario.impacto ??
    escenario.nivel_impacto
  )

}

// Calcula el resultado de la matriz.

function calcularResultado(escenario) {

  const probabilidad = obtenerProbabilidad(escenario)
  const impacto = obtenerImpacto(escenario)

  if (probabilidad === null || impacto === null) {
    return null
  }

  return probabilidad * impacto

}

// Clasificación utilizada por los colores de la matriz.

function nivelPorResultado(resultado) {

  if (resultado === null || resultado === undefined) {
    return 'sin-clasificar'
  }

  if (resultado >= 17) return 'critico'
  if (resultado >= 10) return 'alto'
  if (resultado >= 5) return 'medio'

  return 'bajo'

}

function nombreNivelPorResultado(resultado) {

  const nivel = nivelPorResultado(resultado)

  const nombres = {
    critico: 'Crítico',
    alto: 'Alto',
    medio: 'Medio',
    bajo: 'Bajo'
  }

  return nombres[nivel] || 'No clasificado'

}

// Devuelve los escenarios que corresponden a cada casilla.

function escenariosEnCelda(evaluacion, probabilidad, impacto) {

  return evaluacion.escenarios
    .map((escenario, index) => ({
      escenario,
      index
    }))
    .filter(item => {

      return (
        obtenerProbabilidad(item.escenario) === probabilidad &&
        obtenerImpacto(item.escenario) === impacto
      )

    })

}

// Comprueba cuáles escenarios no tienen valores de escala válidos.

function escenariosSinEscala(evaluacion) {

  return evaluacion.escenarios.filter(escenario => {

    return (
      obtenerProbabilidad(escenario) === null ||
      obtenerImpacto(escenario) === null
    )

  })

}

// Asigna la clase visual a cada casilla.

function claseCelda(probabilidad, impacto) {

  const resultado = probabilidad * impacto

  return `matrix-${nivelPorResultado(resultado)}`

}

// Nombres de los ejes.

function nombreProbabilidad(valor) {

  const nombres = {
    1: 'Muy baja',
    2: 'Baja',
    3: 'Media',
    4: 'Alta',
    5: 'Muy alta'
  }

  return nombres[valor]

}

function nombreImpacto(valor) {

  const nombres = {
    1: 'Insignificante',
    2: 'Menor',
    3: 'Moderado',
    4: 'Mayor',
    5: 'Crítico'
  }

  return nombres[valor]

}

// ============================================
// IMPACTO CIA
// ============================================

function tieneDatosCIA(cia) {

  if (!cia) return false

  return (
    cia.confidencialidad !== null &&
    cia.confidencialidad !== undefined
  ) || (
    cia.integridad !== null &&
    cia.integridad !== undefined
  ) || (
    cia.disponibilidad !== null &&
    cia.disponibilidad !== undefined
  )

}

// ============================================
// INDICADORES
// ============================================

const totalAmenazas = computed(() =>
  evaluaciones.value.reduce(
    (total, evaluacion) => total + evaluacion.amenazas.length,
    0
  )
)

const totalVulnerabilidades = computed(() =>
  evaluaciones.value.reduce(
    (total, evaluacion) => total + evaluacion.vulnerabilidades.length,
    0
  )
)

const activosEvaluados = computed(() =>
  new Set(
    evaluaciones.value.map(evaluacion => evaluacion.activo_id)
  ).size
)

const todosLosEscenarios = computed(() =>
  evaluaciones.value.flatMap(
    evaluacion => evaluacion.escenarios || []
  )
)

function conteoNivel(nivel) {

  return todosLosEscenarios.value.filter(escenario => {

    return normalizarNivel(obtenerNivel(escenario)) === nivel

  }).length

}

// ============================================
// FILTRAR EVALUACIONES
// ============================================

const evaluacionesFiltradas = computed(() => {

  const consulta = busqueda.value
    .toLocaleLowerCase('es')
    .trim()

  return evaluaciones.value.filter(evaluacion => {

    const coincideBusqueda = !consulta || [
      evaluacion.nombre_activo,
      evaluacion.tipo_activo,
      evaluacion.area,
      evaluacion.modelo
    ].some(valor =>
      String(valor || '').toLocaleLowerCase('es').includes(consulta)
    )

    const coincideNivel = !filtroNivel.value ||
      evaluacion.escenarios.some(
        escenario =>
          normalizarNivel(obtenerNivel(escenario)) === filtroNivel.value
      )

    return coincideBusqueda && coincideNivel

  })

})

// ============================================
// FECHAS
// ============================================

function formatearFecha(fecha) {

  if (!fecha) return 'Fecha no disponible'

  const valor = new Date(fecha)

  if (Number.isNaN(valor.getTime())) {
    return 'Fecha no disponible'
  }

  return valor.toLocaleDateString('es-CO', {
    day: 'numeric',
    month: 'long',
    year: 'numeric'
  })

}

// ============================================
// INICIAR
// ============================================

onMounted(() => {
  cargarEvaluaciones()
})

</script>

<style scoped>

.risks-page {
  min-height: 100vh;
  padding: 34px 38px 42px;
  background: #f4f7f5;
  color: #24352d;
  font-family: 'Segoe UI', Arial, sans-serif;
}

.risks-page * {
  box-sizing: border-box;
}

.page-heading,
.section-heading,
.evaluation-top,
.block-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
}

.page-heading {
  margin-bottom: 27px;
}

.eyebrow {
  color: #16875e;
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 1.35px;
}

.page-heading h1 {
  margin: 8px 0 6px;
  color: #20352b;
  font-size: 29px;
}

.page-heading p,
.section-heading p {
  margin: 0;
  color: #7c8982;
  font-size: 12px;
}

.primary-button,
.secondary-button {
  display: inline-flex;
  min-height: 41px;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 10px 16px;
  border: 1px solid transparent;
  border-radius: 8px;
  font: inherit;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
}

.primary-button {
  background: #16875e;
  color: white;
}

.primary-button:hover {
  background: #106d4b;
}

.primary-button:disabled {
  opacity: .6;
  cursor: wait;
}

.secondary-button {
  border-color: #dce5df;
  background: white;
  color: #16875e;
}

.notice {
  margin-bottom: 16px;
  padding: 12px 15px;
  border: 1px solid;
  border-radius: 8px;
  font-size: 11px;
}

.notice-error {
  border-color: #f2d1cf;
  background: #fff3f2;
  color: #a93c35;
}

.notice-success {
  border-color: #d1eadb;
  background: #eff9f2;
  color: #28754d;
}

/* CARGANDO */

.loading-state {
  padding: 75px 20px;
  text-align: center;
  background: white;
  border: 1px solid #e6ece8;
  border-radius: 13px;
}

.loading-state h3 {
  color: #34483b;
  font-size: 15px;
}

.loading-state p {
  color: #89958e;
  font-size: 11px;
}

.spinner {
  width: 34px;
  height: 34px;
  margin: auto;
  border: 3px solid #e1eee6;
  border-top-color: #16875e;
  border-radius: 50%;
  animation: girar .8s linear infinite;
}

@keyframes girar {
  to { transform: rotate(360deg); }
}

/* INDICADORES */

.summary-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 13px;
  margin-bottom: 23px;
}

.summary-card {
  display: flex;
  min-height: 112px;
  align-items: center;
  gap: 13px;
  padding: 17px;
  border: 1px solid #e6ece8;
  border-radius: 12px;
  background: white;
  box-shadow: 0 3px 12px rgba(33,58,44,.035);
}

.summary-icon {
  display: grid;
  width: 41px;
  height: 41px;
  flex: 0 0 41px;
  place-items: center;
  border-radius: 11px;
  background: #e8f5ed;
  color: #16875e;
  font-size: 20px;
}

.threat-card .summary-icon {
  background: #fff2e7;
  color: #d17a2d;
}

.vulnerability-card .summary-icon {
  background: #fff8e5;
  color: #b38b26;
}

.summary-label,
.summary-note {
  display: block;
  color: #78877e;
  font-size: 10px;
}

.summary-number {
  display: block;
  margin: 5px 0 3px;
  color: #24382d;
  font-size: 27px;
}

.summary-note {
  font-size: 9px;
}

/* SECCIONES */

.risk-level-section,
.evaluation-section {
  margin-bottom: 22px;
  padding: 22px;
  border: 1px solid #e6ece8;
  border-radius: 13px;
  background: white;
  box-shadow: 0 4px 18px rgba(33,58,44,.035);
}

.section-heading {
  margin-bottom: 18px;
}

.section-heading h2 {
  margin: 0 0 6px;
  color: #263b30;
  font-size: 17px;
}

/* DISTRIBUCIÓN */

.level-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
}

.level-card {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  border: 1px solid #edf0ee;
  border-radius: 10px;
  background: #fcfdfc;
}

.level-indicator {
  width: 9px;
  height: 36px;
  border-radius: 5px;
  background: #319a6e;
}

.level-critico .level-indicator { background: #c94d4d; }
.level-alto .level-indicator { background: #df8536; }
.level-medio .level-indicator { background: #d0a52e; }
.level-bajo .level-indicator { background: #319a6e; }

.level-name {
  display: block;
  color: #69786f;
  font-size: 10px;
}

.level-card strong {
  display: block;
  margin: 4px 0;
  color: #293b30;
  font-size: 23px;
}

.level-card small {
  color: #9aa59f;
  font-size: 9px;
}

/* FILTROS */

.results-count {
  padding: 7px 11px;
  border-radius: 20px;
  background: #eaf5ee;
  color: #16875e;
  font-size: 10px;
  font-weight: 700;
}

.filters {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.search-box {
  display: flex;
  width: 100%;
  max-width: 430px;
  min-height: 39px;
  align-items: center;
  gap: 9px;
  padding: 0 12px;
  border: 1px solid #dfe8e2;
  border-radius: 8px;
  color: #16875e;
}

.search-box span {
  font-size: 19px;
}

.search-box input {
  width: 100%;
  border: 0;
  outline: 0;
  font: inherit;
  font-size: 11px;
}

.filters select {
  min-width: 160px;
  padding: 9px;
  border: 1px solid #dfe8e2;
  border-radius: 8px;
  background: white;
  color: #526158;
  font-size: 11px;
}

/* EVALUACIONES */

.evaluation-card {
  margin-bottom: 17px;
  padding: 20px;
  border: 1px solid #e6ece8;
  border-radius: 11px;
  background: #fff;
}

.evaluation-card:last-child {
  margin-bottom: 0;
}

.evaluation-top {
  padding-bottom: 17px;
  border-bottom: 1px solid #edf1ee;
}

.asset-information {
  display: flex;
  align-items: center;
  gap: 12px;
}

.asset-icon {
  display: grid;
  width: 42px;
  height: 42px;
  place-items: center;
  border-radius: 10px;
  background: #e8f5ed;
  color: #16875e;
  font-size: 20px;
}

.asset-label {
  color: #16875e;
  font-size: 9px;
  font-weight: 800;
  letter-spacing: .7px;
}

.asset-information h3 {
  margin: 4px 0;
  color: #263b30;
  font-size: 15px;
}

.asset-information p {
  margin: 0;
  color: #89958e;
  font-size: 10px;
}

.evaluation-meta {
  display: flex;
  align-items: flex-end;
  flex-direction: column;
  gap: 8px;
}

.completed-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 9px;
  border-radius: 20px;
  background: #eaf6ef;
  color: #287c58;
  font-size: 9px;
  font-weight: 700;
}

.completed-badge span {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #319a6e;
}

.evaluation-date {
  color: #89958e;
  font-size: 10px;
}

.evaluation-details {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 12px;
  padding: 17px 0;
  border-bottom: 1px solid #edf1ee;
}

.evaluation-details > div {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.evaluation-details span {
  color: #89958e;
  font-size: 9px;
}

.evaluation-details strong {
  color: #34483b;
  font-size: 11px;
  overflow-wrap: anywhere;
}

/* ========================================= */
/* MATRIZ DE PROBABILIDAD E IMPACTO          */
/* ========================================= */

.matrix-section {
  padding: 21px 0;
  border-bottom: 1px solid #edf1ee;
}

.matrix-heading {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 15px;
  margin-bottom: 20px;
}

.matrix-heading h4 {
  margin: 0 0 6px;
  color: #34483b;
  font-size: 14px;
}

.matrix-heading p {
  margin: 0;
  color: #89958e;
  font-size: 10px;
  line-height: 1.5;
}

.matrix-method {
  padding: 6px 10px;
  border-radius: 20px;
  background: #eaf5ee;
  color: #16875e;
  font-size: 9px;
  font-weight: 800;
  white-space: nowrap;
}

.matrix-content {
  display: flex;
  align-items: stretch;
  gap: 12px;
}

.matrix-y-label {
  display: flex;
  align-items: center;
  justify-content: center;
  writing-mode: vertical-rl;
  transform: rotate(180deg);
  color: #65746a;
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 1px;
}

.matrix-table-container {
  width: 100%;
  overflow-x: auto;
}

.risk-matrix {
  width: 100%;
  min-width: 480px;
  table-layout: fixed;
  border-collapse: separate;
  border-spacing: 4px;
}

.risk-matrix th {
  padding: 8px 4px;
  text-align: center;
}

.risk-matrix thead th {
  color: #526158;
  background: #f5f8f6;
  border-radius: 6px;
}

.risk-matrix th strong {
  display: block;
  font-size: 14px;
}

.risk-matrix th small {
  display: block;
  margin-top: 4px;
  color: #718078;
  font-size: 8px;
  font-weight: 500;
}

.matrix-corner {
  color: #16875e !important;
  font-size: 10px;
}

.probability-header {
  width: 90px;
  background: #f5f8f6;
  border-radius: 6px;
}

.risk-matrix td {
  height: 67px;
  padding: 5px;
  border-radius: 6px;
  text-align: center;
  vertical-align: middle;
  border: 1px solid rgba(0,0,0,.035);
}

.matrix-low {
  background: #dff2e5;
  color: #246b45;
}

.matrix-medium {
  background: #fff2c9;
  color: #8a6815;
}

.matrix-high {
  background: #ffe0c2;
  color: #a85419;
}

.matrix-critical {
  background: #f8d4d4;
  color: #a52d2d;
}

.matrix-cell-content {
  display: flex;
  height: 100%;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 5px;
}

.matrix-score {
  font-size: 12px;
  opacity: .75;
}

.matrix-markers {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 3px;
}

.matrix-marker {
  display: inline-flex;
  min-width: 22px;
  height: 19px;
  align-items: center;
  justify-content: center;
  padding: 2px 4px;
  border: 1px solid currentColor;
  border-radius: 4px;
  background: rgba(255,255,255,.7);
  color: #293b30;
  font-size: 8px;
  font-weight: 800;
}

.matrix-legend {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 13px;
  margin-top: 16px;
}

.legend-title {
  color: #526158;
  font-size: 9px;
  font-weight: 800;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 5px;
  color: #718078;
  font-size: 9px;
}

.legend-color {
  width: 10px;
  height: 10px;
  border-radius: 3px;
}

.legend-color.risk-low {
  background: #319a6e;
}

.legend-color.risk-medium {
  background: #d0a52e;
}

.legend-color.risk-high {
  background: #df8536;
}

.legend-color.risk-critical {
  background: #c94d4d;
}

.matrix-explanation {
  margin-top: 17px;
  padding: 13px;
  border: 1px solid #e4ece6;
  border-radius: 8px;
  background: #f8fbf8;
}

.matrix-explanation strong {
  color: #34483b;
  font-size: 10px;
}

.matrix-explanation p {
  margin: 6px 0 0;
  color: #718078;
  font-size: 10px;
  line-height: 1.6;
}

.matrix-warning {
  margin-top: 12px;
  padding: 11px;
  border: 1px solid #f0dfb9;
  border-radius: 7px;
  background: #fffbf1;
  color: #92712c;
  font-size: 10px;
  line-height: 1.5;
}

/* ========================================= */
/* ESCENARIOS                                */
/* ========================================= */

.analysis-block {
  padding: 18px 0;
  border-bottom: 1px solid #edf1ee;
}

.block-heading {
  margin-bottom: 13px;
}

.block-heading h4 {
  margin: 0;
  color: #34483b;
  font-size: 12px;
}

.block-heading > span {
  color: #16875e;
  font-size: 9px;
  font-weight: 700;
}

.scenario-card {
  margin-bottom: 12px;
  padding: 15px;
  border: 1px solid #edf0ee;
  border-radius: 9px;
  background: #fbfdfb;
}

.scenario-card:last-child {
  margin-bottom: 0;
}

.scenario-heading {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}

.scenario-number {
  color: #16875e;
  font-size: 9px;
  font-weight: 800;
  letter-spacing: .7px;
}

.scenario-heading h5 {
  margin: 5px 0;
  color: #304337;
  font-size: 12px;
}

.risk-badge {
  flex-shrink: 0;
  padding: 6px 9px;
  border-radius: 20px;
  font-size: 9px;
  font-weight: 800;
  background: #f0f3f1;
  color: #66756b;
}

.risk-critico {
  background: #fff0ef;
  color: #b64343;
}

.risk-alto {
  background: #fff4e9;
  color: #ba6a20;
}

.risk-medio {
  background: #fff9e8;
  color: #967418;
}

.risk-bajo {
  background: #eaf6ef;
  color: #287c58;
}

.scenario-description {
  margin: 8px 0 14px;
  color: #77857c;
  font-size: 10px;
  line-height: 1.6;
}

.scenario-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.scenario-grid > div {
  padding: 10px;
  border-radius: 7px;
  background: white;
  border: 1px solid #edf1ee;
}

.scenario-grid span {
  display: block;
  margin-bottom: 5px;
  color: #16875e;
  font-size: 9px;
  font-weight: 800;
}

.scenario-grid p {
  margin: 0;
  color: #526158;
  font-size: 10px;
  line-height: 1.5;
  overflow-wrap: anywhere;
}

.scenario-grid p small {
  color: #16875e;
  font-size: 9px;
}

.scenario-consequence {
  grid-column: 1 / -1;
}

.scenario-cia {
  margin-top: 12px;
  padding: 11px;
  border: 1px solid #e1eee6;
  border-radius: 7px;
  background: #f5faf6;
}

.scenario-cia > span {
  display: block;
  margin-bottom: 8px;
  color: #16875e;
  font-size: 9px;
  font-weight: 800;
}

.scenario-cia-values {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.scenario-cia-values small {
  color: #64756a;
  font-size: 9px;
}

.scenario-cia-values strong {
  color: #34483b;
}

.scenario-result {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 9px;
  margin-top: 12px;
  padding: 10px;
  border-radius: 7px;
  background: #f0f6f2;
  color: #64756a;
  font-size: 9px;
}

.scenario-result strong {
  color: #34483b;
}

/* AMENAZAS Y VULNERABILIDADES */

.two-columns {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 25px;
}

.analysis-list,
.recommendation-list,
.missing-block ul {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.analysis-list li {
  display: flex;
  align-items: flex-start;
  gap: 9px;
  color: #65746a;
  font-size: 10px;
  line-height: 1.5;
}

.list-dot {
  width: 7px;
  height: 7px;
  flex: 0 0 7px;
  margin-top: 4px;
  border-radius: 50%;
}

.threat-dot {
  background: #df8536;
}

.vulnerability-dot {
  background: #c5a23d;
}

/* CIA */

.cia-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
}

.cia-card {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 13px;
  border: 1px solid #e7eee9;
  border-radius: 9px;
  background: #fbfdfb;
}

.cia-letter {
  display: grid;
  width: 30px;
  height: 30px;
  flex: 0 0 30px;
  place-items: center;
  border-radius: 8px;
  background: #e7f3eb;
  color: #16875e;
  font-size: 14px;
  font-weight: 800;
}

.cia-card strong {
  color: #34483b;
  font-size: 10px;
}

.cia-card p {
  margin: 5px 0 0;
  color: #77857c;
  font-size: 10px;
  line-height: 1.5;
}

/* RECOMENDACIONES */

.recommendation-block {
  margin-top: 17px;
  padding: 16px;
  border: 1px solid #dceee2;
  border-radius: 9px;
  background: #f5faf6;
}

.recommendation-list li {
  display: flex;
  gap: 10px;
  color: #53665a;
  font-size: 10px;
  line-height: 1.5;
}

.recommendation-list li span {
  color: #16875e;
  font-weight: 900;
}

/* INFORMACIÓN FALTANTE */

.missing-block {
  margin-top: 14px;
  padding: 15px;
  border: 1px solid #f0e4c8;
  border-radius: 9px;
  background: #fffbf1;
}

.missing-block .block-heading h4 {
  color: #95702a;
}

.missing-block li {
  color: #877347;
  font-size: 10px;
  line-height: 1.5;
}

.not-available {
  color: #929e96;
  font-size: 10px;
  line-height: 1.6;
}

/* JSON */

.raw-details {
  margin-top: 16px;
  border-top: 1px solid #edf1ee;
  padding-top: 13px;
}

.raw-details summary {
  color: #16875e;
  font-size: 10px;
  font-weight: 700;
  cursor: pointer;
}

.raw-details pre {
  max-height: 350px;
  overflow: auto;
  margin-top: 12px;
  padding: 14px;
  border-radius: 8px;
  background: #f3f6f4;
  color: #53645a;
  font-size: 10px;
  line-height: 1.6;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

/* VACÍO */

.empty-state {
  padding: 65px 20px;
  text-align: center;
}

.empty-icon {
  display: grid;
  width: 53px;
  height: 53px;
  margin: 0 auto 14px;
  place-items: center;
  border-radius: 14px;
  background: #e8f5ed;
  color: #16875e;
  font-size: 24px;
}

.empty-state h3 {
  color: #34483b;
  font-size: 14px;
}

.empty-state p {
  max-width: 440px;
  margin: 0 auto 18px;
  color: #89958e;
  font-size: 11px;
  line-height: 1.6;
}

/* RESPONSIVE */

@media (max-width: 1000px) {

  .summary-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .evaluation-details {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }

}

@media (max-width: 700px) {

  .risks-page {
    padding: 22px 16px;
  }

  .page-heading {
    align-items: flex-start;
    flex-direction: column;
  }

  .page-heading h1 {
    font-size: 24px;
  }

  .level-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .evaluation-section,
  .risk-level-section {
    padding: 15px;
  }

  .evaluation-top {
    align-items: flex-start;
    flex-direction: column;
  }

  .evaluation-meta {
    align-items: flex-start;
  }

  .evaluation-details {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .two-columns,
  .cia-grid {
    grid-template-columns: 1fr;
  }

  .filters {
    flex-direction: column;
  }

  .search-box {
    max-width: none;
  }

  .filters select {
    width: 100%;
  }

  .matrix-heading {
    flex-direction: column;
  }

}

@media (max-width: 430px) {

  .summary-grid {
    grid-template-columns: 1fr;
  }

  .scenario-grid {
    grid-template-columns: 1fr;
  }

  .scenario-consequence {
    grid-column: auto;
  }

  .evaluation-details {
    grid-template-columns: 1fr 1fr;
  }

  .matrix-legend {
    gap: 9px;
  }

}

</style>