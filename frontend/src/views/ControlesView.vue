
<template>
  <div class="controls-page">

    <!-- ENCABEZADO -->
    <header class="page-heading">
      <div>
        <span class="eyebrow">CLARA IA · SEGURIDAD Y CUMPLIMIENTO</span>
        <h1>Controles de seguridad</h1>
        <p>
          Catálogo completo del Anexo A de ISO/IEC 27001:2022 (93 controles).
          Son los controles con los que se tratan los riesgos evaluados bajo
          ISO/IEC 27005:2022 y forman tu Declaración de Aplicabilidad.
        </p>
      </div>

      <div class="header-actions">
        <button
          class="btn-secondary"
          @click="restablecerCatalogo"
          :disabled="cargando || guardando"
        >
          ↺ Restablecer
        </button>

        <button class="btn-secondary" @click="exportarCSV">
          ↓ Exportar
        </button>

        <button
          class="btn-primary"
          @click="abrirNuevo"
          :disabled="cargando"
        >
          ＋ Registrar control
        </button>
      </div>
    </header>

    <!-- MENSAJE DE ERROR -->
    <div v-if="errorCarga" class="error-message">
      <strong>No fue posible cargar los controles.</strong>
      <p>{{ errorCarga }}</p>
      <button class="btn-secondary" @click="cargarControles">
        Reintentar
      </button>
    </div>

    <!-- INDICADORES -->
    <section class="stats-grid">

      <article class="stat-card">
        <div class="stat-top">
          <span>Total de controles</span>
          <div class="stat-icon blue">▤</div>
        </div>
        <strong>{{ controles.length }}</strong>
        <small>
          {{ totalAplicables }} aplicables ·
          {{ contarEstado('No aplica') }} no aplican
        </small>
      </article>

      <article class="stat-card">
        <div class="stat-top">
          <span>Implementados</span>
          <div class="stat-icon green">✓</div>
        </div>
        <strong>{{ contarEstado('Implementado') }}</strong>
        <small>Controles implementados</small>
      </article>

      <article class="stat-card">
        <div class="stat-top">
          <span>En implementación</span>
          <div class="stat-icon orange">◷</div>
        </div>
        <strong>{{ contarEstado('En implementación') }}</strong>
        <small>Controles en proceso</small>
      </article>

      <article class="stat-card">
        <div class="stat-top">
          <span>Pendientes</span>
          <div class="stat-icon red">!</div>
        </div>
        <strong>{{ contarEstado('Pendiente') }}</strong>
        <small>Requieren atención</small>
      </article>

    </section>

    <!-- PROGRESO -->
    <section class="progress-card">
      <div class="progress-header">
        <div>
          <h3>Estado general de implementación</h3>
          <p>
            Porcentaje sobre los controles que aplican a tu organización.
          </p>
        </div>
        <strong>{{ porcentajeImplementado }}%</strong>
      </div>

      <div class="progress-track">
        <div
          class="progress-fill"
          :style="{ width: porcentajeImplementado + '%' }"
        ></div>
      </div>

      <div class="progress-legend">
        <span><i class="dot green-dot"></i> Implementados</span>
        <span><i class="dot orange-dot"></i> En implementación</span>
        <span><i class="dot red-dot"></i> Pendientes</span>
        <span><i class="dot gray-dot"></i> No aplican</span>
      </div>
    </section>

    <!-- CATEGORÍAS -->
    <section class="categories-section">
      <div class="section-heading">
        <div>
          <h2>Categorías de controles</h2>
          <p>Organización según el Anexo A de ISO/IEC 27001:2022.</p>
        </div>
      </div>

      <div class="categories-grid">
        <button
          v-for="categoria in categorias"
          :key="categoria.nombre"
          class="category-card"
          :class="{ selected: filtroCategoria === categoria.nombre }"
          @click="seleccionarCategoria(categoria.nombre)"
        >
          <div class="category-icon" :class="categoria.color">
            {{ categoria.icono }}
          </div>

          <div class="category-info">
            <strong>{{ categoria.nombre }}</strong>
            <span>
              {{ contarCategoria(categoria.nombre) }} controles registrados
            </span>
          </div>

          <span class="category-arrow">›</span>
        </button>
      </div>
    </section>

    <!-- CATÁLOGO -->
    <section class="catalog-section">

      <div class="catalog-heading">
        <div>
          <h2>Catálogo de controles</h2>
          <p>
            Consulta y gestiona el estado de implementación de tus controles.
          </p>
        </div>

        <span class="result-count">
          {{ controlesFiltrados.length }} resultados
        </span>
      </div>

      <!-- FILTROS -->
      <div class="filters">

        <div class="search-box">
          <span>⌕</span>
          <input
            v-model="busqueda"
            type="text"
            placeholder="Buscar por código, nombre o descripción..."
          />
        </div>

        <select v-model="filtroCategoria">
          <option value="">Todas las categorías</option>
          <option
            v-for="cat in categorias"
            :key="cat.nombre"
            :value="cat.nombre"
          >
            {{ cat.nombre }}
          </option>
        </select>

        <select v-model="filtroEstado">
          <option value="">Todos los estados</option>
          <option
            v-for="estado in estadosFiltro"
            :key="estado"
            :value="estado"
          >
            {{ estado === 'En implementación' ? 'En ejecución' : estado }}
          </option>
        </select>

      </div>

      <!-- CARGANDO -->
      <div v-if="cargando" class="loading-state">
        <div class="loading-spinner"></div>
        <p>Cargando controles de seguridad...</p>
      </div>

      <!-- TABLA -->
      <div v-else class="table-container">
        <table>
          <thead>
            <tr>
              <th>CÓDIGO</th>
              <th>CONTROL DE SEGURIDAD</th>
              <th>CATEGORÍA</th>
              <th>ESTADO</th>
              <th>ACCIONES</th>
            </tr>
          </thead>

          <tbody>
            <tr
              v-for="control in controlesVisibles"
              :key="control.id"
            >
              <td>
                <span class="control-code">
                  {{ control.codigo }}
                </span>
              </td>

              <td>
                <div class="control-name">
                  <strong>{{ control.nombre }}</strong>
                  <small>{{ control.descripcion }}</small>
                </div>
              </td>

              <td>
                <span class="category-tag">
                  {{ control.categoria }}
                </span>
              </td>

              <td>
                <span
                  class="status-tag"
                  :class="claseEstado(control.estado)"
                >
                  {{
                    control.estado === 'En implementación'
                      ? 'En ejecución'
                      : control.estado
                  }}
                </span>
              </td>

              <td>
                <select
                  class="estado-select"
                  :value="estados.includes(control.estado)
                    ? control.estado
                    : 'Pendiente'"
                  :disabled="guardando"
                  @change="cambiarEstado(control, $event.target.value)"
                >
                  <option value="Pendiente">Pendiente</option>
                  <option value="En implementación">En ejecución</option>
                  <option value="Implementado">Implementado</option>
                  <option value="No aplica">No aplica</option>
                </select>
              </td>
            </tr>

            <tr v-if="controlesFiltrados.length === 0">
              <td colspan="5" class="empty-state">
                <div>⌕</div>
                <strong>No se encontraron controles</strong>
                <p>Intenta cambiar los filtros.</p>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div
        v-if="!cargando && controlesFiltrados.length > 0"
        class="table-footer"
      >
        <span>
          Mostrando {{ controlesVisibles.length }}
          de {{ controlesFiltrados.length }} controles
        </span>

        <button
          v-if="controlesVisibles.length < controlesFiltrados.length"
          class="btn-secondary"
          @click="limite += 25"
        >
          Mostrar más
        </button>
      </div>

    </section>

    <!-- MODAL REGISTRAR CONTROL -->
    <div
      v-if="mostrarFormulario"
      class="modal-overlay"
      @click.self="cerrarFormulario"
    >
      <div class="modal-content">

        <div class="modal-header">
          <div>
            <span class="eyebrow">CLARA IA · CATÁLOGO</span>
            <h2>Registrar control</h2>
            <p>Completa la información del control de seguridad.</p>
          </div>

          <button class="close-btn" @click="cerrarFormulario">
            ×
          </button>
        </div>

        <form @submit.prevent="guardarControl">

          <div class="form-grid">

            <div class="form-group">
              <label>Código del control *</label>
              <input
                v-model.trim="formulario.codigo"
                required
                placeholder="Ej. 8.5"
              />
            </div>

            <div class="form-group">
              <label>Norma de referencia</label>
              <select v-model="formulario.norma">
                <option
                  v-for="norma in normas"
                  :key="norma"
                  :value="norma"
                >
                  {{ norma }}
                </option>
              </select>
            </div>

            <div class="form-group full-width">
              <label>Nombre del control *</label>
              <input
                v-model.trim="formulario.nombre"
                required
                placeholder="Nombre del control"
              />
            </div>

            <div class="form-group full-width">
              <label>Descripción *</label>
              <textarea
                v-model.trim="formulario.descripcion"
                required
                rows="3"
                placeholder="Describe el objetivo y alcance del control..."
              ></textarea>
            </div>

            <div class="form-group">
              <label>Categoría *</label>
              <select v-model="formulario.categoria" required>
                <option value="" disabled>
                  Seleccionar categoría
                </option>
                <option
                  v-for="cat in categorias"
                  :key="cat.nombre"
                  :value="cat.nombre"
                >
                  {{ cat.nombre }}
                </option>
              </select>
            </div>

            <div class="form-group">
              <label>Estado de implementación</label>
              <select v-model="formulario.estado">
                <option value="Pendiente">Pendiente</option>
                <option value="En implementación">En ejecución</option>
                <option value="Implementado">Implementado</option>
                <option value="No aplica">No aplica</option>
              </select>
            </div>

            <div class="form-group">
              <label>Fecha de implementación</label>
              <input v-model="formulario.fecha" type="date" />
            </div>

            <div class="form-group full-width">
              <label>Observaciones</label>
              <textarea
                v-model.trim="formulario.observaciones"
                rows="2"
                placeholder="Información adicional..."
              ></textarea>
            </div>

          </div>

          <div class="modal-footer">
            <button
              type="button"
              class="btn-secondary"
              @click="cerrarFormulario"
            >
              Cancelar
            </button>

            <button
              type="submit"
              class="btn-primary"
              :disabled="guardando"
            >
              {{ guardando ? 'Guardando...' : 'Registrar control' }}
            </button>
          </div>

        </form>
      </div>
    </div>

  </div>
