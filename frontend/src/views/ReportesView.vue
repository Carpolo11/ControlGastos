<template>
  <div class="reports-page">
    <header class="page-heading">
      <div>
        <span class="eyebrow">GESTIÓN Y ANÁLISIS</span>
        <h1>Centro de reportes</h1>
        <p>Genera documentos y hojas de cálculo con la información registrada en tu organización.</p>
      </div>
      <button class="refresh-button" type="button" :disabled="cargando" @click="cargarDatos">
        {{ cargando ? 'Actualizando...' : '↻ Actualizar datos' }}
      </button>
    </header>

    <p v-if="mensaje" class="notice notice-success" role="status">{{ mensaje }}</p>
    <p v-if="errorExportacion" class="notice notice-error" role="alert">{{ errorExportacion }}</p>

    <section class="summary-grid" aria-label="Resumen de información">
      <article class="summary-card">
        <span class="summary-icon asset-icon" aria-hidden="true">▣</span>
        <div>
          <span class="summary-label">Activos registrados</span>
          <strong class="summary-number">{{ activos.length }}</strong>
        </div>
      </article>
      <article class="summary-card">
        <span class="summary-icon risk-icon" aria-hidden="true">◈</span>
        <div>
          <span class="summary-label">Riesgos definidos</span>
          <strong class="summary-number">{{ riesgos.length }}</strong>
        </div>
      </article>
      <article class="summary-card">
        <span class="summary-icon treatment-icon" aria-hidden="true">✓</span>
        <div>
          <span class="summary-label">Tratamientos definidos</span>
          <strong class="summary-number">{{ totalTratamientos }}</strong>
        </div>
      </article>
    </section>

    <section class="reports-section" aria-labelledby="pdf-heading">
      <div class="section-heading">
        <div>
          <span class="section-kicker">DOCUMENTOS</span>
          <h2 id="pdf-heading">Reportes en PDF</h2>
          <p>Documentos listos para imprimir o guardar como PDF.</p>
        </div>
        <span class="format-badge pdf-badge">PDF</span>
      </div>

      <div class="report-grid">
        <article class="report-card">
          <div class="card-icon asset-icon" aria-hidden="true">▤</div>
          <div class="report-copy">
            <h3>Inventario de activos</h3>
            <p>Reporte detallado con la información disponible de cada activo registrado.</p>
            <span class="report-count">{{ activos.length }} activos incluidos</span>
          </div>
          <button
            class="action-button pdf-action"
            type="button"
            :disabled="cargandoActivos || errorActivos"
            @click="generarPdfActivos"
          >
            {{ cargandoActivos ? 'Cargando...' : 'Generar PDF' }}
          </button>
        </article>

        <article class="report-card">
          <div class="card-icon risk-icon" aria-hidden="true">◈</div>
          <div class="report-copy">
            <h3>Reporte de riesgos</h3>
            <p>Incluye distribución por nivel y estado, más el detalle de riesgos y sus tratamientos.</p>
            <span class="report-count">{{ riesgos.length }} riesgos · {{ totalTratamientos }} tratamientos</span>
          </div>
          <button
            class="action-button pdf-action"
            type="button"
            :disabled="cargandoRiesgos || errorRiesgos"
            @click="generarPdfRiesgos"
          >
            {{ cargandoRiesgos ? 'Cargando...' : 'Generar PDF' }}
          </button>
        </article>
      </div>
    </section>

    <section class="reports-section" aria-labelledby="excel-heading">
      <div class="section-heading">
        <div>
          <span class="section-kicker">DATOS PARA ANÁLISIS</span>
          <h2 id="excel-heading">Hojas de cálculo</h2>
          <p>Archivos Excel que puedes filtrar, ordenar y seguir editando.</p>
        </div>
        <span class="format-badge excel-badge">XLSX</span>
      </div>

      <div class="report-grid">
        <article class="report-card">
          <div class="card-icon asset-icon" aria-hidden="true">▦</div>
          <div class="report-copy">
            <h3>Inventario completo de activos</h3>
            <p>Exporta todos los campos disponibles para cada activo registrado.</p>
            <span class="report-count">{{ activos.length }} registros · todos los campos</span>
          </div>
          <button
            class="action-button excel-action"
            type="button"
            :disabled="cargandoActivos || errorActivos"
            @click="exportarActivos"
          >
            {{ cargandoActivos ? 'Cargando...' : 'Descargar Excel' }}
          </button>
        </article>

        <article class="report-card">
          <div class="card-icon treatment-icon" aria-hidden="true">▧</div>
          <div class="report-copy">
            <h3>Riesgos y tratamientos</h3>
            <p>Una fila por tratamiento, con el nivel, estado y responsable de cada riesgo.</p>
            <span class="report-count">{{ riesgos.length }} riesgos · {{ totalTratamientos }} tratamientos</span>
          </div>
          <button
            class="action-button excel-action"
            type="button"
            :disabled="cargandoRiesgos || errorRiesgos"
            @click="exportarRiesgos"
          >
            {{ cargandoRiesgos ? 'Cargando...' : 'Descargar Excel' }}
          </button>
        </article>
      </div>
    </section>

    <div v-if="errorActivos || errorRiesgos" class="load-errors" role="alert">
      <h2>No se pudieron cargar todos los datos</h2>
      <p v-if="errorActivos">Activos: {{ errorActivos }}</p>
      <p v-if="errorRiesgos">Riesgos: {{ errorRiesgos }}</p>
      <button class="retry-button" type="button" :disabled="cargando" @click="cargarDatos">
        Volver a intentar
      </button>
    </div>
    <p class="print-hint">Al generar un PDF se abrirá el diálogo de impresión; selecciona “Guardar como PDF”.</p>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import axios from 'axios'
