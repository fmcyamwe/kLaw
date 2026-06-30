"""Pydantic models matching frontend expectations."""

import copy
import re
from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator


# API Response Models
class DocumentUploadResponse(BaseModel):
    """Response for document upload."""

    message: str
    request_id: str
    document_id: str
    processing_status: Literal["pending", "processing", "ready", "failed"] = "pending"
    is_master: bool = False


class MarkdownFileSummary(BaseModel):
    """Details for all original markdown uploaded files."""
    
    document_id: str
    filename: str | None = None
    parent_id: str | None = None
    content: str | None = None
    processing_status: str = "pending"
    created_at: str
    updated_at: str
    processed_data: dict[str, Any] | None = None #hopefully dont bork stuff lool
    filled: str | None = None

class AnotherFileSummary(BaseModel): #same as above
    """Details for all original markdown uploaded files."""
    
    document_id: str
    filename: str | None = None
    parent_id: str | None = None
    content: str | None = None
    processing_status: str = "pending"
    created_at: str
    updated_at: str
    has_processed_data: bool = False #| None
    filled: str | None = None

class AnotherFileListResponse(BaseModel):
    """Response for markdown files list."""

    request_id: str
    data: list[AnotherFileSummary]

class FileListResponse(BaseModel):
    """Response for markdown files list."""

    request_id: str
    data: list[MarkdownFileSummary]

class DocumentFileUpdate(BaseModel):
    """Updating of Document previous template or filled..."""
    filled: str = "" #| None = None
    new_content: str | None = None
    #processed_data: dict[str, Any] | None = None
    clear_data: bool #| None = False
    generate_template: bool | None = False

class GenerateTemplateRequest(BaseModel):
    """Request to generate template fields from existing content."""
    document_id: str


class AnswerInput(BaseModel):
    """User's answer to a clarifying question."""

    question_id: str
    answer: str


class DocumentTemplateRequest(BaseModel):
    """Request to save template fields using provided answers."""

    document_id: str
    answers: list[AnswerInput] | None = None # or use >> dict[str, Any] | None = None 




# Job Description Models
class JobUploadRequest(BaseModel):
    """Request to upload job descriptions."""

    job_descriptions: list[str]
    document_id: str | None = None


class JobUploadResponse(BaseModel):
    """Response for job upload."""

    message: str
    job_id: list[str]
    request: dict[str, Any]


# Config Models
ReasoningEffortLiteral = Literal["minimal", "low", "medium", "high"]


class LLMConfigRequest(BaseModel):
    """Request to update LLM configuration."""

    provider: str | None = None
    model: str | None = None
    api_key: str | None = None
    api_base: str | None = None
    # Optional reasoning-effort override.
    #   - A valid value ("minimal"/"low"/"medium"/"high") updates the setting.
    #   - Empty string clears the field — the server persists "" rather than
    #     removing the key, so the gpt-5 auto-migration does not re-fire.
    #   - None means "don't change this field".
    # Strictly typed so invalid values are rejected at the boundary (422)
    # rather than corrupting config.json and crashing later reads.
    reasoning_effort: Literal["minimal", "low", "medium", "high", ""] | None = None


class LLMConfigResponse(BaseModel):
    """Response for LLM configuration."""

    provider: str
    model: str
    api_key: str  # Masked
    api_base: str | None = None
    reasoning_effort: ReasoningEffortLiteral | None = None


class FeatureConfigRequest(BaseModel):
    """Request to update feature settings."""

    enable_cover_letter: bool | None = None
    enable_outreach_message: bool | None = None


class FeatureConfigResponse(BaseModel):
    """Response for feature settings."""

    enable_cover_letter: bool = False
    enable_outreach_message: bool = False


class LanguageConfigRequest(BaseModel):
    """Request to update language settings."""

    ui_language: str | None = None  # en, es, zh, ja - for interface
    content_language: str | None = None  # en, es, zh, ja - for generated content


class LanguageConfigResponse(BaseModel):
    """Response for language settings."""

    ui_language: str = "en"  # Interface language
    content_language: str = "en"  # Generated content language
    supported_languages: list[str] = ["en", "es", "zh", "ja"]


# API Key Management Models
class ApiKeyProviderStatus(BaseModel):
    """Status of a single API key provider."""

    provider: str  # openai, anthropic, google, etc.
    configured: bool
    masked_key: str | None = None  # Shows last 4 chars if configured


class ApiKeyStatusResponse(BaseModel):
    """Response for API key status check."""

    providers: list[ApiKeyProviderStatus]


class ApiKeysUpdateRequest(BaseModel):
    """Request to update API keys."""

    openai: str | None = None
    anthropic: str | None = None
    google: str | None = None
    openrouter: str | None = None
    deepseek: str | None = None


class ApiKeysUpdateResponse(BaseModel):
    """Response after updating API keys."""

    message: str
    updated_providers: list[str]


class ResetDatabaseRequest(BaseModel):
    """Request to reset database with confirmation."""

    confirm: str | None = None


class GenerateContentResponse(BaseModel):
    """Response for on-demand content generation."""

    content: str
    message: str


# Health/Status Models
class HealthResponse(BaseModel):
    """Health check response."""

    status: str


class StatusResponse(BaseModel):
    """Application status response."""

    status: str
    llm_configured: bool
    llm_healthy: bool
    has_master_document: bool
    database_stats: dict[str, Any]
