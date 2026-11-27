
"""
Servicio de IA de GRC IA.

Funcionalidades:
- RF05: Clasificación de activos mediante Random Forest.
- RF06: Generación de fichas de conocimiento.
- RF15: Análisis de múltiples activos.
- RF16: Evaluación de riesgos mediante Ollama.
- Matriz de riesgos 5x5 calculada mediante Python.

Uso:
    python app.py

Servicio disponible en:
    http://localhost:8000
"""

import json
import re
from pathlib import Path

import joblib
import uvicorn

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

from extractor import extraer_atributos
from ficha import analizar_activo, generar_ficha
from texto import normalizar
from ollama_service import analizar_con_ollama


# ==========================================================
# CONFIGURACIÓN
# ==========================================================

BASE = Path(__file__).resolve().parent

ARCHIVO_MODELO = BASE / "modelo" / "clasificador.joblib"
ARCHIVO_METRICAS = BASE / "modelo" / "metricas.json"

PUERTO = 8000

MODELO_OLLAMA = "qwen2.5:3b"


# ==========================================================
# CARGA DEL MODELO DE CLASIFICACIÓN
# ==========================================================

if not ARCHIVO_MODELO.exists():
    raise SystemExit(
        "No hay modelo entrenado. Ejecuta primero: python entrenar.py"
    )

_paquete = joblib.load(ARCHIVO_MODELO)

MODELO = _paquete["modelo"]
VERSION_MODELO = _paquete["version"]

METRICAS = (
    json.loads(ARCHIVO_METRICAS.read_text(encoding="utf-8"))
    if ARCHIVO_METRICAS.exists()
    else {}
)


# ==========================================================
# PALABRAS CLAVE PARA JUSTIFICAR LA CLASIFICACIÓN
# ==========================================================

PALABRAS_CLAVE = {

    "Computadores y dispositivos": [
        "portatil", "computador", "equipo", "pc", "tablet",
        "celular", "impresora", "escaner", "macbook",
        "iphone", "ipad", "camara"
    ],

    "Servidores": [
        "servidor", "server", "nas", "maquinas virtuales",
        "rack", "dominio"
    ],

    "Aplicaciones y sistemas": [
        "software", "sistema", "aplicacion", "programa",
        "erp", "crm", "pagina web", "facturacion",
        "nomina", "antivirus", "intranet"
    ],

    "Bases de datos": [
        "base de datos", "bases de datos",
        "tablas", "esquema", "registros"
    ],

    "Servicios en la nube": [
        "nube", "cloud", "hosting", "suscripcion",
        "cuenta", "bucket"
    ],

    "Redes y dispositivos de comunicación": [
        "router", "switch", "firewall", "wifi",
        "red", "vpn", "access point", "modem",
        "fibra", "cableado"
    ],
}


# ==========================================================
# MODELOS DE DATOS
# ==========================================================

class Solicitud(BaseModel):

    descripcion: str = Field(
        ...,
        min_length=3,
        max_length=2000
    )


# ==========================================================
# APLICACIÓN FASTAPI
# ==========================================================

app = FastAPI(
    title="GRC IA - Servicio de Inteligencia Artificial",
    description=(
        "Servicio de clasificación de activos y evaluación "
        "de riesgos tecnológicos mediante Inteligencia Artificial."
    ),
    version="1.0.0"
)


# ==========================================================
# FUNCIONES AUXILIARES
# ==========================================================

def contiene(texto: str, palabra: str) -> bool:

    return re.search(
        rf"\b{re.escape(palabra)}\b",
        texto
    ) is not None


def nivel(confianza: float) -> str:

    if confianza >= 0.7:
        return "Alta"

    if confianza >= 0.5:
        return "Media"

    return "Baja"


# ==========================================================
# MATRIZ DE EVALUACIÓN DE RIESGOS 5 X 5
# ==========================================================

