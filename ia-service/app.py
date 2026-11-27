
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

MODELO_OLLAMA = "qwen2.5:7b"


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

    """
    Convierte un valor en texto seguro.
    Evita mostrar None, diccionarios o listas como descripciones.
    """

    if isinstance(valor, str):

        return valor.strip()

    if isinstance(valor, (int, float)):

        return str(valor)

    return valor_defecto


# ==========================================================
# GENERAR DESCRIPCIÓN DE RESPALDO DEL ESCENARIO
# ==========================================================

def generar_descripcion_escenario(riesgo, activo=None):
    """
    Construye una descripción cuando Ollama no devuelve
    el campo descripcion.

    La descripción relaciona:
    - Activo afectado.
    - Amenaza.
    - Vulnerabilidad.
    - Consecuencia.

    No reemplaza una descripción válida generada por Ollama.
    """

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
    """
    Unifica los nombres de los campos que puede devolver Ollama.

    También garantiza que cada escenario de riesgo tenga
    una descripción.

    Ejemplos:
        nombre -> nombre_escenario
        descripcion_riesgo -> descripcion
        recomendaciones -> recomendaciones_de_tratamiento
    """

    if not isinstance(resultado, dict):

        raise ValueError(
            "La respuesta de Ollama debe ser un objeto JSON."
        )

    resultado = resultado.copy()

    # ------------------------------------------------------
    # NORMALIZAR CAMPOS PRINCIPALES
    # ------------------------------------------------------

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

    # ------------------------------------------------------
    # ASEGURAR QUE LOS CAMPOS TIPO LISTA SEAN LISTAS
    # ------------------------------------------------------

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
    # NORMALIZAR LOS ESCENARIOS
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

        # ----------------------------------------------
        # NORMALIZAR NOMBRE DEL ESCENARIO
        # ----------------------------------------------

        if not riesgo.get("nombre_escenario"):

            riesgo["nombre_escenario"] = (
                riesgo.get("nombre")
                or riesgo.get("titulo")
                or riesgo.get("escenario")
                or riesgo.get("name")
                or f"Escenario de riesgo {indice + 1}"
            )

        # ----------------------------------------------
        # NORMALIZAR DESCRIPCIÓN
        # ----------------------------------------------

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

        # ----------------------------------------------
        # GENERAR DESCRIPCIÓN SI OLLAMA NO LA ENTREGA
        # ----------------------------------------------

        if not riesgo["descripcion"]:

            riesgo["descripcion"] = generar_descripcion_escenario(
                riesgo,
                activo
            )

            print(
                f"[AVISO] Escenario {indice + 1}: "
                "se generó una descripción de respaldo."
            )

        # ----------------------------------------------
        # NORMALIZAR AMENAZA
        # ----------------------------------------------

        if not riesgo.get("amenaza"):

            riesgo["amenaza"] = (
                riesgo.get("amenaza_principal")
                or riesgo.get("threat")
                or ""
            )

        # ----------------------------------------------
        # NORMALIZAR VULNERABILIDAD
        # ----------------------------------------------

        if not riesgo.get("vulnerabilidad"):

            riesgo["vulnerabilidad"] = (
                riesgo.get("vulnerabilidad_principal")
                or riesgo.get("weakness")
                or ""
            )

        # ----------------------------------------------
        # NORMALIZAR CONSECUENCIA
        # ----------------------------------------------

        if not riesgo.get("consecuencia"):

            riesgo["consecuencia"] = (
                riesgo.get("impacto_potencial")
                or riesgo.get("consecuencia_potencial")
                or ""
            )

        escenarios_normalizados.append(riesgo)

    resultado["escenarios_de_riesgo"] = escenarios_normalizados

    # ------------------------------------------------------
    # NORMALIZAR LAS RECOMENDACIONES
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
    # NORMALIZAR RESUMEN Y CONCLUSIÓN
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

        if isinstance(probabilidad, bool) or isinstance(impacto, bool):

            raise ValueError(
                "Los valores deben ser números enteros."
            )

        probabilidad_numero = float(probabilidad)
        impacto_numero = float(impacto)

        if not probabilidad_numero.is_integer():

            raise ValueError(
                "La probabilidad debe ser un número entero."
            )

        if not impacto_numero.is_integer():

            raise ValueError(
                "El impacto debe ser un número entero."
            )

        probabilidad = int(probabilidad_numero)
        impacto = int(impacto_numero)

    except (TypeError, ValueError, OverflowError):

        raise ValueError(
            "La probabilidad y el impacto deben ser números enteros "
            "entre 1 y 5. Verifica que Ollama haya entregado ambos valores."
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
    Recalcula los impactos y niveles de riesgo.

    1. Valida los impactos CIA de cada escenario.
    2. Calcula el impacto global como el máximo valor CIA.
    3. Conserva la probabilidad estimada por Ollama.
    4. Calcula el resultado de la matriz mediante Python.
    5. Consolida los impactos globales del activo
       a partir de todos sus escenarios.
    """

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

        # ----------------------------------------------
        # 1. VALIDAR IMPACTOS CIA
        # ----------------------------------------------

        dimensiones = [
            "confidencialidad",
            "integridad",
            "disponibilidad"
        ]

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

        # ----------------------------------------------
        # 2. CALCULAR IMPACTO GLOBAL DEL ESCENARIO
        # ----------------------------------------------

        impacto = max(
            riesgo["confidencialidad"],
            riesgo["integridad"],
            riesgo["disponibilidad"]
        )

        # ----------------------------------------------
        # 3. OBTENER PROBABILIDAD
        # ----------------------------------------------

        probabilidad = riesgo.get("probabilidad")

        if probabilidad is None:
            raise ValueError(
                f"El escenario '{nombre_riesgo}' no contiene "
                "probabilidad."
            )

        # ----------------------------------------------
        # 4. CALCULAR MATRIZ 5 X 5
        # ----------------------------------------------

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

    # ----------------------------------------------
    # 5. CONSOLIDAR IMPACTOS GLOBALES DEL ACTIVO
    # ----------------------------------------------

    analisis["impactos"] = impactos_globales

    print("\n========== IMPACTOS GLOBALES DEL ACTIVO ==========")

    print(
        "Confidencialidad:",
        impactos_globales["confidencialidad"]
    )

    print(
        "Integridad:",
        impactos_globales["integridad"]
    )

    print(
        "Disponibilidad:",
        impactos_globales["disponibilidad"]
    )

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
Debe tener suficiente detalle para que un responsable
de tecnología entienda cómo se podría materializar
el riesgo.

11. No confundas la descripción con la consecuencia:
- Descripción: explica cómo podría ocurrir el riesgo.
- Consecuencia: explica qué sucedería si se materializa.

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

17. No confundas una amenaza con una vulnerabilidad:
- Amenaza: evento o acción que puede causar daño.
- Vulnerabilidad: debilidad que puede ser aprovechada.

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
- Si todos los empleados tienen acceso, identifica
  la debilidad de control de acceso.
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

EJEMPLO DE DESCRIPCIÓN:

"El servidor que almacena información financiera podría
verse comprometido mediante un ataque de phishing dirigido
a los empleados de la organización. Un atacante podría
obtener credenciales válidas y aprovechar la ausencia de
controles de acceso adecuados para ingresar al sistema.
Esta situación podría permitir el acceso no autorizado
a información financiera confidencial."

REGLAS FINALES DEL FORMATO:

- Respeta exactamente los nombres de las propiedades.
- Todos los arreglos deben existir, aunque estén vacíos.
- Cada escenario debe incluir nombre_escenario y descripcion.
- Cada escenario debe incluir amenaza y vulnerabilidad.
- Cada escenario debe incluir probabilidad e impacto.
- Probabilidad e impacto deben ser enteros entre 1 y 5.
- Los valores CIA deben ser enteros entre 1 y 5.
- No omitas las recomendaciones si existen vulnerabilidades.
- Devuelve únicamente un objeto JSON válido.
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
        # 5. RESULTADO ORIGINAL DE CLARA IA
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

            raise ValueError(
                "Ollama no devolvió un objeto JSON."
            )

        # ==================================================
        # 6. NORMALIZAR LA RESPUESTA
        # ==================================================

        print("\n")
        print("=" * 65)
        print("       NORMALIZACIÓN DE RESPUESTA")
        print("=" * 65)

        resultado = normalizar_resultado_ollama(
            resultado,
            activo
        )

        print(
            json.dumps(
                resultado,
                indent=4,
                ensure_ascii=False,
                default=str
            )
        )

        print("=" * 65)

        # ==================================================
        # 7. VALIDAR QUE EXISTAN ESCENARIOS DE RIESGO
        # ==================================================

        riesgos = resultado.get("escenarios_de_riesgo", [])

        if not riesgos:

            print(
                "\nADVERTENCIA: CLARA IA no generó escenarios de riesgo."
            )

            print(
                "Se devuelve el análisis sin una matriz de riesgos "
                "porque no existen escenarios para evaluar."
            )

        # ==================================================
        # 8. RECALCULAR LOS NIVELES DE RIESGO CON PYTHON
        # ==================================================

        print("\n")
        print("=" * 65)
        print("       EVALUACIÓN MEDIANTE MATRIZ 5 X 5")
        print("=" * 65)

        resultado = recalcular_escenarios_riesgo(resultado)

        print("CLARA IA: niveles de riesgo recalculados por Python.")

        print("=" * 65)

        # ==================================================
        # 9. CANTIDAD DE HALLAZGOS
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

            print(f"{categoria}: {len(elementos)}")

        print("=" * 65)

        # ==================================================
        # 10. DISTRIBUCIÓN DE RIESGOS
        # ==================================================

        print("\n========== DISTRIBUCIÓN DE RIESGOS ==========")

        distribucion = {
            "Bajo": 0,
            "Medio": 0,
            "Alto": 0,
            "Crítico": 0
        }

        for riesgo in riesgos:

            nivel_riesgo = riesgo.get(
                "nivel_riesgo",
                "Sin clasificar"
            )

            if nivel_riesgo in distribucion:

                distribucion[nivel_riesgo] += 1

            nombre_escenario = riesgo.get(
                "nombre_escenario",
                "Escenario sin nombre"
            )

            print(
                f"- {nombre_escenario}: "
                f"{riesgo.get('resultado_riesgo', 'Sin puntuación')} "
                f"({nivel_riesgo})"
            )

        print("\nResumen:")

        for nivel_nombre, cantidad in distribucion.items():

            print(f"{nivel_nombre}: {cantidad}")

        print("=============================================\n")

        # ==================================================
        # 11. VALIDACIÓN DE ESTRUCTURA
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

        # Validar descripción individual de cada escenario.
        for indice, riesgo in enumerate(riesgos):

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

        # ==================================================
        # 12. FINALIZACIÓN
        # ==================================================

        print("\nCLARA IA: análisis completado correctamente.")

        # --------------------------------------------------
        # 13. DEVOLVER RESULTADO A NODE.JS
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
