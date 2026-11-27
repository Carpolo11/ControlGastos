
<template>
  <div class="recommendations-page">

    <!-- ENCABEZADO -->
    <header class="page-heading">
      <div>
        <span class="eyebrow">CLARA IA · SEGURIDAD Y CUMPLIMIENTO</span>
        <h1>Plan de tratamiento de riesgos</h1>
        <p>Gestiona las recomendaciones de CLARA IA, asigna responsables y supervisa su cumplimiento.</p>
      </div>

      <button
        class="refresh-button"
        type="button"
        @click="cargarDatos"
        :disabled="cargando"
      >
        {{ cargando ? 'Consultando...' : '↻ Actualizar evaluaciones' }}
      </button>
    </header>

    <!-- NOTIFICACIÓN -->
    <div v-if="notice" class="notice" role="status">
      <span>✓</span>
      {{ notice }}
      <button type="button" @click="notice = ''">×</button>
    </div>

    <!-- ERROR -->
    <div v-if="errorCarga" class="notice error-notice" role="alert">
      <span>⚠</span>
      {{ errorCarga }}
      <button type="button" @click="cargarDatos">Reintentar</button>
    </div>

    <!-- INDICADORES -->
    <section class="summary-grid">

      <article class="summary-card">
        <div class="summary-icon red">⚠</div>
        <div>
          <span>Riesgos analizados</span>
          <strong>{{ riesgos.length }}</strong>
        </div>
      </article>

      <article class="summary-card">
        <div class="summary-icon violet">✦</div>
        <div>
          <span>Recomendaciones</span>
          <strong>{{ totalTratamientos }}</strong>
        </div>
      </article>

      <article class="summary-card">
        <div class="summary-icon amber">◷</div>
        <div>
          <span>Pendientes de asignación</span>
          <strong>{{ tratamientosPendientes }}</strong>
        </div>
      </article>

      <article class="summary-card">
        <div class="summary-icon blue">⚙</div>
        <div>
          <span>En ejecución</span>
          <strong>{{ tratamientosEnEjecucion }}</strong>
        </div>
      </article>

      <article class="summary-card">
        <div class="summary-icon green">✓</div>
        <div>
          <span>Completadas</span>
          <strong>{{ tratamientosCompletados }}</strong>
        </div>
      </article>

    </section>

    <!-- PROGRESO GENERAL -->
    <section class="progress-panel">
      <div class="progress-info">
        <div>
          <h3>Progreso general de los tratamientos</h3>
          <p>Seguimiento de las acciones recomendadas por CLARA IA.</p>
        </div>

        <strong>{{ porcentajeCompletado }}%</strong>
      </div>

      <div class="progress-track">
        <div
          class="progress-fill"
          :style="{ width: porcentajeCompletado + '%' }"
        ></div>
      </div>

      <div class="progress-footer">
        <span>
          {{ tratamientosCompletados }} de {{ totalTratamientos }} tratamientos completados
        </span>
        <span>{{ tratamientosAsignados }} asignados</span>
      </div>
    </section>

    <!-- CONTENIDO PRINCIPAL -->
    <section class="recommendations-layout">

      <!-- PANEL DE RIESGOS -->
      <aside class="risk-panel">

        <div class="panel-heading">
          <div>
            <h2>Riesgos detectados</h2>
            <p>{{ riesgosFiltrados.length }} resultados</p>
          </div>
          <span class="panel-icon">◈</span>
        </div>

        <label class="search-box">
          <span>⌕</span>
          <input
            v-model="busqueda"
            type="search"
            placeholder="Buscar riesgo..."
          />
        </label>

        <div class="risk-tabs">
          <button
            v-for="filtro in filtros"
            :key="filtro.valor"
            type="button"
            :class="{ active: filtroActual === filtro.valor }"
            @click="filtroActual = filtro.valor"
          >
            {{ filtro.nombre }}
          </button>
        </div>

        <div v-if="cargando" class="empty-list">
          <p>Consultando las evaluaciones de CLARA IA...</p>
        </div>

        <div v-else-if="riesgosFiltrados.length" class="risk-list">

          <button
            v-for="riesgo in riesgosFiltrados"
            :key="riesgo.id"
            type="button"
            class="risk-item"
            :class="{
              selected: riesgoSeleccionado?.id === riesgo.id
            }"
            @click="seleccionarRiesgo(riesgo)"
          >

            <div class="risk-item-top">

              <span
                class="level-dot"
                :class="`level-${claseNivel(riesgo.nivel)}`"
              ></span>

              <strong>{{ riesgo.nombre }}</strong>

              <span class="pending-count">
                {{ conteoPendiente(riesgo) }}
              </span>

            </div>

            <div class="risk-meta">
              <span>{{ riesgo.codigo }}</span>
              <span>{{ riesgo.nivel }}</span>
            </div>

            <div class="mini-progress">
              <div
                class="mini-progress-fill"
                :style="{ width: progresoRiesgo(riesgo) + '%' }"
              ></div>
            </div>

          </button>

        </div>

        <div v-else class="empty-list">
          <span>⌕</span>
          <p>No se encontraron riesgos.</p>
        </div>

      </aside>

      <!-- PANEL DE TRATAMIENTOS -->
      <main class="treatment-panel">

        <template v-if="riesgoSeleccionado">

          <!-- INFORMACIÓN DEL RIESGO -->
          <header class="risk-header">

            <div>
              <span class="risk-code">
                {{ riesgoSeleccionado.codigo }}
              </span>

              <h2>{{ riesgoSeleccionado.nombre }}</h2>

              <p>{{ riesgoSeleccionado.descripcion }}</p>

              <div class="asset-info">
                <span>◈ {{ riesgoSeleccionado.activo }}</span>
                <span>▦ {{ riesgoSeleccionado.area }}</span>
              </div>
            </div>

            <span
              class="level-badge"
              :class="`level-${claseNivel(riesgoSeleccionado.nivel)}`"
            >
              {{ riesgoSeleccionado.nivel }}
            </span>

          </header>

          <!-- DATOS DEL RIESGO -->
          <div class="risk-facts">

            <div>
              <span>Impacto</span>
              <strong>{{ riesgoSeleccionado.impacto }}</strong>
            </div>

            <div>
              <span>Probabilidad</span>
              <strong>{{ riesgoSeleccionado.probabilidad }}</strong>
            </div>

            <div>
              <span>Área responsable</span>
              <strong>{{ riesgoSeleccionado.area }}</strong>
            </div>

          </div>

          <!-- ENCABEZADO DE RECOMENDACIONES -->
          <div class="treatment-heading">

            <div>
              <h3>Tratamientos recomendados por CLARA IA</h3>
              <p>
                Revisa las acciones propuestas y asigna a una persona encargada.
              </p>
            </div>

            <span class="ai-label">✦ Generado por IA</span>

          </div>

          <!-- LISTA DE TRATAMIENTOS -->
          <article
            v-for="tratamiento in riesgoSeleccionado.tratamientos"
            :key="tratamiento.id"
            class="treatment-card"
            :class="{
              assigned: tratamiento.estado !== 'Pendiente'
            }"
          >

            <header class="treatment-card-header">

              <div class="treatment-tags">

                <span
                  class="priority-badge"
                  :class="`priority-${claseNivel(tratamiento.prioridad)}`"
                >
                  Prioridad {{ tratamiento.prioridad }}
                </span>

                <span class="confidence">
                  Confianza IA:
                  {{
                    tratamiento.confianza !== null &&
                    tratamiento.confianza !== undefined
                      ? `${tratamiento.confianza}%`
                      : 'No disponible'
                  }}
                </span>

              </div>

              <span
                class="status-badge"
                :class="`status-${claseEstado(tratamiento.estado)}`"
              >
                {{ tratamiento.estado }}
              </span>

            </header>

            <!-- MODO EDICIÓN -->
            <template v-if="editando?.id === tratamiento.id">

              <div class="assignment-form">

                <div class="form-heading">
                  <div class="form-icon">↗</div>
                  <div>
                    <h4>Asignar tratamiento</h4>
                    <p>
                      Define quién será responsable de ejecutar esta acción.
                    </p>
                  </div>
                </div>

                <label class="editor-field">
                  <span>Nombre de la acción</span>
                  <textarea
                    v-model="editando.titulo"
                    rows="2"
                    placeholder="Describe la acción..."
                  ></textarea>
                </label>

                <label class="editor-field">
                  <span>Descripción del tratamiento</span>
                  <textarea
                    v-model="editando.descripcion"
                    rows="3"
                    placeholder="Explica qué debe realizarse..."
                  ></textarea>
                </label>

                <div class="editor-grid">

                  <label class="editor-field">
                    <span>Nombre del responsable *</span>
                    <input
                      v-model="editando.responsable"
                      type="text"
                      placeholder="Ej. Carlos Pérez"
                    />
                  </label>

                  <label class="editor-field">
                    <span>Cargo o área *</span>
                    <input
                      v-model="editando.cargo"
                      type="text"
                      placeholder="Ej. Administrador de sistemas"
                    />
                  </label>

                </div>

                <div class="editor-grid">

                  <label class="editor-field">
                    <span>Fecha límite *</span>
                    <input
                      v-model="editando.fecha"
                      type="date"
                    />
                  </label>

                  <label class="editor-field">
                    <span>Prioridad</span>
                    <select v-model="editando.prioridad">
                      <option value="Alta">Alta</option>
                      <option value="Media">Media</option>
                      <option value="Baja">Baja</option>
                    </select>
                  </label>

                </div>

                <label class="editor-field">
                  <span>Observaciones iniciales</span>
                  <textarea
                    v-model="editando.observaciones"
                    rows="2"
                    placeholder="Instrucciones adicionales para el responsable..."
                  ></textarea>
                </label>

                <div class="editor-actions">

                  <button
                    class="secondary-button"
                    type="button"
                    @click="cancelarEdicion"
                  >
                    Cancelar
                  </button>

                  <button
                    class="primary-button"
                    type="button"
                    @click="guardarAsignacion(tratamiento)"
                  >
                    ✓ Guardar asignación
                  </button>

                </div>

              </div>

            </template>

            <!-- VISTA NORMAL -->
            <template v-else>

              <h4 class="treatment-title">
                {{ tratamiento.titulo }}
              </h4>

              <p class="treatment-description">
                {{ tratamiento.descripcion }}
              </p>

              <div class="treatment-metrics">

                <div>
                  <span>Esfuerzo estimado</span>
                  <strong>{{ tratamiento.esfuerzo }}</strong>
                </div>

                <div>
                  <span>Plazo sugerido</span>
                  <strong>{{ tratamiento.plazo }}</strong>
                </div>

                <div>
                  <span>Prioridad</span>
                  <strong>{{ tratamiento.prioridad }}</strong>
                </div>

              </div>

              <!-- INFORMACIÓN DE ASIGNACIÓN -->
              <div
                v-if="tratamiento.estado !== 'Pendiente'"
                class="assignment-info"
              >

                <div class="assignment-person">

                  <div class="avatar">
                    {{ iniciales(tratamiento.responsable) }}
                  </div>

                  <div>
                    <span>Responsable asignado</span>
                    <strong>{{ tratamiento.responsable }}</strong>
                    <small>{{ tratamiento.cargo }}</small>
                  </div>

                </div>

                <div class="deadline-info">
                  <span>Fecha límite</span>
                  <strong>{{ formatearFecha(tratamiento.fecha) }}</strong>
                  <small
                    v-if="tratamiento.estado !== 'Completado'"
                    :class="{ overdue: estaVencido(tratamiento) }"
                  >
                    {{ textoFecha(tratamiento) }}
                  </small>
                </div>

              </div>

              <!-- OBSERVACIONES -->
              <div
                v-if="tratamiento.observaciones"
                class="observations"
              >
                <strong>Observaciones</strong>
                <p>{{ tratamiento.observaciones }}</p>
              </div>

              <!-- ACCIONES -->
              <footer class="treatment-footer">

                <div class="treatment-actions">

                  <button
                    v-if="tratamiento.estado === 'Pendiente'"
                    class="accept-button"
                    type="button"
                    @click="abrirEdicion(tratamiento)"
                  >
                    + Asignar responsable
                  </button>

                  <template v-else>

                    <button
                      class="modify-button"
                      type="button"
                      @click="abrirEdicion(tratamiento)"
                    >
                      Editar asignación
                    </button>

                    <button
                      v-if="tratamiento.estado === 'Asignado'"
                      class="primary-button"
                      type="button"
                      @click="cambiarEstado(tratamiento, 'En ejecución')"
                    >
                      Iniciar ejecución
                    </button>

                    <button
                      v-if="tratamiento.estado === 'En ejecución'"
                      class="complete-button"
                      type="button"
                      @click="cambiarEstado(tratamiento, 'Completado')"
                    >
                      ✓ Marcar completado
                    </button>

                    <button
                      v-if="tratamiento.estado === 'Completado'"
                      class="reopen-button"
                      type="button"
                      @click="cambiarEstado(tratamiento, 'En ejecución')"
                    >
                      Reabrir tratamiento
                    </button>

                  </template>

                </div>

              </footer>

            </template>

          </article>

          <!-- SIN RECOMENDACIONES -->
          <div
            v-if="!riesgoSeleccionado.tratamientos.length"
            class="empty-selection"
          >
            <span>✦</span>
            <h3>Sin tratamientos registrados</h3>
            <p>Este riesgo todavía no tiene recomendaciones asociadas en el análisis de CLARA IA.</p>
          </div>

        </template>

        <!-- SIN RIESGO SELECCIONADO -->
        <div v-else class="empty-selection">
          <span>✦</span>

          <h3>
            {{
              cargando
                ? 'Consultando evaluaciones...'
                : 'No hay riesgos disponibles'
            }}
          </h3>

          <p>
            {{
              cargando
                ? 'CLARA IA está consultando los resultados.'
                : 'Cuando CLARA IA genere una evaluación de riesgos, aparecerá aquí.'
            }}
          </p>

          <button
            v-if="!cargando"
            class="primary-button"
            type="button"
            @click="cargarDatos"
          >
            Consultar evaluaciones
          </button>
        </div>

      </main>

    </section>

    <footer class="page-footer">
      <span>CLARA IA SECURITY ANALYST</span>
      <span>
        Los riesgos y recomendaciones provienen de CLARA IA.
        Las asignaciones se guardan localmente en este navegador.
      </span>
    </footer>

  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'

