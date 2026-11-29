
const ActivoModel = require('../models/ActivoModel');

const {
  clasificarActivo: clasificarConIA,
  generarFicha,
  ServicioIANoDisponible
} = require('../services/iaService');

const {
  evaluarRiesgo
} = require('../services/riesgoService');


// ============================================
// CONSTANTES DE TRATAMIENTOS
// ============================================

const ESTADOS_TRATAMIENTO = [
  'Pendiente',
  'Asignado',
  'En ejecución',
  'Completado'
];

const PRIORIDADES_TRATAMIENTO = [
  'Baja',
  'Media',
  'Alta',
  'Crítica'
];


// ============================================
// PREPARAR CLASIFICACIÓN CON IA
// ============================================

function prepararClasificacionIA(ia, tipoConfirmado) {

  if (!ia || typeof ia !== 'object' || !ia.categoria) {
    return null;
  }

  const atributos = ia.atributos || {};

  return {
    categoria_sugerida: ia.categoria,
    categoria_confirmada: tipoConfirmado,
    corregida_por_usuario: ia.categoria !== tipoConfirmado,
    confianza: Number(ia.confianza) || null,

    atributos: {
      fabricante: atributos.fabricante || null,
      producto: atributos.producto || null,
      version: atributos.version || null,
      expuesto_internet: atributos.expuesto_internet || null,
      tipos_datos: Array.isArray(atributos.tipos_datos)
        ? atributos.tipos_datos
        : []
    },

    descripcion: ia.descripcion || null,
    modelo: ia.modelo?.version || null,
    fecha: new Date().toISOString()
  };
}


// ============================================
// PREPARAR Y VALIDAR ACTIVO
// ============================================

function prepararActivo(body) {

  const {
    nombre_activo,
    tipo_activo,
    uso,
    area,
    clasificacion,
    acceso,
    control_acceso,
    impacto_confidencialidad,
    quien_modifica,
    registro_cambios,
    validacion_datos,
    impacto_integridad,
    dependencia,
    impacto_disponibilidad,
    copias,
    recuperacion
  } = body;

  if (!nombre_activo || !tipo_activo || !uso || !area) {
    throw new Error(
      'Debes completar los datos básicos del activo.'
    );
  }

  if (
    !clasificacion ||
    !acceso ||
    !control_acceso ||
    !impacto_confidencialidad
  ) {
    throw new Error(
      'Debes completar las preguntas de confidencialidad.'
    );
  }

  if (
    !quien_modifica ||
    !registro_cambios ||
    !validacion_datos ||
    !impacto_integridad
  ) {
    throw new Error(
      'Debes completar las preguntas de integridad.'
    );
  }

  if (
    !dependencia ||
    !impacto_disponibilidad ||
    !copias ||
    !recuperacion
  ) {
    throw new Error(
      'Debes completar las preguntas de disponibilidad.'
    );
  }

  return {

    nombre_activo,
    tipo_activo,

    clasificacion_ia: prepararClasificacionIA(
      body.clasificacion_ia,
      tipo_activo
    ),

    uso,
    area,

    responsable: body.responsable || null,

    datos: Array.isArray(body.datos)
      ? body.datos
      : [],

    clasificacion,
    acceso,
    control_acceso,
    impacto_confidencialidad,

    quien_modifica,
    registro_cambios,
    validacion_datos,
    impacto_integridad,

    dependencia,
    impacto_disponibilidad,
    copias,
    recuperacion,

    tiempo_recuperacion:
      body.tiempo_recuperacion || null,

    ubicacion_datos:
      body.ubicacion_datos || null,

    impacto: {
      confidencialidad: impacto_confidencialidad,
      integridad: impacto_integridad,
      disponibilidad: impacto_disponibilidad
    },

    actualizaciones: registro_cambios

  };
}


// ============================================
// REGISTRAR ACTIVO Y EVALUAR RIESGOS CON IA
// ============================================

