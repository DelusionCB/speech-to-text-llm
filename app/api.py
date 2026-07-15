from fastapi import APIRouter, HTTPException, Query

from app.config import get_settings
from app.formatter import format_text
from app.ollama_client import OllamaClient, OllamaError
from app.schemas import FormatMetaResponse, FormatRequest, FormatResponse, HealthResponse
from app.validation import ValidationError

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    settings = get_settings()
    client = OllamaClient(settings)
    model_ready = await client.is_ready()
    return HealthResponse(
        status="ok" if model_ready else "degraded",
        model_ready=model_ready,
        model=settings.formatter_model,
    )


@router.post("/format")
async def format_route(
    request: FormatRequest,
    include_meta: bool = Query(default=False),
) -> FormatResponse | FormatMetaResponse:
    settings = get_settings()
    trimmed = request.text.strip()

    if len(trimmed) > settings.formatter_max_input_chars:
        raise HTTPException(
            status_code=400,
            detail=f"Text exceeds maximum length of {settings.formatter_max_input_chars} characters.",
        )

    try:
        result = await format_text(
            text=trimmed,
            language=request.language,
            settings=settings,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=exc.message) from exc
    except OllamaError as exc:
        if "timed out" in str(exc).lower():
            raise HTTPException(status_code=504, detail=str(exc)) from exc
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    if include_meta:
        return FormatMetaResponse(
            formatted_text=result.formatted_text,
            meta={
                "model": result.model,
                "latency_ms": result.latency_ms,
                "input_chars": result.input_chars,
                "output_chars": result.output_chars,
            },
        )

    return FormatResponse(formatted_text=result.formatted_text)