// --------------------------------------------------
// CONFIGURACIÓN
// --------------------------------------------------

const API_URL = 'http://localhost:4000/activos/evaluaciones-riesgos'
const STORAGE_KEY = 'grcia-asignaciones-tratamientos-v1'

const filtros = [
  { nombre: 'Todos', valor: 'todos' },
  { nombre: 'Críticos', valor: 'critico' },
  { nombre: 'Pendientes', valor: 'pendientes' }
]

// --------------------------------------------------
// ESTADOS
// --------------------------------------------------

const busqueda = ref('')
const filtroActual = ref('todos')
const riesgos = ref([])
const riesgoSeleccionado = ref(null)
const editando = ref(null)

const notice = ref('')
const errorCarga = ref('')
const cargando = ref(false)

// --------------------------------------------------
// TOKEN DE AUTENTICACIÓN
// --------------------------------------------------

function obtenerToken() {
  const posiblesClaves = [
    'token',
    'accessToken',
    'access_token',
    'jwt',
    'authToken'
  ]

  for (const clave of posiblesClaves) {
    const valor = localStorage.getItem(clave)

    if (valor) return valor
  }

  return null
}

// --------------------------------------------------
// UTILIDADES JSON
// --------------------------------------------------

function parsearJSON(valor) {
  if (typeof valor !== 'string') return valor

  try {
    return JSON.parse(valor)
  } catch {
    return valor
  }
}

