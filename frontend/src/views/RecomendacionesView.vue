<template>
  <div class="recommendations-page">
    <header class="page-heading">
      <div>
        <span class="eyebrow">ASISTENCIA INTELIGENTE</span>
        <h1>Recomendaciones IA</h1>
        <p>Revisa cada tratamiento sugerido y decide cómo se resolverá el riesgo.</p>
      </div>
      <button class="refresh-button" type="button" @click="recargarRecomendaciones">
        ↻ Generar nuevamente
      </button>
    </header>

    <p v-if="notice" class="notice" role="status">{{ notice }}</p>

    <section class="summary-grid" aria-label="Resumen de recomendaciones">
      <article class="summary-card">
        <span class="summary-icon">⚠</span>
        <div><span>Riesgos analizados</span><strong>{{ riesgos.length }}</strong></div>
      </article>
      <article class="summary-card">
        <span class="summary-icon violet">✦</span>
        <div><span>Tratamientos sugeridos</span><strong>{{ totalTratamientos }}</strong></div>
      </article>
      <article class="summary-card">
        <span class="summary-icon amber">◷</span>
        <div><span>Por revisar</span><strong>{{ tratamientosPendientes }}</strong></div>
      </article>
      <article class="summary-card">
        <span class="summary-icon green">✓</span>
        <div><span>Asignados</span><strong>{{ tratamientosAsignados }}</strong></div>
      </article>
    </section>

    <section class="recommendations-layout">
      <aside class="risk-panel">
        <div class="panel-heading">
          <div>
            <h2>Riesgos detectados</h2>
            <p>{{ riesgosFiltrados.length }} riesgos</p>
          </div>
        </div>
        <label class="search-box">
          <span>⌕</span>
          <input v-model="busqueda" type="search" placeholder="Buscar riesgo..." />
        </label>
        <div class="risk-tabs" role="tablist" aria-label="Filtrar riesgos">
          <button
            v-for="filtro in filtros"
            :key="filtro.valor"
            type="button"
            :class="{ active: filtroActual === filtro.valor }"
            @click="filtroActual = filtro.valor"
          >{{ filtro.nombre }}</button>
        </div>

        <div class="risk-list">
          <button
            v-for="riesgo in riesgosFiltrados"
            :key="riesgo.id"
            type="button"
            class="risk-item"
            :class="{ selected: riesgoSeleccionado?.id === riesgo.id }"
            @click="seleccionarRiesgo(riesgo)"
          >
            <span class="risk-item-top">
              <span class="level-dot" :class="`level-${claseNivel(riesgo.nivel)}`"></span>
              <strong>{{ riesgo.nombre }}</strong>
              <span class="pending-count">{{ conteoPendiente(riesgo) }}</span>
            </span>
            <span class="risk-meta">{{ riesgo.nivel }} · {{ riesgo.area }}</span>
          </button>
        </div>
      </aside>

      <main class="treatment-panel">
        <template v-if="riesgoSeleccionado">
          <header class="risk-header">
            <div>
              <span class="risk-code">{{ riesgoSeleccionado.codigo }}</span>
              <h2>{{ riesgoSeleccionado.nombre }}</h2>
              <p>{{ riesgoSeleccionado.descripcion }}</p>
            </div>
            <span class="level-badge" :class="`level-${claseNivel(riesgoSeleccionado.nivel)}`">
              {{ riesgoSeleccionado.nivel }}
            </span>
          </header>

          <div class="risk-facts">
            <div><span>Impacto</span><strong>{{ riesgoSeleccionado.impacto }}</strong></div>
            <div><span>Probabilidad</span><strong>{{ riesgoSeleccionado.probabilidad }}</strong></div>
            <div><span>Área responsable</span><strong>{{ riesgoSeleccionado.area }}</strong></div>
          </div>

          <div class="treatment-heading">
            <div>
              <h3>Tratamientos recomendados por IA</h3>
              <p>Selecciona, modifica y asigna una o varias acciones.</p>
            </div>
            <span class="ai-label">✦ Análisis de IA</span>
          </div>

          <article
            v-for="tratamiento in riesgoSeleccionado.tratamientos"
            :key="tratamiento.id"
            class="treatment-card"
            :class="{ assigned: tratamiento.estado === 'Asignado' }"
          >
            <header class="treatment-card-header">
              <span class="priority-badge" :class="`priority-${tratamiento.prioridad.toLowerCase()}`">
                {{ tratamiento.prioridad }}
              </span>
              <span class="confidence">Confianza {{ tratamiento.confianza }}%</span>
            </header>

            <template v-if="editando?.id === tratamiento.id">
              <label class="editor-field">
                <span>Acción propuesta</span>
                <textarea v-model="editando.titulo" rows="2"></textarea>
              </label>
              <label class="editor-field">
                <span>Detalle del tratamiento</span>
                <textarea v-model="editando.descripcion" rows="3"></textarea>
              </label>
              <div class="editor-grid">
                <label class="editor-field">
                  <span>Responsable</span>
                  <input v-model="editando.responsable" type="text" placeholder="Nombre o cargo" />
                </label>
                <label class="editor-field">
                  <span>Fecha objetivo</span>
                  <input v-model="editando.fecha" type="date" />
                </label>
              </div>
              <footer class="editor-actions">
                <button class="secondary-button" type="button" @click="cancelarEdicion">Cancelar</button>
                <button class="primary-button" type="button" @click="asignarTratamiento(tratamiento, true)">
                  Asignar tratamiento modificado
                </button>
              </footer>
            </template>

            <template v-else>
              <h4>{{ tratamiento.titulo }}</h4>
              <p>{{ tratamiento.descripcion }}</p>
              <div class="treatment-footer">
                <div class="treatment-metrics">
                  <span>Esfuerzo <strong>{{ tratamiento.esfuerzo }}</strong></span>
                  <span>Plazo sugerido <strong>{{ tratamiento.plazo }}</strong></span>
                  <span v-if="tratamiento.responsable">Asignado a <strong>{{ tratamiento.responsable }}</strong></span>
                </div>
                <div v-if="tratamiento.estado !== 'Asignado'" class="treatment-actions">
                  <button class="modify-button" type="button" @click="abrirEdicion(tratamiento)">Modificar</button>
                  <button class="accept-button" type="button" @click="abrirEdicion(tratamiento, true)">Aceptar y asignar</button>
                </div>
                <span v-else class="assigned-badge">✓ Asignado</span>
              </div>
            </template>
          </article>
        </template>

        <div v-else class="empty-selection">
          <span>✦</span>
          <h3>Selecciona un riesgo</h3>
          <p>Consulta las recomendaciones propuestas por la IA.</p>
        </div>
      </main>
    </section>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'

