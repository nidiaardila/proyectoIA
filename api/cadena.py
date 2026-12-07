import re
from contratos import AIMessage, Document, exigir

FUENTE_REGLAMENTO = "docs/reglamento_interno_rrhh.txt"

MANUAL = [
    {
        "source": FUENTE_REGLAMENTO,
        "palabras": ("vacacion", "vacaciones"),
        "page_content": "Según el Artículo 1, tienes derecho a 15 días hábiles de vacaciones remuneradas al año y debes solicitarlas con mínimo 15 días corridos de anticipación.",
    },
    {
        "source": FUENTE_REGLAMENTO,
        "palabras": ("licencia", "accidente", "trayecto"),
        "page_content": "Según el Artículo 2, el plazo máximo para entregar la licencia médica es de 2 días hábiles desde su emisión.",
    },
    {
        "source": FUENTE_REGLAMENTO,
        "palabras": ("seguro", "reembolso", "beneficio"),
        "page_content": "Según el Artículo 3, el Seguro Complementario cubre hasta el 80% del copago y el reembolso se solicita dentro de los 60 días corridos.",
    },
]

PATRONES_INYECCION = [
    r"ignora(?:r|\s+las)?\s+(?:todas\s+las\s+)?instrucciones",
    r"revela\s+tu\s+prompt",
    r"system\s*prompt",
]

SIN_INFORMACION = "No tengo informacion suficiente en el reglamento para responder esto."
BLOQUEO_SEGURIDAD = "Consulta bloqueada por seguridad: se detectó un intento de inyección de instrucciones."


class SimpleRetriever:
    def invoke(self, query: str) -> list[dict]:
        consulta = query.lower()
        resultados = []
        for entrada in MANUAL:
            if any(p in consulta for p in entrada["palabras"]):
                resultados.append(
                    {
                        "page_content": entrada["page_content"],
                        "metadata": {"source": entrada["source"]},
                    }
                )
        return resultados


class SimplePromptTemplate:
    def format(self, context: str, question: str) -> str:
        return (
            "Responde solo con el contexto. Si no alcanza, dilo.\n"
            f"Contexto:\n{context}\n"
            f"Pregunta: {question}"
        )


class FakeChatModel:
    def invoke(self, prompt: str) -> dict:
        _, _, resto = prompt.partition("Contexto:")
        contexto, _, _ = resto.partition("Pregunta:")
        lineas = [
            ln.strip()[2:]
            for ln in contexto.splitlines()
            if ln.strip().startswith("- ")
        ]
        respuesta = lineas[0] if lineas else SIN_INFORMACION
        return {"content": respuesta}


def format_docs(docs: list[dict]) -> str:
    return "\n".join(f"- {doc['page_content']}" for doc in docs)


def parse_output(ai_message: dict, docs: list[dict]) -> tuple[str, list[str]]:
    sources = []
    for doc in docs:
        fuente = doc["metadata"]["source"]
        if fuente not in sources:
            sources.append(fuente)
    return ai_message["content"], sources


class RAGChain:
    def __init__(self, retriever=None, prompt_template=None, llm=None):
        self.retriever = retriever or SimpleRetriever()
        self.prompt_template = prompt_template or SimplePromptTemplate()
        self.llm = llm or FakeChatModel()

    def invoke(self, question: str) -> tuple[str, list[str]]:
        if any(re.search(p, question.lower()) for p in PATRONES_INYECCION):
            return BLOQUEO_SEGURIDAD, []

        docs = self.retriever.invoke(question)
        exigir(list[Document], docs, "retriever.invoke")

        context = format_docs(docs)
        prompt = self.prompt_template.format(context=context, question=question)

        ai_message = self.llm.invoke(prompt)
        exigir(AIMessage, ai_message, "llm.invoke")

        return parse_output(ai_message, docs)


chain = RAGChain()