async function registrarActivo(req, res) {

  try {

    const activo = prepararActivo(req.body);

    const nuevoActivo = await ActivoModel.insertarActivo({
      ...activo,
      usuario_id: req.usuario.id
    });

    console.log('ACTIVO REGISTRADO:', nuevoActivo.id);

    let evaluacionRiesgo = null;
    let estadoEvaluacion = 'pendiente';

    try {

      console.log(
        'CLARA IA: iniciando evaluación de riesgos...'
      );

      const resultadoIA = await evaluarRiesgo(nuevoActivo);

      if (!resultadoIA || !resultadoIA.analisis) {
        throw new Error(
          'CLARA IA no devolvió un análisis válido.'
        );
      }

      evaluacionRiesgo =
        await ActivoModel.guardarEvaluacionRiesgo({

          activo_id: nuevoActivo.id,
          analisis: resultadoIA.analisis,
          modelo: resultadoIA.modelo,
          metodologia: resultadoIA.metodologia || 'ISO 27005'

        });

      estadoEvaluacion = 'completado';

      console.log(
        'CLARA IA: evaluación guardada correctamente.'
      );

    } catch (errorIA) {

      console.error(
        'ERROR EN LA EVALUACIÓN DE CLARA IA:',
        errorIA.message
      );

      estadoEvaluacion = 'pendiente';

    }

    return res.status(201).json({

      mensaje: 'Activo registrado correctamente.',

      activo: nuevoActivo,

      estado_evaluacion: estadoEvaluacion,

      evaluacion_riesgo: evaluacionRiesgo
        ? evaluacionRiesgo.analisis
        : null

    });

  } catch (error) {

    console.error(
      'ERROR AL REGISTRAR ACTIVO:',
      error
    );

    const esValidacion = [
      'Debes completar los datos básicos del activo.',
      'Debes completar las preguntas de confidencialidad.',
      'Debes completar las preguntas de integridad.',
      'Debes completar las preguntas de disponibilidad.'
    ].includes(error.message);

    return res.status(esValidacion ? 400 : 500).json({

      error: esValidacion
        ? error.message
        : 'Error interno al registrar el activo.',

      detalle: error.message

    });

  }

}


// ============================================
// OBTENER ACTIVOS DEL USUARIO
// ============================================

async function obtenerActivos(req, res) {

  try {

    const activos = await ActivoModel.obtenerActivosPorUsuario(
      req.usuario.id
    );

    return res.status(200).json({

      mensaje: 'Activos consultados correctamente.',
      total: activos.length,
      activos

    });

  } catch (error) {

    console.error(
      'ERROR AL CONSULTAR ACTIVOS:',
      error
    );

    return res.status(500).json({
      error: 'Error al obtener los activos.'
    });

  }

}


// ============================================
// OBTENER ACTIVO POR ID
// ============================================

async function obtenerActivoPorId(req, res) {

  try {

    const { id } = req.params;

    if (!/^\d+$/.test(id)) {
      return res.status(400).json({
        error: 'El identificador del activo no es válido.'
      });
    }

    const activo = await ActivoModel.obtenerActivoPorId(
      id,
      req.usuario.id
    );

    if (!activo) {
      return res.status(404).json({
        error: 'No se encontró el activo solicitado.'
      });
    }

    return res.status(200).json({

      mensaje: 'Activo encontrado correctamente.',
      activo

    });

  } catch (error) {

    console.error(
      'ERROR AL CONSULTAR ACTIVO:',
      error
    );

    return res.status(500).json({
      error: 'Error al obtener el activo.'
    });

  }

}


// ============================================
// ACTUALIZAR ACTIVO
// ============================================

async function actualizarActivo(req, res) {

  try {

    const { id } = req.params;

    if (!/^\d+$/.test(id)) {
      return res.status(400).json({
        error: 'El identificador del activo no es válido.'
      });
    }

    const activoExistente = await ActivoModel.obtenerActivoPorId(
      id,
      req.usuario.id
    );

    if (!activoExistente) {
      return res.status(404).json({
        error: 'No se encontró el activo o no tienes permiso para modificarlo.'
      });
    }

    const datosActualizados = prepararActivo(req.body);

    const activoActualizado = await ActivoModel.actualizarActivo(
      id,
      req.usuario.id,
      datosActualizados
    );

    if (!activoActualizado) {
      return res.status(404).json({
        error: 'No fue posible actualizar el activo.'
      });
    }

    return res.status(200).json({

      mensaje: 'Activo actualizado correctamente.',
      activo: activoActualizado

    });

  } catch (error) {

    console.error(
      'ERROR AL ACTUALIZAR ACTIVO:',
      error
    );

    const esValidacion = [
      'Debes completar los datos básicos del activo.',
      'Debes completar las preguntas de confidencialidad.',
      'Debes completar las preguntas de integridad.',
      'Debes completar las preguntas de disponibilidad.'
    ].includes(error.message);

    return res.status(esValidacion ? 400 : 500).json({

      error: esValidacion
        ? error.message
        : 'Error interno al actualizar el activo.',

      detalle: error.message

    });

  }

}


// ============================================
// ELIMINAR ACTIVO
// ============================================