function primerValor(objeto, campos, defecto = '') {
  if (!objeto || typeof objeto !== 'object') {
    return defecto
  }

  for (const campo of campos) {
    const valor = objeto[campo]

    if (valor !== undefined && valor !== null && valor !== '') {
      return valor
    }
  }

  return defecto
}

function obtenerTexto(valor, defecto = '') {
  if (valor === undefined || valor === null || valor === '') {
    return defecto
  }

  if (typeof valor === 'object') {
    return JSON.stringify(valor)
  }

  return String(valor)
}

function normalizarLista(valor) {
  valor = parsearJSON(valor)

  if (Array.isArray(valor)) return valor

  if (valor && typeof valor === 'object') {
    return Object.values(valor)
  }

  return []
}

// --------------------------------------------------
// NORMALIZACIÓN DE NIVELES
// --------------------------------------------------

function normalizarNivel(valor) {
  const texto = String(valor || '').toLocaleLowerCase('es')

  if (
    texto.includes('crít') ||
    texto.includes('critic') ||
    texto.includes('extremo')
  ) return 'Crítico'

  if (
    texto.includes('alto') ||
    texto.includes('high')
  ) return 'Alto'

  if (
    texto.includes('medio') ||
    texto.includes('moderado') ||
    texto.includes('medium')
  ) return 'Medio'

  if (
    texto.includes('bajo') ||
    texto.includes('low')
  ) return 'Bajo'

  return valor || 'Sin clasificar'
}

function normalizarPrioridad(valor) {
  const texto = String(valor || '').toLocaleLowerCase('es')

  if (texto.includes('alta') || texto.includes('alto')) return 'Alta'
  if (texto.includes('baja') || texto.includes('bajo')) return 'Baja'

  return 'Media'
}

// --------------------------------------------------
// EXTRAER EVALUACIONES DEL BACKEND
// --------------------------------------------------

function extraerEvaluaciones(respuesta) {
  const datos = parsearJSON(respuesta)

  if (Array.isArray(datos)) return datos

  if (!datos || typeof datos !== 'object') return []

  const posiblesContenedores = [
    'evaluaciones',
    'resultados',
    'data',
    'datos',
    'evaluaciones_riesgos'
  ]

  for (const campo of posiblesContenedores) {
    const valor = parsearJSON(datos[campo])

    if (Array.isArray(valor)) return valor
  }

  return [datos]
}

// --------------------------------------------------
// EXTRAER RESULTADO DE CLARA IA
// --------------------------------------------------

function extraerContenidoIA(evaluacion) {
  const posiblesCampos = [
    'resultado_ia',
    'resultado',
    'analisis',
    'evaluacion',
    'respuesta_ia',
    'contenido',
    'resultados_ia',
    'datos_ia'
  ]

  for (const campo of posiblesCampos) {
    const valor = parsearJSON(evaluacion?.[campo])

    if (valor && typeof valor === 'object' && !Array.isArray(valor)) {
      return valor
    }
  }

  return evaluacion
}

// --------------------------------------------------
// EXTRAER RIESGOS
// --------------------------------------------------

function extraerRiesgos(contenido) {
  if (!contenido || typeof contenido !== 'object') {
    return []
  }

  const posiblesCampos = [
    'escenarios_de_riesgo',
    'riesgos',
    'riesgos_identificados',
    'escenarios_riesgo',
    'escenarios',
    'risk_scenarios'
  ]

  for (const campo of posiblesCampos) {
    const valor = normalizarLista(contenido[campo])

    if (valor.length > 0) {
      console.log(`Riesgos encontrados en el campo: ${campo}`, valor)
      return valor
    }
  }

  if (
    contenido.escenario_riesgo ||
    contenido.nombre_riesgo ||
    contenido.amenaza_principal
  ) {
    return [contenido]
  }

  console.warn('No se encontraron escenarios de riesgo:', contenido)

  return []
}

// --------------------------------------------------
// NORMALIZAR TRATAMIENTOS
// --------------------------------------------------