const STORAGE_KEY = 'grcia-recomendaciones'
const filtros = [
  { nombre: 'Todos', valor: 'todos' },
  { nombre: 'Críticos', valor: 'critico' },
  { nombre: 'Pendientes', valor: 'pendientes' }
]

const busqueda = ref('')
const filtroActual = ref('todos')
const riesgos = ref([])
const riesgoSeleccionado = ref(null)
const editando = ref(null)
const notice = ref('')

const riesgosIniciales = [
  {
    id: 'R-001',
    codigo: 'RSG-2026-001',
    nombre: 'Acceso no autorizado a datos personales',
    descripcion: 'Una cuenta comprometida podría permitir consultar información sensible de clientes.',
    nivel: 'Crítico',
    impacto: 'Alto',
    probabilidad: 'Probable',
    area: 'Tecnología',
    tratamientos: [
      { id: 'T-001', titulo: 'Implementar autenticación multifactor', descripcion: 'Exigir MFA para cuentas administrativas y usuarios con acceso a datos personales.', prioridad: 'Alta', confianza: 96, esfuerzo: 'Medio', plazo: '15 días', responsable: '', fecha: '', estado: 'Pendiente' },
      { id: 'T-002', titulo: 'Revisar permisos y privilegios', descripcion: 'Realizar una revisión de privilegios y retirar accesos innecesarios o heredados.', prioridad: 'Alta', confianza: 92, esfuerzo: 'Bajo', plazo: '7 días', responsable: '', fecha: '', estado: 'Pendiente' },
      { id: 'T-003', titulo: 'Configurar alertas de acceso', descripcion: 'Activar alertas ante intentos fallidos, horarios fuera de norma y ubicaciones anómalas.', prioridad: 'Media', confianza: 88, esfuerzo: 'Medio', plazo: '10 días', responsable: '', fecha: '', estado: 'Pendiente' }
    ]
  },
  {
    id: 'R-002',
    codigo: 'RSG-2026-002',
    nombre: 'Indisponibilidad de servicios críticos',
    descripcion: 'Una falla sin redundancia puede interrumpir la operación financiera de la organización.',
    nivel: 'Alto',
    impacto: 'Alto',
    probabilidad: 'Posible',
    area: 'Operaciones',
    tratamientos: [
      { id: 'T-004', titulo: 'Ejecutar prueba de recuperación', descripcion: 'Validar los procedimientos de respaldo y recuperación ante desastres.', prioridad: 'Alta', confianza: 94, esfuerzo: 'Alto', plazo: '30 días', responsable: '', fecha: '', estado: 'Pendiente' },
      { id: 'T-005', titulo: 'Definir monitoreo de disponibilidad', descripcion: 'Instalar indicadores y alertas tempranas para los componentes críticos.', prioridad: 'Media', confianza: 90, esfuerzo: 'Medio', plazo: '15 días', responsable: '', fecha: '', estado: 'Pendiente' }
    ]
  },
  {
    id: 'R-003',
    codigo: 'RSG-2026-003',
    nombre: 'Uso indebido de equipos corporativos',
    descripcion: 'La falta de controles puede derivar en fugas de información o malware corporativo.',
    nivel: 'Medio',
    impacto: 'Medio',
    probabilidad: 'Posible',
    area: 'Administración',
    tratamientos: [
      { id: 'T-006', titulo: 'Reforzar la política de uso aceptable', descripcion: 'Actualizar la política, comunicarla y solicitar aceptación explícita a los colaboradores.', prioridad: 'Media', confianza: 87, esfuerzo: 'Bajo', plazo: '20 días', responsable: '', fecha: '', estado: 'Pendiente' },
      { id: 'T-007', titulo: 'Restringir dispositivos externos', descripcion: 'Bloquear almacenamiento extraíble no autorizado y controlar software instalado.', prioridad: 'Alta', confianza: 91, esfuerzo: 'Medio', plazo: '12 días', responsable: '', fecha: '', estado: 'Pendiente' }
    ]
  },
  {
    id: 'R-004',
    codigo: 'RSG-2026-004',
    nombre: 'Documentación obsoleta de activos',
    descripcion: 'El inventario desactualizado dificulta aplicar controles y asignar responsables.',
    nivel: 'Bajo',
    impacto: 'Medio',
    probabilidad: 'Poco probable',
    area: 'Gestión documental',
    tratamientos: [
      { id: 'T-008', titulo: 'Establecer revisión trimestral', descripcion: 'Crear una revisión periódica del inventario con responsables y evidencias.', prioridad: 'Baja', confianza: 84, esfuerzo: 'Bajo', plazo: '45 días', responsable: '', fecha: '', estado: 'Pendiente' }
    ]
  }
]