def calcular_nivel_riesgo(probabilidad, impacto):
    """
    Calcula el nivel de riesgo mediante una matriz 5x5.

    Probabilidad: 1 a 5.
    Impacto: 1 a 5.

    Resultado = Probabilidad x Impacto.

    Clasificación:
        1 a 4   = Bajo
        5 a 9   = Medio
        10 a 16 = Alto
        17 a 25 = Crítico
    """

    try:

        # Evitar aceptar valores decimales o booleanos.
        if isinstance(probabilidad, bool) or isinstance(impacto, bool):
            raise ValueError("Los valores deben ser números enteros.")

        probabilidad_numero = float(probabilidad)
        impacto_numero = float(impacto)

        if not probabilidad_numero.is_integer():
            raise ValueError("La probabilidad debe ser un número entero.")

        if not impacto_numero.is_integer():
            raise ValueError("El impacto debe ser un número entero.")

        probabilidad = int(probabilidad_numero)
        impacto = int(impacto_numero)

    except (TypeError, ValueError, OverflowError):

        raise ValueError(
            "La probabilidad y el impacto deben ser números enteros."
        )

    if not 1 <= probabilidad <= 5:

        raise ValueError(
            f"Probabilidad fuera del rango permitido (1-5): {probabilidad}"
        )

    if not 1 <= impacto <= 5:

        raise ValueError(
            f"Impacto fuera del rango permitido (1-5): {impacto}"
        )

    resultado = probabilidad * impacto

    if resultado <= 4:

        nivel_riesgo = "Bajo"

    elif resultado <= 9:

        nivel_riesgo = "Medio"

    elif resultado <= 16:

        nivel_riesgo = "Alto"

    else:

        nivel_riesgo = "Crítico"

    return {

        "probabilidad": probabilidad,

        "impacto": impacto,

        "resultado_riesgo": resultado,

        "nivel_riesgo": nivel_riesgo

    }


# ==========================================================
# RECALCULAR TODOS LOS ESCENARIOS DE RIESGO
# ==========================================================

def recalcular_escenarios_riesgo(analisis):
    """
    Recalcula el nivel de riesgo de cada escenario.

    La probabilidad y el impacto son estimados por Ollama.
    El resultado y el nivel definitivo son calculados por Python.

    No se utiliza la clasificación de riesgo proporcionada
    originalmente por Ollama.
    """

    riesgos = analisis.get("escenarios_de_riesgo", [])

    if not isinstance(riesgos, list):

        raise ValueError(
            "El campo escenarios_de_riesgo debe ser una lista."
        )

    print("\n========== MATRIZ DE RIESGOS 5 X 5 ==========")

    for indice, riesgo in enumerate(riesgos):

        if not isinstance(riesgo, dict):

            raise ValueError(
                f"El escenario de riesgo número {indice + 1} "
                "no tiene un formato válido."
            )

        # Obtener las puntuaciones generadas por Ollama.
        probabilidad = riesgo.get("probabilidad")

        impacto = riesgo.get("impacto")

        # Calcular el resultado mediante Python.
        evaluacion = calcular_nivel_riesgo(
            probabilidad,
            impacto
        )

        # Reemplazar los valores originales.
        riesgo["probabilidad"] = evaluacion["probabilidad"]

        riesgo["impacto"] = evaluacion["impacto"]

        riesgo["resultado_riesgo"] = evaluacion["resultado_riesgo"]

        riesgo["nivel_riesgo"] = evaluacion["nivel_riesgo"]

        print(
            f"\nRiesgo {indice + 1}: "
            f"{riesgo.get('nombre', 'Sin nombre')}"
        )

        print(
            f"Probabilidad: {evaluacion['probabilidad']}"
        )

        print(
            f"Impacto: {evaluacion['impacto']}"
        )

        print(
            f"Resultado: {evaluacion['resultado_riesgo']}"
        )

        print(
            f"Nivel definitivo: {evaluacion['nivel_riesgo']}"
        )

    print("\n=============================================\n")

    return analisis


# ==========================================================
# RF01 - VERIFICACIÓN DEL SERVICIO
# ==========================================================

@app.get("/salud")
def salud():

    return {
        "estado": "ok",
        "servicio": "GRC IA",
        "modelo_clasificacion": VERSION_MODELO,
        "modelo_analisis_riesgos": MODELO_OLLAMA
    }


