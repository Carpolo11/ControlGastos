<template>
  <div class="alerts-page">
    <header class="page-heading">
      <div>
        <span class="eyebrow">CENTRO DE NOTIFICACIONES</span>
        <h1>Preferencias de alertas</h1>
        <p>Elige qué novedades de seguridad quieres recibir y por qué canal.</p>
      </div>
      <button class="save-button" type="button" @click="guardarPreferencias">
        <span aria-hidden="true">✓</span> Guardar preferencias
      </button>
    </header>

    <p v-if="mensaje" class="save-message" :class="{ error: errorGuardado }" role="status">
      {{ mensaje }}
    </p>

    <section class="overview-card" aria-label="Resumen de preferencias">
      <span class="overview-icon" aria-hidden="true">♢</span>
      <div class="overview-copy">
        <strong>{{ totalActivas }} alertas activas</strong>
        <span>Recibirás avisos por {{ totalCanalesActivos }} {{ totalCanalesActivos === 1 ? 'canal' : 'canales' }}.</span>
      </div>
      <div class="overview-progress" aria-label="Alertas activadas">
        <span>{{ totalActivas }}<small> / {{ totalAlertas }}</small></span>
        <div class="progress-track"><span :style="{ width: `${porcentajeActivas}%` }"></span></div>
      </div>
    </section>

    <div class="settings-grid">
      <section class="settings-card channels-card" aria-labelledby="channels-title">
        <div class="section-heading">
          <div class="section-icon" aria-hidden="true">⌁</div>
          <div>
            <h2 id="channels-title">Canales de notificación</h2>
            <p>Activa los medios en los que quieres recibir avisos.</p>
          </div>
        </div>

        <div class="channel-list">
          <article v-for="channel in canales" :key="channel.id" class="channel-item">
            <span class="channel-icon" aria-hidden="true">{{ channel.icon }}</span>
            <div class="channel-copy">
              <strong>{{ channel.nombre }}</strong>
              <span>{{ channel.descripcion }}</span>
            </div>
            <button
              class="switch"
              :class="{ enabled: preferencias.canales[channel.id] }"
              type="button"
              role="switch"
              :aria-checked="preferencias.canales[channel.id]"
              :aria-label="`${channel.nombre}: ${preferencias.canales[channel.id] ? 'activado' : 'desactivado'}`"
              @click="cambiarCanal(channel.id)"
            >
              <span></span>
            </button>
          </article>
        </div>
      </section>

      <section class="settings-card frequency-card" aria-labelledby="frequency-title">
        <div class="section-heading">
          <div class="section-icon frequency-icon" aria-hidden="true">◷</div>
          <div>
            <h2 id="frequency-title">Frecuencia y prioridad</h2>
            <p>Define cada cuánto recibir las alertas habituales.</p>
          </div>
        </div>

        <div class="frequency-options" role="radiogroup" aria-label="Frecuencia de notificaciones">
          <button
            v-for="option in frecuencias"
            :key="option.id"
            class="frequency-option"
            :class="{ selected: preferencias.frecuencia === option.id }"
            type="button"
            role="radio"
            :aria-checked="preferencias.frecuencia === option.id"
            @click="cambiarFrecuencia(option.id)"
          >
            <span class="radio-mark"></span>
            <span class="frequency-copy">
              <strong>{{ option.nombre }}</strong>
              <small>{{ option.descripcion }}</small>
            </span>
            <span class="frequency-symbol" aria-hidden="true">{{ option.icon }}</span>
          </button>
        </div>

        <p class="priority-note">
          <span aria-hidden="true">!</span>
          Los riesgos críticos y eventos de seguridad importantes se notifican de inmediato,
          independientemente de esta frecuencia.
        </p>
      </section>
    </div>

    <section class="alerts-card" aria-labelledby="alert-types-title">
      <div class="alerts-heading">
        <div>
          <span class="eyebrow">PERSONALIZA TUS AVISOS</span>
          <h2 id="alert-types-title">Tipos de alerta</h2>
          <p>Activa solo las notificaciones que sean relevantes para ti.</p>
        </div>
        <span class="active-count">{{ alertasActivasCategoria(categoriaActual) }} activas</span>
      </div>

      <div class="category-tabs" role="tablist" aria-label="Categorías de alertas">
        <button
          v-for="category in categorias"
          :key="category.id"
          class="category-tab"
          :class="{ selected: categoriaActual === category.id }"
          type="button"
          role="tab"
          :aria-selected="categoriaActual === category.id"
          :aria-controls="`category-panel-${category.id}`"
          @click="categoriaActual = category.id"
        >
          <span class="category-icon" aria-hidden="true">{{ category.icon }}</span>
          <span>{{ category.nombre }}</span>
          <small>{{ alertasActivasCategoria(category.id) }}</small>
        </button>
      </div>

      <div
        :id="`category-panel-${categoriaActual}`"
        class="alert-list"
        role="tabpanel"
        :aria-label="categoriaSeleccionada.nombre"
      >
        <div class="alert-list-heading">
          <div>
            <h3>{{ categoriaSeleccionada.nombre }}</h3>
            <p>{{ categoriaSeleccionada.descripcion }}</p>
          </div>
          <button class="bulk-button" type="button" @click="alternarCategoria">
            {{ todasActivas ? 'Desactivar todas' : 'Activar todas' }}
          </button>
        </div>

        <article v-for="alerta in categoriaSeleccionada.alertas" :key="alerta.id" class="alert-row">
          <span class="alert-status-dot" :class="`priority-${alerta.prioridad.toLowerCase()}`" aria-hidden="true"></span>
          <div class="alert-copy">
            <strong>{{ alerta.nombre }}</strong>
            <span>{{ alerta.descripcion }}</span>
          </div>
          <span class="priority-badge" :class="`priority-${alerta.prioridad.toLowerCase()}`">
            {{ alerta.prioridad }}
          </span>
          <button
            class="switch alert-switch"
            :class="{ enabled: preferencias.alertas[alerta.id] }"
            type="button"
            role="switch"
            :aria-checked="preferencias.alertas[alerta.id]"
            :aria-label="`${alerta.nombre}: ${preferencias.alertas[alerta.id] ? 'activada' : 'desactivada'}`"
            @click="cambiarAlerta(alerta.id)"
          >
            <span></span>
          </button>
        </article>
      </div>
    </section>

    <footer class="privacy-note">
      <span aria-hidden="true">▣</span>
      Tus preferencias se guardan en este navegador y puedes modificarlas cuando quieras.
    </footer>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'