function normalizarTratamientos(
  riesgo,
  idRiesgo,
  recomendacionesGenerales = []
) {
  let tratamientosOriginales = normalizarLista(
    primerValor(
      riesgo,
      [
        'recomendaciones_de_tratamiento',
        'tratamientos',
        'recomendaciones',
        'acciones_recomendadas',
        'medidas_recomendadas',
        'controles_recomendados',
        'planes_tratamiento'
      ],
      []
    )
  )

  if (!tratamientosOriginales.length) {
    tratamientosOriginales = normalizarLista(
      recomendacionesGenerales
    )
  }

  return tratamientosOriginales.map((original, indice) => {
    const tratamiento = typeof original === 'string'
      ? { titulo: original }
      : parsearJSON(original) || {}

    const id = primerValor(
      tratamiento,
      ['id', 'tratamiento_id', 'recomendacion_id', 'codigo'],
      `${idRiesgo}-tratamiento-${indice + 1}`
    )

    const confianza = primerValor(
      tratamiento,
      ['confianza', 'confianza_ia', 'porcentaje_confianza'],
      null
    )

    return {
      id: String(id),

      titulo: obtenerTexto(
        primerValor(
          tratamiento,
          ['titulo', 'nombre', 'accion', 'recomendacion', 'medida'],
          'Recomendación de CLARA IA'
        )
      ),

      descripcion: obtenerTexto(
        primerValor(
          tratamiento,
          ['descripcion', 'detalle', 'justificacion', 'objetivo'],
          'Sin descripción proporcionada por el análisis.'
        )
      ),

      prioridad: normalizarPrioridad(
        primerValor(
          tratamiento,
          ['prioridad', 'nivel_prioridad'],
          riesgo.resultado_riesgo || riesgo.nivel || riesgo.nivel_riesgo
        )
      ),

      confianza: confianza === null
        ? null
        : Number(confianza),

      esfuerzo: obtenerTexto(
        primerValor(
          tratamiento,
          ['esfuerzo', 'esfuerzo_estimado', 'recursos'],
          'Por definir'
        )
      ),

      plazo: obtenerTexto(
        primerValor(
          tratamiento,
          ['plazo', 'plazo_sugerido', 'tiempo_estimado'],
          'Por definir'
        )
      ),

      responsable: '',
      cargo: '',
      fecha: '',
      observaciones: '',
      estado: 'Pendiente'
    }
  })
}

// --------------------------------------------------
// NORMALIZAR RIESGO
// --------------------------------------------------

function normalizarRiesgo(
  riesgoOriginal,
  evaluacion,
  indice,
  recomendacionesGenerales = []
) {
  const riesgo = parsearJSON(riesgoOriginal) || {}

  const idEvaluacion = primerValor(
    evaluacion,
    ['id', 'evaluacion_id', 'id_evaluacion'],
    'evaluacion'
  )

  const idRiesgo = primerValor(
    riesgo,
    ['id', 'riesgo_id', 'codigo', 'id_riesgo'],
    `${idEvaluacion}-riesgo-${indice + 1}`
  )

  const impacto = primerValor(
    riesgo,
    ['impacto', 'nivel_impacto', 'impacto_global'],
    'No especificado'
  )

  const probabilidad = primerValor(
    riesgo,
    ['probabilidad', 'nivel_probabilidad'],
    'No especificada'
  )

  const nivel = primerValor(
    riesgo,
    [
      'resultado_riesgo',
      'nivel',
      'nivel_riesgo',
      'clasificacion',
      'riesgo'
    ],
    'Sin clasificar'
  )

  const nombre = primerValor(
    riesgo,
    [
      'nombre',
      'nombre_riesgo',
      'escenario_riesgo',
      'escenario',
      'titulo',
      'amenaza_principal'
    ],
    `Riesgo ${indice + 1}`
  )

  return {
    id: String(idRiesgo),

    codigo: obtenerTexto(
      primerValor(
        riesgo,
        ['codigo', 'codigo_riesgo'],
        `RSG-${idEvaluacion}-${indice + 1}`
      )
    ),

    nombre: obtenerTexto(nombre),

    descripcion: obtenerTexto(
      primerValor(
        riesgo,
        ['descripcion', 'resumen', 'detalle', 'justificacion'],
        'Sin descripción del escenario de riesgo.'
      )
    ),

    activo: obtenerTexto(
      primerValor(
        riesgo,
        ['activo', 'nombre_activo', 'activo_afectado'],
        primerValor(
          evaluacion,
          ['nombre_activo'],
          'Activo no especificado'
        )
      )
    ),

    nivel: normalizarNivel(nivel),

    impacto: typeof impacto === 'object'
      ? obtenerTexto(
          primerValor(
            impacto,
            ['nivel', 'valor', 'clasificacion'],
            'No especificado'
          )
        )
      : obtenerTexto(impacto),

    probabilidad: typeof probabilidad === 'object'
      ? obtenerTexto(
          primerValor(
            probabilidad,
            ['nivel', 'valor', 'clasificacion'],
            'No especificada'
          )
        )
      : obtenerTexto(probabilidad),

    area: obtenerTexto(
      primerValor(
        riesgo,
        ['area', 'area_responsable', 'departamento'],
        primerValor(
          evaluacion,
          ['area'],
          'No especificada'
        )
      )
    ),

    tratamientos: normalizarTratamientos(
      riesgo,
      idRiesgo,
      recomendacionesGenerales
    )
  }
}

// --------------------------------------------------
// LOCALSTORAGE: RECUPERAR ASIGNACIONES
// --------------------------------------------------

function obtenerAsignacionesGuardadas() {
  try {
    const guardado = localStorage.getItem(STORAGE_KEY)

    if (!guardado) return {}

    const datos = JSON.parse(guardado)

    return datos && typeof datos === 'object' && !Array.isArray(datos)
      ? datos
      : {}

  } catch (error) {
    console.error('Error leyendo asignaciones:', error)
    return {}
  }
}

// --------------------------------------------------
// FUSIONAR DATOS DE IA Y ASIGNACIONES
// --------------------------------------------------

function fusionarAsignaciones(riesgosNuevos) {
  const asignaciones = obtenerAsignacionesGuardadas()

  return riesgosNuevos.map(riesgo => ({
    ...riesgo,

    tratamientos: riesgo.tratamientos.map(tratamiento => {
      const guardado = asignaciones[tratamiento.id]

      if (!guardado) return tratamiento

      return {
        ...tratamiento,
        responsable: guardado.responsable || '',
        cargo: guardado.cargo || '',
        fecha: guardado.fecha || '',
        observaciones: guardado.observaciones || '',
        estado: guardado.estado || 'Pendiente',
        fechaAsignacion: guardado.fechaAsignacion || null,
        fechaActualizacion: guardado.fechaActualizacion || null,
        fechaCompletado: guardado.fechaCompletado || null
      }
    })
  }))
}

// --------------------------------------------------
// CONSULTAR EVALUACIONES DEL BACKEND
// --------------------------------------------------