import * as XLSX from 'xlsx'

const RIESGOS_KEY = 'grcia-riesgos'
const activos = ref([])
const riesgos = ref([])
const cargandoActivos = ref(false)
const cargandoRiesgos = ref(false)
const errorActivos = ref('')
const errorRiesgos = ref('')
const errorExportacion = ref('')
const mensaje = ref('')
const cargando = computed(() => cargandoActivos.value || cargandoRiesgos.value)

const totalTratamientos = computed(() =>
  riesgos.value.reduce((total, riesgo) => total + obtenerTratamientos(riesgo).length, 0)
)

function obtenerTratamientos(riesgo) {
  const tratamientos = riesgo.tratamientos ?? riesgo.tratamientos_definidos
  if (Array.isArray(tratamientos)) return tratamientos
  if (Array.isArray(riesgo.tratamiento)) return riesgo.tratamiento
  if (riesgo.tratamiento) return [riesgo.tratamiento]
  return []
}

async function cargarActivos() {
  cargandoActivos.value = true
  errorActivos.value = ''
  try {
    const token = localStorage.getItem('token')
    if (!token) throw new Error('No se encontró el token de autenticación.')
    const respuesta = await axios.get('http://localhost:4000/activos', {
      headers: { Authorization: `Bearer ${token}` }
    })
    if (!Array.isArray(respuesta.data.activos)) {
      throw new Error('La respuesta del servidor no contiene una lista de activos válida.')
    }
    activos.value = respuesta.data.activos
  } catch (error) {
    console.error('Error al cargar los activos para reportes:', error)
    errorActivos.value =
      error.response?.data?.error ||
      error.message ||
      'No fue posible consultar los activos.'
  } finally {
    cargandoActivos.value = false
  }
}

function cargarRiesgos() {
  cargandoRiesgos.value = true
  errorRiesgos.value = ''
  try {
    const guardados = localStorage.getItem(RIESGOS_KEY)
    if (!guardados) {
      riesgos.value = []
      return
    }
    const registros = JSON.parse(guardados)
    if (!Array.isArray(registros)) throw new Error('El formato guardado no es válido.')
    riesgos.value = registros
  } catch (error) {
    console.error('Error al cargar los riesgos para reportes:', error)
    errorRiesgos.value = 'No se pudieron leer los riesgos guardados en este navegador.'
  } finally {
    cargandoRiesgos.value = false
  }
}