</template>

<script setup>
import { computed, ref, watch, onMounted } from 'vue'

// ======================================
// CONSTANTES
// ======================================

const NORMA_BASE = 'ISO/IEC 27001:2022 (Anexo A)'

const API_BASE = 'http://localhost:4000/controles-seguridad'

const normas = [
  NORMA_BASE,
  'ISO/IEC 27002:2022',
  'Política interna / otra'
]

const estados = [
  'Implementado',
  'En implementación',
  'Pendiente',
  'No aplica'
]

const estadosFiltro = [
  'Implementado',
  'En implementación',
  'Pendiente',
  'No aplica'
]

const categorias = [
  { nombre: 'Organizacional', icono: '▤', color: 'blue' },
  { nombre: 'Personas', icono: '♙', color: 'purple' },
  { nombre: 'Físico', icono: '▣', color: 'orange' },
  { nombre: 'Tecnológico', icono: '⌘', color: 'green' }
]

const categoriaPorGrupo = {
  '5': 'Organizacional',
  '6': 'Personas',
  '7': 'Físico',
  '8': 'Tecnológico'
}

// ======================================
// ANEXO A ISO/IEC 27001:2022
// 93 CONTROLES
// ======================================

const ANEXO_A = [

  // 5. ORGANIZACIONALES (37)

  ['5.1', 'Políticas de seguridad de la información', 'Definir, aprobar, publicar y revisar periódicamente la política general y las políticas específicas de seguridad de la información.'],
  ['5.2', 'Roles y responsabilidades de seguridad de la información', 'Definir y asignar los roles y responsabilidades de seguridad según las necesidades de la organización.'],
  ['5.3', 'Segregación de funciones', 'Separar las funciones y áreas de responsabilidad en conflicto para reducir el riesgo de fraude y uso indebido.'],
  ['5.4', 'Responsabilidades de la dirección', 'Exigir que la dirección haga que todo el personal aplique la seguridad según las políticas y procedimientos establecidos.'],
  ['5.5', 'Contacto con las autoridades', 'Establecer y mantener contacto con las autoridades pertinentes para reportar incidentes y atender requisitos legales.'],
  ['5.6', 'Contacto con grupos de interés especial', 'Mantener contacto con foros y asociaciones profesionales de seguridad para conocer buenas prácticas y amenazas.'],
  ['5.7', 'Inteligencia de amenazas', 'Recopilar y analizar información sobre amenazas para generar inteligencia que apoye las decisiones de seguridad.'],
  ['5.8', 'Seguridad de la información en la gestión de proyectos', 'Integrar la seguridad de la información en la gestión de todos los proyectos.'],
  ['5.9', 'Inventario de información y otros activos asociados', 'Elaborar y mantener un inventario de la información y los activos asociados, con sus propietarios.'],
  ['5.10', 'Uso aceptable de la información y otros activos', 'Identificar, documentar e implementar reglas para el uso aceptable y el manejo de la información y los activos.'],
  ['5.11', 'Devolución de activos', 'Asegurar que el personal y los terceros devuelvan los activos de la organización al terminar su vínculo.'],
  ['5.12', 'Clasificación de la información', 'Clasificar la información según su confidencialidad, integridad, disponibilidad y los requisitos de las partes interesadas.'],
  ['5.13', 'Etiquetado de la información', 'Etiquetar la información de acuerdo con el esquema de clasificación adoptado por la organización.'],
  ['5.14', 'Transferencia de información', 'Establecer reglas, procedimientos o acuerdos para proteger todos los tipos de transferencia de información.'],
  ['5.15', 'Control de acceso', 'Establecer reglas para controlar el acceso físico y lógico a la información y otros activos asociados.'],
  ['5.16', 'Gestión de identidades', 'Gestionar el ciclo de vida completo de las identidades de los usuarios.'],
  ['5.17', 'Información de autenticación', 'Controlar la asignación y gestión de la información de autenticación, e instruir al personal sobre su manejo seguro.'],
  ['5.18', 'Derechos de acceso', 'Asignar, revisar, modificar y retirar los derechos de acceso según la política de control de acceso.'],
  ['5.19', 'Seguridad en las relaciones con proveedores', 'Definir procesos para gestionar los riesgos de seguridad asociados al uso de productos y servicios de proveedores.'],
  ['5.20', 'Seguridad en los acuerdos con proveedores', 'Establecer y acordar con cada proveedor los requisitos de seguridad de la información pertinentes.'],
  ['5.21', 'Seguridad en la cadena de suministro de las TIC', 'Gestionar los riesgos de seguridad asociados a la cadena de suministro de productos y servicios TIC.'],
  ['5.22', 'Seguimiento, revisión y gestión de cambios de servicios de proveedores', 'Monitorear y revisar regularmente las prácticas de seguridad de los proveedores y los cambios en sus servicios.'],
  ['5.23', 'Seguridad en el uso de servicios en la nube', 'Establecer procesos para la adquisición, uso, gestión y salida de los servicios en la nube.'],
  ['5.24', 'Planificación y preparación de la gestión de incidentes', 'Planificar la gestión de incidentes definiendo procesos, roles y responsabilidades.'],
  ['5.25', 'Evaluación y decisión sobre eventos de seguridad', 'Evaluar los eventos de seguridad y decidir si deben clasificarse como incidentes.'],
  ['5.26', 'Respuesta a incidentes de seguridad', 'Responder a los incidentes de seguridad conforme a los procedimientos documentados.'],
  ['5.27', 'Aprendizaje de los incidentes de seguridad', 'Usar el conocimiento obtenido de los incidentes para fortalecer los controles existentes.'],
  ['5.28', 'Recolección de evidencias', 'Establecer procedimientos para identificar, recolectar y preservar evidencias de eventos de seguridad.'],
  ['5.29', 'Seguridad durante una interrupción', 'Planificar cómo mantener la seguridad de la información en un nivel adecuado durante una interrupción.'],
  ['5.30', 'Preparación de las TIC para la continuidad del negocio', 'Planificar, implementar y probar la preparación de las TIC según los objetivos de continuidad y recuperación.'],
  ['5.31', 'Requisitos legales, estatutarios, regulatorios y contractuales', 'Identificar, documentar y mantener actualizados los requisitos aplicables a la seguridad de la información.'],
  ['5.32', 'Derechos de propiedad intelectual', 'Implementar procedimientos para proteger los derechos de propiedad intelectual.'],
  ['5.33', 'Protección de registros', 'Proteger los registros contra pérdida, destrucción, falsificación, acceso no autorizado y divulgación.'],
  ['5.34', 'Privacidad y protección de datos personales', 'Identificar y cumplir los requisitos de privacidad y protección de datos personales, por ejemplo la Ley 1581 de 2012 en Colombia.'],
  ['5.35', 'Revisión independiente de la seguridad de la información', 'Revisar de forma independiente y planificada el enfoque de gestión de la seguridad de la información.'],
  ['5.36', 'Cumplimiento de políticas, reglas y normas de seguridad', 'Revisar regularmente el cumplimiento de las políticas, reglas y normas de seguridad de la organización.'],
  ['5.37', 'Procedimientos operativos documentados', 'Documentar los procedimientos operativos y ponerlos a disposición del personal que los necesita.'],

  // 6. PERSONAS (8)

  ['6.1', 'Selección de personal', 'Verificar los antecedentes de los candidatos antes de su vinculación y de forma continua, conforme a la ley y la ética.'],
  ['6.2', 'Términos y condiciones de empleo', 'Incluir en los contratos las responsabilidades de seguridad del personal y de la organización.'],
  ['6.3', 'Concientización, educación y formación en seguridad', 'Capacitar al personal y a las partes interesadas con formación y actualizaciones periódicas en seguridad de la información.'],
  ['6.4', 'Proceso disciplinario', 'Formalizar y comunicar un proceso disciplinario para quienes incumplan las políticas de seguridad.'],
  ['6.5', 'Responsabilidades tras la terminación o cambio de empleo', 'Definir y comunicar las responsabilidades de seguridad que siguen vigentes después de una desvinculación o cambio de cargo.'],
  ['6.6', 'Acuerdos de confidencialidad o no divulgación', 'Identificar, documentar, revisar y firmar acuerdos de confidencialidad que reflejen las necesidades de protección de la información.'],
  ['6.7', 'Trabajo remoto', 'Implementar medidas de seguridad cuando el personal trabaja de forma remota.'],
  ['6.8', 'Notificación de eventos de seguridad de la información', 'Proporcionar un mecanismo para que el personal reporte oportunamente eventos observados o sospechados.'],

  // 7. FÍSICOS (14)

  ['7.1', 'Perímetros de seguridad física', 'Definir y usar perímetros de seguridad para proteger las áreas que contienen información y activos.'],
  ['7.2', 'Ingreso físico', 'Proteger las áreas seguras mediante controles de entrada y puntos de acceso adecuados.'],
  ['7.3', 'Seguridad de oficinas, salas e instalaciones', 'Diseñar e implementar seguridad física en oficinas, salas e instalaciones.'],
  ['7.4', 'Monitoreo de la seguridad física', 'Monitorear continuamente las instalaciones para detectar accesos físicos no autorizados.'],
  ['7.5', 'Protección contra amenazas físicas y ambientales', 'Diseñar medidas de protección contra amenazas como incendios, inundaciones y otros desastres.'],
  ['7.6', 'Trabajo en áreas seguras', 'Diseñar e implementar medidas de seguridad para el trabajo dentro de las áreas seguras.'],
  ['7.7', 'Escritorio y pantalla limpios', 'Definir reglas de escritorio limpio para documentos y medios, y de pantalla limpia para los equipos.'],
  ['7.8', 'Ubicación y protección de equipos', 'Ubicar y proteger los equipos para reducir los riesgos de amenazas ambientales y accesos no autorizados.'],
  ['7.9', 'Seguridad de los activos fuera de las instalaciones', 'Proteger los activos que se encuentran fuera de las instalaciones de la organización.'],
  ['7.10', 'Medios de almacenamiento', 'Gestionar los medios de almacenamiento durante su ciclo de vida: adquisición, uso, transporte y eliminación.'],
  ['7.11', 'Servicios de apoyo', 'Proteger las instalaciones contra fallos de energía y otras interrupciones de los servicios de apoyo.'],
  ['7.12', 'Seguridad del cableado', 'Proteger los cables de energía y de datos contra interceptación, interferencia o daños.'],
  ['7.13', 'Mantenimiento de equipos', 'Mantener correctamente los equipos para asegurar su disponibilidad, integridad y confidencialidad.'],
  ['7.14', 'Eliminación o reutilización segura de equipos', 'Verificar que los datos y el software licenciado se eliminen antes de desechar o reutilizar un equipo.'],

  // 8. TECNOLÓGICOS (34)

  ['8.1', 'Dispositivos de usuario final', 'Proteger la información almacenada, procesada o accesible desde dispositivos de usuario final.'],
  ['8.2', 'Derechos de acceso privilegiados', 'Restringir y gestionar la asignación y el uso de los derechos de acceso privilegiados.'],
  ['8.3', 'Restricción de acceso a la información', 'Restringir el acceso a la información y a otros activos según la política de control de acceso.'],
  ['8.4', 'Acceso al código fuente', 'Gestionar adecuadamente el acceso de lectura y escritura al código fuente, las herramientas de desarrollo y las bibliotecas.'],
  ['8.5', 'Autenticación segura', 'Implementar tecnologías y procedimientos de autenticación seguros de acuerdo con las restricciones de acceso.'],
  ['8.6', 'Gestión de la capacidad', 'Monitorear y ajustar el uso de los recursos según los requisitos de capacidad actuales y esperados.'],
  ['8.7', 'Protección contra malware', 'Implementar protección contra software malicioso apoyada en la concientización de los usuarios.'],
  ['8.8', 'Gestión de vulnerabilidades técnicas', 'Obtener información sobre vulnerabilidades técnicas, evaluar la exposición y adoptar medidas apropiadas.'],
  ['8.9', 'Gestión de la configuración', 'Establecer, documentar, implementar, monitorear y revisar las configuraciones de seguridad de hardware, software y redes.'],
  ['8.10', 'Eliminación de información', 'Eliminar la información almacenada en sistemas y dispositivos cuando ya no sea necesaria.'],
  ['8.11', 'Enmascaramiento de datos', 'Enmascarar los datos según la política de control de acceso y los requisitos del negocio y de la legislación.'],
  ['8.12', 'Prevención de fuga de datos', 'Aplicar medidas de prevención de fuga de datos en sistemas, redes y dispositivos que manejan información sensible.'],
  ['8.13', 'Copias de seguridad de la información', 'Mantener copias de seguridad de la información, el software y los sistemas, y probarlas periódicamente.'],
  ['8.14', 'Redundancia de las instalaciones de procesamiento de información', 'Implementar redundancia suficiente para cumplir los requisitos de disponibilidad.'],
  ['8.15', 'Registro de actividades', 'Generar, almacenar, proteger y analizar registros de actividades, excepciones, fallos y otros eventos relevantes.'],
  ['8.16', 'Actividades de monitoreo', 'Monitorear redes, sistemas y aplicaciones para detectar comportamientos anómalos y posibles incidentes.'],
  ['8.17', 'Sincronización de relojes', 'Sincronizar los relojes de los sistemas de procesamiento de información con fuentes de tiempo aprobadas.'],
  ['8.18', 'Uso de programas utilitarios privilegiados', 'Restringir y controlar estrictamente el uso de programas utilitarios capaces de evadir los controles de seguridad.'],
  ['8.19', 'Instalación de software en sistemas operativos', 'Implementar procedimientos para gestionar de forma segura la instalación de software en sistemas operativos.'],
  ['8.20', 'Seguridad de redes', 'Asegurar, gestionar y controlar las redes y los dispositivos de red para proteger la información.'],
  ['8.21', 'Seguridad de los servicios de red', 'Identificar, implementar y monitorear los mecanismos de seguridad y los niveles de servicio de los servicios de red.'],
  ['8.22', 'Segregación de redes', 'Segregar los grupos de servicios de información, usuarios y sistemas en las redes de la organización.'],
  ['8.23', 'Filtrado web', 'Gestionar el acceso a sitios web externos para reducir la exposición a contenido malicioso.'],
  ['8.24', 'Uso de criptografía', 'Definir e implementar reglas para el uso efectivo de la criptografía y la gestión de claves criptográficas.'],
  ['8.25', 'Ciclo de vida de desarrollo seguro', 'Establecer y aplicar reglas para el desarrollo seguro de software y sistemas.'],
  ['8.26', 'Requisitos de seguridad de las aplicaciones', 'Identificar, especificar y aprobar los requisitos de seguridad al desarrollar o adquirir aplicaciones.'],
  ['8.27', 'Arquitectura de sistemas segura y principios de ingeniería', 'Establecer, documentar y aplicar principios de ingeniería segura en el desarrollo de sistemas.'],
  ['8.28', 'Codificación segura', 'Aplicar principios de codificación segura en el desarrollo de software.'],
  ['8.29', 'Pruebas de seguridad en el desarrollo y la aceptación', 'Definir e implementar procesos de pruebas de seguridad dentro del ciclo de vida del desarrollo.'],
  ['8.30', 'Desarrollo contratado externamente', 'Dirigir, monitorear y revisar las actividades relacionadas con el desarrollo de sistemas contratado externamente.'],
  ['8.31', 'Separación de entornos de desarrollo, pruebas y producción', 'Separar y proteger los entornos de desarrollo, pruebas y producción.'],
  ['8.32', 'Gestión de cambios', 'Someter los cambios en las instalaciones y sistemas de información a procedimientos de gestión de cambios.'],
  ['8.33', 'Información de prueba', 'Seleccionar, proteger y gestionar adecuadamente la información utilizada en las pruebas.'],
  ['8.34', 'Protección de los sistemas de información durante las pruebas de auditoría', 'Planificar y acordar las pruebas de auditoría para minimizar el impacto en los sistemas operativos.']
]

