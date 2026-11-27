import requests
import json

# ============================================
# CONFIGURACIÓN DE OLLAMA
# ============================================

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen2.5:3b"
TIMEOUT = 600

# Cuánto tiempo se mantiene el modelo cargado en memoria
KEEP_ALIVE = "30m"

# Máximo de tokens que puede generar (el JSON de salida es largo)
NUM_PREDICT = 3500


# ============================================
# ANALIZAR ACTIVO CON CLARA IA
# ============================================

def analizar_con_ollama(prompt, contexto=None):

    contexto = contexto or {}

    # Convertir el contexto a JSON
    contexto_json = json.dumps(
        contexto,
        ensure_ascii=False,
        indent=2,
        default=str
    )

    # ========================================
    # MENSAJES PARA OLLAMA
    # ========================================

    mensajes = [
        {
            "role": "system",
            "content": """
Eres CLARA IA SECURITY ANALYST.

Eres especialista en ciberseguridad y gestión de
riesgos tecnológicos bajo ISO/IEC 27005:2022.

Tu responsabilidad es analizar los activos tecnológicos
utilizando exclusivamente la información proporcionada.

REGLAS OBLIGATORIAS:

1. Analiza todos los campos recibidos del activo.
2. No ignores las amenazas seleccionadas por el usuario.
3. No cambies el nombre, tipo, uso ni características del activo.
4. No inventes aplicaciones, servidores, incidentes,
   ataques ocurridos ni evidencias.
5. Diferencia claramente:
   - Amenaza: causa potencial de un incidente.
   - Vulnerabilidad: debilidad que puede ser explotada.
   - Riesgo: posibilidad de que una amenaza explote
     una vulnerabilidad y produzca consecuencias.
6. No confundas una amenaza seleccionada con un incidente
   que realmente haya ocurrido.
7. Si una vulnerabilidad no está confirmada, identifícala
   como potencial y explica qué falta verificar.
8. Relaciona cada escenario con el activo real recibido.
9. Considera confidencialidad, integridad y disponibilidad.
10. Utiliza los impactos declarados por el usuario.
11. No contradigas los datos proporcionados.
12. Si faltan datos, indícalos en informacion_faltante.
13. No generes escenarios duplicados.
14. Las recomendaciones deben ser concretas y relacionadas
    con los riesgos identificados.
15. Utiliza controles de ISO/IEC 27002:2022 cuando corresponda.

EVALUACIÓN:

Probabilidad: 1 a 5.
Impacto: 1 a 5.

La puntuación definitiva será calculada posteriormente
por el sistema Python:

Resultado = Probabilidad x Impacto.

Clasificación:
1 a 4: Bajo.
5 a 9: Medio.
10 a 16: Alto.
17 a 25: Crítico.

Puedes proponer probabilidad e impacto de 1 a 5,
pero debes justificar ambas puntuaciones.

No inventes el resultado matemático.
No fuerces una clasificación para justificar una conclusión.

FORMATO:

Responde exclusivamente con JSON válido.
Respeta exactamente la estructura solicitada por el usuario.
No utilices Markdown ni explicaciones fuera del JSON.
"""
        },
        {
            "role": "user",
            "content": (
                "INFORMACIÓN DEL ACTIVO:\n"
                + contexto_json
                + "\n\nINSTRUCCIONES DEL ANÁLISIS:\n"
                + str(prompt)
            )
        }
    ]

    respuesta = None

    try:

        # ========================================
        # REGISTRO DE INFORMACIÓN ENVIADA
        # ========================================

        print("\n========== DATOS ENVIADOS A OLLAMA ==========")
        print("Modelo:", MODEL)
        print("Campos del activo:", list(contexto.keys()))
        print("Cantidad de caracteres del contexto:", len(contexto_json))
        print("Cantidad de caracteres del prompt:", len(str(prompt)))
        print("=============================================\n")

        # ========================================
        # SOLICITUD A OLLAMA
        # ========================================

        respuesta = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "messages": mensajes,
                "stream": False,
                "format": "json",
                "keep_alive": KEEP_ALIVE,
                "options": {
                    "temperature": 0.1,
                    "top_p": 0.9,
                    "repeat_penalty": 1.1,
                    "num_ctx": 8192,
                    "num_predict": NUM_PREDICT
                }
            },
            timeout=TIMEOUT
        )

        respuesta.raise_for_status()

        datos = respuesta.json()

        # ========================================
        # INFORMACIÓN DEL PROCESAMIENTO
        # ========================================

        print("\n========== INFORMACIÓN DE OLLAMA ==========")
        print("Modelo utilizado:", datos.get("model"))
        print("Tokens de entrada:", datos.get("prompt_eval_count"))
        print("Tokens de salida:", datos.get("eval_count"))
        print("Motivo de finalización:", datos.get("done_reason"))

        duracion_total = datos.get("total_duration")
        if duracion_total:
            print("Duración total (s):", round(duracion_total / 1e9, 1))

        print("===========================================\n")

        # ========================================
        # EXTRAER RESPUESTA
        # ========================================

        contenido = datos.get("message", {}).get("content", "")

        if not contenido:
            raise Exception("Ollama devolvió una respuesta vacía.")

        print("\n========== RESPUESTA ORIGINAL DE OLLAMA ==========")
        print(contenido)
        print("==================================================\n")

        # ========================================
        # CONVERTIR A JSON
        # ========================================

        try:
            resultado = json.loads(contenido)

        except json.JSONDecodeError as error:
            print("Error interpretando JSON:", error)
            print("Contenido recibido:", contenido)

            # Si Ollama paró por límite de tokens, el JSON quedó cortado
            if datos.get("done_reason") == "length":
                raise Exception(
                    "CLARA IA se quedó sin tokens y el JSON quedó "
                    "incompleto. Aumenta NUM_PREDICT o reduce la "
                    "cantidad de hallazgos solicitados."
                )

            raise Exception(
                "CLARA IA generó una respuesta que no es JSON válido."
            )

        # ========================================
        # VALIDAR RESPUESTA
        # ========================================

        if not isinstance(resultado, dict):
            raise Exception(
                "La respuesta de CLARA IA no es un objeto JSON."
            )

        print("========== VALIDACIÓN DE CLARA IA ==========")
        print("Modelo:", MODEL)
        print("Tipo de respuesta:", type(resultado).__name__)
        print("Campos recibidos:", list(resultado.keys()))
        print("============================================\n")

        return resultado

    # ============================================
    # MANEJO DE ERRORES
    # ============================================

    except requests.exceptions.ConnectionError:
        raise Exception(
            "No se pudo conectar con Ollama. "
            "Verifica que esté ejecutándose."
        )

    except requests.exceptions.Timeout:
        raise Exception(
            "Ollama tardó demasiado en responder."
        )

    except requests.exceptions.HTTPError as error:
        detalle = respuesta.text[:1000] if respuesta is not None else ""
        raise Exception(
            f"Error HTTP de Ollama: {error}. "
            f"Respuesta: {detalle}"
        )

    except requests.exceptions.RequestException as error:
        raise Exception(
            f"Error de comunicación con Ollama: {error}"
        )