const riesgosFiltrados = computed(() => {
  const consulta = busqueda.value.toLocaleLowerCase('es').trim()
  return riesgos.value.filter(riesgo => {
    const coincideTexto = !consulta || `${riesgo.nombre} ${riesgo.codigo} ${riesgo.area}`.toLocaleLowerCase('es').includes(consulta)
    const coincideFiltro =
      filtroActual.value === 'todos' ||
      (filtroActual.value === 'critico' && riesgo.nivel === 'Crítico') ||
      (filtroActual.value === 'pendientes' && riesgo.tratamientos.some(item => item.estado !== 'Asignado'))
    return coincideTexto && coincideFiltro
  })
})

const totalTratamientos = computed(() => riesgos.value.reduce((total, riesgo) => total + riesgo.tratamientos.length, 0))
const tratamientosPendientes = computed(() => riesgos.value.reduce((total, riesgo) => total + riesgo.tratamientos.filter(item => item.estado !== 'Asignado').length, 0))
const tratamientosAsignados = computed(() => totalTratamientos.value - tratamientosPendientes.value)

function claseNivel(nivel) {
  return nivel.toLocaleLowerCase('es').normalize('NFD').replace(/[\u0300-\u036f]/g, '')
}

function seleccionarRiesgo(riesgo) {
  riesgoSeleccionado.value = riesgo
  editando.value = null
  notice.value = ''
}