// ======================================
// CONSTRUIR CATÁLOGO BASE
// ======================================

function construirCatalogoBase() {
  return ANEXO_A.map(([codigo, nombre, descripcion]) => ({
    id: `A.${codigo}`,
    codigo,
    nombre,
    categoria: categoriaPorGrupo[codigo.split('.')[0]],
    norma: NORMA_BASE,
    descripcion,
    estado: 'Pendiente',
    fecha: '',
    observaciones: '',
    es_personalizado: false
  }))
}

// ======================================
// ESTADOS DE LA VISTA
// ======================================

const controles = ref([])

const cargando = ref(false)
const guardando = ref(false)
const errorCarga = ref('')

// ======================================
// AUTENTICACIÓN
// ======================================

function obtenerToken() {
  return (
    localStorage.getItem('token') ||
    localStorage.getItem('accessToken') ||
    localStorage.getItem('access_token') ||
    localStorage.getItem('jwt') ||
    localStorage.getItem('authToken')
  )
}

function obtenerHeaders() {
  const token = obtenerToken()

  if (!token) {
    throw new Error(
      'No se encontró el token de autenticación. Inicia sesión nuevamente.'
    )
  }

  return {
    'Content-Type': 'application/json',
    Authorization: `Bearer ${token}`
  }
}

