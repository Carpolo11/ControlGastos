const db = require('../db');

// ============================================
// 1. OBTENER CONTROLES DE SEGURIDAD POR USUARIO
// ============================================

async function obtenerControlesPorUsuario(usuarioId) {

  const query = `
    SELECT
      id,
      usuario_id,
      codigo,
      nombre,
      descripcion,
      categoria,
      norma,
      estado,
      fecha,
      observaciones,
      es_personalizado,
      created_at,
      updated_at
    FROM controles_seguridad
    WHERE usuario_id = $1
    ORDER BY codigo;
  `;

  const result = await db.query(query, [usuarioId]);

  return result.rows;
}


// ============================================
// 2. GUARDAR O ACTUALIZAR UN CONTROL
// ============================================

async function guardarControl(control, usuarioId) {

  const query = `
    INSERT INTO controles_seguridad (
      usuario_id,
      codigo,
      nombre,
      descripcion,
      categoria,
      norma,
      estado,
      fecha,
      observaciones,
      es_personalizado
    )
    VALUES (
      $1, $2, $3, $4, $5, $6, $7, $8, $9, $10
    )

    ON CONFLICT (usuario_id, codigo)

    DO UPDATE SET
      nombre = EXCLUDED.nombre,
      descripcion = EXCLUDED.descripcion,
      categoria = EXCLUDED.categoria,
      norma = EXCLUDED.norma,
      estado = EXCLUDED.estado,
      fecha = EXCLUDED.fecha,
      observaciones = EXCLUDED.observaciones,
      updated_at = CURRENT_TIMESTAMP

    RETURNING *;
  `;

  const values = [
    usuarioId,
    control.codigo,
    control.nombre,
    control.descripcion || null,
    control.categoria,
    control.norma || 'ISO/IEC 27001:2022 (Anexo A)',
    control.estado || 'Pendiente',
    control.fecha || null,
    control.observaciones || null,
    control.es_personalizado || false
  ];

  const result = await db.query(query, values);

  return result.rows[0];
}


// ============================================
// 3. ELIMINAR UN CONTROL PERSONALIZADO
// ============================================

async function eliminarControlPersonalizado(codigo, usuarioId) {

  const query = `
    DELETE FROM controles_seguridad
    WHERE codigo = $1
      AND usuario_id = $2
      AND es_personalizado = TRUE
    RETURNING *;
  `;

  const result = await db.query(query, [
    codigo,
    usuarioId
  ]);

  return result.rows[0] || null;
}


// ============================================
// 4. RESTABLECER PROCESO DEL USUARIO
// ============================================

async function restablecerControlesPorUsuario(usuarioId) {

  const query = `
    DELETE FROM controles_seguridad
    WHERE usuario_id = $1
    RETURNING id;
  `;

  const result = await db.query(query, [usuarioId]);

  return result.rowCount;
}


// ============================================
// EXPORTAR FUNCIONES
// ============================================

module.exports = {
  obtenerControlesPorUsuario,
  guardarControl,
  eliminarControlPersonalizado,
  restablecerControlesPorUsuario
};