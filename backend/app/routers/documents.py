"""File documents management endpoints."""

import json
import logging
#from pathlib import Path
from uuid import uuid4
from typing import Any

from fastapi import APIRouter, File, HTTPException, Query, UploadFile

from fastapi.responses import Response
from app.database import db
from app.pdf import render_pdf, PDFRenderError
from app.config import settings

logger = logging.getLogger(__name__)

from app.schemas import (
    MarkdownFileSummary,
    AnotherFileSummary,
    AnotherFileListResponse,
    DocumentUploadResponse,
    DocumentTemplateRequest,
    DocumentFileUpdate,
    GenerateTemplateRequest
)

from app.services import extract_document_fields, convert_document,fill_template_fields

#from app.agents import agent, get_daate

router = APIRouter(prefix="/documents", tags=["Documents"])

def _check_is_markdown_file(filename: str, filetype: str) -> bool:
    is_md_file = filename.lower().endswith('.md')  #('.png', '.jpg', '.jpeg')) 
    if filetype in MARKDOWN_TYPE and is_md_file: #gotta make sure the extension
        return True
    logger.warning(f"In _check_is_markdown_file: {filename}, {is_md_file}, {filetype}")
    return False


ALLOWED_TYPES = {
    "application/pdf",
    "application/msword",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}

MARKDOWN_TYPE = { #.md files that dont need parsing..umm BEWARE tho as used when the server or system cannot determine the specific file format..
    "application/octet-stream",
    "text/markdown" ##huh now sending as this type smh
}

MAX_FILE_SIZE = 4 * 1024 * 1024  # 4MB


async def extract_md_file_template(content: str, filename: str) -> DocumentUploadResponse:
    try:
        content_fields = await extract_document_fields(content)
    except Exception as e:
        logger.error(f"Document extracting failed: {e}")
        raise HTTPException(
            status_code=422,
            detail=f"Failed to extract fields from markdown document:>> {filename}",
        )
    
    doc = db.create_document(
        content=content,
        content_type="md",
        filename=filename,
        is_master=False,
        processed_data=content_fields,
        processing_status="ready",
    )

    return DocumentUploadResponse(
        message=f"File {filename} successfully processed as MD and stored in the DB",
        request_id=str(uuid4()),
        document_id=doc["document_id"],
    )


async def extract_file_template(content: str) -> dict[str,Any]:
    try:
        content_fields = await extract_document_fields(content)
    except Exception as e:
        logger.error(f"Document template extracting failed: {e}")
        ##umm this exception below?
        raise HTTPException(
            status_code=422,
            detail=f"Failed to extract fields from markdown document",
        )
    return content_fields


@router.get("/mdfiles", response_model=AnotherFileListResponse)
async def list_md_documents(include_content: bool = Query(False)) -> AnotherFileListResponse:
    """List markdown Files, optionally including their content.
    For templates as 'processed_data' should be queried per file
    """

    #result = await get_daate() ##yeee ..borks when llm not running
    #print("Weee...agent?",result)
    
    docs = db.get_md_files()

    pdf_res = db.get_pdf_files()

    if pdf_res:
        for x in pdf_res:
            #print(x)
            docs.append(x)
    
    #umm wouldnt below bork if no file present? 
    # >>yup! gotta check that not None!! >>lool same the for loop below...
    # umm prolly will bork here again when using empty list? >>nope works fine
    docs.sort(key=lambda item: item.get("updated_at", ""), reverse=True) if docs else print("\n OOPS no md files")
#MarkdownFileSummary
    summaries = [
        AnotherFileSummary( 
            document_id=doc["document_id"],
            filename=doc.get("filename"),
            parent_id=doc.get("parent_id"),
            content= doc.get("content") if include_content else "",
            processing_status=doc.get("processing_status", "pending"),
            created_at=doc.get("created_at", ""),
            updated_at=doc.get("updated_at", ""),
            has_processed_data= False if doc.get("processed_data",None) is None else True # doc.get("processed_data",False)
        )
        for doc in docs
    ]
    #FileListResponse
    return AnotherFileListResponse(request_id=str(uuid4()), data=summaries)