// ======================================
// CONSULTAR CONTROLES DEL USUARIO
// ======================================

async function cargarControles() {
  cargando.value = true
  errorCarga.value = ''

  try {
    const respuesta = await fetch(API_BASE, {
      method: 'GET',
      headers: obtenerHeaders()
    })

    const datos = await respuesta.json()

    if (!respuesta.ok) {
      throw new Error(
        datos.error || 'No fue posible consultar los controles.'
      )
    }

    const guardados = datos.controles || []

    // Crear un mapa para encontrar rápidamente
    // los controles que ya están guardados.
    const mapaControles = new Map(
      guardados.map(control => [
        control.codigo,
        control
      ])
    )

    // Reconstruir los 93 controles originales.
    // Si no existe un registro en PostgreSQL,
    // el control conserva el estado Pendiente.
    const catalogo = construirCatalogoBase().map(base => {
      const guardado = mapaControles.get(base.codigo)

      if (!guardado) {
        return base
      }

      return {
        ...base,
        ...guardado,
        id: base.id
      }
    })

    // Recuperar los controles personalizados
    // que pertenecen al usuario autenticado.
    const personalizados = guardados
      .filter(control => control.es_personalizado)
      .map(control => ({
        ...control,
        id: `custom-${control.codigo}`
      }))

    controles.value = [
      ...catalogo,
      ...personalizados
    ]

  } catch (error) {
    console.error('ERROR AL CARGAR CONTROLES:', error)
    errorCarga.value = error.message

  } finally {
    cargando.value = false
  }
}

