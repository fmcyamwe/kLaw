"""LLM prompt templates."""


from app.prompts.templates import (
    EXTRACT_DOCUMENT_FIELDS_PROMPT,
    ANOTHER_EXTRACT,
    DOCUMENT_FIELD_FORMAT,
    REPLACE_FIELDS_PROMPT,
    PROD_TRY_MARKDOWN_PROMPT,
    get_language_name,
)

__all__ = [
    "EXTRACT_DOCUMENT_FIELDS_PROMPT",
    "ANOTHER_EXTRACT",
    "DOCUMENT_FIELD_FORMAT",
    "REPLACE_FIELDS_PROMPT",
    "PROD_TRY_MARKDOWN_PROMPT",
    "get_language_name"
]