const categorias = [
  {
    id: 'riesgos',
    nombre: 'Identificación y evaluación',
    icon: '⌕',
    descripcion: 'Nuevos riesgos, cambios de nivel y evaluaciones pendientes.',
    alertas: [
      { id: 'nuevo-riesgo', nombre: 'Nuevo riesgo identificado', descripcion: 'Cuando se registra un nuevo riesgo.', prioridad: 'Media', activa: true },
      { id: 'riesgo-critico', nombre: 'Riesgo de nivel crítico', descripcion: 'Cuando un riesgo alcanza un nivel crítico.', prioridad: 'Crítica', activa: true },
      { id: 'riesgo-alto', nombre: 'Riesgo de nivel alto', descripcion: 'Cuando se identifica un riesgo alto.', prioridad: 'Alta', activa: true },
      { id: 'cambio-nivel-riesgo', nombre: 'Cambio en el nivel de riesgo', descripcion: 'Cuando cambia la clasificación de un riesgo.', prioridad: 'Alta', activa: false },
      { id: 'riesgo-sin-evaluar', nombre: 'Riesgo sin evaluar', descripcion: 'Cuando un riesgo registrado todavía no tiene evaluación.', prioridad: 'Media', activa: true },
      { id: 'riesgo-pendiente-revision', nombre: 'Riesgo pendiente de revisión', descripcion: 'Cuando un riesgo necesita una nueva evaluación.', prioridad: 'Media', activa: false }
    ]
  },
  {
    id: 'activos',
    nombre: 'Activos tecnológicos',
    icon: '▣',
    descripcion: 'Registros, evaluaciones y cambios en los activos.',
    alertas: [
      { id: 'nuevo-activo', nombre: 'Nuevo activo registrado', descripcion: 'Cuando se agrega un activo tecnológico.', prioridad: 'Media', activa: true },
      { id: 'activo-sin-evaluar', nombre: 'Activo sin evaluar', descripcion: 'Cuando un activo no tiene evaluación de riesgos asociada.', prioridad: 'Media', activa: false },
      { id: 'vulnerabilidad', nombre: 'Vulnerabilidad identificada', descripcion: 'Cuando se detecta una vulnerabilidad en un activo.', prioridad: 'Crítica', activa: true },
      { id: 'activo-critico', nombre: 'Activo crítico identificado', descripcion: 'Cuando un activo es clasificado como crítico.', prioridad: 'Alta', activa: true },
      { id: 'cambio-activo', nombre: 'Cambio en la información del activo', descripcion: 'Cuando se modifican los datos de un activo.', prioridad: 'Baja', activa: false }
    ]
  },
  {
    id: 'tratamientos',
    nombre: 'Tratamiento de riesgos',
    icon: '↗',
    descripcion: 'Planes, fechas límite y acciones de mitigación.',
    alertas: [
      { id: 'nuevo-tratamiento', nombre: 'Nuevo tratamiento asignado', descripcion: 'Cuando se establece un plan de tratamiento.', prioridad: 'Media', activa: true },
      { id: 'tratamiento-proximo', nombre: 'Tratamiento próximo a vencer', descripcion: 'Cuando se acerca la fecha límite de una actividad.', prioridad: 'Alta', activa: true },
      { id: 'tratamiento-vencido', nombre: 'Tratamiento vencido', descripcion: 'Cuando una actividad supera su fecha de cumplimiento.', prioridad: 'Alta', activa: true },
      { id: 'tratamiento-completado', nombre: 'Tratamiento completado', descripcion: 'Cuando finaliza una acción de mitigación.', prioridad: 'Baja', activa: false },
      { id: 'riesgo-sin-tratamiento', nombre: 'Riesgo sin tratamiento', descripcion: 'Cuando un riesgo no tiene acciones definidas.', prioridad: 'Alta', activa: true },
      { id: 'tratamiento-aprobacion', nombre: 'Tratamiento pendiente de aprobación', descripcion: 'Cuando una acción requiere autorización.', prioridad: 'Media', activa: false }
    ]
  },
  {
    id: 'seguimiento',
    nombre: 'Seguimiento y control',
    icon: '◎',
    descripcion: 'Riesgo residual, controles y actividades de seguimiento.',
    alertas: [
      { id: 'riesgo-residual', nombre: 'Riesgo residual elevado', descripcion: 'Cuando el riesgo continúa alto después del tratamiento.', prioridad: 'Crítica', activa: true },
      { id: 'riesgo-reevaluacion', nombre: 'Riesgo que requiere reevaluación', descripcion: 'Cuando corresponde revisar nuevamente un riesgo.', prioridad: 'Media', activa: true },
      { id: 'control-ineficaz', nombre: 'Control ineficaz', descripcion: 'Cuando un control no reduce adecuadamente el riesgo.', prioridad: 'Alta', activa: true },
      { id: 'actividad-incumplida', nombre: 'Incumplimiento de una actividad', descripcion: 'Cuando una actividad de seguimiento no se completa.', prioridad: 'Alta', activa: true },
      { id: 'cambio-estado-riesgo', nombre: 'Cambio en el estado del riesgo', descripcion: 'Cuando cambia entre identificado, en tratamiento, mitigado o aceptado.', prioridad: 'Media', activa: false }
    ]
  },
  {
    id: 'administracion',
    nombre: 'Administración y seguridad',
    icon: '◇',
    descripcion: 'Cambios de acceso, configuración y seguridad del sistema.',
    alertas: [
      { id: 'nuevo-usuario', nombre: 'Nuevo usuario registrado', descripcion: 'Cuando se crea una cuenta de usuario.', prioridad: 'Media', activa: false },
      { id: 'cambio-permisos', nombre: 'Cambio de permisos', descripcion: 'Cuando se modifican los permisos de un usuario.', prioridad: 'Alta', activa: true },
      { id: 'inicio-sospechoso', nombre: 'Inicio de sesión sospechoso', descripcion: 'Cuando se detecta un acceso potencialmente inusual.', prioridad: 'Crítica', activa: true },
      { id: 'cambio-configuracion', nombre: 'Modificación de configuraciones', descripcion: 'Cuando cambian parámetros importantes del sistema.', prioridad: 'Alta', activa: true },
      { id: 'respaldo-fallido', nombre: 'Respaldo fallido', descripcion: 'Cuando falla un proceso de copia de seguridad.', prioridad: 'Crítica', activa: true }
    ]
  }
]

