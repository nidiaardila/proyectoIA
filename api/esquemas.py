from pydantic import BaseModel, ConfigDict, Field


class Consulta(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    pregunta: str = Field(
        description="Pregunta del colaborador sobre políticas de RRHH, entre 3 y 500 caracteres.",
        examples=["¿Cuántos días hábiles de vacaciones anuales tengo?"],
        min_length=3,
        max_length=500,
    )


class Respuesta(BaseModel):
    respuesta: str
    fuentes: list[str]
    trace_id: str | None = None


class Articulo(BaseModel):
    codigo: str
    titulo: str
    resumen: str


class CampoInvalido(BaseModel):
    campo: str = Field(description="Campo que no cumple la regla.")
    problema: str = Field(description="Qué regla incumple.")


class ErrorRespuesta(BaseModel):
    codigo: str = Field(description="Código estable del error.")
    mensaje: str = Field(description="Explicación legible del error.")
    campos: list[CampoInvalido] | None = Field(
        default=None, description="Detalle por campo, si aplica."
    )