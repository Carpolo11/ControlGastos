
"""
Servicio de IA de GRC IA.

Funcionalidades:
- RF05: Clasificación de activos mediante Random Forest.
- RF06: Generación de fichas de conocimiento.
- RF15: Análisis de múltiples activos.
- RF16: Evaluación de riesgos mediante Ollama.
- Matriz de riesgos 5x5 calculada mediante Python.
- Generación y normalización de descripciones de escenarios.

Uso:
    python app.py

Servicio:
    http://127.0.0.1:8000
"""

import json
import re
import asyncio
import logging

from pathlib import Path

import joblib
import uvicorn

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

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

MODELO_OLLAMA = "qwen2.5:7b"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger("GRC_IA")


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


def texto_seguro(valor, valor_defecto=""):

    if isinstance(valor, str):
        return valor.strip()

    if isinstance(valor, (int, float)):
        return str(valor)

    return valor_defecto


# ==========================================================
# GENERAR DESCRIPCIÓN DE RESPALDO DEL ESCENARIO
# ==========================================================

def generar_descripcion_escenario(riesgo, activo=None):

    nombre_activo = texto_seguro(
        (activo or {}).get("nombre_activo"),
        "el activo tecnológico"
    )

    amenaza = texto_seguro(
        riesgo.get("amenaza")
        or riesgo.get("amenaza_principal"),
        "una amenaza de seguridad"
    )

    vulnerabilidad = texto_seguro(
        riesgo.get("vulnerabilidad")
        or riesgo.get("vulnerabilidad_principal"),
        "una debilidad de seguridad"
    )

    consecuencia = texto_seguro(
        riesgo.get("consecuencia")
        or riesgo.get("impacto_potencial")
        or riesgo.get("consecuencia_potencial"),
        "afectaciones a la seguridad de la información"
    )

    descripcion = (
        f"El activo tecnológico «{nombre_activo}» podría verse "
        f"afectado por la amenaza de {amenaza}. Esta amenaza "
        f"podría aprovechar la vulnerabilidad identificada como "
        f"{vulnerabilidad}, permitiendo que se materialice un "
        f"incidente de seguridad. Como resultado, podrían "
        f"presentarse consecuencias como: {consecuencia}"
    )

    return descripcion + "."


# ==========================================================
# NORMALIZACIÓN DE LA RESPUESTA DE OLLAMA
# ==========================================================