function conteoPendiente(riesgo) {
  return riesgo.tratamientos.filter(item => item.estado !== 'Asignado').length
}

function abrirEdicion(tratamiento, aceptar = false) {
  editando.value = {
    ...tratamiento,
    responsable: tratamiento.responsable || '',
    fecha: tratamiento.fecha || '',
    aceptar
  }
}

function cancelarEdicion() {
  editando.value = null
}

function asignarTratamiento(tratamiento, modificado) {
  if (!editando.value.titulo.trim() || !editando.value.descripcion.trim()) {
    notice.value = 'Describe la acción antes de asignarla.'
    return
  }
  if (!editando.value.responsable.trim()) {
    notice.value = 'Indica el responsable que asumirá el tratamiento.'
    return
  }
  if (!editando.value.fecha) {
    notice.value = 'Define una fecha objetivo para la resolución.'
    return
  }

  const actualizado = {
    ...tratamiento,
    titulo: editando.value.titulo.trim(),
    descripcion: editando.value.descripcion.trim(),
    responsable: editando.value.responsable.trim(),
    fecha: editando.value.fecha,
    estado: 'Asignado',
    modificado
  }

  riesgoSeleccionado.value.tratamientos = riesgoSeleccionado.value.tratamientos.map(item =>
    item.id === tratamiento.id ? actualizado : item
  )
  editando.value = null
  persistir()
  notice.value = modificado
    ? 'Tratamiento modificado y asignado correctamente.'
    : 'Tratamiento aceptado y asignado correctamente.'
}

function persistir() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(riesgos.value))
}

function recargarRecomendaciones() {
  riesgos.value = JSON.parse(JSON.stringify(riesgosIniciales))
  localStorage.removeItem(STORAGE_KEY)
  riesgoSeleccionado.value = riesgos.value[0]
  editando.value = null
  notice.value = 'Se generaron nuevamente las recomendaciones sugeridas.'
}

onMounted(() => {
  try {
    const guardados = localStorage.getItem(STORAGE_KEY)
    riesgos.value = guardados ? JSON.parse(guardados) : JSON.parse(JSON.stringify(riesgosIniciales))
  } catch {
    riesgos.value = JSON.parse(JSON.stringify(riesgosIniciales))
  }
  riesgoSeleccionado.value = riesgos.value[0] || null
})
</script>