@router.get("", response_model=MarkdownFileSummary)
async def get_document(document_id: str = Query(...)) -> MarkdownFileSummary:
    """Fetch document details by ID.

    Returns both raw markdown and structured data (if available)
    Applies lazy migration for section metadata if needed.
    """
    doc = db.get_document(document_id)

    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    # Get processing status (default to "pending" for old records)
    processing_status = doc.get("processing_status", "pending")

    # Build response
    return MarkdownFileSummary(
        document_id=doc["document_id"],
        filename=doc.get("filename"),
        parent_id=doc.get("parent_id"),
        content=doc["content"],
        processing_status=processing_status,
        created_at=doc.get("created_at",""),
        updated_at=doc.get("updated_at", ""),
        processed_data = doc.get("processed_data",dict()), #umm just in case default of dict() ?,
        filled = doc.get("filled_template","") #in case of previous generated document...
    )

@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(file: UploadFile = File(...)) -> DocumentUploadResponse:
    """Upload and process a document file (PDF/DOCX).

    Converts the file to Markdown and stores it in the database.
    Optionally parses to structured JSON if LLM is configured.
    """
    logger.warning(f"In Upload_document: {file.size}, {file.filename}, {file.content_type}")
    #print("\n 🤖 upload_doc \n\n", file)

    is_md_file = False #to skip pdf conversion

    # Validate file type 
    if file.content_type not in ALLOWED_TYPES:
        if not _check_is_markdown_file(file.filename,file.content_type):
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type: {file.content_type}. Allowed: PDF, DOC, DOCX, MD",
            )
        else:
            print("\n 🤖 upload_doc \n GOT a markdown file!!", file.content_type, file.filename)
            is_md_file = True

    # Read and validate size
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum size: {MAX_FILE_SIZE // (1024*1024)}MB",
        )

    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Empty file")

    if is_md_file:
        # print(str(content,'utf-8')) # same as >> print(content.decode('utf-8'))
        ## #utf-8 better on llm? remove the b' methink
        return await extract_md_file_template(content.decode("utf-8"), file.filename)
    
    # Convert to markdown..wonder if double parse of markdown changes...toTest?
    try:
        markdown_content = await convert_document(content, file.filename or "document.pdf")
    except Exception as e:
        logger.error(f"Document parsing failed: {e}")
        raise HTTPException(
            status_code=422,
            detail="Failed to parse document. Please ensure it's a valid PDF or DOCX file.",
        )
    
    #bon just extract and return response for pdf
    return await extract_md_file_template(markdown_content, file.filename)

