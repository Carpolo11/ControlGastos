<template>
  <div class="risks-page">
    <header class="page-heading">
      <div>
        <span class="eyebrow">SEGURIDAD Y CUMPLIMIENTO</span>
        <h1>Gestión de riesgos</h1>
        <p>Identifica, asigna y da seguimiento a los riesgos de tu organización.</p>
      </div>
      <button class="primary-button" type="button" @click="abrirFormulario()">
        <span aria-hidden="true">＋</span> Nuevo riesgo
      </button>
    </header>

    <p v-if="error" class="notice notice-error" role="alert">{{ error }}</p>
    <p v-if="mensaje" class="notice notice-success" role="status">{{ mensaje }}</p>

    <section class="summary-grid" aria-label="Resumen de riesgos">
      <article class="summary-card total-card">
        <span class="summary-icon" aria-hidden="true">◈</span>
        <div>
          <span class="summary-label">Total identificados</span>
          <strong class="summary-number">{{ riesgos.length }}</strong>
          <span class="summary-note">incluye registros finalizados</span>
        </div>
      </article>
      <article class="summary-card active-card">
        <span class="summary-icon" aria-hidden="true">↗</span>
        <div>
          <span class="summary-label">Riesgos activos</span>
          <strong class="summary-number">{{ riesgosActivos.length }}</strong>
          <span class="summary-note">pendientes o en proceso</span>
        </div>
      </article>
      <article
        v-for="nivel in niveles"
        :key="nivel"
        class="summary-card severity-card"
        :class="`severity-${claseNivel(nivel)}`"
      >
        <span class="severity-dot" aria-hidden="true"></span>
        <div>
          <span class="summary-label">{{ nivel }}</span>
          <strong class="summary-number">{{ conteoNivelActivo(nivel) }}</strong>
          <span class="summary-note">activos</span>
        </div>
      </article>
    </section>

    <section class="risk-list-card">
      <div class="list-heading">
        <div>
          <h2>Registro de riesgos</h2>
          <p>Los riesgos finalizados se conservan para consulta y monitoreo.</p>
        </div>
        <label class="search-box">
          <span aria-hidden="true">⌕</span>
          <input
            v-model="busqueda"
            type="search"
            placeholder="Buscar riesgo, responsable..."
            aria-label="Buscar riesgo o responsable"
          />
        </label>
      </div>

      <div class="list-controls">
        <div class="filter-tabs" role="tablist" aria-label="Filtrar por estado">
          <button
            v-for="filtro in filtrosEstado"
            :key="filtro.valor"
            class="filter-tab"
            :class="{ selected: filtroEstado === filtro.valor }"
            type="button"
            role="tab"
            :aria-selected="filtroEstado === filtro.valor"
            @click="filtroEstado = filtro.valor"
          >
            {{ filtro.nombre }}
            <span class="tab-count">{{ conteoEstado(filtro.valor) }}</span>
          </button>
        </div>
        <label class="category-filter">
          <span class="sr-only">Filtrar por nivel</span>
          <select v-model="filtroNivel" aria-label="Filtrar por nivel de riesgo">
            <option value="">Todos los niveles</option>
            <option v-for="nivel in niveles" :key="nivel" :value="nivel">{{ nivel }}</option>
          </select>
        </label>
      </div>

      <div v-if="riesgosFiltrados.length" class="table-scroll">
        <table>
          <thead>
            <tr>
              <th scope="col">Riesgo identificado</th>
              <th scope="col">Nivel</th>
              <th scope="col">Reacción esperada</th>
              <th scope="col">Responsable</th>
              <th scope="col">Tratamiento asignado</th>
              <th scope="col">Estado</th>
              <th scope="col"><span class="sr-only">Acciones</span></th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="riesgo in riesgosFiltrados" :key="riesgo.id">
              <td class="risk-cell">
                <strong>{{ riesgo.nombre }}</strong>
                <span>{{ riesgo.descripcion || 'Sin descripción adicional' }}</span>
                <small>Identificado el {{ formatearFecha(riesgo.fecha) }}</small>
              </td>
              <td>
                <span class="level-badge" :class="`level-${claseNivel(riesgo.nivel)}`">
                  <span class="severity-dot" aria-hidden="true"></span>{{ riesgo.nivel }}
                </span>
              </td>
              <td class="reaction-cell">{{ riesgo.reaccion }}</td>
              <td class="owner-cell">
                <span class="owner-avatar" aria-hidden="true">{{ iniciales(riesgo.responsable) }}</span>
                <span>{{ riesgo.responsable }}</span>
              </td>
              <td class="treatment-cell">{{ riesgo.tratamiento }}</td>
              <td>
                <span class="status-badge" :class="`status-${claseEstado(riesgo.estado)}`">
                  <span class="status-dot" aria-hidden="true"></span>{{ riesgo.estado }}
                </span>
              </td>
              <td>
                <button
                  class="edit-button"
                  type="button"
                  :aria-label="`Editar riesgo: ${riesgo.nombre}`"
                  @click="abrirFormulario(riesgo)"
                >
                  Editar
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-else class="empty-state">
        <span class="empty-icon" aria-hidden="true">◈</span>
        <h3>{{ riesgos.length ? 'No hay resultados para estos filtros' : 'Aún no hay riesgos registrados' }}</h3>
        <p>
          {{
            riesgos.length
              ? 'Prueba con otros términos o cambia los filtros.'
              : 'Registra un riesgo para asignar su responsable, nivel y tratamiento.'
          }}
        </p>
        <button v-if="!riesgos.length" class="secondary-button" type="button" @click="abrirFormulario()">
          Registrar primer riesgo
        </button>
      </div>

      <footer v-if="riesgos.length" class="list-footer">
        Mostrando {{ riesgosFiltrados.length }} de {{ riesgos.length }} registros
        <span>·</span> {{ riesgosFinalizados.length }} finalizados en monitoreo
      </footer>
    </section>

    <div v-if="formularioAbierto" class="modal-backdrop" @click.self="cerrarFormulario">
      <section
        class="risk-dialog"
        role="dialog"
        aria-modal="true"
        aria-labelledby="dialog-title"
      >
        <header class="dialog-heading">
          <div>
            <span class="eyebrow">{{ riesgoEditado ? 'ACTUALIZACIÓN' : 'NUEVO REGISTRO' }}</span>
            <h2 id="dialog-title">{{ riesgoEditado ? 'Editar riesgo' : 'Registrar riesgo' }}</h2>
          </div>
          <button class="close-button" type="button" aria-label="Cerrar" @click="cerrarFormulario">×</button>
        </header>

        <form class="risk-form" @submit.prevent="guardarRiesgo">
          <label class="field field-full">
            <span>Nombre del riesgo <b>*</b></span>
            <input v-model.trim="formulario.nombre" required maxlength="120" placeholder="Ej. Acceso no autorizado a información" />
          </label>
          <label class="field field-full">
            <span>Descripción</span>
            <textarea v-model.trim="formulario.descripcion" rows="2" maxlength="500" placeholder="Describe la amenaza y su posible impacto"></textarea>
          </label>
          <label class="field">
            <span>Nivel de riesgo <b>*</b></span>
            <select v-model="formulario.nivel" required>
              <option v-for="nivel in niveles" :key="nivel" :value="nivel">{{ nivel }}</option>
            </select>
          </label>
          <label class="field">
            <span>Tiempo de reacción esperado <b>*</b></span>
            <input v-model.trim="formulario.reaccion" required maxlength="80" placeholder="Ej. 24 horas" />
          </label>
          <label class="field">
            <span>Responsable <b>*</b></span>
            <input v-model.trim="formulario.responsable" required maxlength="100" placeholder="Nombre del responsable" />
          </label>
          <label class="field">
            <span>Estado <b>*</b></span>
            <select v-model="formulario.estado" required>
              <option v-for="estado in estados" :key="estado" :value="estado">{{ estado }}</option>
            </select>
          </label>
          <label class="field field-full">
            <span>Tratamiento asignado <b>*</b></span>
            <textarea v-model.trim="formulario.tratamiento" required rows="3" maxlength="500" placeholder="Acciones definidas para mitigar, transferir, aceptar o evitar el riesgo"></textarea>
          </label>
          <p v-if="errorFormulario" class="form-error field-full" role="alert">{{ errorFormulario }}</p>
          <footer class="dialog-actions field-full">
            <button class="secondary-button" type="button" @click="cerrarFormulario">Cancelar</button>
            <button class="primary-button" type="submit">{{ riesgoEditado ? 'Guardar cambios' : 'Crear riesgo' }}</button>
          </footer>
        </form>
      </section>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'