def normalizar_resultado_ollama(resultado, activo=None):

    if not isinstance(resultado, dict):

        raise ValueError(
            "La respuesta de Ollama debe ser un objeto JSON."
        )

    resultado = resultado.copy()

    equivalencias = {

        "escenarios_de_riesgo": [
            "escenarios",
            "riesgos",
            "escenarios_riesgo"
        ],

        "recomendaciones_de_tratamiento": [
            "recomendaciones",
            "tratamientos",
            "recomendaciones_tratamiento"
        ],

        "informacion_faltante": [
            "datos_faltantes",
            "informacion_adicional",
            "datos_adicionales"
        ]

    }

    for campo_principal, alternativas in equivalencias.items():

        if campo_principal not in resultado:

            for alternativa in alternativas:

                if alternativa in resultado:

                    resultado[campo_principal] = resultado[alternativa]

                    print(
                        f"Normalización: '{alternativa}' "
                        f"convertido a '{campo_principal}'."
                    )

                    break

    campos_lista = [
        "amenazas",
        "vulnerabilidades",
        "escenarios_de_riesgo",
        "recomendaciones_de_tratamiento",
        "informacion_faltante"
    ]

    for campo in campos_lista:

        if campo not in resultado:
            resultado[campo] = []

        if not isinstance(resultado[campo], list):

            raise ValueError(
                f"El campo '{campo}' debe ser una lista. "
                f"Se recibió: {type(resultado[campo]).__name__}."
            )

    # ------------------------------------------------------
    # NORMALIZAR ESCENARIOS
    # ------------------------------------------------------

    escenarios_normalizados = []

    for indice, riesgo in enumerate(
        resultado["escenarios_de_riesgo"]
    ):

        if not isinstance(riesgo, dict):

            raise ValueError(
                f"El escenario {indice + 1} no tiene un formato válido."
            )

        riesgo = riesgo.copy()

        if not riesgo.get("nombre_escenario"):

            riesgo["nombre_escenario"] = (
                riesgo.get("nombre")
                or riesgo.get("titulo")
                or riesgo.get("escenario")
                or riesgo.get("name")
                or f"Escenario de riesgo {indice + 1}"
            )

        if not texto_seguro(riesgo.get("descripcion")):

            riesgo["descripcion"] = (
                riesgo.get("descripcion_escenario")
                or riesgo.get("descripcion_riesgo")
                or riesgo.get("detalle")
                or riesgo.get("explicacion")
                or riesgo.get("resumen")
                or riesgo.get("escenario_riesgo")
                or ""
            )

        riesgo["descripcion"] = texto_seguro(
            riesgo.get("descripcion")
        )

        if not riesgo["descripcion"]:

            riesgo["descripcion"] = generar_descripcion_escenario(
                riesgo,
                activo
            )

            print(
                f"[AVISO] Escenario {indice + 1}: "
                "se generó una descripción de respaldo."
            )

        if not riesgo.get("amenaza"):

            riesgo["amenaza"] = (
                riesgo.get("amenaza_principal")
                or riesgo.get("threat")
                or ""
            )

        if not riesgo.get("vulnerabilidad"):

            riesgo["vulnerabilidad"] = (
                riesgo.get("vulnerabilidad_principal")
                or riesgo.get("weakness")
                or ""
            )

        if not riesgo.get("consecuencia"):

            riesgo["consecuencia"] = (
                riesgo.get("impacto_potencial")
                or riesgo.get("consecuencia_potencial")
                or ""
            )

        escenarios_normalizados.append(riesgo)

    resultado["escenarios_de_riesgo"] = escenarios_normalizados

    # ------------------------------------------------------
    # NORMALIZAR RECOMENDACIONES
    # ------------------------------------------------------

    recomendaciones_normalizadas = []

    for recomendacion in resultado[
        "recomendaciones_de_tratamiento"
    ]:

        if not isinstance(recomendacion, dict):

            raise ValueError(
                "Cada recomendación debe ser un objeto JSON."
            )

        recomendacion = recomendacion.copy()

        if not recomendacion.get("vulnerabilidad"):

            recomendacion["vulnerabilidad"] = (
                recomendacion.get("hallazgo")
                or recomendacion.get("debilidad")
                or ""
            )

        if not recomendacion.get("solucion"):

            recomendacion["solucion"] = (
                recomendacion.get("recomendacion")
                or recomendacion.get("tratamiento")
                or recomendacion.get("accion")
                or ""
            )

        recomendaciones_normalizadas.append(recomendacion)

    resultado["recomendaciones_de_tratamiento"] = (
        recomendaciones_normalizadas
    )

    # ------------------------------------------------------
    # RESUMEN Y CONCLUSIÓN
    # ------------------------------------------------------

    if not resultado.get("resumen"):

        resultado["resumen"] = (
            resultado.get("analisis_general")
            or resultado.get("descripcion_general")
            or "Análisis del activo realizado por CLARA IA."
        )

    if not resultado.get("conclusion"):

        resultado["conclusion"] = (
            resultado.get("conclusiones")
            or "La evaluación debe complementarse con la validación "
               "de los responsables de seguridad de la organización."
        )

    print("\nNormalización de respuesta: completada.")

    return resultado


# ==========================================================
# MATRIZ DE EVALUACIÓN DE RIESGOS 5 X 5
# ==========================================================