# ==========================================================
# RF05 - CLASIFICACIÓN DE ACTIVOS
# ==========================================================

@app.post("/clasificar")
def clasificar(solicitud: Solicitud):

    descripcion = solicitud.descripcion.strip()

    if len(descripcion) < 3:

        raise HTTPException(
            status_code=400,
            detail="Describe el activo con algunas palabras más."
        )

    atributos = extraer_atributos(descripcion)

    pista = atributos.pop("_pista_catalogo")

    texto = normalizar(descripcion)

    probabilidades = dict(
        zip(
            MODELO.classes_,
            (
                float(p)
                for p in MODELO.predict_proba([descripcion])[0]
            )
        )
    )

    if pista:

        probabilidades = {
            c: 0.7 * p + (
                0.3 if c == pista["categoria_sugerida"] else 0.0
            )
            for c, p in probabilidades.items()
        }

    ranking = sorted(
        probabilidades.items(),
        key=lambda x: x[1],
        reverse=True
    )

    categoria, confianza = ranking[0]

    encontradas = [
        p
        for p in PALABRAS_CLAVE.get(categoria, [])
        if contiene(texto, p)
    ]

    sin_evidencia = (
        not pista
        and not any(
            contiene(texto, p)
            for palabras in PALABRAS_CLAVE.values()
            for p in palabras
        )
    )

    if sin_evidencia:

        confianza = min(confianza, 0.3)

    justificacion = [

        f"El modelo de aprendizaje automático (Random Forest) "
        f"asignó la categoría «{categoria}» "
        f"con {confianza:.0%} de confianza."

    ]

    if encontradas:

        justificacion.append(
            "Palabras de la descripción que apoyan esta categoría: "
            + ", ".join(encontradas)
            + "."
        )

    if pista:

        if pista["categoria_sugerida"] == categoria:

            justificacion.append(
                f"Se reconoció el producto {pista['producto']} "
                f"({pista['fabricante']}), que corresponde a esta categoría; "
                f"esto reforzó la confianza."
            )

        else:

            justificacion.append(
                f"Se reconoció el producto {pista['producto']}, "
                f"que suele ser «{pista['categoria_sugerida']}». "
                f"Revisa cuál describe mejor tu activo."
            )

    advertencia = None

    if sin_evidencia:

        advertencia = (
            "No se reconoció ningún término de un activo tecnológico. "
            "Describe el activo con más detalle."
        )

    elif confianza < 0.5:

        advertencia = (
            "La confianza es baja: la descripción es ambigua "
            "o el activo es poco común. Verifica la categoría."
        )

    return {

        "categoria": categoria,

        "confianza": round(confianza, 3),

        "nivel_confianza": nivel(confianza),

        "alternativas": [
            {
                "categoria": c,
                "probabilidad": round(float(p), 3)
            }
            for c, p in ranking[1:3]
        ],

        "atributos": atributos,

        "justificacion": justificacion,

        "advertencia": advertencia,

        "generado_con_ia": True,

        "modelo": {
            "tipo": "Random Forest",
            "version": VERSION_MODELO,
            "precision_validacion": METRICAS.get(
                "precision_validacion"
            )
        }

    }


# ==========================================================
# RF06 - FICHA DE CONOCIMIENTO DEL ACTIVO
# ==========================================================

@app.post("/ficha")
def ficha(activo: dict):

    if not activo.get("nombre_activo"):

        raise HTTPException(
            status_code=400,
            detail="Faltan los datos del activo."
        )

    return generar_ficha(activo)


# ==========================================================
# RF15 - ANÁLISIS DE MÚLTIPLES ACTIVOS
# ==========================================================

@app.post("/analisis-activos")
def analisis_activos(activos: list[dict]):

    return [
        analizar_activo(activo)
        for activo in activos[:1000]
    ]


# ==========================================================
# RF16 - EVALUACIÓN DE RIESGOS CON OLLAMA
# ==========================================================

