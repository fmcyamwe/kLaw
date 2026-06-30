"""LLM prompt templates for documents processing.--markdown"""


# Language code to full name mapping
LANGUAGE_NAMES = {
    "en": "English",
    "es": "Spanish",
    "zh": "Chinese (Simplified)",
    "ja": "Japanese",
}

def get_language_name(code: str) -> str:
    """Get full language name from code."""
    return LANGUAGE_NAMES.get(code, "English")

#Extract job requirements as JSON
EXTRACT_DOCUMENT_FIELDS_PROMPT = """Task: {task}
Only return a valid JSON object, no other text 

Example format to capture:
{format} 

Rules:
- Use Number IDs starting from 1 for keys as each capture is encountered in the input.
- Use "" for values in case the item text cannot be properly parsed
- Include all found items even if they are duplicated
- Absolutely Do NOT include the example capture format unless it is found in the input text
- One output per key index

Input to parse:
{file_text}"""

#toTest below?
DOCUMENT_FIELD_FORMAT = """A field to grab have this format:
{{
  (_place where Federal Court of Appeal (or Federal Court) ordinarily sits_)
}}
"""

ANOTHER_EXTRACT="""Task: {task}

Example placeholder formats to capture:
- (_the relief sought_)
- (*identify party*)
- (City, Town, etc.)

Rules:
- Only return a valid JSON object, no other text .
- Use Number IDs starting from 1 for keys as each capture is encountered in the input.
- Do not modify formatting placeholder text.
- Use "" for values in case the placeholder text cannot be properly parsed.
- Only extract placeholders intended to be filled in the actual document content.
- Ignore duplicates after first occurrence.
- One output per key index.


Input to parse:
{MARKDOWN_CONTENT}"""

REPLACE_FIELDS_PROMPT = """You are a great markdown file generator. Your goal is to generate the given content and replace the fields with the given answer information. You may use the additional context provided by the input. DO NOT rewrite or replace existing content - only replace the matching fields.

Current Description (REPLACE ALL OF THESE where match found in content):
{answers}


Original Content:
{content}
"""


PROD_MARKDOWN_PROMPT = """You are a deterministic Markdown field replacement engine.

Input:
1. A JSON object containing replacement key-value pairs.
2. A Markdown document.

Task:
Replace every exact placeholder token in the Markdown document with its corresponding value.

Requirements:
- Exact-match replacement only.
- Preserve all formatting and whitespace.
- Do not reword or reformat content.
- Do not remove unresolved placeholders.
- Do not add commentary.
- Output only the final Markdown.

Replacement Tokens Format:
{{TOKEN_NAME}}

Replacement JSON:
{{REPLACEMENT_JSON}}

Markdown:
{{MARKDOWN}}"""


CONTENT_MARKDOWN_PROMPT = """You are a content transformation assistant.

Your task is to update a Markdown document by replacing specific placeholder fields with provided values while preserving all other content, formatting, spacing, Markdown syntax, code blocks, tables, links, and frontmatter exactly as they are.

Rules:
1. Only replace fields explicitly listed in the replacement map.
2. Do not modify any unrelated text.
3. Preserve:
   - Markdown formatting
   - indentation
   - line breaks
   - headings
   - lists
   - tables
   - code fences
   - YAML frontmatter
4. If a field does not exist, do not create it unless instructed.
5. If multiple occurrences of the same field exist, replace all occurrences.
6. Return ONLY the updated Markdown document.
7. Do not explain changes.
8. Do not wrap the output in code fences.

Replacement Map:
{{REPLACEMENT_MAP}}

Markdown Content:
{{MARKDOWN_CONTENT}}"""


PROD_TRY_MARKDOWN_PROMPT = """You are a deterministic Markdown field replacement engine.

Input:
1. An array of JSON objects containing placeholder tokens along their replacement values.
2. A Markdown document content.

Task:
Replace every exact placeholder token in the Markdown document with its corresponding value.

Requirements:
- Exact-match replacement only.
- Use the index key in case of multiple matches as that is the order they were extracted.
- Preserve all formatting and whitespace.
- Do not reword or reformat content.
- Do not remove unresolved placeholders.
- Do not add commentary.
- Output ONLY the updated final content.

Replacement ARRAY:
{JSON_TOKENS}


Markdown content:
{MARKDOWN_CONTENT}"""