const canales = [
  { id: 'aplicacion', nombre: 'Dentro de la aplicación', descripcion: 'Avisos en tu centro de notificaciones.', icon: '▣', activo: true },
  { id: 'correo', nombre: 'Correo electrónico', descripcion: 'Envío al correo asociado a tu cuenta.', icon: '✉', activo: true },
  { id: 'push', nombre: 'Notificaciones push', descripcion: 'Avisos en tiempo real desde tu navegador.', icon: '◉', activo: false },
  { id: 'resumen', nombre: 'Resumen periódico', descripcion: 'Consolidado de alertas y novedades.', icon: '▤', activo: false }
]

const frecuencias = [
  { id: 'inmediata', nombre: 'Inmediata', descripcion: 'Recibe cada aviso al instante.', icon: '↗' },
  { id: 'diaria', nombre: 'Diaria', descripcion: 'Un resumen cada día.', icon: '☼' },
  { id: 'semanal', nombre: 'Semanal', descripcion: 'Un informe cada semana.', icon: '▦' }
]

const totalAlertas = categorias.reduce((total, categoria) => total + categoria.alertas.length, 0)
const usuario = (() => {
  try {
    return JSON.parse(localStorage.getItem('usuario') || '{}')
  } catch {
    return {}
  }
})()
const clavePreferencias = `grcia-alertas-${usuario.id || usuario.email || 'usuario'}`

