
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
      propietario,
      datos,
      impacto,
      clasificacion,
      acceso,
      control_acceso,
      impacto_confidencialidad,
      proteccion_confidencialidad,
      quien_modifica,
      registro_cambios,
      validacion_datos,
      proteccion_integridad,
      impacto_integridad,
      dependencia,
      impacto_disponibilidad,
      copias,
      recuperacion,
      tiempo_recuperacion,
      ubicacion_datos,
      amenazas,
      vulnerabilidades,
      incidentes,
      observaciones,
      actualizaciones,
      proteccion,
      clasificacion_ia
    )
    VALUES (
      $1, $2, $3, $4, $5, $6, $7, $8::jsonb, $9::jsonb,
      $10, $11, $12, $13, $14, $15, $16, $17, $18, $19,
      $20, $21, $22, $23, $24, $25, $26, $27, $28, $29,
      $30, $31, $32::jsonb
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
    activo.propietario || null,
    JSON.stringify(activo.datos || []),
    JSON.stringify(activo.impacto || {}),
    activo.clasificacion,
    activo.acceso,
    activo.control_acceso,
    activo.impacto_confidencialidad,
    activo.proteccion_confidencialidad || null,
    activo.quien_modifica,
    activo.registro_cambios,
    activo.validacion_datos,
    activo.proteccion_integridad || null,
    activo.impacto_integridad,
    activo.dependencia,
    activo.impacto_disponibilidad,
    activo.copias,
    activo.recuperacion,
    activo.tiempo_recuperacion || null,
    activo.ubicacion_datos || null,
    activo.amenazas || [],
    activo.vulnerabilidades || null,
    activo.incidentes || null,
    activo.observaciones || null,
    activo.actualizaciones || null,
    activo.proteccion || null,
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
    WHERE id = $1 AND usuario_id = $2;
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
      propietario = $6,
      datos = $7::jsonb,
      impacto = $8::jsonb,
      clasificacion = $9,
      acceso = $10,
      control_acceso = $11,
      impacto_confidencialidad = $12,
      proteccion_confidencialidad = $13,
      quien_modifica = $14,
      registro_cambios = $15,
      validacion_datos = $16,
      proteccion_integridad = $17,
      impacto_integridad = $18,
      dependencia = $19,
      impacto_disponibilidad = $20,
      copias = $21,
      recuperacion = $22,
      tiempo_recuperacion = $23,
      ubicacion_datos = $24,
      amenazas = $25,
      vulnerabilidades = $26,
      incidentes = $27,
      observaciones = $28,
      actualizaciones = $29,
      proteccion = $30,
      clasificacion_ia = $31::jsonb
    WHERE id = $32 AND usuario_id = $33
    RETURNING *;
  `;

  const values = [
    activo.nombre_activo,
    activo.tipo_activo,
    activo.uso,
    activo.area,
    activo.responsable || null,
    activo.propietario || null,
    JSON.stringify(activo.datos || []),
    JSON.stringify(activo.impacto || {}),
    activo.clasificacion,
    activo.acceso,
    activo.control_acceso,
    activo.impacto_confidencialidad,
    activo.proteccion_confidencialidad || null,
    activo.quien_modifica,
    activo.registro_cambios,
    activo.validacion_datos,
    activo.proteccion_integridad || null,
    activo.impacto_integridad,
    activo.dependencia,
    activo.impacto_disponibilidad,
    activo.copias,
    activo.recuperacion,
    activo.tiempo_recuperacion || null,
    activo.ubicacion_datos || null,
    activo.amenazas || [],
    activo.vulnerabilidades || null,
    activo.incidentes || null,
    activo.observaciones || null,
    activo.actualizaciones || null,
    activo.proteccion || null,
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
    WHERE id = $1 AND usuario_id = $2
    RETURNING *;
  `;

  const result = await db.query(query, [id, usuario_id]);

  return result.rows[0];
}


// ============================================
// EXPORTAR FUNCIONES
// ============================================

module.exports = {
  insertarActivo,
  guardarEvaluacionRiesgo,
  obtenerEvaluacionesRiesgoPorUsuario,
  obtenerActivosPorUsuario,
  obtenerActivoPorId,
  actualizarActivo,
  eliminarActivo
};