async function cargarDatos() {
  if (cargando.value) return

  cargando.value = true
  errorCarga.value = ''
  notice.value = ''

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

    if (!respuesta.ok) {
      if (respuesta.status === 401 || respuesta.status === 403) {
        throw new Error(
          'Tu sesión no es válida o no tienes permiso para consultar estas evaluaciones.'
        )
      }

      throw new Error(`Error del servidor: ${respuesta.status}`)
    }

    const datos = await respuesta.json()

    console.log('========== RESPUESTA DEL BACKEND ==========')
    console.log(datos)

    const evaluaciones = extraerEvaluaciones(datos)

    console.log('========== EVALUACIONES ==========')
    console.log(evaluaciones)

    const riesgosNuevos = []

    evaluaciones.forEach((evaluacion, indiceEvaluacion) => {
      const contenido = extraerContenidoIA(evaluacion)

      console.log(
        `========== EVALUACIÓN ${indiceEvaluacion + 1} ==========`
      )

      console.log('Contenido de CLARA IA:', contenido)

      console.log(
        'Escenarios de riesgo:',
        contenido?.escenarios_de_riesgo
      )

      console.log(
        'Recomendaciones:',
        contenido?.recomendaciones_de_tratamiento
      )

      const riesgosEvaluacion = extraerRiesgos(contenido)

      const recomendacionesGenerales = normalizarLista(
        contenido?.recomendaciones_de_tratamiento
      )

      riesgosEvaluacion.forEach((riesgo, indice) => {
        riesgosNuevos.push(
          normalizarRiesgo(
            riesgo,
            evaluacion,
            indice,
            recomendacionesGenerales
          )
        )
      })
    })

    riesgos.value = fusionarAsignaciones(riesgosNuevos)

    if (riesgoSeleccionado.value) {
      riesgoSeleccionado.value =
        riesgos.value.find(
          riesgo => riesgo.id === riesgoSeleccionado.value.id
        ) || riesgos.value[0] || null
    } else {
      riesgoSeleccionado.value = riesgos.value[0] || null
    }

    editando.value = null

    if (!riesgos.value.length) {
      notice.value =
        'No se encontraron escenarios de riesgo en las evaluaciones recibidas. Revisa la respuesta de CLARA IA.'
    } else {
      notice.value =
        `Se cargaron ${riesgos.value.length} riesgos desde las evaluaciones de CLARA IA.`
    }

    console.log('========== RIESGOS NORMALIZADOS ==========')
    console.log(riesgos.value)

  } catch (error) {
    console.error('Error consultando evaluaciones:', error)

    errorCarga.value =
      error.message || 'No fue posible consultar las evaluaciones.'

  } finally {
    cargando.value = false
  }
}

// --------------------------------------------------
// COMPUTED
// --------------------------------------------------

const riesgosFiltrados = computed(() => {
  const consulta = busqueda.value.toLocaleLowerCase('es').trim()

  return riesgos.value.filter(riesgo => {
    const coincideTexto =
      !consulta ||
      `${riesgo.nombre} ${riesgo.codigo} ${riesgo.area} ${riesgo.activo}`
        .toLocaleLowerCase('es')
        .includes(consulta)

    const coincideFiltro =
      filtroActual.value === 'todos' ||
      (
        filtroActual.value === 'critico' &&
        claseNivel(riesgo.nivel) === 'critico'
      ) ||
      (
        filtroActual.value === 'pendientes' &&
        riesgo.tratamientos.some(item => item.estado === 'Pendiente')
      )

    return coincideTexto && coincideFiltro
  })
})

const todosLosTratamientos = computed(() =>
  riesgos.value.flatMap(riesgo => riesgo.tratamientos)
)

const totalTratamientos = computed(() =>
  todosLosTratamientos.value.length
)

const tratamientosPendientes = computed(() =>
  todosLosTratamientos.value.filter(
    item => item.estado === 'Pendiente'
  ).length
)

const tratamientosAsignados = computed(() =>
  todosLosTratamientos.value.filter(
    item => item.estado === 'Asignado'
  ).length
)

const tratamientosEnEjecucion = computed(() =>
  todosLosTratamientos.value.filter(
    item => item.estado === 'En ejecución'
  ).length
)

const tratamientosCompletados = computed(() =>
  todosLosTratamientos.value.filter(
    item => item.estado === 'Completado'
  ).length
)

const porcentajeCompletado = computed(() => {
  if (!totalTratamientos.value) return 0

  return Math.round(
    (tratamientosCompletados.value / totalTratamientos.value) * 100
  )
})

// --------------------------------------------------
// UTILIDADES
// --------------------------------------------------

function claseNivel(nivel) {
  return String(nivel || '')
    .toLocaleLowerCase('es')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
}

function claseEstado(estado) {
  return String(estado || '')
    .toLocaleLowerCase('es')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/\s+/g, '-')
}

function iniciales(nombre) {
  if (!nombre) return '?'

  return nombre
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map(palabra => palabra.charAt(0).toUpperCase())
    .join('')
}

function formatearFecha(fecha) {
  if (!fecha) return 'Sin definir'

  const partes = fecha.split('-')

  if (partes.length !== 3) return fecha

  return `${partes[2]}/${partes[1]}/${partes[0]}`
}

function estaVencido(tratamiento) {
  if (!tratamiento.fecha || tratamiento.estado === 'Completado') {
    return false
  }

  const hoy = new Date()
  hoy.setHours(0, 0, 0, 0)

  const limite = new Date(`${tratamiento.fecha}T00:00:00`)

  return limite < hoy
}

function textoFecha(tratamiento) {
  if (!tratamiento.fecha) return 'Sin fecha límite'

  if (estaVencido(tratamiento)) return 'Fecha vencida'

  return 'Fecha objetivo'
}

function conteoPendiente(riesgo) {
  return riesgo.tratamientos.filter(
    item => item.estado === 'Pendiente'
  ).length
}

function progresoRiesgo(riesgo) {
  if (!riesgo.tratamientos.length) return 0

  const completados = riesgo.tratamientos.filter(
    item => item.estado === 'Completado'
  ).length

  return Math.round(
    (completados / riesgo.tratamientos.length) * 100
  )
}

// --------------------------------------------------
// SELECCIÓN
// --------------------------------------------------

function seleccionarRiesgo(riesgo) {
  riesgoSeleccionado.value = riesgo
  editando.value = null
  notice.value = ''
}

// --------------------------------------------------
// EDICIÓN
// --------------------------------------------------

function clonarDatos(datos) {
  return JSON.parse(JSON.stringify(datos))
}

function abrirEdicion(tratamiento) {
  editando.value = {
    ...clonarDatos(tratamiento),
    responsable: tratamiento.responsable || '',
    cargo: tratamiento.cargo || '',
    fecha: tratamiento.fecha || '',
    observaciones: tratamiento.observaciones || ''
  }

  notice.value = ''
}

function cancelarEdicion() {
  editando.value = null
}

// --------------------------------------------------
// GUARDAR ASIGNACIÓN
// --------------------------------------------------

function guardarAsignacion(tratamiento) {
  if (!editando.value) return

  const formulario = editando.value

  if (!formulario.titulo?.trim()) {
    notice.value = 'Debes ingresar el nombre de la acción.'
    return
  }

  if (!formulario.descripcion?.trim()) {
    notice.value = 'Debes ingresar la descripción del tratamiento.'
    return
  }

  if (!formulario.responsable.trim()) {
    notice.value = 'Debes indicar el nombre del responsable.'
    return
  }

  if (!formulario.cargo.trim()) {
    notice.value = 'Debes indicar el cargo o área del responsable.'
    return
  }

  if (!formulario.fecha) {
    notice.value = 'Debes establecer una fecha límite.'
    return
  }

  const fechaLimite = new Date(`${formulario.fecha}T00:00:00`)

  if (Number.isNaN(fechaLimite.getTime())) {
    notice.value = 'La fecha límite no es válida.'
    return
  }

  const actualizado = {
    ...tratamiento,
    titulo: formulario.titulo.trim(),
    descripcion: formulario.descripcion.trim(),
    prioridad: formulario.prioridad,
    responsable: formulario.responsable.trim(),
    cargo: formulario.cargo.trim(),
    fecha: formulario.fecha,
    observaciones: formulario.observaciones.trim(),

    estado: tratamiento.estado === 'Pendiente'
      ? 'Asignado'
      : tratamiento.estado,

    fechaAsignacion:
      tratamiento.fechaAsignacion || new Date().toISOString()
  }

  actualizarTratamiento(actualizado)
  editando.value = null
  persistir()

  notice.value = 'Tratamiento asignado y guardado correctamente.'
}