function preferenciasIniciales() {
  const alertas = {}
  const canalPreferencias = {}
  categorias.forEach(categoria => categoria.alertas.forEach(alerta => {
    alertas[alerta.id] = alerta.activa
  }))
  canales.forEach(canal => {
    canalPreferencias[canal.id] = canal.activo
  })
  return { alertas, canales: canalPreferencias, frecuencia: 'diaria' }
}

function cargarPreferencias() {
  const iniciales = preferenciasIniciales()
  try {
    const guardadas = JSON.parse(localStorage.getItem(clavePreferencias) || 'null')
    if (!guardadas || typeof guardadas !== 'object') return iniciales
    const frecuenciaValida = frecuencias.some(option => option.id === guardadas.frecuencia)
    return {
      alertas: { ...iniciales.alertas, ...(guardadas.alertas || {}) },
      canales: { ...iniciales.canales, ...(guardadas.canales || {}) },
      frecuencia: frecuenciaValida ? guardadas.frecuencia : iniciales.frecuencia
    }
  } catch {
    return iniciales
  }
}

const preferencias = ref(cargarPreferencias())
const categoriaActual = ref(categorias[0].id)
const mensaje = ref('')
const errorGuardado = ref(false)

const categoriaSeleccionada = computed(() =>
  categorias.find(categoria => categoria.id === categoriaActual.value) || categorias[0]
)
const totalActivas = computed(() =>
  Object.values(preferencias.value.alertas).filter(Boolean).length
)
const totalCanalesActivos = computed(() =>
  Object.values(preferencias.value.canales).filter(Boolean).length
)
const porcentajeActivas = computed(() => Math.round((totalActivas.value / totalAlertas) * 100))
const todasActivas = computed(() =>
  categoriaSeleccionada.value.alertas.every(alerta => preferencias.value.alertas[alerta.id])
)