def calcular_nivel_riesgo(probabilidad, impacto):

    try:

        if isinstance(probabilidad, bool) or isinstance(impacto, bool):
            raise ValueError()

        probabilidad_numero = float(probabilidad)
        impacto_numero = float(impacto)

        if not probabilidad_numero.is_integer():
            raise ValueError()

        if not impacto_numero.is_integer():
            raise ValueError()

        probabilidad = int(probabilidad_numero)
        impacto = int(impacto_numero)

    except (TypeError, ValueError, OverflowError):

        raise ValueError(
            "La probabilidad y el impacto deben ser números enteros "
            "entre 1 y 5."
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

    riesgos = analisis.get("escenarios_de_riesgo", [])

    if not isinstance(riesgos, list):

        raise ValueError(
            "El campo escenarios_de_riesgo debe ser una lista."
        )

    print("\n========== MATRIZ DE RIESGOS 5 X 5 ==========")

    impactos_globales = {
        "confidencialidad": 0,
        "integridad": 0,
        "disponibilidad": 0
    }

    for indice, riesgo in enumerate(riesgos):

        if not isinstance(riesgo, dict):

            raise ValueError(
                f"El escenario {indice + 1} no tiene un formato válido."
            )

        nombre_riesgo = (
            riesgo.get("nombre_escenario")
            or riesgo.get("nombre")
            or f"Escenario de riesgo {indice + 1}"
        )

        dimensiones = [
            "confidencialidad",
            "integridad",
            "disponibilidad"
        ]

        # --------------------------------------------------
        # VALIDAR CIA
        # --------------------------------------------------

        for dimension in dimensiones:

            valor = riesgo.get(dimension)

            try:

                if isinstance(valor, bool):
                    raise ValueError()

                numero = float(valor)

                if not numero.is_integer():
                    raise ValueError()

                numero = int(numero)

                if not 1 <= numero <= 5:
                    raise ValueError()

                riesgo[dimension] = numero

            except (TypeError, ValueError, OverflowError):

                raise ValueError(
                    f"El escenario '{nombre_riesgo}' tiene un valor "
                    f"inválido en {dimension}. Debe ser un entero "
                    "entre 1 y 5."
                )

            impactos_globales[dimension] = max(
                impactos_globales[dimension],
                riesgo[dimension]
            )

        # --------------------------------------------------
        # IMPACTO GLOBAL
        # --------------------------------------------------

        impacto = max(
            riesgo["confidencialidad"],
            riesgo["integridad"],
            riesgo["disponibilidad"]
        )

        # --------------------------------------------------
        # PROBABILIDAD
        # --------------------------------------------------

        probabilidad = riesgo.get("probabilidad")

        if probabilidad is None:

            raise ValueError(
                f"El escenario '{nombre_riesgo}' no contiene "
                "probabilidad."
            )

        # --------------------------------------------------
        # MATRIZ 5X5
        # --------------------------------------------------

        evaluacion = calcular_nivel_riesgo(
            probabilidad,
            impacto
        )

        riesgo["nombre_escenario"] = nombre_riesgo

        riesgo["probabilidad"] = evaluacion["probabilidad"]

        riesgo["impacto"] = evaluacion["impacto"]

        riesgo["resultado_riesgo"] = evaluacion["resultado_riesgo"]

        riesgo["nivel_riesgo"] = evaluacion["nivel_riesgo"]

        print(f"\nRiesgo {indice + 1}: {nombre_riesgo}")

        print(f"Descripción: {riesgo.get('descripcion', '')}")

        print(f"Confidencialidad: {riesgo['confidencialidad']}")

        print(f"Integridad: {riesgo['integridad']}")

        print(f"Disponibilidad: {riesgo['disponibilidad']}")

        print(f"Probabilidad: {evaluacion['probabilidad']}")

        print(f"Impacto global: {evaluacion['impacto']}")

        print(f"Resultado: {evaluacion['resultado_riesgo']}")

        print(f"Nivel definitivo: {evaluacion['nivel_riesgo']}")

    # ------------------------------------------------------
    # CONSOLIDAR IMPACTOS DEL ACTIVO
    # ------------------------------------------------------

    analisis["impactos"] = impactos_globales

    print("\n========== IMPACTOS GLOBALES DEL ACTIVO ==========")

    print("Confidencialidad:", impactos_globales["confidencialidad"])

    print("Integridad:", impactos_globales["integridad"])

    print("Disponibilidad:", impactos_globales["disponibilidad"])

    print("==================================================")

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
# RF06 - FICHA DE CONOCIMIENTO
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
    Recibe el activo, ejecuta Ollama en un hilo de trabajo,
    normaliza el resultado y calcula la matriz 5x5 mediante Python.
    """

    # ------------------------------------------------------
    # 1. RECIBIR JSON
    # ------------------------------------------------------

    try:

        activo = await request.json()

    except Exception as error:

        logger.error("ERROR AL LEER JSON: %s", str(error))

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
    # 2. VALIDAR ACTIVO
    # ------------------------------------------------------

    nombre = activo.get("nombre_activo")

    if not isinstance(nombre, str) or not nombre.strip():

        raise HTTPException(
            status_code=400,
            detail="Falta el nombre del activo."
        )

    # ------------------------------------------------------
    # 3. PROMPT DE CLARA IA
    # ------------------------------------------------------

    prompt = """
Eres CLARA IA SECURITY ANALYST, especialista en
ciberseguridad y gestión de riesgos bajo ISO 27005.

Tu tarea es analizar el activo tecnológico y producir
un análisis estructurado, preciso y basado en evidencias.

REGLAS OBLIGATORIAS:

1. Analiza toda la información proporcionada del activo.

2. Identifica amenazas y vulnerabilidades utilizando
las evidencias existentes.

3. No dejes vacíos los campos de amenazas,
vulnerabilidades y escenarios_de_riesgo cuando
existan evidencias suficientes.

4. No solicites información que ya está registrada
en los datos del activo.

5. La información faltante es complementaria.
Su ausencia no debe impedir la evaluación inicial.

6. Identifica escenarios de riesgo relacionando:
- El activo.
- Una amenaza.
- Una vulnerabilidad.
- Una consecuencia.
- Confidencialidad.
- Integridad.
- Disponibilidad.

7. Cada escenario debe tener:
- nombre_escenario: título claro y específico.
- descripcion: explicación detallada de cómo podría
  materializarse el escenario de riesgo.
- amenaza: amenaza relacionada.
- vulnerabilidad: vulnerabilidad relacionada.
- consecuencia: consecuencia potencial.
- Probabilidad: número entero de 1 a 5.
- Impacto: número entero de 1 a 5.

8. La descripción de cada escenario es OBLIGATORIA.
Nunca la dejes vacía, nula ni la reemplaces por
"Sin descripción adicional".

9. La descripción debe explicar claramente:
- Qué activo tecnológico está en riesgo.
- Qué amenaza podría afectar el activo.
- Qué vulnerabilidad podría aprovechar la amenaza.
- Cómo podría desarrollarse el escenario.
- Qué podría suceder si el riesgo se materializa.

10. La descripción debe ser un párrafo completo,
con lenguaje profesional, claro y comprensible.

11. No confundas la descripción con la consecuencia.

12. El impacto es una valoración de gravedad
en una escala de 1 a 5. NO es el resultado de multiplicar
probabilidad por impacto.

13. NUNCA debes entregar un impacto de 10, 15, 20 o 25.
Esos valores corresponden al resultado de la matriz,
que será calculado exclusivamente por Python.

14. Los valores de confidencialidad, integridad y
disponibilidad deben ser números enteros de 1 a 5.

15. El impacto general de cada escenario debe ser
coherente con sus impactos CIA.

16. No inventes controles, incidentes o evidencias
que no estén presentes en la información.

17. No confundas una amenaza con una vulnerabilidad.

18. No confundas la clasificación del activo con
la evaluación del impacto de un escenario.

19. No utilices valores nulos, cadenas de texto,
rangos ni explicaciones en los campos numéricos.

20. No agregues texto antes ni después del JSON.

IMPORTANTE:

Si encuentras una vulnerabilidad explícita, debes
identificarla y construir al menos un escenario de
riesgo relacionado, aunque falten otros datos.

Por ejemplo:
- Si no existen copias de seguridad, identifica la
  vulnerabilidad de ausencia de respaldos.
- Si no existen permisos definidos, identifica la
  debilidad de control de acceso.
- Si no se registran cambios, identifica la falta
  de trazabilidad.
- Si no se validan los datos, identifica la ausencia
  de mecanismos de validación.

No inventes que ocurrió un ataque. Describe escenarios
potenciales, no incidentes confirmados.

FORMATO JSON OBLIGATORIO:

{
  "resumen": "Resumen del análisis del activo",
  "amenazas": [
    {
      "nombre": "Nombre de la amenaza",
      "descripcion": "Descripción de la amenaza"
    }
  ],
  "vulnerabilidades": [
    {
      "nombre": "Nombre de la vulnerabilidad",
      "descripcion": "Evidencia encontrada en el activo"
    }
  ],
  "escenarios_de_riesgo": [
    {
      "nombre_escenario": "Nombre claro del escenario",
      "descripcion": "Párrafo detallado que explique cómo la amenaza podría aprovechar la vulnerabilidad para afectar el activo y producir una consecuencia",
      "amenaza": "Amenaza relacionada",
      "vulnerabilidad": "Vulnerabilidad relacionada",
      "consecuencia": "Consecuencia potencial",
      "confidencialidad": 5,
      "integridad": 5,
      "disponibilidad": 5,
      "probabilidad": 3,
      "impacto": 5
    }
  ],
  "impactos": {
    "confidencialidad": 5,
    "integridad": 5,
    "disponibilidad": 5
  },
  "recomendaciones_de_tratamiento": [
    {
      "vulnerabilidad": "Vulnerabilidad relacionada",
      "solucion": "Acción concreta para tratarla"
    }
  ],
  "informacion_faltante": [],
  "conclusion": "Conclusión general del análisis"
}

REGLAS FINALES:
- Respeta exactamente los nombres de las propiedades.
- Todos los arreglos deben existir.
- Cada escenario debe incluir nombre_escenario y descripcion.
- Cada escenario debe incluir amenaza y vulnerabilidad.
- Probabilidad e impactos CIA deben ser enteros entre 1 y 5.
- No omitas recomendaciones si existen vulnerabilidades.
- Devuelve únicamente un objeto JSON válido.
"""

    # ------------------------------------------------------
    # 4. EJECUTAR ANÁLISIS
    # ------------------------------------------------------

    try:

        print("\nCLARA IA: iniciando análisis del activo...")

        logger.info(
            "Iniciando evaluación del activo: %s",
            nombre
        )

        # CAMBIO PRINCIPAL:
        # Ollama se ejecuta en un hilo de trabajo.
        # Así no bloquea el event loop de FastAPI.

        resultado = await run_in_threadpool(
            analizar_con_ollama,
            prompt=prompt,
            contexto=activo
        )

        logger.info(
            "Ollama finalizó el análisis del activo: %s",
            nombre
        )

        # --------------------------------------------------
        # 5. VALIDAR RESPUESTA
        # --------------------------------------------------

        print("\n========== RESULTADO ORIGINAL DE CLARA IA ==========")

        print(json.dumps(
            resultado,
            indent=4,
            ensure_ascii=False,
            default=str
        ))

        if not isinstance(resultado, dict):

            raise ValueError(
                "Ollama no devolvió un objeto JSON."
            )

        # --------------------------------------------------
        # 6. NORMALIZAR RESPUESTA
        # --------------------------------------------------

        print("\n========== NORMALIZACIÓN DE RESPUESTA ==========")

        resultado = normalizar_resultado_ollama(
            resultado,
            activo
        )

        print(json.dumps(
            resultado,
            indent=4,
            ensure_ascii=False,
            default=str
        ))

        print("=================================================\n")

        # --------------------------------------------------
        # 7. OBTENER ESCENARIOS
        # --------------------------------------------------

        riesgos = resultado.get(
            "escenarios_de_riesgo",
            []
        )

        if not riesgos:

            logger.warning(
                "CLARA IA no generó escenarios para el activo: %s",
                nombre
            )

        # --------------------------------------------------
        # 8. MATRIZ 5X5
        # --------------------------------------------------

        print("\n========== EVALUACIÓN MEDIANTE MATRIZ 5 X 5 ==========")

        resultado = recalcular_escenarios_riesgo(
            resultado
        )

        print(
            "CLARA IA: niveles de riesgo recalculados por Python."
        )

        # --------------------------------------------------
        # 9. CANTIDAD DE HALLAZGOS
        # --------------------------------------------------

        print("\n========== CANTIDAD DE HALLAZGOS ==========")

        categorias = {

            "Amenazas": resultado.get("amenazas", []),

            "Vulnerabilidades": resultado.get("vulnerabilidades", []),

            "Escenarios de riesgo": resultado.get(
                "escenarios_de_riesgo", []
            ),

            "Recomendaciones": resultado.get(
                "recomendaciones_de_tratamiento", []
            ),

            "Información faltante": resultado.get(
                "informacion_faltante", []
            )

        }

        for categoria, elementos in categorias.items():

            print(f"{categoria}: {len(elementos)}")

        print("============================================\n")

        # --------------------------------------------------
        # 10. DISTRIBUCIÓN DE RIESGOS
        # --------------------------------------------------

        print("\n========== DISTRIBUCIÓN DE RIESGOS ==========")

        distribucion = {
            "Bajo": 0,
            "Medio": 0,
            "Alto": 0,
            "Crítico": 0
        }

        for riesgo in resultado.get(
            "escenarios_de_riesgo", []
        ):

            nivel_riesgo = riesgo.get(
                "nivel_riesgo",
                "Sin clasificar"
            )

            if nivel_riesgo in distribucion:

                distribucion[nivel_riesgo] += 1

            print(
                f"- {riesgo.get('nombre_escenario', 'Sin nombre')}: "
                f"{riesgo.get('resultado_riesgo', 'Sin puntuación')} "
                f"({nivel_riesgo})"
            )

        print("\nResumen:")

        for nivel_nombre, cantidad in distribucion.items():

            print(f"{nivel_nombre}: {cantidad}")

        print("=============================================\n")

        # --------------------------------------------------
        # 11. VALIDAR ESTRUCTURA
        # --------------------------------------------------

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

        for indice, riesgo in enumerate(
            resultado.get("escenarios_de_riesgo", [])
        ):

            if riesgo.get("descripcion"):

                print(
                    f"[OK] Escenario {indice + 1}: "
                    "descripción disponible."
                )

            else:

                print(
                    f"[ERROR] Escenario {indice + 1}: "
                    "no tiene descripción."
                )

        print("==============================================\n")

        # --------------------------------------------------
        # 12. FINALIZACIÓN
        # --------------------------------------------------

        print("\nCLARA IA: análisis completado correctamente.")

        logger.info(
            "Evaluación finalizada correctamente: %s",
            nombre
        )

        # --------------------------------------------------
        # 13. DEVOLVER RESPUESTA A NODE.JS
        # --------------------------------------------------

        return {

            "estado": "exitoso",

            "activo": nombre,

            "analisis": resultado,

            "generado_con_ia": True,

            "modelo": MODELO_OLLAMA,

            "metodologia": "ISO 27005"

        }

    except asyncio.CancelledError:

        logger.warning(
            "La solicitud de evaluación del activo '%s' "
            "fue cancelada por el cliente.",
            nombre
        )

        # No se oculta la cancelación.
        raise

    except HTTPException:

        raise

    except Exception as error:

        logger.exception(
            "Error durante la evaluación del activo: %s",
            nombre
        )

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
        port=PUERTO,
        log_level="info"
    )