const STORAGE_KEY = 'grcia-riesgos'
const niveles = ['Crítico', 'Alto', 'Medio', 'Bajo']
const estados = ['Pendiente', 'En proceso', 'Finalizado']
const filtrosEstado = [
  { nombre: 'Todos', valor: 'todos' },
  { nombre: 'Activos', valor: 'activos' },
  { nombre: 'Finalizados', valor: 'finalizados' }
]

const riesgos = ref([])
const error = ref('')
const mensaje = ref('')
const busqueda = ref('')
const filtroEstado = ref('todos')
const filtroNivel = ref('')
const formularioAbierto = ref(false)
const riesgoEditado = ref(null)
const errorFormulario = ref('')
const formulario = ref(formularioVacio())

function formularioVacio() {
  return {
    nombre: '',
    descripcion: '',
    nivel: 'Medio',
    reaccion: '',
    responsable: '',
    tratamiento: '',
    estado: 'Pendiente'
  }
}

const riesgosActivos = computed(() => riesgos.value.filter(riesgo => riesgo.estado !== 'Finalizado'))
const riesgosFinalizados = computed(() => riesgos.value.filter(riesgo => riesgo.estado === 'Finalizado'))

const riesgosFiltrados = computed(() => {
  const consulta = busqueda.value.toLocaleLowerCase('es').trim()
  return riesgos.value.filter(riesgo => {
    const coincideEstado =
      filtroEstado.value === 'todos' ||
      (filtroEstado.value === 'activos' && riesgo.estado !== 'Finalizado') ||
      (filtroEstado.value === 'finalizados' && riesgo.estado === 'Finalizado')
    const coincideNivel = !filtroNivel.value || riesgo.nivel === filtroNivel.value
    const coincideBusqueda =
      !consulta ||
      [riesgo.nombre, riesgo.descripcion, riesgo.responsable, riesgo.tratamiento, riesgo.nivel]
        .some(valor => String(valor || '').toLocaleLowerCase('es').includes(consulta))
    return coincideEstado && coincideNivel && coincideBusqueda
  })
})