// ======================================
// GUARDAR CONTROL EN POSTGRESQL
// ======================================

async function guardarControlEnBD(control) {
  const respuesta = await fetch(
    `${API_BASE}/${encodeURIComponent(control.codigo)}`,
    {
      method: 'PUT',
      headers: obtenerHeaders(),
      body: JSON.stringify({
        nombre: control.nombre,
        descripcion: control.descripcion,
        categoria: control.categoria,
        norma: control.norma,
        estado: control.estado,
        fecha: control.fecha || null,
        observaciones: control.observaciones || null
      })
    }
  )

  const datos = await respuesta.json()

  if (!respuesta.ok) {
    throw new Error(
      datos.error || 'No fue posible guardar el control.'
    )
  }

  return datos.control
}

// ======================================
// RESTABLECER SEGUIMIENTO
// ======================================

async function restablecerCatalogo() {
  const confirmar = window.confirm(
    'Se eliminará el seguimiento guardado de tus controles y los controles personalizados. Los 93 controles originales volverán a estado Pendiente. ¿Deseas continuar?'
  )

  if (!confirmar) return

  try {
    guardando.value = true

    const respuesta = await fetch(API_BASE, {
      method: 'DELETE',
      headers: obtenerHeaders()
    })

    const datos = await respuesta.json()

    if (!respuesta.ok) {
      throw new Error(
        datos.error || 'No fue posible restablecer los controles.'
      )
    }

    controles.value = construirCatalogoBase()

    alert(
      'El seguimiento de tus controles fue restablecido correctamente.'
    )

  } catch (error) {
    console.error('ERROR AL RESTABLECER:', error)
    alert(error.message)

  } finally {
    guardando.value = false
  }
}

