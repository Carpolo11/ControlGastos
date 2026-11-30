
const ControlesSeguridadModel = require('../models/ControlesSeguridadModel');

const ESTADOS_CONTROL = [
  'Pendiente',
  'En implementación',
  'Implementado',
  'No aplica'
];

// ============================================
// OBTENER CONTROLES DEL USUARIO
// ============================================

async function obtenerControles(req, res) {
  try {
    const controles =
      await ControlesSeguridadModel.obtenerControlesPorUsuario(
        req.usuario.id
      );

    return res.status(200).json({
      estado: 'exitoso',
      mensaje: 'Controles consultados correctamente.',
      total: controles.length,
      controles
    });

  } catch (error) {
    console.error('ERROR AL CONSULTAR CONTROLES:', error);

    return res.status(500).json({
      estado: 'error',
      error: 'No fue posible consultar los controles de seguridad.'
    });
  }
}

// ============================================
// GUARDAR O ACTUALIZAR UN CONTROL
// ============================================

async function guardarControl(req, res) {
  try {
    const { codigo } = req.params;

    const {
      nombre,
      descripcion,
      categoria,
      norma,
      estado,
      fecha,
      observaciones
    } = req.body;

    if (!codigo || !String(codigo).trim()) {
      return res.status(400).json({
        error: 'El código del control es obligatorio.'
      });
    }

    if (
      !nombre ||
      !String(nombre).trim() ||
      !categoria ||
      !String(categoria).trim()
    ) {
      return res.status(400).json({
        error: 'El nombre y la categoría del control son obligatorios.'
      });
    }

    const estadoFinal = estado || 'Pendiente';

    if (!ESTADOS_CONTROL.includes(estadoFinal)) {
      return res.status(400).json({
        error: 'El estado seleccionado no es válido.',
        estados_permitidos: ESTADOS_CONTROL
      });
    }

    if (
      fecha &&
      !/^\d{4}-\d{2}-\d{2}$/.test(fecha)
    ) {
      return res.status(400).json({
        error: 'La fecha debe tener el formato YYYY-MM-DD.'
      });
    }

    const control = {
      codigo: String(codigo).trim(),
      nombre: String(nombre).trim(),
      descripcion: descripcion
        ? String(descripcion).trim()
        : null,
      categoria: String(categoria).trim(),
      norma: norma || 'ISO/IEC 27001:2022 (Anexo A)',
      estado: estadoFinal,
      fecha: fecha || null,
      observaciones: observaciones
        ? String(observaciones).trim()
        : null,
      es_personalizado: false
    };

    const resultado =
      await ControlesSeguridadModel.guardarControl(
        control,
        req.usuario.id
      );

    return res.status(200).json({
      estado: 'exitoso',
      mensaje: 'Control guardado correctamente.',
      control: resultado
    });

  } catch (error) {
    console.error('ERROR AL GUARDAR CONTROL:', error);

    return res.status(500).json({
      estado: 'error',
      error: 'No fue posible guardar el control.',
      detalle: error.message
    });
  }
}

// ============================================
// CREAR CONTROL PERSONALIZADO
// ============================================

async function crearControlPersonalizado(req, res) {
  try {
    const {
      codigo,
      nombre,
      descripcion,
      categoria,
      norma,
      estado,
      fecha,
      observaciones
    } = req.body;

    if (
      !codigo ||
      !nombre ||
      !categoria
    ) {
      return res.status(400).json({
        error: 'Debes proporcionar el código, nombre y categoría del control.'
      });
    }

    const estadoFinal = estado || 'Pendiente';

    if (!ESTADOS_CONTROL.includes(estadoFinal)) {
      return res.status(400).json({
        error: 'El estado seleccionado no es válido.'
      });
    }

    const control = {
      codigo: String(codigo).trim(),
      nombre: String(nombre).trim(),
      descripcion: descripcion
        ? String(descripcion).trim()
        : null,
      categoria: String(categoria).trim(),
      norma: norma || 'Control personalizado',
      estado: estadoFinal,
      fecha: fecha || null,
      observaciones: observaciones
        ? String(observaciones).trim()
        : null,
      es_personalizado: true
    };

    const resultado =
      await ControlesSeguridadModel.guardarControl(
        control,
        req.usuario.id
      );

    return res.status(201).json({
      estado: 'exitoso',
      mensaje: 'Control personalizado creado correctamente.',
      control: resultado
    });

  } catch (error) {
    console.error('ERROR AL CREAR CONTROL PERSONALIZADO:', error);

    return res.status(500).json({
      estado: 'error',
      error: 'No fue posible crear el control personalizado.',
      detalle: error.message
    });
  }
}

// ============================================
// ELIMINAR CONTROL PERSONALIZADO
// ============================================

async function eliminarControlPersonalizado(req, res) {
  try {
    const { codigo } = req.params;

    if (!codigo) {
      return res.status(400).json({
        error: 'Debes proporcionar el código del control.'
      });
    }

    const eliminado =
      await ControlesSeguridadModel.eliminarControlPersonalizado(
        codigo,
        req.usuario.id
      );

    if (!eliminado) {
      return res.status(404).json({
        error: 'No se encontró el control personalizado.'
      });
    }

    return res.status(200).json({
      estado: 'exitoso',
      mensaje: 'Control personalizado eliminado correctamente.',
      control: eliminado
    });

  } catch (error) {
    console.error('ERROR AL ELIMINAR CONTROL:', error);

    return res.status(500).json({
      estado: 'error',
      error: 'No fue posible eliminar el control personalizado.'
    });
  }
}

// ============================================
// RESTABLECER CONTROLES DEL USUARIO
// ============================================

async function restablecerControles(req, res) {
  try {
    const total =
      await ControlesSeguridadModel.restablecerControlesPorUsuario(
        req.usuario.id
      );

    return res.status(200).json({
      estado: 'exitoso',
      mensaje: 'El seguimiento de tus controles fue restablecido.',
      registros_eliminados: total
    });

  } catch (error) {
    console.error('ERROR AL RESTABLECER CONTROLES:', error);

    return res.status(500).json({
      estado: 'error',
      error: 'No fue posible restablecer los controles.'
    });
  }
}

module.exports = {
  obtenerControles,
  guardarControl,
  crearControlPersonalizado,
  eliminarControlPersonalizado,
  restablecerControles
};