async function cargarDatos() {
  mensaje.value = ''
  errorExportacion.value = ''
  await Promise.all([cargarActivos(), Promise.resolve(cargarRiesgos())])
}

function normalizarValor(valor) {
  if (valor === null || valor === undefined) return ''
  if (Array.isArray(valor)) return valor.map(normalizarValor).filter(Boolean).join(', ')
  if (typeof valor === 'object') return JSON.stringify(valor)
  return String(valor)
}

function nombreCampo(campo) {
  const nombres = {
    id: 'ID',
    usuario_id: 'ID de usuario',
    nombre_activo: 'Nombre del activo',
    tipo_activo: 'Tipo de activo',
    clasificacion_ia: 'Clasificación IA',
    clasificacion: 'Clasificación',
    area: 'Área',
    uso: 'Uso',
    responsable: 'Responsable',
    propietario: 'Propietario',
    datos: 'Información procesada',
    acceso: 'Quién accede',
    control_acceso: 'Control de acceso',
    amenazas: 'Amenazas',
    vulnerabilidades: 'Vulnerabilidades',
    incidentes: 'Incidentes',
    observaciones: 'Observaciones',
    creado_en: 'Fecha de creación',
    fecha_creacion: 'Fecha de creación'
  }
  return nombres[campo] || campo.replace(/_/g, ' ').replace(/\b\w/g, letra => letra.toLocaleUpperCase('es'))
}

function exportarActivos() {
  try {
    const campos = [...new Set(activos.value.flatMap(activo => Object.keys(activo)))]
    const filas = activos.value.map(activo =>
      Object.fromEntries(campos.map(campo => [nombreCampo(campo), normalizarValor(activo[campo])]))
    )
    const hoja = XLSX.utils.json_to_sheet(filas, { header: campos.map(nombreCampo) })
    hoja['!cols'] = campos.map(campo => ({ wch: Math.min(Math.max(nombreCampo(campo).length + 3, 16), 32) }))
    const libro = XLSX.utils.book_new()
    XLSX.utils.book_append_sheet(libro, hoja, 'Activos')
    XLSX.writeFile(libro, `inventario-activos-${fechaArchivo()}.xlsx`)
    mensaje.value = 'El Excel de activos se descargó correctamente.'
    errorExportacion.value = ''
  } catch (error) {
    console.error('Error al generar el Excel de activos:', error)
    errorExportacion.value = 'No fue posible generar el Excel de activos.'
  }
}

function filasRiesgos() {
  return riesgos.value.flatMap(riesgo => {
    const tratamientos = obtenerTratamientos(riesgo)
    const filas = tratamientos.length ? tratamientos : ['']
    return filas.map(tratamiento => {
      const detalle = typeof tratamiento === 'object' && tratamiento !== null ? tratamiento : {}
      return {
        'ID del riesgo': normalizarValor(riesgo.id),
        Riesgo: normalizarValor(riesgo.nombre),
        Descripción: normalizarValor(riesgo.descripcion),
        Nivel: normalizarValor(riesgo.nivel),
        'Reacción esperada': normalizarValor(riesgo.reaccion),
        'Estado del riesgo': normalizarValor(riesgo.estado),
        'Responsable del riesgo': normalizarValor(riesgo.responsable),
        Tratamiento: normalizarValor(typeof tratamiento === 'string' ? tratamiento : detalle.titulo || detalle.nombre || detalle.descripcion),
        'Detalle del tratamiento': normalizarValor(detalle.descripcion),
        'Estado del tratamiento': normalizarValor(detalle.estado || riesgo.estado),
        'Responsable del tratamiento': normalizarValor(detalle.responsable || riesgo.responsable),
        Prioridad: normalizarValor(detalle.prioridad),
        'Fecha objetivo': normalizarValor(detalle.fecha)
      }
    })
  })
}