// ======================================
// CARGAR AL ENTRAR A LA VISTA
// ======================================

onMounted(() => {
  cargarControles()
})

// ======================================
// ESTADOS Y FILTROS
// ======================================

const busqueda = ref('')
const filtroCategoria = ref('')
const filtroEstado = ref('')
const limite = ref(25)

watch(
  [busqueda, filtroCategoria, filtroEstado],
  () => {
    limite.value = 25
  }
)

const controlesFiltrados = computed(() => {
  const texto = busqueda.value.toLowerCase().trim()

  return controles.value
    .filter(control => {
      const coincideTexto =
        !texto ||
        control.codigo.toLowerCase().includes(texto) ||
        control.nombre.toLowerCase().includes(texto) ||
        control.descripcion.toLowerCase().includes(texto)

      const coincideCategoria =
        !filtroCategoria.value ||
        control.categoria === filtroCategoria.value

      const coincideEstado =
        !filtroEstado.value ||
        control.estado === filtroEstado.value

      return (
        coincideTexto &&
        coincideCategoria &&
        coincideEstado
      )
    })
    .sort((a, b) =>
      a.codigo.localeCompare(
        b.codigo,
        'es',
        { numeric: true }
      )
    )
})

const controlesVisibles = computed(() =>
  controlesFiltrados.value.slice(0, limite.value)
)

// ======================================
// CAMBIAR ESTADO DEL CONTROL
// ======================================

function fechaLocal() {
  const fecha = new Date()

  const anio = fecha.getFullYear()
  const mes = String(fecha.getMonth() + 1).padStart(2, '0')
  const dia = String(fecha.getDate()).padStart(2, '0')

  return `${anio}-${mes}-${dia}`
}

async function cambiarEstado(control, nuevoEstado) {
  if (!estados.includes(nuevoEstado)) return

  const index = controles.value.findIndex(
    c => c.id === control.id
  )

  if (index === -1) return

  const controlAnterior = {
    ...controles.value[index]
  }

  const controlActualizado = {
    ...controlAnterior,
    estado: nuevoEstado,
    fecha: nuevoEstado === 'Implementado'
      ? (controlAnterior.fecha || fechaLocal())
      : ''
  }

  // Actualizar visualmente.
  controles.value[index] = controlActualizado

  try {
    guardando.value = true

    const guardado = await guardarControlEnBD(
      controlActualizado
    )

    controles.value[index] = {
      ...controlActualizado,
      ...guardado,
      id: controlAnterior.id
    }

  } catch (error) {
    // Recuperar los datos anteriores si falla el guardado.
    controles.value[index] = controlAnterior

    console.error('ERROR AL ACTUALIZAR CONTROL:', error)
    alert(error.message)

  } finally {
    guardando.value = false
  }
}

// ======================================
// INDICADORES
// ======================================

function contarEstado(estado) {
  return controles.value.filter(
    c => c.estado === estado
  ).length
}

function contarCategoria(categoria) {
  return controles.value.filter(
    c => c.categoria === categoria
  ).length
}

const totalAplicables = computed(() =>
  controles.value.filter(
    c => c.estado !== 'No aplica'
  ).length
)

const porcentajeImplementado = computed(() => {
  if (!totalAplicables.value) return 0

  return Math.round(
    (contarEstado('Implementado') / totalAplicables.value) * 100
  )
})

// ======================================
// FILTROS DE CATEGORÍA
// ======================================

function seleccionarCategoria(categoria) {
  filtroCategoria.value =
    filtroCategoria.value === categoria
      ? ''
      : categoria
}

// ======================================
// FORMULARIO
// ======================================

const mostrarFormulario = ref(false)

const formularioVacio = () => ({
  id: null,
  codigo: '',
  nombre: '',
  categoria: '',
  norma: NORMA_BASE,
  descripcion: '',
  estado: 'Pendiente',
  fecha: '',
  observaciones: ''
})

const formulario = ref(formularioVacio())

function abrirNuevo() {
  formulario.value = formularioVacio()
  mostrarFormulario.value = true
}

function cerrarFormulario() {
  mostrarFormulario.value = false
  formulario.value = formularioVacio()
}

// ======================================
// REGISTRAR CONTROL PERSONALIZADO
// ======================================

async function guardarControl() {
  const codigo = formulario.value.codigo.trim()

  const codigoDuplicado = controles.value.some(c =>
    c.codigo.toLowerCase() === codigo.toLowerCase()
  )

  if (codigoDuplicado) {
    alert('Ya existe un control con ese código.')
    return
  }

  try {
    guardando.value = true

    const respuesta = await fetch(API_BASE, {
      method: 'POST',
      headers: obtenerHeaders(),
      body: JSON.stringify({
        codigo,
        nombre: formulario.value.nombre,
        descripcion: formulario.value.descripcion,
        categoria: formulario.value.categoria,
        norma: formulario.value.norma,
        estado: formulario.value.estado,
        fecha: formulario.value.fecha || null,
        observaciones: formulario.value.observaciones || null
      })
    })

    const datos = await respuesta.json()

    if (!respuesta.ok) {
      throw new Error(
        datos.error || 'No fue posible registrar el control.'
      )
    }

    controles.value.push({
      ...datos.control,
      id: `custom-${datos.control.codigo}`
    })

    cerrarFormulario()

    alert('Control registrado correctamente.')

  } catch (error) {
    console.error('ERROR AL REGISTRAR CONTROL:', error)
    alert(error.message)

  } finally {
    guardando.value = false
  }
}

// ======================================
// ESTILOS DE ESTADO
// ======================================

function claseEstado(estado) {
  if (estado === 'Implementado') return 'status-green'
  if (estado === 'En implementación') return 'status-orange'
  if (estado === 'No aplica') return 'status-gray'

  return 'status-red'
}

// ======================================
// EXPORTAR CSV
// ======================================