@app.post("/evaluar-riesgo")
async def evaluar_riesgo(request: Request):

    """
    Recibe las respuestas completas del formulario,
    las envía a Ollama y obtiene el análisis de riesgos.

    Posteriormente, Python calcula el nivel definitivo
    mediante la matriz de riesgos 5x5.
    """

    # ------------------------------------------------------
    # 1. RECIBIR Y VALIDAR EL JSON
    # ------------------------------------------------------

    try:

        activo = await request.json()

    except Exception as error:

        print("ERROR AL LEER JSON:", str(error))

        raise HTTPException(
            status_code=400,
            detail="El cuerpo de la solicitud no contiene un JSON válido."
        )

    if not isinstance(activo, dict):

        raise HTTPException(
            status_code=400,
            detail="Los datos del activo deben enviarse como un objeto JSON."
        )

    print("\n========== ACTIVO RECIBIDO ==========")

    print(json.dumps(
        activo,
        indent=4,
        ensure_ascii=False
    ))

    print("=====================================\n")

    # ------------------------------------------------------
    # 2. VALIDAR EL ACTIVO
    # ------------------------------------------------------

    nombre = activo.get("nombre_activo")

    if not isinstance(nombre, str) or not nombre.strip():

        raise HTTPException(
            status_code=400,
            detail="Falta el nombre del activo."
        )

    # ------------------------------------------------------
    # 3. INSTRUCCIONES PARA CLARA IA
    # ------------------------------------------------------

    prompt = """
Eres CLARA IA SECURITY ANALYST, especialista en ciberseguridad
y gestión de riesgos tecnológicos.

Tu metodología se basa en:
- ISO/IEC 27005:2022 para identificar y evaluar riesgos.
- ISO/IEC 27002:2022 para recomendar controles.
- Principios CIA: confidencialidad, integridad y disponibilidad.

OBJETIVO:
Analizar todas las respuestas del activo proporcionadas
por el usuario. Identificar amenazas, vulnerabilidades,
escenarios de riesgo y acciones de tratamiento.

REGLAS DE ANÁLISIS:

1. Analiza todos los campos recibidos, relacionando
   la información disponible.

2. AMENAZAS:
Identifica eventos que puedan afectar al activo.
Explica cómo podrían materializarse y utiliza evidencias
de las respuestas. No confundas amenazas con incidentes.

3. VULNERABILIDADES:
Identifica debilidades de seguridad.
Clasifícalas como:
- Declarada: confirmada por el usuario.
- Inferida: deducida de la información.
- No verificada: indicios insuficientes para confirmarla.

No confundas información faltante con controles inexistentes.

4. ESCENARIOS DE RIESGO:
Relaciona activo, amenaza, vulnerabilidad, evento
y consecuencia.
Evalúa cada escenario considerando los tres principios CIA.
No generes escenarios sin fundamento.

5. EVALUACIÓN:
Probabilidad: 1 a 5.
Impacto: 1 a 5.

Escala de impacto:
1 Insignificante, 2 Menor, 3 Moderado,
4 Mayor, 5 Crítico.

Evalúa confidencialidad, integridad y disponibilidad
individualmente y justifica cada valoración.

Entrega probabilidad e impacto como números enteros.
Calcula también el resultado preliminar:
probabilidad × impacto.

Clasificación:
1-4: Bajo.
5-9: Medio.
10-16: Alto.
17-25: Crítico.

Las puntuaciones son estimaciones preliminares.

6. TRATAMIENTO:
Recomienda controles aplicables de ISO/IEC 27002:2022.
Considera las categorías:
5 Organizacionales, 6 Personas,
7 Físicos y 8 Tecnológicos.

Para cada recomendación indica:
- Código y nombre del control.
- Categoría.
- Justificación.
- Acción concreta.
- Riesgo relacionado.
- Tipo: Implementar, Fortalecer o Verificar.
- Prioridad: Alta, Media o Baja.

No inventes códigos ni nombres de controles.
Si no puedes identificar un control con seguridad,
indica que requiere validación normativa.

7. INFORMACIÓN FALTANTE:
Formula preguntas específicas para aclarar debilidades,
controles y condiciones de seguridad desconocidas.

REGLAS OBLIGATORIAS:
- No inventes datos, incidentes ni controles.
- No confundas amenazas con vulnerabilidades.
- No presentes inferencias como hechos confirmados.
- No repitas hallazgos.
- No descartes información relevante.
- Analiza todos los campos recibidos.
- Relaciona cada hallazgo con su evidencia.
- Responde exclusivamente en español.
- Devuelve únicamente JSON válido.
- No utilices Markdown ni explicaciones fuera del JSON.

ESTRUCTURA DE SALIDA:

{
  "resumen": "",
  "amenazas": [
    {
      "nombre": "",
      "descripcion": "",
      "activo_afectado": "",
      "evidencia": [],
      "confianza": "Alta"
    }
  ],
  "vulnerabilidades": [
    {
      "nombre": "",
      "descripcion": "",
      "activo_afectado": "",
      "evidencia": [],
      "estado": "Declarada",
      "confianza": "Alta"
    }
  ],
  "escenarios_de_riesgo": [
    {
      "nombre": "",
      "descripcion": "",
      "activo_afectado": "",
      "amenaza": "",
      "vulnerabilidad": "",
      "evento_riesgo": "",
      "consecuencia": "",
      "impacto_cia": {
        "confidencialidad": "",
        "integridad": "",
        "disponibilidad": ""
      },
      "probabilidad": 1,
      "impacto": 1,
      "resultado_riesgo": 1,
      "nivel_riesgo": "Bajo",
      "justificacion": ""
    }
  ],
  "impactos": {
    "confidencialidad": "",
    "integridad": "",
    "disponibilidad": ""
  },
  "recomendaciones_de_tratamiento": [
    {
      "accion": "",
      "riesgo_relacionado": "",
      "vulnerabilidad_relacionada": "",
      "control_iso": {
        "codigo": "",
        "nombre": "",
        "categoria": "Tecnológico",
        "justificacion": ""
      },
      "tipo_accion": "Implementar",
      "objetivo": "",
      "prioridad": "Alta"
    }
  ],
  "informacion_faltante": [
    {
      "dato_requerido": "",
      "motivo": "",
      "pregunta": ""
    }
  ],
  "conclusion": ""
}

Los arreglos deben incluir todos los hallazgos
que tengan sustento en la información recibida.
Si no existen hallazgos, devuelve [].
No generes resultados ficticios para completar la estructura.
"""


    # ------------------------------------------------------
    # 4. ENVIAR TODAS LAS RESPUESTAS A OLLAMA
    # ------------------------------------------------------

    try:

        print("\nCLARA IA: iniciando análisis del activo...")

        resultado = analizar_con_ollama(
            prompt=prompt,
            contexto=activo
        )

        # ==================================================
        # DEPURACIÓN: RESULTADO ORIGINAL DE CLARA IA
        # ==================================================

        print("\n")
        print("=" * 65)
        print("       RESULTADO ORIGINAL DE CLARA IA")
        print("=" * 65)

        print(json.dumps(
            resultado,
            indent=4,
            ensure_ascii=False,
            default=str
        ))

        # --------------------------------------------------
        # COMPROBAR QUE EL RESULTADO SEA UN DICCIONARIO
        # --------------------------------------------------

        if not isinstance(resultado, dict):

            print("\nERROR: Ollama no devolvió un diccionario JSON.")

            print("Tipo recibido:", type(resultado).__name__)

            raise ValueError(
                "Ollama no devolvió un objeto JSON."
            )

        # ==================================================
        # 5. RECALCULAR LOS NIVELES DE RIESGO CON PYTHON
        # ==================================================

        print("\n")
        print("=" * 65)
        print("       EVALUACIÓN MEDIANTE MATRIZ 5 X 5")
        print("=" * 65)

        resultado = recalcular_escenarios_riesgo(resultado)

        print("CLARA IA: niveles de riesgo recalculados por Python.")

        print("=" * 65)

        # ==================================================
        # 6. CANTIDAD DE HALLAZGOS
        # ==================================================

        print("\n")
        print("=" * 65)
        print("          CANTIDAD DE HALLAZGOS")
        print("=" * 65)

        amenazas = resultado.get("amenazas", [])
        vulnerabilidades = resultado.get("vulnerabilidades", [])
        riesgos = resultado.get("escenarios_de_riesgo", [])
        recomendaciones = resultado.get(
            "recomendaciones_de_tratamiento", []
        )
        informacion_faltante = resultado.get(
            "informacion_faltante", []
        )

        categorias = {
            "Amenazas": amenazas,
            "Vulnerabilidades": vulnerabilidades,
            "Escenarios de riesgo": riesgos,
            "Recomendaciones": recomendaciones,
            "Información faltante": informacion_faltante
        }

        for categoria, elementos in categorias.items():

            if isinstance(elementos, list):

                print(f"{categoria}: {len(elementos)}")

            else:

                print(
                    f"{categoria}: FORMATO INCORRECTO "
                    f"({type(elementos).__name__})"
                )

        print("=" * 65)

        # ==================================================
        # 7. DISTRIBUCIÓN DE RIESGOS
        # ==================================================

        if isinstance(riesgos, list):

            print("\n========== DISTRIBUCIÓN DE RIESGOS ==========")

            distribucion = {
                "Bajo": 0,
                "Medio": 0,
                "Alto": 0,
                "Crítico": 0
            }

            for riesgo in riesgos:

                if isinstance(riesgo, dict):

                    nivel_riesgo = riesgo.get(
                        "nivel_riesgo",
                        "Sin clasificar"
                    )

                    if nivel_riesgo in distribucion:

                        distribucion[nivel_riesgo] += 1

                    print(
                        f"- {riesgo.get('nombre', 'Sin nombre')}: "
                        f"{riesgo.get('resultado_riesgo', 'Sin puntuación')} "
                        f"({nivel_riesgo})"
                    )

            print("\nResumen:")

            for nivel_nombre, cantidad in distribucion.items():

                print(f"{nivel_nombre}: {cantidad}")

            print("=============================================\n")

        # ==================================================
        # 8. VALIDACIÓN DE ESTRUCTURA
        # ==================================================

        print("\n========== VALIDACIÓN DE ESTRUCTURA ==========")

        campos_obligatorios = [
            "resumen",
            "amenazas",
            "vulnerabilidades",
            "escenarios_de_riesgo",
            "impactos",
            "recomendaciones_de_tratamiento",
            "informacion_faltante",
            "conclusion"
        ]

        for campo in campos_obligatorios:

            if campo in resultado:

                print(f"[OK] Campo encontrado: {campo}")

            else:

                print(f"[FALTA] Campo ausente: {campo}")

        print("==============================================\n")

        # --------------------------------------------------
        # VALIDAR QUE LOS ARREGLOS TENGAN EL FORMATO CORRECTO
        # --------------------------------------------------

        for campo in [
            "amenazas",
            "vulnerabilidades",
            "escenarios_de_riesgo",
            "recomendaciones_de_tratamiento",
            "informacion_faltante"
        ]:

            if campo in resultado and not isinstance(
                resultado[campo], list
            ):

                print(
                    f"ADVERTENCIA: el campo '{campo}' "
                    "no contiene una lista."
                )

        # ==================================================
        # 9. FINALIZACIÓN
        # ==================================================

        print("\nCLARA IA: análisis completado correctamente.")

        # --------------------------------------------------
        # 10. DEVOLVER RESULTADO A NODE.JS
        # --------------------------------------------------

        return {

            "estado": "exitoso",

            "activo": nombre,

            "analisis": resultado,

            "generado_con_ia": True,

            "modelo": MODELO_OLLAMA,

            "metodologia": "ISO 27005"

        }

    except Exception as error:

        print("\n========== ERROR EN OLLAMA / EVALUACIÓN ==========")

        print(type(error).__name__)

        print(str(error))

        print("=====================================\n")

        raise HTTPException(
            status_code=503,
            detail=(
                "No fue posible evaluar el riesgo con Ollama: "
                + str(error)
            )
        )


# ==========================================================
# INICIO DEL SERVIDOR
# ==========================================================

if __name__ == "__main__":

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=PUERTO
    )