function alertasActivasCategoria(id) {
  const categoria = categorias.find(item => item.id === id)
  return categoria
    ? categoria.alertas.filter(alerta => preferencias.value.alertas[alerta.id]).length
    : 0
}

function marcarCambios() {
  mensaje.value = 'Tienes cambios sin guardar.'
  errorGuardado.value = false
}

function cambiarAlerta(id) {
  preferencias.value.alertas[id] = !preferencias.value.alertas[id]
  marcarCambios()
}

function cambiarCanal(id) {
  preferencias.value.canales[id] = !preferencias.value.canales[id]
  marcarCambios()
}

function cambiarFrecuencia(id) {
  preferencias.value.frecuencia = id
  marcarCambios()
}

function alternarCategoria() {
  const activar = !todasActivas.value
  categoriaSeleccionada.value.alertas.forEach(alerta => {
    preferencias.value.alertas[alerta.id] = activar
  })
  marcarCambios()
}

function guardarPreferencias() {
  try {
    localStorage.setItem(clavePreferencias, JSON.stringify(preferencias.value))
    mensaje.value = 'Preferencias guardadas en este navegador.'
    errorGuardado.value = false
  } catch {
    mensaje.value = 'No fue posible guardar los cambios. Revisa el almacenamiento de tu navegador.'
    errorGuardado.value = true
  }
}
</script>

<style scoped>
.alerts-page {
  min-height: 100vh;
  padding: 34px 36px 28px;
  background: #f4f7f5;
  color: #24352d;
}

.alerts-page * {
  box-sizing: border-box;
}

.page-heading {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
  margin-bottom: 22px;
}

.eyebrow {
  color: #16875e;
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 1.4px;
}

.page-heading h1 {
  margin: 7px 0 5px;
  color: #20352b;
  font-size: 28px;
  letter-spacing: -0.7px;
}

.page-heading p,
.section-heading p,
.alerts-heading p,
.alert-list-heading p {
  margin: 0;
  color: #7c8982;
  font-size: 12px;
  line-height: 1.55;
}

.save-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 9px;
  min-height: 42px;
  padding: 0 16px;
  border: 0;
  border-radius: 9px;
  background: #16875e;
  color: #fff;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
  transition: background 0.2s, transform 0.2s;
}

.save-button:hover {
  transform: translateY(-1px);
  background: #117451;
}

.save-button:focus-visible,
.switch:focus-visible,
.category-tab:focus-visible,
.frequency-option:focus-visible,
.bulk-button:focus-visible {
  outline: 3px solid rgba(22, 135, 94, 0.28);
  outline-offset: 2px;
}

.save-message {
  margin: -7px 0 16px;
  color: #16875e;
  font-size: 12px;
}

.save-message.error {
  color: #b83a2e;
}

.overview-card,
.settings-card,
.alerts-card {
  border: 1px solid #e6ece8;
  border-radius: 13px;
  background: #fff;
  box-shadow: 0 4px 18px rgba(33, 58, 44, 0.035);
}

.overview-card {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-bottom: 18px;
  padding: 15px 20px;
}

.overview-icon,
.section-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  flex: 0 0 auto;
  width: 40px;
  height: 40px;
  border-radius: 11px;
  background: #e7f5ee;
  color: #16875e;
  font-size: 21px;
}

.overview-copy {
  display: flex;
  flex: 1;
  flex-direction: column;
  gap: 2px;
}

.overview-copy strong {
  color: #263b30;
  font-size: 14px;
}

.overview-copy span {
  color: #89958e;
  font-size: 11px;
}

.overview-progress {
  width: 155px;
  color: #34483b;
  font-size: 12px;
  font-weight: 700;
  text-align: right;
}

.overview-progress small {
  color: #9aa59f;
  font-size: 10px;
  font-weight: 500;
}

.progress-track {
  height: 5px;
  margin-top: 6px;
  overflow: hidden;
  border-radius: 5px;
  background: #edf2ef;
}