function exportarCSV() {
  const columnas = [
    'Código',
    'Nombre',
    'Categoría',
    'Norma',
    'Estado',
    'Fecha',
    'Descripción',
    'Observaciones'
  ]

  const filas = controlesFiltrados.value.map(c => [
    c.codigo,
    c.nombre,
    c.categoria,
    c.norma,
    c.estado,
    c.fecha,
    c.descripcion,
    c.observaciones
  ])

  const escapar = valor =>
    `"${String(valor ?? '').replace(/"/g, '""')}"`

  const contenido = [
    columnas.map(escapar).join(';'),
    ...filas.map(fila =>
      fila.map(escapar).join(';')
    )
  ].join('\n')

  const blob = new Blob(
    ['\uFEFF' + contenido],
    { type: 'text/csv;charset=utf-8;' }
  )

  const url = URL.createObjectURL(blob)
  const enlace = document.createElement('a')

  enlace.href = url
  enlace.download = 'declaracion_aplicabilidad_controles.csv'
  enlace.click()

  URL.revokeObjectURL(url)
}
</script>

<style scoped>
* {
  box-sizing: border-box;
}

.controls-page {
  min-height: 100vh;
  padding: 32px;
  background: #f7f8fc;
  color: #182230;
  font-family: Inter, system-ui, -apple-system, sans-serif;
}

/* ENCABEZADO */

.page-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  margin-bottom: 28px;
}

.eyebrow {
  display: block;
  color: #6474d8;
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 1.3px;
  margin-bottom: 9px;
}

.page-heading h1 {
  font-size: 28px;
  margin: 0 0 8px;
  font-weight: 750;
  letter-spacing: -0.8px;
}

.page-heading p,
.catalog-heading p,
.section-heading p,
.progress-header p {
  color: #778195;
  font-size: 13px;
  margin: 0;
  line-height: 1.6;
}

.page-heading p {
  max-width: 720px;
}

.header-actions {
  display: flex;
  gap: 10px;
}

button {
  cursor: pointer;
  font-family: inherit;
}

button:disabled {
  opacity: .55;
  cursor: not-allowed;
}

.btn-primary,
.btn-secondary {
  padding: 11px 16px;
  border-radius: 9px;
  font-size: 12px;
  font-weight: 700;
  transition: .2s;
  white-space: nowrap;
}

.btn-primary {
  background: #5968d9;
  color: white;
  border: 1px solid #5968d9;
}

.btn-primary:hover:not(:disabled) {
  background: #4655c4;
}

.btn-secondary {
  background: white;
  border: 1px solid #e0e4ed;
  color: #445066;
}

.btn-secondary:hover:not(:disabled) {
  background: #f2f4fa;
}

/* MENSAJES */

.error-message {
  padding: 16px;
  margin-bottom: 20px;
  border: 1px solid #f2c7c7;
  border-radius: 10px;
  background: #fff5f5;
  color: #a33d45;
  font-size: 12px;
}

.error-message p {
  margin: 6px 0 12px;
}

.loading-state {
  padding: 45px 15px;
  text-align: center;
  color: #778195;
  font-size: 12px;
}

.loading-spinner {
  width: 30px;
  height: 30px;
  border: 3px solid #e5e8f2;
  border-top-color: #5968d9;
  border-radius: 50%;
  margin: 0 auto 12px;
  animation: girar .8s linear infinite;
}

@keyframes girar {
  to {
    transform: rotate(360deg);
  }
}

/* ESTADÍSTICAS */

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
  margin-bottom: 18px;
}

.stat-card {
  background: white;
  border: 1px solid #eaedf3;
  border-radius: 12px;
  padding: 19px;
  box-shadow: 0 2px 8px rgba(25, 35, 65, .025);
}

.stat-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  color: #778195;
  font-size: 12px;
  font-weight: 600;
}

.stat-card > strong {
  display: block;
  font-size: 29px;
  margin: 14px 0 5px;
  letter-spacing: -1px;
}

.stat-card small {
  color: #929bad;
  font-size: 11px;
}

.stat-icon {
  width: 34px;
  height: 34px;
  border-radius: 9px;
  display: grid;
  place-items: center;
  font-weight: 800;
  font-size: 17px;
}

.blue {
  color: #5265d4;
  background: #edf0ff;
}

.green {
  color: #169b72;
  background: #e7f8f1;
}

.orange {
  color: #d58a26;
  background: #fff5e6;
}

.red {
  color: #df5c65;
  background: #fff0f0;
}

.purple {
  color: #8964ca;
  background: #f3edff;
}

/* PROGRESO */

.progress-card {
  background: white;
  border: 1px solid #eaedf3;
  border-radius: 12px;
  padding: 21px;
  margin-bottom: 28px;
}

.progress-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 17px;
}

.progress-header h3 {
  font-size: 14px;
  margin: 0 0 6px;
}

.progress-header > strong {
  color: #5968d9;
  font-size: 24px;
}

.progress-track {
  height: 9px;
  border-radius: 20px;
  background: #edf0f5;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: #26ae83;
  border-radius: 20px;
  transition: width .3s;
}

.progress-legend {
  display: flex;
  gap: 24px;
  margin-top: 15px;
  flex-wrap: wrap;
}

.progress-legend span {
  font-size: 11px;
  color: #778195;
}

.dot {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  margin-right: 5px;
}