function conteoNivelActivo(nivel) {
  return riesgosActivos.value.filter(riesgo => riesgo.nivel === nivel).length
}

function conteoEstado(filtro) {
  if (filtro === 'activos') return riesgosActivos.value.length
  if (filtro === 'finalizados') return riesgosFinalizados.value.length
  return riesgos.value.length
}

function claseNivel(nivel) {
  return nivel.toLocaleLowerCase('es').normalize('NFD').replace(/[\u0300-\u036f]/g, '')
}

function claseEstado(estado) {
  return estado.toLocaleLowerCase('es').replace(' ', '-')
}

function formatearFecha(fecha) {
  const valor = new Date(`${fecha}T00:00:00`)
  return Number.isNaN(valor.getTime())
    ? 'fecha no disponible'
    : valor.toLocaleDateString('es-CO', { day: 'numeric', month: 'short', year: 'numeric' })
}

function iniciales(nombre) {
  return nombre.trim().split(/\s+/).slice(0, 2).map(parte => parte[0]?.toLocaleUpperCase('es') || '').join('')
}

function persistirRiesgos(registros) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(registros))
  riesgos.value = registros
  error.value = ''
}

function abrirFormulario(riesgo = null) {
  riesgoEditado.value = riesgo
  formulario.value = riesgo ? { ...riesgo } : formularioVacio()
  errorFormulario.value = ''
  mensaje.value = ''
  formularioAbierto.value = true
}

function cerrarFormulario() {
  formularioAbierto.value = false
  riesgoEditado.value = null
}