// --------------------------------------------------
// CAMBIAR ESTADO
// --------------------------------------------------

function cambiarEstado(tratamiento, nuevoEstado) {
  if (!['Asignado', 'En ejecución', 'Completado'].includes(nuevoEstado)) {
    return
  }

  const actualizado = {
    ...tratamiento,
    estado: nuevoEstado,
    fechaActualizacion: new Date().toISOString(),

    fechaCompletado: nuevoEstado === 'Completado'
      ? new Date().toISOString()
      : null
  }

  actualizarTratamiento(actualizado)
  persistir()

  notice.value = nuevoEstado === 'Completado'
    ? 'Tratamiento marcado como completado.'
    : `Estado actualizado: ${nuevoEstado}.`
}

// --------------------------------------------------
// ACTUALIZAR TRATAMIENTO
// --------------------------------------------------

function actualizarTratamiento(actualizado) {
  riesgos.value = riesgos.value.map(riesgo => ({
    ...riesgo,

    tratamientos: riesgo.tratamientos.map(item =>
      item.id === actualizado.id
        ? actualizado
        : item
    )
  }))

  if (riesgoSeleccionado.value) {
    riesgoSeleccionado.value =
      riesgos.value.find(
        riesgo => riesgo.id === riesgoSeleccionado.value.id
      ) || null
  }
}

// --------------------------------------------------
// GUARDAR ÚNICAMENTE ASIGNACIONES
// --------------------------------------------------

function persistir() {
  try {
    const asignaciones = {}

    riesgos.value.forEach(riesgo => {
      riesgo.tratamientos.forEach(tratamiento => {
        if (tratamiento.estado !== 'Pendiente') {
          asignaciones[tratamiento.id] = {
            responsable: tratamiento.responsable,
            cargo: tratamiento.cargo,
            fecha: tratamiento.fecha,
            observaciones: tratamiento.observaciones,
            estado: tratamiento.estado,
            fechaAsignacion: tratamiento.fechaAsignacion || null,
            fechaActualizacion: tratamiento.fechaActualizacion || null,
            fechaCompletado: tratamiento.fechaCompletado || null
          }
        }
      })
    })

    localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify(asignaciones)
    )

  } catch (error) {
    console.error('Error guardando asignaciones:', error)
    notice.value = 'No se pudieron guardar los cambios en el navegador.'
  }
}

// --------------------------------------------------
// INICIALIZACIÓN
// --------------------------------------------------

onMounted(() => {
  cargarDatos()
})
</script>

<style scoped>
.recommendations-page {
  min-height: 100vh;
  padding: 34px 38px 35px;
  background: #f4f7f5;
  color: #24352d;
  font-family: 'Segoe UI', Arial, sans-serif;
}

.recommendations-page * {
  box-sizing: border-box;
}

button,
input,
textarea,
select {
  font-family: inherit;
}

.page-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
  margin-bottom: 25px;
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
  font-size: 28px;
  letter-spacing: -.6px;
}

.page-heading p {
  max-width: 650px;
  margin: 0;
  color: #7c8982;
  font-size: 12px;
  line-height: 1.6;
}

.refresh-button {
  min-height: 40px;
  padding: 10px 15px;
  border: 1px solid #dce5df;
  border-radius: 8px;
  background: #fff;
  color: #53665a;
  font-size: 11px;
  font-weight: 700;
  cursor: pointer;
  transition: .2s;
}

.refresh-button:hover {
  border-color: #16875e;
  color: #16875e;
}

.refresh-button:disabled {
  opacity: .6;
  cursor: not-allowed;
}

.notice {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 17px;
  padding: 11px 14px;
  border: 1px solid #bfe0cd;
  border-radius: 9px;
  background: #eff9f2;
  color: #28754d;
  font-size: 11px;
}

.notice > span {
  font-weight: 900;
}

.notice button {
  margin-left: auto;
  border: 0;
  background: transparent;
  color: inherit;
  font-size: 13px;
  cursor: pointer;
}

.error-notice {
  border-color: #f0caca;
  background: #fff2f1;
  color: #b64343;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 11px;
  margin-bottom: 17px;
}

.summary-card {
  display: flex;
  min-height: 86px;
  align-items: center;
  gap: 11px;
  padding: 13px;
  border: 1px solid #e6ece8;
  border-radius: 11px;
  background: #fff;
}

.summary-icon {
  display: grid;
  width: 37px;
  height: 37px;
  flex: 0 0 37px;
  place-items: center;
  border-radius: 10px;
  font-size: 16px;
}

.summary-icon.red {
  background: #fff0ef;
  color: #c94d4d;
}

.summary-icon.violet {
  background: #f1efff;
  color: #7766c8;
}

.summary-icon.amber {
  background: #fff4e6;
  color: #c77b22;
}

.summary-icon.blue {
  background: #edf4ff;
  color: #527fbe;
}

.summary-icon.green {
  background: #eaf6ef;
  color: #287c58;
}

.summary-card span {
  display: block;
  color: #78877e;
  font-size: 9px;
  line-height: 1.4;
}

.summary-card strong {
  display: block;
  margin-top: 5px;
  color: #24382d;
  font-size: 23px;
  line-height: 1;
}

.progress-panel {
  margin-bottom: 20px;
  padding: 17px 19px;
  border: 1px solid #e6ece8;
  border-radius: 11px;
  background: #fff;
}

.progress-info {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 15px;
  margin-bottom: 13px;
}

.progress-info h3 {
  margin: 0 0 4px;
  color: #34483b;
  font-size: 12px;
}

.progress-info p {
  margin: 0;
  color: #89958e;
  font-size: 10px;
}

.progress-info > strong {
  color: #16875e;
  font-size: 22px;
}

.progress-track {
  height: 8px;
  overflow: hidden;
  border-radius: 10px;
  background: #eaf0ec;
}

.progress-fill {
  height: 100%;
  border-radius: 10px;
  background: linear-gradient(90deg, #16875e, #42b77e);
  transition: width .3s ease;
}

.progress-footer {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  margin-top: 9px;
  color: #8a9690;
  font-size: 9px;
}

.recommendations-layout {
  display: grid;
  grid-template-columns: 295px minmax(0, 1fr);
  min-height: 610px;
  overflow: hidden;
  border: 1px solid #e3eae5;
  border-radius: 13px;
  background: #fff;
  box-shadow: 0 4px 18px rgba(33, 58, 44, .035);
}

.risk-panel {
  border-right: 1px solid #e8eee9;
  background: #fbfcfb;
}

.panel-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 19px 17px 13px;
}

.panel-heading h2 {
  margin: 0 0 4px;
  color: #31443a;
  font-size: 14px;
}