async function eliminarActivo(req, res) {

  try {

    const { id } = req.params;

    if (!/^\d+$/.test(id)) {
      return res.status(400).json({
        error: 'El identificador del activo no es válido.'
      });
    }

    const activoEliminado = await ActivoModel.eliminarActivo(
      id,
      req.usuario.id
    );

    if (!activoEliminado) {
      return res.status(404).json({
        error: 'No se encontró el activo o no tienes permiso para eliminarlo.'
      });
    }

    return res.status(200).json({

      mensaje: 'Activo eliminado correctamente.',
      activo: activoEliminado

    });

  } catch (error) {

    console.error(
      'ERROR AL ELIMINAR ACTIVO:',
      error
    );

    return res.status(500).json({

      error: 'Error interno al eliminar el activo.',

      detalle: error.message

    });

  }

}


// ============================================
// RF05: CLASIFICAR ACTIVO CON IA
// ============================================

async function clasificarActivo(req, res) {

  const descripcion = (
    req.body.descripcion || ''
  ).trim();

  if (descripcion.length < 3) {
    return res.status(400).json({
      error: 'Describe el activo con algunas palabras.'
    });
  }

  try {

    const resultado = await clasificarConIA(descripcion);

    return res.status(200).json({

      ...resultado,
      descripcion

    });

  } catch (error) {

    if (error instanceof ServicioIANoDisponible) {
      return res.status(503).json({
        error: 'El servicio de IA no está disponible.'
      });
    }

    console.error(
      'ERROR AL CLASIFICAR ACTIVO:',
      error.message
    );

    return res.status(error.status || 500).json({

      error: error.status
        ? error.message
        : 'No fue posible clasificar el activo.'

    });

  }

}


// ============================================
// RF06: FICHA DE CONOCIMIENTO DEL ACTIVO
// ============================================

async function obtenerFichaActivo(req, res) {

  const { id } = req.params;

  if (!/^\d+$/.test(id)) {
    return res.status(400).json({
      error: 'El identificador del activo no es válido.'
    });
  }

  try {

    const activo = await ActivoModel.obtenerActivoPorId(
      id,
      req.usuario.id
    );

    if (!activo) {
      return res.status(404).json({
        error: 'No se encontró el activo solicitado.'
      });
    }

    const ficha = await generarFicha({

      id: activo.id,
      nombre_activo: activo.nombre_activo,
      tipo_activo: activo.tipo_activo,
      uso: activo.uso,
      area: activo.area,
      datos: activo.datos,
      clasificacion: activo.clasificacion,
      impacto_confidencialidad: activo.impacto_confidencialidad,
      impacto_integridad: activo.impacto_integridad,
      impacto_disponibilidad: activo.impacto_disponibilidad,
      dependencia: activo.dependencia,
      copias: activo.copias,
      clasificacion_ia: activo.clasificacion_ia

    });

    return res.status(200).json(ficha);

  } catch (error) {

    if (error instanceof ServicioIANoDisponible) {
      return res.status(503).json({
        error: 'El servicio de IA no está disponible.'
      });
    }

    console.error(
      'ERROR AL GENERAR FICHA:',
      error.message
    );

    return res.status(500).json({
      error: 'No fue posible generar la ficha del activo.'
    });

  }

}


// ============================================
// EVALUAR ACTIVO EXISTENTE CON CLARA IA
// ============================================

async function evaluarRiesgoActivo(req, res) {

  try {

    const id = Number(req.params.id);

    if (!Number.isInteger(id) || id <= 0) {
      return res.status(400).json({
        error: 'El ID del activo no es válido.'
      });
    }

    const activo = await ActivoModel.obtenerActivoPorId(
      id,
      req.usuario.id
    );

    if (!activo) {
      return res.status(404).json({
        error: 'No se encontró el activo o no tienes permiso para consultarlo.'
      });
    }

    console.log('================================');
    console.log('CLARA IA: INICIANDO EVALUACIÓN');
    console.log('Activo:', activo.nombre_activo);
    console.log('ID:', activo.id);
    console.log('================================');

    const resultadoIA = await evaluarRiesgo(activo);

    if (!resultadoIA || !resultadoIA.analisis) {
      throw new Error(
        'CLARA IA no devolvió un análisis válido.'
      );
    }

    const evaluacion = await ActivoModel.guardarEvaluacionRiesgo({

      activo_id: activo.id,
      analisis: resultadoIA.analisis,
      modelo: resultadoIA.modelo,
      metodologia: resultadoIA.metodologia || 'ISO 27005'

    });

    console.log(
      'CLARA IA: EVALUACIÓN GUARDADA CORRECTAMENTE'
    );

    return res.status(200).json({

      estado: 'completado',

      mensaje: 'El análisis de CLARA IA se realizó correctamente.',

      activo: {
        id: activo.id,
        nombre_activo: activo.nombre_activo,
        tipo_activo: activo.tipo_activo,
        area: activo.area
      },

      evaluacion_id: evaluacion.id,

      analisis: resultadoIA.analisis,

      modelo: resultadoIA.modelo,

      metodologia: resultadoIA.metodologia || 'ISO 27005'

    });

  } catch (error) {

    console.error(
      'ERROR EVALUANDO ACTIVO CON CLARA IA:',
      error
    );

    return res.status(500).json({

      estado: 'error',

      error: error.message ||
        'No fue posible evaluar el activo.'

    });

  }

}


