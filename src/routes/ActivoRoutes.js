
// routes/activosRoutes.js
const express = require('express');
const router = express.Router();

const ActivoController = require('../controllers/ActivController');
const verificarToken = require('../middlewares/authMiddleware');


router.post(
  '/clasificar',
  verificarToken,
  ActivoController.clasificarActivo
);

// ============================================
// EVALUACIONES DE RIESGO
// IMPORTANTE: ESTA RUTA DEBE IR ANTES DE /:id
// ============================================
router.get(
  '/evaluaciones-riesgos',
  verificarToken,
  ActivoController.listarEvaluacionesRiesgo
);

// ============================================
// REGISTRAR Y CONSULTAR ACTIVOS
// ============================================
router.post(
  '/',
  verificarToken,
  ActivoController.registrarActivo
);

router.get(
  '/',
  verificarToken,
  ActivoController.obtenerActivos
);

// ============================================
// OPERACIONES POR ID
// ============================================
router.get(
  '/:id/ficha',
  verificarToken,
  ActivoController.obtenerFichaActivo
);

router.post(
  '/:id/evaluar-riesgo',
  verificarToken,
  ActivoController.evaluarRiesgoActivo
);

router.get(
  '/:id',
  verificarToken,
  ActivoController.obtenerActivoPorId
);

router.put(
  '/:id',
  verificarToken,
  ActivoController.actualizarActivo
);

router.delete(
  '/:id',
  verificarToken,
  ActivoController.eliminarActivo
);

module.exports = router;