function exportarRiesgos() {
  try {
    const filas = filasRiesgos()
    const hoja = XLSX.utils.json_to_sheet(filas)
    hoja['!cols'] = Object.keys(filas[0] || {}).map(() => ({ wch: 24 }))
    const libro = XLSX.utils.book_new()
    XLSX.utils.book_append_sheet(libro, hoja, 'Riesgos y tratamientos')
    XLSX.writeFile(libro, `riesgos-tratamientos-${fechaArchivo()}.xlsx`)
    mensaje.value = 'El Excel de riesgos y tratamientos se descargó correctamente.'
    errorExportacion.value = ''
  } catch (error) {
    console.error('Error al generar el Excel de riesgos:', error)
    errorExportacion.value = 'No fue posible generar el Excel de riesgos.'
  }
}

function escaparHtml(valor) {
  return normalizarValor(valor).replace(/[&<>"']/g, caracter => ({
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#39;'
  })[caracter])
}

function fechaArchivo() {
  return new Date().toISOString().slice(0, 10)
}

function conteoPor(campo, valor) {
  return riesgos.value.filter(riesgo =>
    String(riesgo[campo] || '').toLocaleLowerCase('es') === valor.toLocaleLowerCase('es')
  ).length
}

function graficasRiesgosHtml() {
  const niveles = ['Crítico', 'Alto', 'Medio', 'Bajo']
  const estados = [...new Set(riesgos.value.map(riesgo => riesgo.estado).filter(Boolean))]
  const barras = (titulo, elementos, campo, clase) => `
    <section class="chart">
      <h2>${titulo}</h2>
      ${elementos.length ? elementos.map(valor => {
        const total = conteoPor(campo, valor)
        const ancho = riesgos.value.length ? Math.round(total / riesgos.value.length * 100) : 0
        return `<div class="bar-row"><span>${escaparHtml(valor)}</span><div class="track"><i class="${clase}" style="width:${ancho}%"></i></div><b>${total}</b></div>`
      }).join('') : '<p class="muted">Sin datos registrados</p>'}
    </section>`
  return `<div class="charts">
    ${barras('Riesgos por nivel', niveles, 'nivel', 'level-bar')}
    ${barras('Riesgos por estado', estados, 'estado', 'status-bar')}
  </div>`
}

function tablaPdfActivos() {
  if (!activos.value.length) return '<p class="empty">No hay activos registrados.</p>'
  const campos = [...new Set(activos.value.flatMap(activo => Object.keys(activo)))]
  return `<div class="table-wrap"><table><thead><tr>${campos.map(campo => `<th>${escaparHtml(nombreCampo(campo))}</th>`).join('')}</tr></thead><tbody>
    ${activos.value.map(activo => `<tr>${campos.map(campo => `<td>${escaparHtml(normalizarValor(activo[campo])) || '—'}</td>`).join('')}</tr>`).join('')}
  </tbody></table></div>`
}

function tablaPdfRiesgos() {
  const filas = filasRiesgos()
  if (!filas.length) return '<p class="empty">No hay riesgos registrados.</p>'
  const campos = ['Riesgo', 'Nivel', 'Estado del riesgo', 'Responsable del riesgo', 'Tratamiento', 'Estado del tratamiento', 'Responsable del tratamiento']
  return `<div class="table-wrap"><table><thead><tr>${campos.map(campo => `<th>${escaparHtml(campo)}</th>`).join('')}</tr></thead><tbody>
    ${filas.map(fila => `<tr>${campos.map(campo => `<td>${escaparHtml(fila[campo]) || '—'}</td>`).join('')}</tr>`).join('')}
  </tbody></table></div>`
}

