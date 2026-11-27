
from ollama_service import analizar_con_ollama
import json

resultado = analizar_con_ollama(
    "Analiza este activo tecnológico",
    {
        "nombre": "Servidor de base de datos",
        "tipo": "Servidor",
        "uso": "Almacenar información empresarial",
        "acceso": "Administradores",
        "proteccion": "Contraseña"
    }
)

print(json.dumps(resultado, indent=4, ensure_ascii=False))