// ============================================
// LISTAR EVALUACIONES DE RIESGO GUARDADAS
// ============================================

async function listarEvaluacionesRiesgo(req, res) {

  try {

    const usuarioId = req.usuario.id;

    const evaluaciones =
      await ActivoModel.obtenerEvaluacionesRiesgoPorUsuario(
        usuarioId
      );

    return res.status(200).json({

      estado: 'exitoso',

      mensaje: 'Evaluaciones de riesgos consultadas correctamente.',

      total: evaluaciones.length,

      evaluaciones

    });

  } catch (error) {

    console.error(
      'ERROR AL CONSULTAR EVALUACIONES DE RIESGO:',
      error
    );

    return res.status(500).json({

      estado: 'error',

      mensaje: 'No fue posible consultar las evaluaciones de riesgos.'

    });

  }

}


// ============================================
// LISTAR TRATAMIENTOS GUARDADOS
// ============================================

async function listarTratamientos(req, res) {

  try {

    const usuarioId = req.usuario.id;

    const tratamientos =
      await ActivoModel.obtenerTratamientosPorUsuario(usuarioId);

    return res.status(200).json({

      estado: 'exitoso',

      mensaje: 'Tratamientos consultados correctamente.',

      total: tratamientos.length,

      tratamientos

    });

  } catch (error) {

    console.error(
      'ERROR AL CONSULTAR TRATAMIENTOS:',
      error
    );

    return res.status(500).json({

      estado: 'error',

      mensaje: 'No fue posible consultar los tratamientos.',
      detalle: error.message

    });

  }

}


// ============================================
// GUARDAR O ACTUALIZAR UN TRATAMIENTO
// ============================================