@router.post("/save", response_model=DocumentUploadResponse) #toRename > /generate
async def save_template(request: DocumentTemplateRequest) -> DocumentUploadResponse:
    """Save responses to document template fields and generate completed file...prolly"""
    logger.warning(f"In Save_document: {request}")

    doc = db.get_document(request.document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    ##doc_template = json.loads(doc["processed_data"]) ##the doc_template is a Python dictionary >>but craps out smh even using load()
    doc_template = doc["processed_data"]
    
    # Filter and Group answers by item_id
    answers_by_item: dict[str, str] = {} ##list[AnswerInput]
    another_try_by_key:list[dict[str, str]] = []
    for answer in request.answers:
        template_item = doc_template.get(answer.question_id, "")
        if template_item:
            #if template_item not in answers_by_item:
            #    answers_by_item[template_item] = []
            answers_by_item[template_item] = answer.answer
            ##with [answer.question_id] that be #{'5': 'floo'} >>#issue for same template_items tho.
            another_try_by_key.append({"index":answer.question_id, "placeholder":template_item, "value": answer.answer })
            ##[{'index': '5', 'placeholder': '_Date_', 'value': '454'}]
    
    #print("\n 🤖 Save_doc euuh \n", answers_by_item, "WITH \n", another_try_by_key) 
    
    try:
        completed = await fill_template_fields(doc["content"], another_try_by_key)
    except Exception as e:
        logger.error(f"Document Generation failed: {e}") #should prolly return 500 instead to retry in front?
        raise HTTPException(
            status_code=422,
            detail="Failed to extract fields from document. Please ensure it's a valid PDF or DOCX file.",
        )
    #save this just in case?
    db.update_document(doc["document_id"], {
        "filled_template": completed,
        "processing_status": "ready",
        })
    
    return DocumentUploadResponse(
        message=completed, #f"Template responses successfully processed and stored in the DB >> {completed}",
        request_id=str(uuid4()),
        document_id=doc["document_id"],
    )

@router.put("/generate", response_model=MarkdownFileSummary)
async def generate_new_template(request: GenerateTemplateRequest) -> MarkdownFileSummary:
    """Generate new template fields.

    Validates the new configuration before saving.
    """
    logger.warning(f"In generate: {request}")

    doc = db.get_document(request.document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    #if document_data.generate_template:
        #print("\n 🤖 update_document_endpoint oooh gonna generate new template!!\n ",document_data.generate_template,updated["document_id"],document_id)
    try:
        template_fields = await extract_file_template(doc["content"])
    except Exception as e:
        logger.error(f"Document template extracting failed: {e}")
        raise HTTPException(
            status_code=422,
            detail="Failed to extract fields from document. Please ensure it's a valid PDF or DOCX file.",
        )
    db.update_document(request.document_id, {
            "processed_data": template_fields,
            "processing_status": "ready",
        })

    return MarkdownFileSummary(
        document_id=doc["document_id"],
        filename=doc.get("filename"),
        parent_id=doc.get("parent_id"),
        content=doc["content"],
        processing_status=doc.get("processing_status", "ready"),
        created_at=doc.get("created_at",""),
        updated_at=doc.get("updated_at", ""),
        processed_data = template_fields,
        filled = doc.get("filled_template","") #in case of previous filled document...
    )
           

@router.patch("/{document_id}", response_model=MarkdownFileSummary)
async def update_document_endpoint(
    document_id: str, document_data: DocumentFileUpdate
) -> MarkdownFileSummary:
    """Update a Document with new structured data.Usually to delete the previously filled template info"""
    existing = db.get_document(document_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Document not found")

    #updated_data = document_data.model_dump()
    #updated_content = json.dumps(updated_data, indent=2) 
    # updated_data, "\n AND...",updated_content)
    print("\n 🤖 update_document_endpoint \n ",document_id, document_data)#

    updated = db.update_document(
        document_id,
        {
            "content": document_data.new_content if document_data.new_content else existing["content"], #existing["content"] should be present lool  #existing.get("content", ""), 
            #also if should change below..especially to None..bon prolly no need..toReview**
            # processed_data even if not clearing processed_data...could be replaced below...
            "processed_data": None if document_data.clear_data else existing["processed_data"], 
            "filled_template": document_data.filled, # clear previous "filled_template" 
        },
    )

    if not updated:
        raise HTTPException(status_code=500, detail="Failed to update document")

    if document_data.generate_template:
        #print("\n 🤖 update_document_endpoint oooh gonna generate new template!!\n ",document_data.generate_template,updated["document_id"],document_id)
        try:
            template_fields = await extract_file_template(document_data.new_content)
        except Exception as e:
            logger.error(f"Document template extracting failed: {e}")
            raise HTTPException(
                status_code=422,
                detail="Failed to extract fields from document. Please ensure it's a valid PDF or DOCX file.",
            )
        db.update_document(document_id, {
            "processed_data": template_fields,
            "processing_status": "ready",
        })
    
    doc = db.get_document(document_id)
    return MarkdownFileSummary(
        document_id=doc["document_id"],
        filename=doc.get("filename"),
        parent_id=doc.get("parent_id"),
        content=doc["content"],
        processing_status=doc.get("processing_status", "ready"),
        created_at=doc.get("created_at",""),
        updated_at=doc.get("updated_at", ""),
        processed_data = doc.get("processed_data",dict()),
        filled = doc.get("filled_template","") #prolly unlikely..
    )


@router.get("/{document_id}/pdf")
async def download_document_pdf(
    document_id: str,
    template: str = Query("swiss-single"),
    pageSize: str = Query("A4", pattern="^(A4|LETTER)$"),
    marginTop: int = Query(10, ge=5, le=25),
    marginBottom: int = Query(10, ge=5, le=25),
    marginLeft: int = Query(10, ge=5, le=25),
    marginRight: int = Query(10, ge=5, le=25),
    sectionSpacing: int = Query(3, ge=1, le=5),
    itemSpacing: int = Query(2, ge=1, le=5),
    lineHeight: int = Query(3, ge=1, le=5),
    fontSize: int = Query(3, ge=1, le=5),
    headerScale: int = Query(3, ge=1, le=5),
    headerFont: str = Query("serif", pattern="^(serif|sans-serif|mono)$"),
    bodyFont: str = Query("sans-serif", pattern="^(serif|sans-serif|mono)$"),
    compactMode: bool = Query(False),
    showContactIcons: bool = Query(False),
) -> Response:
    """Generate a PDF for a document using headless Chromium.

    Accepts template settings for customization:
    - template: swiss-single or swiss-two-column
    - pageSize: A4 or LETTER
    - marginTop/Bottom/Left/Right: page margins in mm (5-25)
    - sectionSpacing: gap between sections (1-5)
    - itemSpacing: gap between items (1-5)
    - lineHeight: text line height (1-5)
    - fontSize: base font size (1-5)
    - headerScale: header size scale (1-5)
    - headerFont: serif, sans-serif, or mono
    - bodyFont: serif, sans-serif, or mono
    - compactMode: enable tighter spacing
    - showContactIcons: show icons in contact info
    """
    doc = db.get_document(document_id) #umm no need? toReview**
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    # Build print URL with all settings
    params = (
        f"template={template}"
        f"&pageSize={pageSize}"
        f"&marginTop={marginTop}"
        f"&marginBottom={marginBottom}"
        f"&marginLeft={marginLeft}"
        f"&marginRight={marginRight}"
        f"&sectionSpacing={sectionSpacing}"
        f"&itemSpacing={itemSpacing}"
        f"&lineHeight={lineHeight}"
        f"&fontSize={fontSize}"
        f"&headerScale={headerScale}"
        f"&headerFont={headerFont}"
        f"&bodyFont={bodyFont}"
        f"&compactMode={str(compactMode).lower()}"
        f"&showContactIcons={str(showContactIcons).lower()}"
    )
    url = f"{settings.frontend_base_url}/docDownload/{document_id}?{params}" #documents

    print("\n 🤖 download_document_pdf \n", url)
    #http://localhost:4200/documents/4445105a-e106-4590-842c-71a5bf8a4560?template=swiss-single&pageSize=A4&marginTop=10&marginBottom=10&marginLeft=10&marginRight=10&sectionSpacing=3&itemSpacing=2&lineHeight=3&fontSize=3&headerScale=3&headerFont=serif&bodyFont=sans-serif&compactMode=false&showContactIcons=false

    # Use the exact margins provided; compact mode only affects spacing.
    pdf_margins = {
        "top": marginTop,
        "right": marginRight,
        "bottom": marginBottom,
        "left": marginLeft,
    }

    # Render PDF with margins applied to every page
    try:
        pdf_bytes = await render_pdf(url, pageSize,selector= ".document-print", margins=pdf_margins)
    except PDFRenderError as e:
        raise HTTPException(status_code=503, detail=str(e))

    headers = {
        "Content-Disposition": f'attachment; filename="document_{document_id}.pdf"'
    }
    return Response(content=pdf_bytes, media_type="application/pdf", headers=headers)


@router.delete("/{document_id}")
async def delete_docuemtn(document_id: str) -> dict:
    """Delete a document by ID."""
    logger.warning(f"In delete_document: {document_id}")
    if not db.delete_document(document_id):
        raise HTTPException(status_code=404, detail="Document not found")

    return {"message": "Document deleted successfully"}