.panel-heading p {
  margin: 0;
  color: #8a9690;
  font-size: 10px;
}

.panel-icon {
  color: #16875e;
  font-size: 21px;
}

.search-box {
  display: flex;
  height: 37px;
  align-items: center;
  gap: 8px;
  margin: 0 15px 12px;
  padding: 0 10px;
  border: 1px solid #dfe8e2;
  border-radius: 8px;
  background: #fff;
  color: #16875e;
}

.search-box input {
  width: 100%;
  border: 0;
  outline: 0;
  color: #34463b;
  font-size: 10px;
}

.risk-tabs {
  display: flex;
  gap: 5px;
  padding: 0 13px 11px;
  border-bottom: 1px solid #e8eee9;
}

.risk-tabs button {
  min-height: 29px;
  padding: 5px 8px;
  border: 0;
  border-radius: 7px;
  background: transparent;
  color: #78867e;
  font-size: 9px;
  font-weight: 700;
  cursor: pointer;
}

.risk-tabs button.active {
  background: #eaf5ef;
  color: #16875e;
}

.risk-list {
  padding: 8px;
}

.risk-item {
  display: block;
  width: 100%;
  margin-bottom: 5px;
  padding: 12px 10px;
  border: 1px solid transparent;
  border-radius: 9px;
  background: transparent;
  text-align: left;
  cursor: pointer;
  transition: .2s;
}

.risk-item:hover {
  background: #f3f7f4;
}

.risk-item.selected {
  border-color: #b9dacf;
  background: #edf7f2;
}

.risk-item-top {
  display: grid;
  grid-template-columns: 8px minmax(0, 1fr) auto;
  align-items: start;
  gap: 8px;
}

.risk-item-top strong {
  color: #31443a;
  font-size: 10px;
  line-height: 1.4;
}

.level-dot {
  width: 7px;
  height: 7px;
  margin-top: 4px;
  border-radius: 50%;
  background: #319a6e;
}

.level-dot.level-critico {
  background: #c94d4d;
}

.level-dot.level-alto {
  background: #df8536;
}

.level-dot.level-medio {
  background: #d0a52e;
}

.level-dot.level-bajo {
  background: #319a6e;
}

.pending-count {
  min-width: 19px;
  height: 19px;
  border-radius: 10px;
  background: #fff;
  color: #718078;
  text-align: center;
  font-size: 9px;
  line-height: 19px;
}

.risk-meta {
  display: flex;
  justify-content: space-between;
  gap: 8px;
  margin: 7px 0 8px 15px;
  color: #89958e;
  font-size: 8px;
}

.mini-progress {
  height: 4px;
  margin-left: 15px;
  overflow: hidden;
  border-radius: 5px;
  background: #e7eee9;
}

.mini-progress-fill {
  height: 100%;
  border-radius: 5px;
  background: #2c9a6a;
}

.empty-list {
  padding: 40px 15px;
  color: #89958e;
  text-align: center;
  font-size: 11px;
}

.treatment-panel {
  min-width: 0;
  padding: 24px;
}

.risk-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 18px;
  padding-bottom: 18px;
  border-bottom: 1px solid #edf2ef;
}

.risk-code {
  color: #16875e;
  font-size: 9px;
  font-weight: 800;
  letter-spacing: .8px;
}

.risk-header h2 {
  margin: 7px 0 6px;
  color: #263b30;
  font-size: 19px;
  line-height: 1.35;
}

.risk-header p {
  max-width: 650px;
  margin: 0;
  color: #7c8982;
  font-size: 10px;
  line-height: 1.6;
}

.asset-info {
  display: flex;
  flex-wrap: wrap;
  gap: 13px;
  margin-top: 11px;
  color: #718078;
  font-size: 9px;
}

.level-badge {
  padding: 6px 9px;
  border-radius: 20px;
  background: #eaf6ef;
  color: #287c58;
  font-size: 9px;
  font-weight: 800;
  white-space: nowrap;
}

.level-badge.level-critico {
  background: #fff0ef;
  color: #b64343;
}

.level-badge.level-alto {
  background: #fff4e9;
  color: #ba6a20;
}

.level-badge.level-medio {
  background: #fff9e8;
  color: #967418;
}

.level-badge.level-bajo {
  background: #eaf6ef;
  color: #287c58;
}

.risk-facts {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  margin: 15px 0 22px;
  border: 1px solid #edf1ee;
  border-radius: 9px;
  background: #fafbfa;
}

.risk-facts div {
  padding: 11px 13px;
  border-right: 1px solid #edf1ee;
}

.risk-facts div:last-child {
  border-right: 0;
}

.risk-facts span {
  display: block;
  color: #919c96;
  font-size: 8px;
  text-transform: uppercase;
}

.risk-facts strong {
  display: block;
  margin-top: 5px;
  color: #506157;
  font-size: 10px;
}

.treatment-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 15px;
  margin-bottom: 13px;
}

.treatment-heading h3 {
  margin: 0 0 4px;
  color: #34483b;
  font-size: 13px;
}

.treatment-heading p {
  margin: 0;
  color: #89958e;
  font-size: 10px;
  line-height: 1.5;
}

.ai-label {
  padding: 6px 9px;
  border-radius: 20px;
  background: #f1efff;
  color: #7060b4;
  font-size: 9px;
  font-weight: 800;
  white-space: nowrap;
}

.treatment-card {
  margin-bottom: 12px;
  padding: 15px 16px;
  border: 1px solid #e5ebe7;
  border-radius: 10px;
  background: #fff;
  transition: .2s;
}

.treatment-card:hover {
  border-color: #cbded2;
}

.treatment-card.assigned {
  background: #fcfefc;
}

.treatment-card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.treatment-tags {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 9px;
}

.priority-badge {
  padding: 4px 7px;
  border-radius: 12px;
  background: #fff4e6;
  color: #b86e25;
  font-size: 8px;
  font-weight: 800;
  text-transform: uppercase;
}

.priority-badge.priority-baja {
  background: #edf5f0;
  color: #5f826e;
}

.priority-badge.priority-alta {
  background: #fff0ef;
  color: #b64343;
}

.confidence {
  color: #9188a8;
  font-size: 9px;
}

.status-badge {
  padding: 5px 8px;
  border-radius: 12px;
  background: #fff4e6;
  color: #b7792c;
  font-size: 8px;
  font-weight: 800;
  white-space: nowrap;
}

.status-asignado {
  background: #edf4ff;
  color: #527fbe;
}

.status-en-ejecucion {
  background: #f1efff;
  color: #7060b4;
}

.status-completado {
  background: #eaf6ef;
  color: #287c58;
}

.treatment-title {
  margin: 11px 0 6px;
  color: #30443a;
  font-size: 13px;
}

.treatment-description {
  margin: 0;
  color: #738179;
  font-size: 10px;
  line-height: 1.6;
}

.treatment-metrics {
  display: flex;
  flex-wrap: wrap;
  gap: 22px;
  margin-top: 13px;
  padding-bottom: 12px;
  border-bottom: 1px solid #eef2ef;
}

