import pytest

from app.validation import ValidationError, validate_formatted_output


def test_validate_accepts_well_formed_output() -> None:
    result = validate_formatted_output(
        input_text="hello world",
        output_text="Hello, world.",
        min_length_ratio=0.85,
        max_length_ratio=1.15,
    )
    assert result == "Hello, world."


def test_validate_rejects_empty_output() -> None:
    with pytest.raises(ValidationError) as exc:
        validate_formatted_output(
            input_text="hello world",
            output_text="   ",
            min_length_ratio=0.85,
            max_length_ratio=1.15,
        )
    assert exc.value.code == "empty_output"


def test_validate_rejects_summarized_output() -> None:
    with pytest.raises(ValidationError) as exc:
        validate_formatted_output(
            input_text="hello world this is a longer input",
            output_text="Hi.",
            min_length_ratio=0.85,
            max_length_ratio=1.15,
        )
    assert exc.value.code == "length_ratio"


def test_validate_strips_wrapping_quotes() -> None:
    result = validate_formatted_output(
        input_text="hello world",
        output_text='"Hello, world."',
        min_length_ratio=0.85,
        max_length_ratio=1.15,
    )
    assert result == "Hello, world."