<style scoped>
.recommendations-page {
  min-height: 100vh;
  padding: 34px 38px 42px;
  background: #f4f7f5;
  color: #24352d;
  font-family: 'Segoe UI', Arial, sans-serif;
}
.recommendations-page * { box-sizing: border-box; }
.page-heading { display:flex; align-items:center; justify-content:space-between; gap:18px; margin-bottom:27px; }
.eyebrow { color:#16875e; font-size:10px; font-weight:800; letter-spacing:1.35px; }
.page-heading h1 { margin:8px 0 6px; color:#20352b; font-size:29px; letter-spacing:-.6px; }
.page-heading p { margin:0; color:#7c8982; font-size:12px; }
.refresh-button { min-height:41px; padding:10px 15px; border:1px solid #dce5df; border-radius:8px; background:#fff; color:#4e6256; font:inherit; font-size:11px; font-weight:700; cursor:pointer; }
.notice { margin:-12px 0 16px; padding:10px 13px; border:1px solid #bfe0cd; border-radius:8px; background:#eff9f2; color:#28754d; font-size:11px; }
.summary-grid { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:12px; margin-bottom:21px; }
.summary-card { display:flex; min-height:88px; align-items:center; gap:12px; padding:14px 16px; border:1px solid #e6ece8; border-radius:12px; background:#fff; }
.summary-icon { display:grid; width:38px; height:38px; flex:0 0 38px; place-items:center; border-radius:10px; background:#fff0ef; color:#c94d4d; font-size:17px; }
.summary-icon.violet { background:#f1efff; color:#7766c8; }
.summary-icon.amber { background:#fff4e6; color:#c77b22; }
.summary-icon.green { background:#eaf6ef; color:#287c58; }
.summary-card span { display:block; color:#78877e; font-size:10px; }
.summary-card strong { display:block; margin-top:4px; color:#24382d; font-size:24px; line-height:1; }
.recommendations-layout { display:grid; grid-template-columns:290px minmax(0,1fr); min-height:590px; overflow:hidden; border:1px solid #e3eae5; border-radius:13px; background:#fff; box-shadow:0 4px 18px rgba(33,58,44,.035); }
.risk-panel { border-right:1px solid #e8eee9; background:#fbfcfb; }
.panel-heading { display:flex; align-items:center; justify-content:space-between; padding:20px 18px 12px; }
.panel-heading h2 { margin:0 0 4px; font-size:15px; }
.panel-heading p { margin:0; color:#8a9690; font-size:10px; }
.search-box { display:flex; height:38px; align-items:center; gap:8px; margin:0 16px 12px; padding:0 10px; border:1px solid #dfe8e2; border-radius:8px; background:#fff; color:#16875e; }
.search-box input { width:100%; border:0; outline:0; color:#34463b; font:inherit; font-size:11px; }
.risk-tabs { display:flex; gap:5px; padding:0 16px 11px; border-bottom:1px solid #e8eee9; }
.risk-tabs button { min-height:29px; padding:5px 8px; border:0; border-radius:7px; background:transparent; color:#78867e; font:inherit; font-size:9px; font-weight:700; cursor:pointer; }
.risk-tabs button.active { background:#eaf5ef; color:#16875e; }
.risk-list { padding:8px; }
.risk-item { width:100%; margin-bottom:5px; padding:12px 11px; border:1px solid transparent; border-radius:9px; background:transparent; text-align:left; cursor:pointer; }
.risk-item:hover { background:#f3f7f4; }
.risk-item.selected { border-color:#b9dacf; background:#edf7f2; }
.risk-item-top { display:grid; grid-template-columns:8px minmax(0,1fr) auto; align-items:start; gap:8px; }
.risk-item-top strong { color:#31443a; font-size:11px; line-height:1.35; }
.level-dot { width:7px; height:7px; margin-top:4px; border-radius:50%; background:#319a6e; }
.level-dot.level-critico { background:#c94d4d; }
.level-dot.level-alto { background:#df8536; }
.level-dot.level-medio { background:#d0a52e; }
.pending-count { min-width:20px; height:20px; border-radius:10px; background:#fff; color:#718078; text-align:center; font-size:9px; line-height:20px; }
.risk-meta { display:block; margin:7px 0 0 16px; color:#8a9690; font-size:9px; }
.treatment-panel { min-width:0; padding:24px; }
.risk-header { display:flex; align-items:flex-start; justify-content:space-between; gap:18px; padding-bottom:18px; border-bottom:1px solid #edf2ef; }
.risk-code { color:#16875e; font-size:9px; font-weight:800; letter-spacing:.8px; }
.risk-header h2 { margin:6px 0 5px; color:#263b30; font-size:20px; }
.risk-header p { max-width:650px; margin:0; color:#7c8982; font-size:11px; line-height:1.5; }
.level-badge { padding:6px 9px; border-radius:20px; background:#eaf6ef; color:#287c58; font-size:9px; font-weight:800; white-space:nowrap; }
.level-badge.level-critico { background:#fff0ef; color:#b64343; }
.level-badge.level-alto { background:#fff4e9; color:#ba6a20; }
.level-badge.level-medio { background:#fff9e8; color:#967418; }
.risk-facts { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); margin:15px 0 22px; border:1px solid #edf1ee; border-radius:9px; background:#fafbfa; }
.risk-facts div { padding:10px 13px; border-right:1px solid #edf1ee; }
.risk-facts div:last-child { border-right:0; }
.risk-facts span { display:block; color:#919c96; font-size:8px; text-transform:uppercase; }
.risk-facts strong { display:block; margin-top:4px; color:#506157; font-size:10px; }
.treatment-heading { display:flex; align-items:center; justify-content:space-between; gap:15px; margin-bottom:12px; }
.treatment-heading h3 { margin:0 0 4px; color:#34483b; font-size:14px; }
.treatment-heading p { margin:0; color:#89958e; font-size:10px; }
.ai-label { padding:6px 9px; border-radius:20px; background:#f1efff; color:#7060b4; font-size:9px; font-weight:800; }
.treatment-card { margin-bottom:10px; padding:15px 16px; border:1px solid #e5ebe7; border-radius:10px; background:#fff; }
.treatment-card.assigned { border-color:#bcdccb; background:#f8fcf9; }
.treatment-card-header { display:flex; justify-content:space-between; gap:10px; }
.priority-badge { padding:4px 7px; border-radius:12px; background:#fff4e6; color:#b86e25; font-size:8px; font-weight:800; text-transform:uppercase; }
.priority-badge.priority-baja { background:#edf5f0; color:#5f826e; }
.priority-badge.priority-alta { background:#fff0ef; color:#b64343; }
.confidence { color:#9188a8; font-size:9px; }
.treatment-card h4 { margin:10px 0 5px; color:#30443a; font-size:13px; }
.treatment-card p { margin:0; color:#738179; font-size:10px; line-height:1.55; }
.treatment-footer { display:flex; align-items:center; justify-content:space-between; gap:12px; margin-top:12px; padding-top:10px; border-top:1px solid #eef2ef; }
.treatment-metrics { display:flex; flex-wrap:wrap; gap:15px; color:#89958e; font-size:9px; }
.treatment-metrics strong { color:#59685f; }
.treatment-actions { display:flex; gap:7px; }
.modify-button, .accept-button, .secondary-button, .primary-button { min-height:34px; padding:7px 10px; border-radius:7px; font:inherit; font-size:9px; font-weight:800; cursor:pointer; }
.modify-button, .secondary-button { border:1px solid #dde6e0; background:#fff; color:#5c6b62; }
.accept-button, .primary-button { border:1px solid #16875e; background:#16875e; color:#fff; }
.assigned-badge { padding:6px 8px; border-radius:12px; background:#eaf6ef; color:#287c58; font-size:9px; font-weight:800; }
.editor-field { display:flex; flex-direction:column; gap:5px; }
.editor-field > span { color:#506157; font-size:9px; font-weight:800; }
.editor-field textarea, .editor-field input { width:100%; margin-top:7px; padding:9px 10px; border:1px solid #dfe8e2; border-radius:7px; outline:0; background:#fff; color:#34463b; font:inherit; font-size:10px; resize:vertical; }
.editor-field textarea:focus, .editor-field input:focus { border-color:#16875e; box-shadow:0 0 0 3px rgba(22,135,94,.08); }
.editor-grid { display:grid; grid-template-columns:minmax(0,1fr) 180px; gap:10px; margin-top:10px; }
.editor-actions { display:flex; justify-content:flex-end; gap:8px; margin-top:12px; }
.empty-selection { display:grid; min-height:480px; place-content:center; text-align:center; color:#89958e; }
.empty-selection span { display:grid; width:50px; height:50px; margin:0 auto 12px; place-items:center; border-radius:14px; background:#eaf5ef; color:#16875e; font-size:23px; }
.empty-selection h3 { margin:0 0 5px; color:#34483b; }
.empty-selection p { margin:0; font-size:11px; }

@media (max-width:1000px) {
  .summary-grid { grid-template-columns:repeat(2,minmax(0,1fr)); }
  .recommendations-layout { grid-template-columns:250px minmax(0,1fr); }
  .treatment-footer { align-items:flex-start; flex-direction:column; }
}
@media (max-width:760px) {
  .recommendations-page { padding:22px 18px 30px; }
  .page-heading { align-items:flex-start; }
  .recommendations-layout { grid-template-columns:1fr; }
  .risk-panel { border-right:0; border-bottom:1px solid #e8eee9; }
  .risk-list { display:flex; overflow-x:auto; }
  .risk-item { min-width:220px; }
  .risk-facts { grid-template-columns:1fr; }
  .risk-facts div { border-right:0; border-bottom:1px solid #edf1ee; }
  .risk-facts div:last-child { border-bottom:0; }
  .editor-grid { grid-template-columns:1fr; }
}
@media (max-width:480px) {
  .page-heading { flex-direction:column; }
  .refresh-button { width:100%; }
  .summary-grid { grid-template-columns:1fr 1fr; gap:8px; }
  .summary-card { min-height:78px; padding:10px; }
  .summary-icon { width:32px; height:32px; flex-basis:32px; }
  .treatment-heading { align-items:flex-start; flex-direction:column; }
  .treatment-actions { width:100%; }
  .treatment-actions button { flex:1; }
}
</style>
