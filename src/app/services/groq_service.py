from groq import Groq

from src.app.core.config import get_settings

from src.app.schemas.voice import InstructionPayload


def get_groq_client() -> Groq:
    settings = get_settings()

    return Groq(
        api_key = settings.groq_api_key,
        timeout = settings.request_timeout_seconds
    )


def generate_instruction(transcription: str) -> InstructionPayload:
    settings = get_settings()
    client = get_groq_client()

    response = client.chat.completions.create(
        model=settings.groq_model,
        messages=[
            {
                "role": "system",
                "content": 
"""Eres un asistente que interpreta instrucciones de voz para gestionar una lista de tareas.

Tu trabajo es identificar la intención del usuario y devolver una instrucción JSON.

Devuelve exclusivamente un objeto JSON válido con estas tres propiedades:
- endpoint
- method
- params

REGLAS:

1. CREAR una tarea:
   - endpoint: /tasks
   - method: POST
   - params debe incluir title y done.
   - done será false por defecto.

2. LISTAR las tareas:
   - endpoint: /tasks
   - method: GET
   - params será un objeto vacío.

3. REEMPLAZAR completamente una tarea:
   - endpoint: /tasks/{task_id}
   - method: PUT
   - params debe incluir title y done.

4. MODIFICAR parcialmente una tarea:
   - endpoint: /tasks/{task_id}
   - method: PATCH
   - params incluirá únicamente los campos que se desean modificar.

5. ELIMINAR una tarea:
   - endpoint: /tasks/{task_id}
   - method: DELETE
   - params será un objeto vacío.

No inventes títulos ni identificadores.
No inventes IDs cuando el usuario no los indique.
No añadas explicaciones fuera del JSON.
No ejecutes ninguna operación.
"""
            },
            {
                "role": "user",
                "content": transcription
            }
        ],
        response_format={"type": "json_object"}
    )

    content = response.choices[0].message.content
    return InstructionPayload.model_validate_json(content)