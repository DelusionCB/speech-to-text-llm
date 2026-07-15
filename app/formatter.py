import time
from dataclasses import dataclass

from app.config import Settings, SupportedLanguage, get_settings
from app.ollama_client import OllamaClient, OllamaError
from app.validation import ValidationError, validate_formatted_output


@dataclass(frozen=True)
class FormatResult:
    formatted_text: str
    latency_ms: int
    model: str
    input_chars: int
    output_chars: int


async def format_text(
    *,
    text: str,
    language: SupportedLanguage,
    settings: Settings | None = None,
    ollama: OllamaClient | None = None,
) -> FormatResult:
    resolved_settings = settings or get_settings()
    trimmed = text.strip()

    if not trimmed:
        raise ValueError("Text must not be empty.")
    if len(trimmed) > resolved_settings.formatter_max_input_chars:
        raise ValueError(
            f"Text exceeds maximum length of {resolved_settings.formatter_max_input_chars} characters."
        )

    client = ollama or OllamaClient(resolved_settings)
    started = time.perf_counter()

    try:
        raw_output = await client.generate_formatted_text(text=trimmed, language=language)
    except OllamaError:
        raise

    latency_ms = int((time.perf_counter() - started) * 1000)

    try:
        formatted_text = validate_formatted_output(
            input_text=trimmed,
            output_text=raw_output,
            min_length_ratio=resolved_settings.formatter_min_length_ratio,
            max_length_ratio=resolved_settings.formatter_max_length_ratio,
        )
    except ValidationError:
        raise

    return FormatResult(
        formatted_text=formatted_text,
        latency_ms=latency_ms,
        model=resolved_settings.formatter_model,
        input_chars=len(trimmed),
        output_chars=len(formatted_text),
    )