function guardarRiesgo() {
  errorFormulario.value = ''
  const datos = {
    ...formulario.value,
    nombre: formulario.value.nombre.trim(),
    responsable: formulario.value.responsable.trim(),
    reaccion: formulario.value.reaccion.trim(),
    tratamiento: formulario.value.tratamiento.trim()
  }

  if (!datos.nombre || !datos.responsable || !datos.reaccion || !datos.tratamiento) {
    errorFormulario.value = 'Completa todos los campos obligatorios.'
    return
  }

  const registros = riesgoEditado.value
    ? riesgos.value.map(riesgo => riesgo.id === riesgoEditado.value.id ? { ...riesgo, ...datos } : riesgo)
    : [{
        ...datos,
        id: globalThis.crypto?.randomUUID?.() || `${Date.now()}-${Math.random().toString(36).slice(2)}`,
        fecha: new Date().toISOString().slice(0, 10)
      }, ...riesgos.value]

  try {
    persistirRiesgos(registros)
    mensaje.value = riesgoEditado.value ? 'Los cambios se guardaron correctamente.' : 'El riesgo se registró correctamente.'
    cerrarFormulario()
  } catch {
    errorFormulario.value = 'No fue posible guardar los cambios en este navegador.'
  }
}

onMounted(() => {
  try {
    const guardados = localStorage.getItem(STORAGE_KEY)
    if (!guardados) return
    const registros = JSON.parse(guardados)
    if (!Array.isArray(registros)) throw new Error('El formato guardado no es válido.')
    riesgos.value = registros
  } catch {
    error.value = 'No se pudieron leer los riesgos guardados. Los datos locales no se modificaron.'
  }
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

.risks-page * { box-sizing: border-box; }

.page-heading, .list-heading, .list-controls, .dialog-heading, .dialog-actions {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
}

.page-heading { margin-bottom: 27px; }
.eyebrow { color: #16875e; font-size: 10px; font-weight: 800; letter-spacing: 1.35px; }
.page-heading h1 { margin: 8px 0 6px; color: #20352b; font-size: 29px; letter-spacing: -.6px; }
.page-heading p, .list-heading p { margin: 0; color: #7c8982; font-size: 12px; }

.primary-button, .secondary-button {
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
  transition: background .2s, transform .2s;
}
.primary-button { background: #16875e; color: #fff; }
.primary-button:hover { background: #106d4b; transform: translateY(-1px); }
.primary-button span { font-size: 17px; line-height: 1; }
.secondary-button { border-color: #dce5df; background: #fff; color: #53645a; }
.secondary-button:hover { background: #f5f8f6; }

.summary-grid {
  display: grid;
  grid-template-columns: 1.2fr 1.2fr repeat(4, minmax(110px, .8fr));
  gap: 12px;
  margin-bottom: 21px;
}
.summary-card {
  display: flex;
  min-height: 112px;
  align-items: center;
  gap: 13px;
  padding: 17px 15px;
  border: 1px solid #e6ece8;
  border-radius: 12px;
  background: #fff;
  box-shadow: 0 3px 12px rgba(33, 58, 44, .035);
}
.summary-icon {
  display: grid;
  width: 39px;
  height: 39px;
  flex: 0 0 39px;
  place-items: center;
  border-radius: 11px;
  background: #e8f5ed;
  color: #16875e;
  font-size: 19px;
}
.active-card .summary-icon { background: #fff4e6; color: #ca8022; }
.summary-label, .summary-note { display: block; color: #78877e; font-size: 10px; }
.summary-label { font-weight: 650; }
.summary-number { display: block; margin: 5px 0 3px; color: #24382d; font-size: 25px; line-height: 1; }
.summary-note { font-size: 9px; }
.severity-card { min-height: 100px; gap: 10px; padding: 14px 12px; }
.severity-card .summary-number { font-size: 22px; }
.severity-dot { display: inline-block; width: 8px; height: 8px; flex: 0 0 8px; border-radius: 50%; }
.severity-critico .severity-dot, .level-critico .severity-dot { background: #c94d4d; }
.severity-alto .severity-dot, .level-alto .severity-dot { background: #df8536; }
.severity-medio .severity-dot, .level-medio .severity-dot { background: #d0a52e; }
.severity-bajo .severity-dot, .level-bajo .severity-dot { background: #319a6e; }

.risk-list-card {
  overflow: hidden;
  border: 1px solid #e6ece8;
  border-radius: 13px;
  background: #fff;
  box-shadow: 0 4px 18px rgba(33, 58, 44, .035);
}
.list-heading { padding: 22px 24px 19px; }
.list-heading h2 { margin: 0 0 6px; color: #263b30; font-size: 17px; }
.list-heading p { font-size: 11px; }
.search-box {
  display: flex;
  width: min(310px, 42%);
  min-height: 38px;
  align-items: center;
  gap: 9px;
  padding: 0 12px;
  border: 1px solid #dfe8e2;
  border-radius: 8px;
  color: #16875e;
}
.search-box:focus-within { border-color: #16875e; box-shadow: 0 0 0 3px rgba(22, 135, 94, .08); }
.search-box > span { font-size: 19px; }
.search-box input { width: 100%; border: 0; outline: 0; color: #34463b; font: inherit; font-size: 11px; }
.search-box input::placeholder { color: #a0aaa4; }
.list-controls { min-height: 56px; padding: 0 24px; border-top: 1px solid #eef2ef; border-bottom: 1px solid #e8eee9; }
.filter-tabs { display: flex; align-self: stretch; gap: 20px; }
.filter-tab {
  position: relative;
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 0 2px;
  border: 0;
  background: transparent;
  color: #79867e;
  font: inherit;
  font-size: 11px;
  font-weight: 600;
  cursor: pointer;
}
.filter-tab.selected { color: #16875e; }
.filter-tab.selected::after { position: absolute; right: 0; bottom: -1px; left: 0; height: 2px; background: #16875e; content: ''; }
.tab-count { min-width: 19px; padding: 2px 5px; border-radius: 10px; background: #f0f4f1; color: #718078; text-align: center; font-size: 9px; }
.category-filter select, .field select, .field input, .field textarea {
  width: 100%;
  min-height: 38px;
  padding: 9px 10px;
  border: 1px solid #dfe8e2;
  border-radius: 7px;
  outline: 0;
  background: #fff;
  color: #34463b;
  font: inherit;
  font-size: 11px;
}
.category-filter select { min-width: 145px; }
.category-filter select:focus, .field select:focus, .field input:focus, .field textarea:focus { border-color: #16875e; box-shadow: 0 0 0 3px rgba(22, 135, 94, .08); }

.table-scroll { width: 100%; overflow-x: auto; }
table { width: 100%; min-width: 1000px; border-collapse: collapse; text-align: left; }
thead { background: #f7f9f7; }
th { padding: 12px 14px; border-bottom: 1px solid #e8eee9; color: #718078; font-size: 9px; font-weight: 800; letter-spacing: .45px; text-transform: uppercase; }
td { padding: 15px 14px; border-bottom: 1px solid #eef2ef; color: #596a60; font-size: 10px; vertical-align: middle; }
tbody tr:last-child td { border-bottom: 0; }
tbody tr:hover { background: #fbfdfb; }
.risk-cell { width: 23%; min-width: 190px; }
.risk-cell strong, .risk-cell span, .risk-cell small { display: block; }
.risk-cell strong { margin-bottom: 4px; color: #263b30; font-size: 11px; }
.risk-cell span { max-width: 290px; color: #76847c; line-height: 1.45; }
.risk-cell small { margin-top: 7px; color: #9aa59f; font-size: 9px; }
.level-badge, .status-badge { display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; }
.level-badge { padding: 5px 8px; border-radius: 20px; background: #f4f6f5; color: #526158; font-size: 9px; font-weight: 700; }
.level-critico { background: #fff0ef; color: #b64343; }
.level-alto { background: #fff4e9; color: #ba6a20; }
.level-medio { background: #fff9e8; color: #967418; }
.level-bajo { background: #eaf6ef; color: #287c58; }
.reaction-cell { min-width: 115px; color: #43564a; font-weight: 600; }
.owner-cell { min-width: 130px; }
.owner-avatar { display: inline-grid; width: 25px; height: 25px; margin-right: 7px; place-items: center; border-radius: 50%; background: #e8f2ed; color: #24765a; font-size: 8px; font-weight: 800; vertical-align: middle; }
.treatment-cell { min-width: 150px; max-width: 230px; line-height: 1.5; }
.status-badge { padding: 5px 8px; border-radius: 20px; font-size: 9px; font-weight: 700; }
.status-dot { width: 6px; height: 6px; border-radius: 50%; background: currentColor; }
.status-pendiente { background: #fff6e8; color: #b97a1e; }
.status-en-proceso { background: #eaf3ff; color: #4278b7; }
.status-finalizado { background: #eaf6ef; color: #287c58; }
.edit-button { padding: 6px 9px; border: 1px solid #e0e9e3; border-radius: 6px; background: #fff; color: #16875e; font: inherit; font-size: 10px; font-weight: 700; cursor: pointer; }
.edit-button:hover { background: #eef7f1; }
.list-footer { display: flex; align-items: center; gap: 8px; padding: 14px 24px; border-top: 1px solid #eef2ef; color: #8a9790; font-size: 10px; }

.empty-state { padding: 48px 20px; text-align: center; }
.empty-icon { display: grid; width: 50px; height: 50px; margin: 0 auto 13px; place-items: center; border-radius: 14px; background: #e8f5ed; color: #16875e; font-size: 23px; }
.empty-state h3 { margin: 0 0 7px; color: #34483b; font-size: 14px; }
.empty-state p { margin: 0 0 18px; color: #89958e; font-size: 11px; }

.notice { margin: 0 0 14px; padding: 11px 14px; border: 1px solid; border-radius: 8px; font-size: 11px; }
.notice-error, .form-error { border-color: #f2d1cf; background: #fff3f2; color: #a93c35; }
.notice-success { border-color: #d1eadb; background: #eff9f2; color: #28754d; }
.modal-backdrop { position: fixed; z-index: 1200; inset: 0; display: grid; overflow-y: auto; place-items: center; padding: 22px; background: rgba(15, 35, 29, .48); }
.risk-dialog { width: min(620px, 100%); overflow: hidden; border: 1px solid #e3ebe5; border-radius: 13px; background: #fff; box-shadow: 0 20px 60px rgba(18, 38, 29, .2); }
.dialog-heading { padding: 20px 23px; border-bottom: 1px solid #edf1ee; }
.dialog-heading h2 { margin: 5px 0 0; color: #263b30; font-size: 19px; }
.close-button { width: 31px; height: 31px; border: 0; border-radius: 7px; background: #f3f6f4; color: #6f7d74; font-size: 21px; cursor: pointer; }
.risk-form { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 15px; padding: 21px 23px 23px; }
.field { display: flex; min-width: 0; flex-direction: column; gap: 6px; }
.field-full { grid-column: 1 / -1; }
.field > span { color: #506157; font-size: 10px; font-weight: 700; }
.field b { color: #c94d4d; }
.field textarea { resize: vertical; }
.form-error { grid-column: 1 / -1; margin: 0; padding: 9px 11px; border: 1px solid; border-radius: 7px; font-size: 10px; }
.dialog-actions { justify-content: flex-end; padding-top: 4px; }
.sr-only { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0, 0, 0, 0); white-space: nowrap; clip-path: inset(50%); }

@media (max-width: 1150px) {
  .summary-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
}
@media (max-width: 760px) {
  .risks-page { padding: 22px 18px 30px; }
  .page-heading { align-items: flex-start; }
  .page-heading h1 { font-size: 25px; }
  .summary-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 9px; }
  .summary-card { min-height: 94px; padding: 13px 10px; }
  .summary-icon { width: 34px; height: 34px; flex-basis: 34px; }
  .list-heading { align-items: stretch; flex-direction: column; padding: 18px; }
  .search-box { width: 100%; }
  .list-controls { align-items: flex-start; flex-direction: column; gap: 0; padding: 0 18px; }
  .filter-tabs { width: 100%; justify-content: space-between; gap: 10px; }
  .filter-tab { min-height: 47px; font-size: 10px; }
  .category-filter { width: 100%; padding: 0 0 12px; }
  .category-filter select { width: 100%; }
  .risk-form { padding: 18px; }
}
@media (max-width: 480px) {
  .page-heading { flex-direction: column; }
  .page-heading .primary-button { align-self: stretch; }
  .summary-card { gap: 8px; }
  .summary-label { font-size: 9px; }
  .summary-number { font-size: 21px; }
  .summary-note { font-size: 8px; }
  .risk-form { grid-template-columns: 1fr; }
  .field-full { grid-column: auto; }
  .dialog-actions { grid-column: auto; }
  .list-footer { flex-wrap: wrap; padding: 13px 17px; }
}
</style>