async function guardarTratamiento(req, res) {

  try {

    const {

      evaluacion_riesgo_id,
      riesgo_clave,
      riesgo_nombre,
      tratamiento_clave,
      titulo,
      descripcion,
      vulnerabilidad,
      responsable,
      cargo,
      fecha_limite,
      prioridad,
      observaciones,
      estado,
      origen

    } = req.body;

    // ----------------------------------------
    // VALIDAR EVALUACIÓN
    // ----------------------------------------

    const evaluacionId = Number(evaluacion_riesgo_id);

    if (
      !Number.isInteger(evaluacionId) ||
      evaluacionId <= 0
    ) {
      return res.status(400).json({
        error: 'Debes proporcionar el ID real de la evaluación de riesgos.'
      });
    }

    // ----------------------------------------
    // VALIDAR IDENTIFICADORES
    // ----------------------------------------

    if (
      !riesgo_clave ||
      !riesgo_nombre ||
      !tratamiento_clave
    ) {
      return res.status(400).json({
        error: 'Faltan los identificadores o el nombre del riesgo y tratamiento.'
      });
    }

    // ----------------------------------------
    // VALIDAR INFORMACIÓN
    // ----------------------------------------

    if (
      !titulo ||
      !String(titulo).trim() ||
      !descripcion ||
      !String(descripcion).trim()
    ) {
      return res.status(400).json({
        error: 'El título y la descripción del tratamiento son obligatorios.'
      });
    }

    if (
      !responsable ||
      !String(responsable).trim() ||
      !cargo ||
      !String(cargo).trim()
    ) {
      return res.status(400).json({
        error: 'Debes indicar el responsable y su cargo.'
      });
    }

    // ----------------------------------------
    // VALIDAR FECHA
    // ----------------------------------------

    if (
      !fecha_limite ||
      !/^\d{4}-\d{2}-\d{2}$/.test(fecha_limite) ||
      Number.isNaN(Date.parse(`${fecha_limite}T00:00:00Z`))
    ) {
      return res.status(400).json({
        error: 'Debes proporcionar una fecha límite válida en formato YYYY-MM-DD.'
      });
    }

    // ----------------------------------------
    // VALIDAR PRIORIDAD
    // ----------------------------------------

    const prioridadFinal = prioridad || 'Media';

    if (!PRIORIDADES_TRATAMIENTO.includes(prioridadFinal)) {
      return res.status(400).json({
        error: 'La prioridad seleccionada no es válida.'
      });
    }

    // ----------------------------------------
    // VALIDAR ESTADO
    // ----------------------------------------

    const estadoFinal = estado || 'Asignado';

    if (!ESTADOS_TRATAMIENTO.includes(estadoFinal)) {
      return res.status(400).json({
        error: 'El estado seleccionado no es válido.'
      });
    }

    // ----------------------------------------
    // PREPARAR DATOS
    // ----------------------------------------

    const tratamiento = {

      evaluacion_riesgo_id: evaluacionId,

      riesgo_clave: String(riesgo_clave).trim(),

      riesgo_nombre: String(riesgo_nombre).trim(),

      tratamiento_clave: String(tratamiento_clave).trim(),

      titulo: String(titulo).trim(),

      descripcion: String(descripcion).trim(),

      vulnerabilidad: vulnerabilidad
        ? String(vulnerabilidad).trim()
        : null,

      responsable: String(responsable).trim(),

      cargo: String(cargo).trim(),

      fecha_limite,

      prioridad: prioridadFinal,

      observaciones: observaciones
        ? String(observaciones).trim()
        : null,

      estado: estadoFinal,

      origen: origen === 'Manual' ? 'Manual' : 'IA'

    };

    // ----------------------------------------
    // GUARDAR EN POSTGRESQL
    // ----------------------------------------

    const resultado =
      await ActivoModel.guardarTratamiento(
        tratamiento,
        req.usuario.id
      );

    if (!resultado) {
      return res.status(500).json({
        error: 'No fue posible guardar el tratamiento.'
      });
    }

    return res.status(200).json({

      estado: 'exitoso',

      mensaje: 'Tratamiento guardado correctamente en PostgreSQL.',

      tratamiento: resultado

    });

  } catch (error) {

    console.error(
      'ERROR AL GUARDAR TRATAMIENTO:',
      error
    );

    if (error.code === '23503') {
      return res.status(404).json({
        error: 'La evaluación de riesgos indicada no existe.'
      });
    }

    return res.status(500).json({

      estado: 'error',

      error: 'No fue posible guardar el tratamiento.',

      detalle: error.message

    });

  }

}


// ============================================
// ACTUALIZAR ESTADO DE UN TRATAMIENTO
// ============================================

async function actualizarEstadoTratamiento(req, res) {

  try {

    const id = Number(req.params.id);

    const { estado } = req.body;

    // ----------------------------------------
    // VALIDAR ID
    // ----------------------------------------

    if (!Number.isInteger(id) || id <= 0) {
      return res.status(400).json({
        error: 'El identificador del tratamiento no es válido.'
      });
    }

    // ----------------------------------------
    // VALIDAR ESTADO
    // ----------------------------------------

    if (!ESTADOS_TRATAMIENTO.includes(estado)) {
      return res.status(400).json({

        error: 'Estado no válido.',

        estados_permitidos: ESTADOS_TRATAMIENTO

      });
    }

    // ----------------------------------------
    // ACTUALIZAR EN POSTGRESQL
    // ----------------------------------------

    const tratamiento =
      await ActivoModel.actualizarEstadoTratamiento(
        id,
        estado,
        req.usuario.id
      );

    if (!tratamiento) {
      return res.status(404).json({
        error: 'No se encontró el tratamiento o no tienes permiso para modificarlo.'
      });
    }

    return res.status(200).json({

      estado: 'exitoso',

      mensaje: 'Estado del tratamiento actualizado correctamente.',

      tratamiento

    });

  } catch (error) {

    console.error(
      'ERROR AL ACTUALIZAR ESTADO:',
      error
    );

    return res.status(500).json({

      estado: 'error',

      error: 'No fue posible actualizar el estado del tratamiento.',

      detalle: error.message

    });

  }

}


// ============================================
// EXPORTAR CONTROLADORES
// ============================================

module.exports = {

  obtenerFichaActivo,
  clasificarActivo,
  registrarActivo,
  obtenerActivos,
  obtenerActivoPorId,
  actualizarActivo,
  eliminarActivo,
  evaluarRiesgoActivo,
  listarEvaluacionesRiesgo,

  // TRATAMIENTOS
  listarTratamientos,
  guardarTratamiento,
  actualizarEstadoTratamiento

};
