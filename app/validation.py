import re

PREAMBLE_PATTERNS = [
    re.compile(r"^here(?:'s| is)\s", re.IGNORECASE),
    re.compile(r"^sure[!,.]?\s*", re.IGNORECASE),
    re.compile(r"^formatted(?: text)?:\s*", re.IGNORECASE),
]


class ValidationError(Exception):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


def strip_wrapping_quotes(text: str) -> str:
    stripped = text.strip()
    if len(stripped) >= 2 and stripped[0] == stripped[-1] and stripped[0] in {'"', "'"}:
        return stripped[1:-1].strip()
    return stripped


def strip_known_preamble(text: str) -> str:
    cleaned = text.strip()
    for pattern in PREAMBLE_PATTERNS:
        cleaned = pattern.sub("", cleaned, count=1).strip()
    return cleaned


def validate_formatted_output(
    *,
    input_text: str,
    output_text: str,
    min_length_ratio: float,
    max_length_ratio: float,
) -> str:
    cleaned = strip_known_preamble(strip_wrapping_quotes(output_text.strip()))
    if not cleaned:
        raise ValidationError("empty_output", "Model returned empty formatted text.")

    input_len = len(input_text.strip())
    output_len = len(cleaned)
    if input_len == 0:
        raise ValidationError("empty_input", "Input text is empty.")

    # Short dictation snippets often grow proportionally when punctuation is added.
    if input_len < 50:
        min_ratio = 0.5
        max_ratio = 1.5
    else:
        min_ratio = min_length_ratio
        max_ratio = max_length_ratio

    ratio = output_len / input_len
    if ratio < min_ratio or ratio > max_ratio:
        raise ValidationError(
            "length_ratio",
            f"Formatted text length ratio {ratio:.2f} is outside {min_ratio:.2f}-{max_ratio:.2f}.",
        )

    lowered = cleaned.lower()
    if lowered.startswith("here is") or lowered.startswith("here's"):
        raise ValidationError("preamble", "Model output contains a preamble instead of formatted text.")

    return cleaned