.progress-track span {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: #269b75;
  transition: width 0.2s ease;
}

.settings-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.15fr) minmax(310px, 0.85fr);
  gap: 18px;
  margin-bottom: 18px;
}

.settings-card {
  padding: 20px;
}

.section-heading {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 15px;
}

.section-heading h2,
.alerts-heading h2 {
  margin: 0 0 4px;
  color: #263b30;
  font-size: 16px;
}

.section-icon {
  width: 36px;
  height: 36px;
  font-size: 18px;
}

.frequency-icon {
  background: #f1edfc;
  color: #7862b2;
}

.channel-list {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  column-gap: 18px;
}

.channel-item {
  display: flex;
  min-width: 0;
  align-items: center;
  gap: 10px;
  padding: 12px 0;
  border-top: 1px solid #eef2ef;
}

.channel-icon {
  display: flex;
  flex: 0 0 auto;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  border-radius: 9px;
  background: #f4f7f5;
  color: #527166;
  font-size: 17px;
}

.channel-copy,
.alert-copy,
.frequency-copy {
  display: flex;
  min-width: 0;
  flex: 1;
  flex-direction: column;
  gap: 3px;
}

.channel-copy strong,
.alert-copy strong {
  color: #34483b;
  font-size: 11px;
  font-weight: 700;
}

.channel-copy span,
.alert-copy span {
  color: #89958e;
  font-size: 10px;
  line-height: 1.45;
}

.switch {
  position: relative;
  flex: 0 0 auto;
  width: 36px;
  height: 21px;
  padding: 0;
  border: 0;
  border-radius: 20px;
  background: #d7dfda;
  cursor: pointer;
  transition: background 0.2s;
}

.switch span {
  position: absolute;
  top: 3px;
  left: 3px;
  width: 15px;
  height: 15px;
  border-radius: 50%;
  background: #fff;
  box-shadow: 0 1px 3px rgba(30, 50, 40, 0.2);
  transition: transform 0.2s;
}

.switch.enabled {
  background: #16875e;
}

.switch.enabled span {
  transform: translateX(15px);
}

.frequency-options {
  display: grid;
  gap: 7px;
}

.frequency-option {
  display: flex;
  align-items: center;
  gap: 10px;
  min-height: 49px;
  padding: 8px 10px;
  border: 1px solid #e8eeea;
  border-radius: 9px;
  background: #fff;
  color: #34483b;
  text-align: left;
  cursor: pointer;
  transition: border 0.2s, background 0.2s;
}

.frequency-option.selected {
  border-color: #a9d8c4;
  background: #f5fbf7;
}

.radio-mark {
  display: grid;
  flex: 0 0 auto;
  width: 15px;
  height: 15px;
  place-items: center;
  border: 1.5px solid #bdc9c1;
  border-radius: 50%;
}

.selected .radio-mark {
  border-color: #16875e;
}

.selected .radio-mark::after {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #16875e;
  content: "";
}

.frequency-copy strong {
  font-size: 11px;
}

.frequency-copy small {
  color: #89958e;
  font-size: 10px;
}

.frequency-symbol {
  margin-left: auto;
  color: #82948a;
  font-size: 17px;
}

.priority-note {
  display: flex;
  gap: 8px;
  margin: 12px 0 0;
  color: #83631a;
  font-size: 10px;
  line-height: 1.5;
}

.priority-note > span {
  display: flex;
  flex: 0 0 auto;
  align-items: center;
  justify-content: center;
  width: 16px;
  height: 16px;
  border-radius: 50%;
  background: #fff3d4;
  font-weight: 800;
}

.alerts-card {
  overflow: hidden;
}

.alerts-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 20px 22px 16px;
}

.alerts-heading .eyebrow {
  display: inline-block;
  margin-bottom: 5px;
  font-size: 9px;
}

.alerts-heading h2 {
  font-size: 17px;
}

.active-count {
  padding: 6px 10px;
  border-radius: 20px;
  background: #eaf6ef;
  color: #287451;
  font-size: 10px;
  font-weight: 700;
  white-space: nowrap;
}

