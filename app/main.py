from fastapi import FastAPI

from app.api import router

app = FastAPI(
    title="Speech-to-Text LLM Formatter",
    description="Formats raw speech-to-text output into clean written text.",
    version="0.1.0",
)
app.include_router(router)


@app.get("/")
async def root() -> dict[str, str]:
    return {"service": "speech-to-text-llm", "docs": "/docs"}
