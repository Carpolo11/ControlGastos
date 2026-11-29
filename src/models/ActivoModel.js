
const db = require('../db');


// ============================================
// REGISTRAR UN ACTIVO
// ============================================

async function insertarActivo(activo) {

  const query = `
    INSERT INTO activos (
      usuario_id,
      nombre_activo,
      tipo_activo,
      uso,
      area,
      responsable,
      datos,
      impacto,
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
      tiempo_recuperacion,
      ubicacion_datos,
      actualizaciones,
      clasificacion_ia
    )
    VALUES (
      $1, $2, $3, $4, $5, $6, $7::jsonb, $8::jsonb,
      $9, $10, $11, $12, $13, $14, $15, $16,
      $17, $18, $19, $20, $21, $22, $23, $24::jsonb
    )
    RETURNING *;
  `;

  const values = [
    activo.usuario_id,
    activo.nombre_activo,
    activo.tipo_activo,
    activo.uso,
    activo.area,
    activo.responsable || null,
    JSON.stringify(activo.datos || []),
    JSON.stringify(activo.impacto || {}),
    activo.clasificacion,
    activo.acceso,
    activo.control_acceso,
    activo.impacto_confidencialidad,
    activo.quien_modifica,
    activo.registro_cambios,
    activo.validacion_datos,
    activo.impacto_integridad,
    activo.dependencia,
    activo.impacto_disponibilidad,
    activo.copias,
    activo.recuperacion,
    activo.tiempo_recuperacion || null,
    activo.ubicacion_datos || null,
    activo.actualizaciones || null,
    activo.clasificacion_ia
      ? JSON.stringify(activo.clasificacion_ia)
      : null
  ];

  const result = await db.query(query, values);

  return result.rows[0];
}


// ============================================
// GUARDAR EVALUACIÓN DE RIESGOS DE CLARA IA
// ============================================

async function guardarEvaluacionRiesgo(evaluacion) {

  const query = `
    INSERT INTO evaluaciones_riesgos (
      activo_id,
      analisis,
      modelo,
      metodologia,
      estado
    )
    VALUES ($1, $2::jsonb, $3, $4, $5)
    RETURNING *;
  `;

  const values = [
    evaluacion.activo_id,
    JSON.stringify(evaluacion.analisis),
    evaluacion.modelo || null,
    evaluacion.metodologia || 'ISO 27005',
    'completado'
  ];

  const result = await db.query(query, values);

  return result.rows[0];
}


// ============================================
// OBTENER EVALUACIONES DE RIESGO POR USUARIO
// ============================================

async function obtenerEvaluacionesRiesgoPorUsuario(usuarioId) {

  const query = `
    SELECT
      er.id,
      er.activo_id,
      er.analisis,
      er.modelo,
      er.metodologia,
      er.estado,
      er.fecha_evaluacion,
      a.nombre_activo,
      a.tipo_activo,
      a.area,
      a.responsable
    FROM evaluaciones_riesgos er
    INNER JOIN activos a
      ON a.id = er.activo_id
    WHERE a.usuario_id = $1
    ORDER BY er.fecha_evaluacion DESC;
  `;

  const result = await db.query(query, [usuarioId]);

  return result.rows;
}


// ============================================
// OBTENER LOS ACTIVOS DEL USUARIO
// ============================================

async function obtenerActivosPorUsuario(usuario_id) {

  const query = `
    SELECT *
    FROM activos
    WHERE usuario_id = $1
    ORDER BY id DESC;
  `;

  const result = await db.query(query, [usuario_id]);

  return result.rows;
}


// ============================================
// OBTENER UN ACTIVO POR ID
// ============================================

async function obtenerActivoPorId(id, usuario_id) {

  const query = `
    SELECT *
    FROM activos
    WHERE id = $1
      AND usuario_id = $2;
  `;

  const result = await db.query(query, [id, usuario_id]);

  return result.rows[0];
}


// ============================================
// ACTUALIZAR UN ACTIVO
// ============================================

async function actualizarActivo(id, usuario_id, activo) {

  const query = `
    UPDATE activos
    SET
      nombre_activo = $1,
      tipo_activo = $2,
      uso = $3,
      area = $4,
      responsable = $5,
      datos = $6::jsonb,
      impacto = $7::jsonb,
      clasificacion = $8,
      acceso = $9,
      control_acceso = $10,
      impacto_confidencialidad = $11,
      quien_modifica = $12,
      registro_cambios = $13,
      validacion_datos = $14,
      impacto_integridad = $15,
      dependencia = $16,
      impacto_disponibilidad = $17,
      copias = $18,
      recuperacion = $19,
      tiempo_recuperacion = $20,
      ubicacion_datos = $21,
      actualizaciones = $22,
      clasificacion_ia = $23::jsonb
    WHERE id = $24
      AND usuario_id = $25
    RETURNING *;
  `;

  const values = [
    activo.nombre_activo,
    activo.tipo_activo,
    activo.uso,
    activo.area,
    activo.responsable || null,
    JSON.stringify(activo.datos || []),
    JSON.stringify(activo.impacto || {}),
    activo.clasificacion,
    activo.acceso,
    activo.control_acceso,
    activo.impacto_confidencialidad,
    activo.quien_modifica,
    activo.registro_cambios,
    activo.validacion_datos,
    activo.impacto_integridad,
    activo.dependencia,
    activo.impacto_disponibilidad,
    activo.copias,
    activo.recuperacion,
    activo.tiempo_recuperacion || null,
    activo.ubicacion_datos || null,
    activo.actualizaciones || null,
    activo.clasificacion_ia
      ? JSON.stringify(activo.clasificacion_ia)
      : null,
    id,
    usuario_id
  ];

  const result = await db.query(query, values);

  return result.rows[0];
}


