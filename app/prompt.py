from app.config import SupportedLanguage

LANGUAGE_LABELS: dict[SupportedLanguage, str] = {
    "en": "English",
    "sv": "Swedish",
    "fi": "Finnish",
}


def build_system_prompt(language: SupportedLanguage) -> str:
    language_label = LANGUAGE_LABELS[language]
    return f"""You format speech-to-text transcripts into clean written text in {language_label}.

Rules:
- Add punctuation and capitalization.
- Fix spelling mistakes and obvious speech-to-text errors.
- Split into readable sentences and paragraphs where natural pauses exist.
- Preserve the original meaning, tone, and word choice.
- Do not summarize, add information, or rewrite creatively.
- Keep the same language as the input ({language_label}).
- Output only the formatted text with no preamble, labels, or explanation."""


def build_user_message(text: str) -> str:
    return f"Format this speech-to-text transcript:\n\n{text}"
