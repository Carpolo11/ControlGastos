const { fetch, Agent } = require('undici');

const IA_URL = process.env.IA_SERVICE_URL || 'http://127.0.0.1:8000';

// 10 minutos (igual que TIMEOUT = 600 en ollama_service.py)
const TIMEOUT_MS = 600000;

// Agente con timeouts largos para que undici no corte a los 300 s
const agente = new Agent({
    headersTimeout: TIMEOUT_MS,
    bodyTimeout: TIMEOUT_MS,
    connectTimeout: 30000
});

// Enviar el activo a CLARA IA para evaluar sus riesgos
async function evaluarRiesgo(activo) {

    console.log('CLARA IA: enviando activo para evaluación de riesgos...');

    // No enviar información personal innecesaria
    const {
        usuario_id,
        responsable,
        propietario,
        ...datosParaIA
    } = activo;

    const respuesta = await fetch(`${IA_URL}/evaluar-riesgo`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(datosParaIA),
        signal: AbortSignal.timeout(TIMEOUT_MS),
        dispatcher: agente
    });

    // Leer como texto primero por si la respuesta no es JSON válido
    const texto = await respuesta.text();

    let resultado;

    try {
        resultado = JSON.parse(texto);
    } catch {
        throw new Error(
            `CLARA IA devolvió una respuesta no válida (HTTP ${respuesta.status}): ` +
            texto.slice(0, 200)
        );
    }

    if (!respuesta.ok) {
        throw new Error(
            resultado.detail ||
            resultado.error ||
            'No fue posible evaluar los riesgos del activo.'
        );
    }

    if (!resultado.analisis) {
        throw new Error('CLARA IA no devolvió un análisis válido.');
    }

    console.log('CLARA IA: evaluación recibida correctamente.');

    return resultado;
}

module.exports = {
    evaluarRiesgo
};