function abrirPdf(titulo, contenido) {
  const ventana = window.open('', '_blank')
  if (!ventana) {
    errorExportacion.value = 'El navegador bloqueó la ventana del reporte. Permite ventanas emergentes e inténtalo de nuevo.'
    return
  }
  ventana.document.open()
  ventana.document.write(`<!doctype html>
    <html lang="es"><head><meta charset="utf-8"><title>${escaparHtml(titulo)}</title>
    <style>
      *{box-sizing:border-box}body{margin:0;padding:32px;color:#24352d;font:12px Arial,sans-serif}
      header{display:flex;justify-content:space-between;align-items:flex-start;border-bottom:3px solid #16875e;padding-bottom:15px;margin-bottom:20px}
      h1{font-size:23px;margin:4px 0 6px}header p,.muted{color:#718078;margin:0}.eyebrow{font-size:9px;font-weight:bold;letter-spacing:1.2px;color:#16875e}
      .meta{text-align:right;color:#718078;font-size:10px}.charts{display:grid;grid-template-columns:1fr 1fr;gap:22px;margin:20px 0 28px}
      .chart{border:1px solid #e3ebe5;border-radius:8px;padding:14px}.chart h2{font-size:13px;margin:0 0 12px}
      .bar-row{display:grid;grid-template-columns:90px 1fr 24px;align-items:center;gap:8px;margin:10px 0;font-size:10px}
      .track{height:9px;border-radius:9px;background:#edf2ee;overflow:hidden}.track i{display:block;height:100%;border-radius:9px;background:#1a8975}
      .track i.status-bar{background:#6688bd}.bar-row b{text-align:right}.section-title{font-size:15px;margin:24px 0 10px}
      .table-wrap{overflow:visible}table{width:100%;border-collapse:collapse;font-size:9px}th{background:#edf5f0;color:#3e5a4a;text-align:left}
      th,td{border:1px solid #dfe7e1;padding:6px;vertical-align:top;overflow-wrap:anywhere}tr{break-inside:avoid}
      .empty{padding:18px;border:1px dashed #cbd8ce;border-radius:7px;color:#718078}
      @page{size:landscape;margin:14mm}@media print{body{padding:0}.charts{break-inside:avoid}}
    </style></head><body>
    <header><div><span class="eyebrow">GRC IA · REPORTES</span><h1>${escaparHtml(titulo)}</h1><p>Información registrada en el sistema</p></div>
    <div class="meta">Generado el ${escaparHtml(new Date().toLocaleDateString('es-CO'))}<br>${activos.value.length} activos · ${riesgos.value.length} riesgos</div></header>
    ${contenido}
    <script>window.addEventListener('load',function(){setTimeout(function(){window.focus();window.print()},250)})<\/script>
    </body></html>`)
  ventana.document.close()
  errorExportacion.value = ''
}

function generarPdfActivos() {
  abrirPdf('Inventario de activos', `<h2 class="section-title">Activos registrados (${activos.value.length})</h2>${tablaPdfActivos()}`)
}

function generarPdfRiesgos() {
  const riesgosActivos = riesgos.value.filter(riesgo => riesgo.estado !== 'Finalizado').length
  const contenido = `<div class="charts">
    <div class="chart"><h2>Resumen general</h2><div class="bar-row"><span>Total de riesgos</span><div></div><b>${riesgos.value.length}</b></div><div class="bar-row"><span>Activos</span><div></div><b>${riesgosActivos}</b></div><div class="bar-row"><span>Finalizados</span><div></div><b>${riesgos.value.length - riesgosActivos}</b></div></div>
    ${graficasRiesgosHtml()}</div>
    <h2 class="section-title">Riesgos y tratamientos definidos</h2>${tablaPdfRiesgos()}`
  abrirPdf('Reporte de riesgos', contenido)
}

onMounted(cargarDatos)
</script>

<style scoped>
.reports-page {
  min-height: 100vh;
  padding: 34px 38px 42px;
  background: #f4f7f5;
  color: #24352d;
  font-family: 'Segoe UI', Arial, sans-serif;
}

