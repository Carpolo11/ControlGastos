
const express = require('express');
const router = express.Router();

const ControlesSeguridadController =
  require('../controllers/ControlesSeguridadController');

const verificarToken =
  require('../middlewares/authMiddleware');

// ============================================
// CONSULTAR CONTROLES DEL USUARIO
// ============================================

router.get(
  '/',
  verificarToken,
  ControlesSeguridadController.obtenerControles
);

// ============================================
// CREAR CONTROL PERSONALIZADO
// ============================================

router.post(
  '/',
  verificarToken,
  ControlesSeguridadController.crearControlPersonalizado
);

// ============================================
// RESTABLECER SEGUIMIENTO DEL USUARIO
// ============================================

router.delete(
  '/',
  verificarToken,
  ControlesSeguridadController.restablecerControles
);

// ============================================
// ACTUALIZAR ESTADO DE UN CONTROL
// ============================================

router.put(
  '/:codigo',
  verificarToken,
  ControlesSeguridadController.guardarControl
);

// ============================================
// ELIMINAR CONTROL PERSONALIZADO
// ============================================

router.delete(
  '/:codigo',
  verificarToken,
  ControlesSeguridadController.eliminarControlPersonalizado
);

module.exports = router;