.category-tabs {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 7px;
  padding: 0 22px 17px;
  border-bottom: 1px solid #edf1ee;
}

.category-tab {
  display: flex;
  min-width: 0;
  align-items: center;
  gap: 7px;
  min-height: 40px;
  padding: 7px 9px;
  border: 1px solid #e9eeeb;
  border-radius: 8px;
  background: #fff;
  color: #687970;
  font-family: inherit;
  font-size: 10px;
  font-weight: 600;
  text-align: left;
  cursor: pointer;
  transition: background 0.2s, border 0.2s, color 0.2s;
}

.category-tab.selected {
  border-color: #badfce;
  background: #f0f8f3;
  color: #176f50;
}

.category-tab > span:nth-child(2) {
  overflow: hidden;
  text-overflow: ellipsis;
}

.category-icon {
  flex: 0 0 auto;
  font-size: 14px;
}

.category-tab small {
  margin-left: auto;
  color: #8a9a91;
  font-size: 9px;
}

.alert-list {
  padding: 17px 22px 8px;
}

.alert-list-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 15px;
  margin-bottom: 8px;
}

.alert-list-heading h3 {
  margin: 0 0 3px;
  color: #34483b;
  font-size: 13px;
}

.alert-list-heading p {
  font-size: 10px;
}

.bulk-button {
  padding: 7px 10px;
  border: 1px solid #dce8e0;
  border-radius: 7px;
  background: #fff;
  color: #287451;
  font-family: inherit;
  font-size: 10px;
  font-weight: 700;
  white-space: nowrap;
  cursor: pointer;
}

.bulk-button:hover {
  background: #f3f8f4;
}

.alert-row {
  display: flex;
  align-items: center;
  gap: 11px;
  min-height: 58px;
  border-top: 1px solid #eef2ef;
}

.alert-status-dot {
  flex: 0 0 auto;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #95a39b;
}

.alert-status-dot.priority-crítica {
  background: #cf5148;
  box-shadow: 0 0 0 3px #fcebea;
}

.alert-status-dot.priority-alta {
  background: #df8b3c;
}

.alert-status-dot.priority-media {
  background: #c4a349;
}

.alert-copy {
  gap: 2px;
}

.priority-badge {
  min-width: 48px;
  padding: 4px 7px;
  border-radius: 5px;
  font-size: 9px;
  font-weight: 700;
  text-align: center;
}

.priority-badge.priority-crítica {
  background: #fff0ef;
  color: #b83a2e;
}

.priority-badge.priority-alta {
  background: #fff4e8;
  color: #a9661c;
}

.priority-badge.priority-media {
  background: #fff9e8;
  color: #8d741e;
}

.priority-badge.priority-baja {
  background: #f0f3f1;
  color: #697970;
}

.privacy-note {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 14px 4px 0;
  color: #89958e;
  font-size: 10px;
}

.privacy-note span {
  color: #16875e;
  font-size: 14px;
}

@media (max-width: 1100px) {
  .category-tabs {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }

  .settings-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 700px) {
  .alerts-page {
    padding: 20px 16px;
  }

  .page-heading h1 {
    font-size: 24px;
  }

  .save-button {
    width: 100%;
  }

  .overview-card {
    padding: 13px;
  }

  .overview-progress {
    width: 94px;
  }

  .settings-card {
    padding: 16px;
  }

  .channel-list {
    grid-template-columns: 1fr;
  }

  .category-tabs {
    display: flex;
    overflow-x: auto;
    padding-right: 16px;
    padding-left: 16px;
    scrollbar-width: thin;
  }

  .category-tab {
    flex: 0 0 auto;
    max-width: 210px;
  }

  .alerts-heading,
  .alert-list {
    padding-right: 16px;
    padding-left: 16px;
  }

  .alert-row {
    gap: 8px;
  }

  .alert-copy span {
    font-size: 9px;
  }

  .priority-badge {
    min-width: 0;
    padding: 4px 5px;
  }
}
</style>