.reports-page * { box-sizing: border-box; }
.page-heading, .section-heading, .report-card { display: flex; align-items: center; justify-content: space-between; gap: 18px; }
.page-heading { margin-bottom: 25px; }
.eyebrow, .section-kicker { color: #16875e; font-size: 10px; font-weight: 800; letter-spacing: 1.35px; }
.page-heading h1 { margin: 8px 0 6px; color: #20352b; font-size: 29px; letter-spacing: -.6px; }
.page-heading p, .section-heading p { margin: 0; color: #7c8982; font-size: 12px; }
.refresh-button, .retry-button { border: 1px solid #dbe7de; border-radius: 8px; padding: 10px 14px; background: #fff; color: #387563; font-size: 11px; font-weight: 700; cursor: pointer; }
.refresh-button:disabled, .retry-button:disabled { opacity: .6; cursor: wait; }
.summary-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; margin-bottom: 26px; }
.summary-card { display: flex; align-items: center; gap: 13px; padding: 17px 19px; border: 1px solid #e6ece8; border-radius: 11px; background: #fff; }
.summary-icon, .card-icon { display: grid; place-items: center; flex: 0 0 auto; border-radius: 10px; font-size: 20px; }
.summary-icon { width: 42px; height: 42px; }
.asset-icon { background: #e8f5ed; color: #16875e; }
.risk-icon { background: #fff0e8; color: #c26c35; }
.treatment-icon { background: #edf1fb; color: #627bb1; }
.summary-label { display: block; color: #7c8982; font-size: 11px; }
.summary-number { display: block; margin-top: 3px; color: #273b30; font-size: 23px; }
.reports-section { margin: 0 0 21px; padding: 22px; border: 1px solid #e5ece7; border-radius: 12px; background: #fff; box-shadow: 0 3px 14px rgba(33, 58, 44, .03); }
.section-heading { margin-bottom: 17px; }
.section-heading h2 { margin: 4px 0 5px; color: #273b30; font-size: 17px; }
.format-badge { padding: 7px 10px; border-radius: 6px; font-size: 9px; font-weight: 800; letter-spacing: .5px; }
.pdf-badge { background: #fff0ef; color: #c75c55; }
.excel-badge { background: #e8f5ed; color: #16875e; }
.report-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 13px; }
.report-card { align-items: flex-start; min-width: 0; padding: 17px; border: 1px solid #e8eeea; border-radius: 9px; background: #fcfdfc; }
.card-icon { width: 38px; height: 38px; font-size: 18px; }
.report-copy { flex: 1; min-width: 0; }
.report-copy h3 { margin: 1px 0 6px; color: #2b4034; font-size: 13px; }
.report-copy p { margin: 0 0 9px; color: #7c8982; font-size: 11px; line-height: 1.5; }
.report-count { color: #698076; font-size: 10px; font-weight: 700; }
.action-button { flex: 0 0 auto; align-self: center; border: 0; border-radius: 7px; padding: 10px 12px; color: #fff; font-size: 10px; font-weight: 700; cursor: pointer; transition: transform .18s, opacity .18s; }
.action-button:hover:not(:disabled) { transform: translateY(-1px); }
.action-button:disabled { opacity: .55; cursor: not-allowed; }
.pdf-action { background: #c7655e; }
.excel-action { background: #16875e; }
.notice, .load-errors { margin: 0 0 17px; padding: 12px 14px; border-radius: 8px; font-size: 11px; }
.notice-success { border: 1px solid #d5ebdf; background: #eff9f2; color: #287044; }
.notice-error, .load-errors { border: 1px solid #f1d8d5; background: #fff5f4; color: #a84038; }
.load-errors h2 { margin: 0 0 7px; font-size: 13px; }
.load-errors p { margin: 4px 0; }
.retry-button { margin-top: 10px; color: #9c463e; }
.print-hint { margin: 7px 2px 0; color: #87938c; font-size: 10px; }

@media (max-width: 900px) {
  .reports-page { padding: 26px 22px 34px; }
  .report-card { flex-wrap: wrap; }
  .action-button { margin-left: 55px; }
}
@media (max-width: 620px) {
  .reports-page { padding: 20px 15px 28px; }
  .page-heading { align-items: flex-start; flex-direction: column; }
  .page-heading h1 { font-size: 25px; }
  .summary-grid { grid-template-columns: 1fr; gap: 9px; }
  .reports-section { padding: 17px 13px; }
  .report-grid { grid-template-columns: 1fr; }
  .report-card { align-items: flex-start; }
  .action-button { margin-left: 51px; }
}
</style>