.green-dot { background: #26ae83; }
.orange-dot { background: #e9a23b; }
.red-dot { background: #e36c73; }
.gray-dot { background: #a9b1c0; }

/* CATEGORÍAS */

.categories-section,
.catalog-section {
  margin-bottom: 28px;
}

.section-heading,
.catalog-heading {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.section-heading h2,
.catalog-heading h2 {
  font-size: 16px;
  margin: 0 0 6px;
}

.categories-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 13px;
}

.category-card {
  background: white;
  border: 1px solid #eaedf3;
  padding: 16px;
  border-radius: 11px;
  display: flex;
  align-items: center;
  gap: 12px;
  text-align: left;
  transition: .2s;
  min-width: 0;
}

.category-card:hover,
.category-card.selected {
  border-color: #8793e8;
  background: #f9faff;
}

.category-icon {
  flex-shrink: 0;
  width: 38px;
  height: 38px;
  display: grid;
  place-items: center;
  border-radius: 10px;
  font-size: 17px;
}

.category-info {
  min-width: 0;
  flex: 1;
}

.category-info strong {
  display: block;
  font-size: 12px;
  margin-bottom: 5px;
}

.category-info span {
  font-size: 10px;
  color: #929bad;
}

.category-arrow {
  color: #9ba4b4;
  font-size: 21px;
}

/* TABLA */

.catalog-section {
  background: white;
  border: 1px solid #eaedf3;
  border-radius: 13px;
  padding: 21px;
}

.result-count {
  font-size: 11px;
  background: #f0f2fa;
  padding: 7px 11px;
  border-radius: 7px;
  color: #5968d9;
  font-weight: 700;
}

.filters {
  display: flex;
  gap: 11px;
  margin-bottom: 19px;
}

.search-box {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 9px;
  border: 1px solid #e3e7ef;
  border-radius: 8px;
  padding: 0 12px;
  min-width: 150px;
}

.search-box span {
  font-size: 21px;
  color: #929bad;
}

.search-box input {
  border: none;
  outline: none;
  width: 100%;
  padding: 11px 0;
  font-size: 11px;
  background: transparent;
}

.filters select,
.form-group input,
.form-group select,
.form-group textarea {
  border: 1px solid #e3e7ef;
  border-radius: 8px;
  padding: 11px;
  outline: none;
  color: #465066;
  background: white;
  font-family: inherit;
  font-size: 11px;
}

.filters select:focus,
.search-box:focus-within,
.form-group input:focus,
.form-group select:focus,
.form-group textarea:focus {
  border-color: #7180df;
}

.table-container {
  width: 100%;
  overflow-x: auto;
}

table {
  border-collapse: collapse;
  width: 100%;
  min-width: 850px;
  text-align: left;
}

thead {
  background: #f8f9fc;
}

th {
  color: #8b95a6;
  font-size: 9px;
  letter-spacing: .6px;
  font-weight: 800;
  padding: 13px 11px;
  white-space: nowrap;
}

td {
  padding: 15px 11px;
  border-bottom: 1px solid #f0f1f5;
  font-size: 11px;
}

tbody tr:hover {
  background: #fafbff;
}

.control-code {
  background: #edf0ff;
  color: #5968d9;
  padding: 6px 9px;
  border-radius: 6px;
  font-weight: 800;
  font-size: 10px;
}

.control-name {
  max-width: 340px;
}

.control-name strong {
  display: block;
  font-size: 11px;
  color: #283346;
  margin-bottom: 5px;
}

.control-name small {
  color: #929bad;
  font-size: 10px;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.category-tag {
  color: #66718a;
  background: #f1f3f7;
  padding: 6px 9px;
  border-radius: 6px;
  white-space: nowrap;
  font-size: 10px;
}

.status-tag {
  display: inline-block;
  border-radius: 6px;
  padding: 6px 9px;
  font-size: 10px;
  font-weight: 700;
  white-space: nowrap;
}

.status-green {
  color: #16845e;
  background: #e6f7ef;
}

.status-orange {
  color: #b7791f;
  background: #fff4df;
}

.status-red {
  color: #d34e59;
  background: #fff0f0;
}

.status-gray {
  color: #6b7587;
  background: #eef0f4;
}

/* SELECTOR DE ESTADO */

.estado-select {
  min-width: 145px;
  padding: 8px 10px;
  border: 1px solid #e3e7ef;
  border-radius: 7px;
  background: white;
  color: #465066;
  font-family: inherit;
  font-size: 11px;
  font-weight: 600;
  cursor: pointer;
  outline: none;
}

.estado-select:focus {
  border-color: #7180df;
}

.estado-select:hover {
  border-color: #b6bff0;
}

.estado-select:disabled {
  opacity: .6;
  cursor: not-allowed;
}

.table-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-top: 16px;
  color: #8b95a6;
  font-size: 11px;
}

.empty-state {
  text-align: center;
  padding: 40px 15px;
  color: #7b879a;
}

.empty-state div {
  font-size: 30px;
  margin-bottom: 10px;
}

.empty-state strong {
  display: block;
  font-size: 13px;
}

.empty-state p {
  font-size: 11px;
}

/* MODAL DE REGISTRO */

.modal-overlay {
  position: fixed;
  inset: 0;
  z-index: 1000;
  background: rgba(18, 27, 47, .50);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
  overflow-y: auto;
}

.modal-content {
  background: white;
  width: 100%;
  max-width: 690px;
  max-height: 92vh;
  overflow-y: auto;
  border-radius: 15px;
  padding: 25px;
  box-shadow: 0 15px 60px rgba(0,0,0,.15);
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 24px;
}

.modal-header h2 {
  font-size: 19px;
  margin: 0 0 6px;
}

.modal-header p {
  font-size: 11px;
  color: #8b95a6;
  margin: 0;
}

.close-btn {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  border: 1px solid #e9ecf2;
  background: white;
  color: #66718a;
  font-size: 20px;
}

.form-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 17px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 7px;
  min-width: 0;
}

.form-group label {
  font-size: 11px;
  font-weight: 700;
  color: #48546a;
}

.form-group input,
.form-group select,
.form-group textarea {
  width: 100%;
}

.form-group textarea {
  resize: vertical;
}

.full-width {
  grid-column: 1 / -1;
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 25px;
  padding-top: 18px;
  border-top: 1px solid #edf0f4;
}

/* RESPONSIVE */

@media (max-width: 1000px) {
  .stats-grid,
  .categories-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .page-heading {
    flex-direction: column;
    align-items: flex-start;
  }
}

@media (max-width: 650px) {
  .controls-page {
    padding: 18px;
  }

  .header-actions {
    width: 100%;
    flex-wrap: wrap;
  }

  .header-actions button {
    flex: 1;
  }

  .stats-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .categories-grid {
    grid-template-columns: 1fr;
  }

  .filters {
    flex-direction: column;
  }

  .form-grid {
    grid-template-columns: 1fr;
  }

  .full-width {
    grid-column: auto;
  }

  .catalog-section {
    padding: 14px;
  }
}
</style>