// ============================================
// ELIMINAR UN ACTIVO
// ============================================

async function eliminarActivo(id, usuario_id) {

  const query = `
    DELETE FROM activos
    WHERE id = $1
      AND usuario_id = $2
    RETURNING *;
  `;

  const result = await db.query(query, [id, usuario_id]);

  return result.rows[0];
}


// ============================================
// TRATAMIENTOS DE RIESGOS
// ============================================


// ============================================
// 1. OBTENER TRATAMIENTOS POR USUARIO
// ============================================

async function obtenerTratamientosPorUsuario(usuarioId) {

  const query = `
    SELECT
      tr.id,
      tr.evaluacion_riesgo_id,
      tr.riesgo_clave,
      tr.riesgo_nombre,
      tr.tratamiento_clave,
      tr.titulo,
      tr.descripcion,
      tr.vulnerabilidad,
      tr.responsable,
      tr.cargo,
      tr.fecha_limite,
      tr.prioridad,
      tr.observaciones,
      tr.estado,
      tr.origen,
      tr.fecha_asignacion,
      tr.fecha_actualizacion,
      tr.fecha_completado,

      er.activo_id,
      a.nombre_activo,
      a.tipo_activo,
      a.area

    FROM tratamientos_riesgo tr

    INNER JOIN evaluaciones_riesgos er
      ON er.id = tr.evaluacion_riesgo_id

    INNER JOIN activos a
      ON a.id = er.activo_id

    WHERE a.usuario_id = $1

    ORDER BY tr.fecha_asignacion DESC, tr.id DESC;
  `;

  const result = await db.query(query, [usuarioId]);

  return result.rows;
}


// ============================================
// 2. GUARDAR O ACTUALIZAR UN TRATAMIENTO
// ============================================

async function guardarTratamiento(tratamiento, usuarioId) {

  const query = `
    INSERT INTO tratamientos_riesgo (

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
      origen,
      fecha_completado

    )

    SELECT

      er.id,
      $2,
      $3,
      $4,
      $5,
      $6,
      $7,
      $8,
      $9,
      $10,
      $11,
      $12,
      $13::VARCHAR,
      $14,

      CASE
        WHEN $13::VARCHAR = 'Completado'
          THEN CURRENT_TIMESTAMP
        ELSE NULL
      END

    FROM evaluaciones_riesgos er

    INNER JOIN activos a
      ON a.id = er.activo_id

    WHERE er.id = $1
      AND a.usuario_id = $15

    ON CONFLICT (
      evaluacion_riesgo_id,
      riesgo_clave,
      tratamiento_clave
    )

    DO UPDATE SET

      riesgo_nombre = EXCLUDED.riesgo_nombre,
      titulo = EXCLUDED.titulo,
      descripcion = EXCLUDED.descripcion,
      vulnerabilidad = EXCLUDED.vulnerabilidad,
      responsable = EXCLUDED.responsable,
      cargo = EXCLUDED.cargo,
      fecha_limite = EXCLUDED.fecha_limite,
      prioridad = EXCLUDED.prioridad,
      observaciones = EXCLUDED.observaciones,
      estado = EXCLUDED.estado,
      origen = EXCLUDED.origen,

      fecha_actualizacion = CURRENT_TIMESTAMP,

      fecha_completado = CASE
        WHEN EXCLUDED.estado = 'Completado'
          THEN COALESCE(
            tratamientos_riesgo.fecha_completado,
            CURRENT_TIMESTAMP
          )
        ELSE NULL
      END

    RETURNING *;
  `;

  const values = [
    tratamiento.evaluacion_riesgo_id,
    tratamiento.riesgo_clave,
    tratamiento.riesgo_nombre,
    tratamiento.tratamiento_clave,
    tratamiento.titulo,
    tratamiento.descripcion,
    tratamiento.vulnerabilidad,
    tratamiento.responsable,
    tratamiento.cargo,
    tratamiento.fecha_limite,
    tratamiento.prioridad,
    tratamiento.observaciones,
    tratamiento.estado,
    tratamiento.origen,
    usuarioId
  ];

  const result = await db.query(query, values);

  return result.rows[0] || null;
}


// ============================================
// 3. ACTUALIZAR ESTADO DE UN TRATAMIENTO
// ============================================

async function actualizarEstadoTratamiento(
  tratamientoId,
  nuevoEstado,
  usuarioId
) {

  const query = `
    UPDATE tratamientos_riesgo tr

    SET
      estado = $1::VARCHAR,

      fecha_actualizacion = CURRENT_TIMESTAMP,

      fecha_completado = CASE

        WHEN $1::VARCHAR = 'Completado'
          THEN COALESCE(
            tr.fecha_completado,
            CURRENT_TIMESTAMP
          )

        ELSE NULL

      END

    FROM evaluaciones_riesgos er

    INNER JOIN activos a
      ON a.id = er.activo_id

    WHERE tr.id = $2

      AND tr.evaluacion_riesgo_id = er.id

      AND a.usuario_id = $3

    RETURNING tr.*;
  `;

  const values = [
    nuevoEstado,
    tratamientoId,
    usuarioId
  ];

  const result = await db.query(query, values);

  return result.rows[0] || null;
}


// ============================================
// EXPORTAR FUNCIONES
// ============================================

module.exports = {

  // ACTIVOS
  insertarActivo,
  guardarEvaluacionRiesgo,
  obtenerEvaluacionesRiesgoPorUsuario,
  obtenerActivosPorUsuario,
  obtenerActivoPorId,
  actualizarActivo,
  eliminarActivo,

  // TRATAMIENTOS
  obtenerTratamientosPorUsuario,
  guardarTratamiento,
  actualizarEstadoTratamiento

};
