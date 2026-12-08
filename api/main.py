#pip install fastapi uvicorn pydantic httpx2
#FastAPI: framework que me permite crear una API con endpoints (método, ruta, cuerpo)
#Uvicorn: implementar mi servidor web de manera local
#Para ejecutar mi API: uvicorn main:app --reload, Otro puerto: uvicorn main:app --reload --port 8001

import config
import uuid
from typing import Annotated

from fastapi import FastAPI, HTTPException, Path

from cadena import chain
from errores import registrar
from esquemas import Articulo, Consulta, ErrorRespuesta, Respuesta

app = FastAPI(
    title="Asistente de RRHH y Políticas Internas",
    version="0.2.0",
    description="Servicio de consultas sobre el reglamento interno de RRHH.",
)
registrar(app)

ERRORES_CONSULTA = {
    422: {"model": ErrorRespuesta, "description": "Entrada inválida."},
}

ERRORES_RECURSO = {
    404: {"model": ErrorRespuesta, "description": "El recurso no existe."},
    422: {"model": ErrorRespuesta, "description": "Identificador inválido."},
}

ARTICULOS = {
    "ART-01": {
        "titulo": "Artículo 1. Política de Vacaciones Anuales",
        "resumen": "15 días hábiles de vacaciones remuneradas por año calendario.",
    },
    "ART-02": {
        "titulo": "Artículo 2. Licencias Médicas y Accidentes de Trayecto",
        "resumen": "Aviso dentro de las 24 horas y entrega de licencia en 2 días hábiles.",
    },
    "ART-03": {
        "titulo": "Artículo 3. Beneficios Corporativos y Seguro Complementario",
        "resumen": "Cobertura de hasta el 80% del copago en prestaciones médicas.",
    },
}


@app.get("/bienvenido", tags=["sistema"])
def bienvenido():
    return {"respuesta": "¡Bienvenido a FastAPI!"}


@app.get("/salud", tags=["sistema"], summary="Comprobación de salud")
def salud():
    modelo = "configurado" if config.modelo_configurado() else "sin clave"
    return {
        "estado": "ok",
        "entorno": config.entorno(),
        "modelo": modelo,
    }


@app.post(
    "/consultas",
    response_model=Respuesta,
    tags=["consultas"],
    summary="Consulta sobre el reglamento interno de RRHH",
    responses=ERRORES_CONSULTA,
)
def consultar(datos: Consulta):
    texto, fuentes = chain.invoke(datos.pregunta)
    return Respuesta(
        respuesta=texto,
        fuentes=fuentes,
        trace_id=f"trace-{uuid.uuid4().hex[:8]}",
    )


@app.post(
    "/consultas_v2",
    response_model=Respuesta,
    tags=["consultas"],
    summary="Alias de consulta para interfaz",
    responses=ERRORES_CONSULTA,
)
def consultar_v2(datos: Consulta):
    return consultar(datos)


@app.get(
    "/articulos/{codigo}",
    response_model=Articulo,
    tags=["reglamento"],
    summary="Consultar un artículo del reglamento por código",
    responses=ERRORES_RECURSO,
)
def consultar_articulo(
    codigo: Annotated[
        str,
        Path(
            pattern=r"^ART-\d{2}$",
            description="Identificador con formato ART-00.",
            examples=["ART-01"],
        ),
    ],
):
    art = ARTICULOS.get(codigo)
    if art is None:
        raise HTTPException(404, f"No existe el artículo {codigo}.")
    return Articulo(codigo=codigo, **art)