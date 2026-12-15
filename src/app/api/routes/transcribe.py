from fastapi import APIRouter, File, HTTPException, UploadFile, status

from src.app.schemas.voice import TranscribeFlowResponse

from src.app.services.groq_service import get_groq_client, generate_instruction
from src.app.core.config import get_settings
from src.app.schemas.voice import TranscribeFlowResponse, TaskCreate
from src.app.api.routes.tasks import get_tasks, create_task, delete_task, update_task, replace_task
from src.app.schemas.voice import TaskUpdate, TaskReplace


router = APIRouter(tags=["transcribe"])


@router.get("/")
async def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/transcribe", response_model=TranscribeFlowResponse)
async def transcribe_and_run_flow(
    audio: UploadFile = File(...)
) -> TranscribeFlowResponse:
    settings = get_settings()
    client = get_groq_client()

    audio_bytes = await audio.read()

    transcription = client.audio.transcriptions.create(
    model=settings.groq_transcription_model,
    file=(
        audio.filename,
        audio_bytes,
        audio.content_type
    ),
    response_format="json"
    )

    instruction = generate_instruction(transcription.text)

    if instruction.method == "POST":
        payload = TaskCreate(**instruction.params)
        result = create_task(payload)
    elif instruction.method == "GET":
        result = get_tasks()
    elif instruction.method == "DELETE":
        task_id = int(instruction.endpoint.split("/")[-1])
        result = delete_task(task_id)
    elif instruction.method == "PATCH":
        task_id = int(instruction.endpoint.split("/")[-1])
        payload = TaskUpdate(**instruction.params)
        result = update_task(task_id, payload)
    elif instruction.method == "PUT":
         task_id = int(instruction.endpoint.split("/")[-1])
         payload = TaskReplace(**instruction.params)
         result = replace_task(task_id, payload)
    else:
        raise HTTPException(
            status_code= status.HTTP_400_BAD_REQUEST,
            detail="Unsupported instruction"
        )

    return TranscribeFlowResponse(
        transcription= transcription.text,
        instruction= instruction,
        result= result)