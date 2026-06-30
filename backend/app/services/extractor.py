import tempfile
#import json
from pathlib import Path
from typing import Any

from markitdown import MarkItDown

from app.llm import complete_json
from app.prompts.templates import PROD_TRY_MARKDOWN_PROMPT,ANOTHER_EXTRACT #EXTRACT_DOCUMENT_FIELDS_PROMPT, REPLACE_FIELDS_PROMPT, 
#huh no module named 'backend' when prefix..

async def extract_document_fields(markdown_text: str) -> dict[str, Any]:
    """From document markdown extract given field format in structured JSON using LLM

    Args:
        markdown_text: Parse document content in markdown format

    Returns:
        Structured fields that need to be filled out
    """

    #in the given formats? || (_the relief sought_) or (*identify party*) or (date)
    #todo** should allow user to also set format? 
    #task = "Extract all items with the given format from the input text."
    #prompt = EXTRACT_DOCUMENT_FIELDS_PROMPT.format(
    #    task=task,
    #    format="(_the relief sought_) or (date)",
    #    file_text=markdown_text,
    #)

    task = "Extract all placeholder fields that requires user-provided content from the input text."
    prompt = ANOTHER_EXTRACT.format(
        task=task,
        MARKDOWN_CONTENT=markdown_text,
    )

    result = await complete_json(
        prompt=prompt,
        system_prompt="You are a placeholder extraction engine."
        #oldie "You are a JSON extraction engine. Output only valid JSON, no explanations.",
    )

    # Validate against schema >>borks unless exact schema >>skipped 
    #validated = DocumentData.model_validate(result)
    #return validated.model_dump()
    return result

async def convert_document(content: bytes, filename: str) -> str:
    """Convert PDF/DOCX to Markdown using markitdown.

    Args:
        content: Raw file bytes
        filename: Original filename for extension detection

    Returns:
        Markdown text content
    """
    suffix = Path(filename).suffix.lower()
    # Write to temp file for markitdown
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(content)
        tmp_path = Path(tmp.name)

    try:
        md = MarkItDown()
        result = md.convert(str(tmp_path))
        return result.text_content
    finally:
        tmp_path.unlink(missing_ok=True)

async def fill_template_fields(document: str, responses:list[dict[str, str]]) -> str: #list[AnswerInput] | None: ##dict[str, Any]
    
    analysis_prompt = PROD_TRY_MARKDOWN_PROMPT.format(JSON_TOKENS=responses, MARKDOWN_CONTENT=document) #FILL_TEMPLATE_PROMPT 

    analysis_result = await complete_json(
        prompt=analysis_prompt,
        system_prompt="You are a content transformation assistant.",
        get_content_system=True)
    
    #print("\n 🤖 fill_template_fields \n\n", responses, "\nWEEE\n", analysis_result)
    return analysis_result

