"""Vera management endpoints."""

import json
import logging
#from pathlib import Path
from uuid import uuid4
from typing import Any
from pathlib import Path
import tempfile

from fastapi import APIRouter, File, HTTPException, UploadFile

#from app.database import db
#from app.pdf import render_pdf, PDFRenderError
#from app.config import settings

logger = logging.getLogger(__name__)

from app.schemas import ( #guess available at root cause do import in __init__
    #Conversation,
    #Lead,
    #Sequence,
    DocumentUploadResponse
)

from app.services import (transcribe_audio) #write_to_file 
from app.agents import agent, get_daate

router = APIRouter(prefix="/conversations", tags=["Conversations"])


MAX_FILE_SIZE = 4 * 1024 * 1024  # 4MB

SOUND_TYPE = { #.md files that dont need parsing..umm BEWARE tho as used when the server or system cannot determine the specific file format..
  "audio/mpeg",
  "audio/mpeg3",
  "audio/mp3", 
  "audio/x-mpeg",
  "audio/wav",
  }

def _check_is_sound_file(filename: str, filetype : str) -> bool:
  is_sound_file = filename.lower().endswith(('.mp3','.wav','.mp4')) #('.png', '.jpg', '.jpeg')) 
  if is_sound_file: #filetype in SOUND_TYPE:  #and is_md_file: #gotta make sure the extension
    return True
  
  return False


@router.post("/upload", response_model=DocumentUploadResponse)
#async def upload_sound(filey: UploadFile = File(...)) -> DocumentUploadResponse: #not using File as default
async def upload_sound(file: UploadFile) -> DocumentUploadResponse:    
    """Upload and parses a voice file (WAV/MP3).
    """
    #logger.warning(f"In conversation_sound: {file.size}, {file.filename}, {file.content_type}")
    
    is_sd_file = _check_is_sound_file(file.filename,file.content_type) 
    logger.warning(f"In conversation_sound: {file.size}, {file.filename}, {file.content_type} >> is sound: {is_sd_file}")
    
    #if file.content_type not in ALLOWED_TYPES:
    if not is_sd_file:
      raise HTTPException(
          status_code=400,
          detail=f"Invalid file type: {file.content_type}. Allowed: WAV,MP3,MP4",
      )
      #else:
      #      print("\n 🤖 upload_sound \n GOT a markdown file!!", file.content_type, file.filename)
      #      is_md_file = True

    # Read and validate size ...prolly have to also dumpt into a temp file 
    content = await file.read() #this needed?!?
    if len(content) > MAX_FILE_SIZE:
      raise HTTPException(
        status_code=413,
        detail=f"File too large. Maximum size: {MAX_FILE_SIZE // (1024*1024)}MB",
      )
    
    #print("\n 🤖 conversation_sound \n GOT content", len(content))
    suffix = Path(file.filename).suffix.lower()
    with tempfile.NamedTemporaryFile(suffix=suffix, dir='', delete=False) as tmp: #add delete_on_close flags? toSee*
      tmp.write(content)
      tmp_path = Path(tmp.name)
      print("\n 🤖 conversation_sound \n Transformed!!",len(content), tmp_path, tmp.name)

    try:
      content_path = await transcribe_audio(str(tmp_path)) #umm shouldnt be under with?
    except Exception as e:
      logger.error(f"Document parsing failed: {e}")
      raise HTTPException(
        status_code=422,
        detail="Failed to parse document. Please ensure it's a valid PDF or DOCX file.",
        )
    finally:
        tmp_path.unlink(missing_ok=True) #fix leak? >>nope still warning but does remove audio file!


    #result = await get_daate() ##yeee ..borks when llm not running and blocks rest
    #print("Weee...agent?",result)

    return DocumentUploadResponse(
        message=f"File {file.filename} >> {content_path} successfully processed as MD and stored in the DB",
        request_id=str(uuid4()),
        document_id="WAAA"
    )
    ##Bon hanno rero...can be trickly as need to 
    ## place each segment with proper speaker of Alex and client
    ## Create any action object that is conversed about
    ## At the end create
    #print("\n 🤖 upload_sound \n ",content_path)
    #return content_path #Res
    