.treatment-metrics div span,
.assignment-person span,
.deadline-info span {
  display: block;
  margin-bottom: 4px;
  color: #89958e;
  font-size: 8px;
}

.treatment-metrics div strong {
  color: #59685f;
  font-size: 9px;
}

.assignment-info {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 15px;
  margin-top: 12px;
  padding: 11px;
  border: 1px solid #edf1ee;
  border-radius: 9px;
  background: #fafcfb;
}

.assignment-person {
  display: flex;
  align-items: center;
  gap: 10px;
}

.avatar {
  display: grid;
  width: 36px;
  height: 36px;
  flex: 0 0 36px;
  place-items: center;
  border-radius: 50%;
  background: #e7f4ec;
  color: #16875e;
  font-size: 11px;
  font-weight: 800;
}

.assignment-person strong,
.deadline-info strong {
  display: block;
  color: #3c5145;
  font-size: 10px;
}

.assignment-person small,
.deadline-info small {
  display: block;
  margin-top: 3px;
  color: #89958e;
  font-size: 9px;
}

.deadline-info {
  text-align: right;
}

.deadline-info small.overdue {
  color: #c94d4d;
  font-weight: 800;
}

.observations {
  margin-top: 11px;
  padding: 10px;
  border-left: 3px solid #c8dfd0;
  border-radius: 4px;
  background: #f7faf8;
}

.observations strong {
  color: #506157;
  font-size: 9px;
}

.observations p {
  margin: 4px 0 0;
  color: #738179;
  font-size: 9px;
  line-height: 1.5;
}

.treatment-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 13px;
}

.treatment-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
}

.modify-button,
.accept-button,
.secondary-button,
.primary-button,
.complete-button,
.reopen-button {
  min-height: 34px;
  padding: 8px 11px;
  border-radius: 7px;
  font-size: 9px;
  font-weight: 800;
  cursor: pointer;
  transition: .2s;
}

.modify-button,
.secondary-button {
  border: 1px solid #dde6e0;
  background: #fff;
  color: #5c6b62;
}

.modify-button:hover,
.secondary-button:hover {
  border-color: #16875e;
  color: #16875e;
}

.accept-button,
.primary-button {
  border: 1px solid #16875e;
  background: #16875e;
  color: #fff;
}

.accept-button:hover,
.primary-button:hover {
  background: #116d4b;
}

.complete-button {
  border: 1px solid #258354;
  background: #eaf6ef;
  color: #287c58;
}

.complete-button:hover {
  background: #d9efdf;
}

.reopen-button {
  border: 1px solid #d7dfda;
  background: #f7f9f7;
  color: #66756b;
}

.assignment-form {
  margin-top: 12px;
  padding: 16px;
  border: 1px solid #cfe2d5;
  border-radius: 10px;
  background: #f9fcfa;
}

.form-heading {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 17px;
}

.form-icon {
  display: grid;
  width: 36px;
  height: 36px;
  place-items: center;
  border-radius: 9px;
  background: #e5f4eb;
  color: #16875e;
  font-size: 17px;
}

.form-heading h4 {
  margin: 0 0 4px;
  color: #30443a;
  font-size: 12px;
}

.form-heading p {
  margin: 0;
  color: #89958e;
  font-size: 9px;
}

.editor-field {
  display: flex;
  flex-direction: column;
  gap: 6px;
  margin-bottom: 12px;
}

.editor-field > span {
  color: #506157;
  font-size: 9px;
  font-weight: 800;
}

.editor-field textarea,
.editor-field input,
.editor-field select {
  width: 100%;
  min-height: 36px;
  padding: 9px 10px;
  border: 1px solid #dfe8e2;
  border-radius: 7px;
  outline: 0;
  background: #fff;
  color: #34463b;
  font-size: 10px;
}

.editor-field textarea {
  resize: vertical;
  line-height: 1.5;
}

.editor-field textarea:focus,
.editor-field input:focus,
.editor-field select:focus {
  border-color: #16875e;
  box-shadow: 0 0 0 3px rgba(22, 135, 94, .08);
}

.editor-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 11px;
}

.editor-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 5px;
}

.empty-selection {
  display: grid;
  min-height: 450px;
  place-content: center;
  text-align: center;
  color: #89958e;
}

.empty-selection > span {
  display: grid;
  width: 50px;
  height: 50px;
  margin: 0 auto 12px;
  place-items: center;
  border-radius: 14px;
  background: #eaf5ef;
  color: #16875e;
  font-size: 23px;
}

.empty-selection h3 {
  margin: 0 0 5px;
  color: #34483b;
  font-size: 14px;
}

.empty-selection p {
  margin: 0 0 15px;
  font-size: 10px;
}

.empty-selection button {
  justify-self: center;
}

.page-footer {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  margin-top: 17px;
  color: #929d96;
  font-size: 9px;
}

.page-footer span:first-child {
  color: #16875e;
  font-weight: 800;
  letter-spacing: .6px;
}

/* RESPONSIVE */

@media (max-width: 1200px) {
  .summary-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }

  .recommendations-layout {
    grid-template-columns: 260px minmax(0, 1fr);
  }
}

@media (max-width: 900px) {
  .recommendations-page {
    padding: 25px 22px;
  }

  .summary-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .recommendations-layout {
    grid-template-columns: 1fr;
  }

  .risk-panel {
    border-right: 0;
    border-bottom: 1px solid #e8eee9;
  }

  .risk-list {
    display: flex;
    overflow-x: auto;
  }

  .risk-item {
    min-width: 225px;
  }
}

@media (max-width: 600px) {
  .recommendations-page {
    padding: 20px 13px;
  }

  .page-heading {
    align-items: flex-start;
    flex-direction: column;
  }

  .refresh-button {
    width: 100%;
  }

  .summary-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 8px;
  }

  .summary-card {
    min-height: 75px;
    padding: 10px;
  }

  .summary-icon {
    width: 32px;
    height: 32px;
    flex-basis: 32px;
  }

  .treatment-panel {
    padding: 16px 12px;
  }

  .risk-header {
    flex-direction: column;
  }

  .risk-facts {
    grid-template-columns: 1fr;
  }

  .risk-facts div {
    border-right: 0;
    border-bottom: 1px solid #edf1ee;
  }

  .risk-facts div:last-child {
    border-bottom: 0;
  }

  .treatment-heading {
    align-items: flex-start;
    flex-direction: column;
  }

  .treatment-card-header {
    align-items: flex-start;
    flex-direction: column;
  }

  .assignment-info {
    align-items: flex-start;
    flex-direction: column;
  }

  .deadline-info {
    text-align: left;
  }

  .editor-grid {
    grid-template-columns: 1fr;
    gap: 0;
  }

  .editor-actions {
    flex-direction: column;
  }

  .editor-actions button {
    width: 100%;
  }

  .treatment-actions {
    width: 100%;
  }

  .treatment-actions button {
    flex: 1;
  }

  .page-footer {
    flex-direction: column;
  }
}
</style>
