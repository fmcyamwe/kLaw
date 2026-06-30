"""TinyDB database layer for JSON storage."""

from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4

from tinydb import Query, TinyDB, where
from tinydb.table import Table

from app.config import settings


def md_find_func(val, ending):
    return str(val).endswith(ending) ##yeeeyuh! umm have to be outside of class


class Database:
    """TinyDB wrapper for documents data."""

    def __init__(self, db_path: Path | None = None):
        self.db_path = db_path or settings.db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._db: TinyDB | None = None

    @property
    def db(self) -> TinyDB:
        """Lazy initialization of TinyDB instance."""
        if self._db is None:
            self._db = TinyDB(self.db_path)
        return self._db

    @property
    def documents(self) -> Table:
        """Documents table."""
        return self.db.table("documents")

    @property
    def jobs(self) -> Table:
        """Job descriptions table."""
        return self.db.table("jobs")

    @property
    def improvements(self) -> Table:
        """Improvement results table."""
        return self.db.table("improvements")

    def close(self) -> None:
        """Close database connection."""
        if self._db is not None:
            self._db.close()
            self._db = None

    # Document operations
    def create_document(
        self,
        content: str,
        content_type: str = "md",
        filename: str | None = None,
        is_master: bool = False,
        parent_id: str | None = None,
        processed_data: dict[str, Any] | None = None,
        processing_status: str = "pending"
    ) -> dict[str, Any]:
        """Create a new document entry.

        processing_status: "pending", "processing", "ready", "failed"
        """
        document_id = str(uuid4())
        now = datetime.now(timezone.utc).isoformat()

        doc = {
            "document_id": document_id,
            "content": content,
            "content_type": content_type,
            "filename": filename,
            "is_master": is_master,
            "parent_id": parent_id,
            "processed_data": processed_data,
            "processing_status": processing_status,
            #"cover_letter": cover_letter,
            #"outreach_message": outreach_message,
            "created_at": now,
            "updated_at": now,
        }
        self.documents.insert(doc)
        return doc

    def get_document(self, document_id: str) -> dict[str, Any] | None:
        """Get a document by ID."""
        Document = Query()
        result = self.documents.search(Document.document_id == document_id)
        return result[0] if result else None

    def get_master_document(self) -> dict[str, Any] | None:
        """Get the master document if exists."""
        Document = Query()
        result = self.documents.search(Document.is_master == True)
        return result[0] if result else None

    #def md_find_func(val, ending):
    #    return str(val).endswith(ending) 
    # ##works!! but have to put outside of this class

    def get_pdf_files(self) -> list[dict[str, Any]] | None:
        """Get all the pdf files if there are any."""
        Document = Query()
        result = self.documents.search(Document.filename.test(md_find_func,'.pdf'))
        return list(result) if result else []

    def get_md_files(self) -> list[dict[str, Any]] | None:
        """Get all the original .md files if there are any."""
        Document = Query()
        test_func = lambda s: str(s).endswith('.md') #huh works and elegant too!!        

        result = self.documents.search(Document.filename.test(test_func)) 

        return list(result) if result else [] #need the extra list prolly?

    def update_document(
        self, document_id: str, updates: dict[str, Any]
    ) -> dict[str, Any] | None:
        """Update document by ID."""
        Document = Query()
        updates["updated_at"] = datetime.now(timezone.utc).isoformat()
        self.documents.update(updates, Document.document_id == document_id)
        return self.get_document(document_id)

    def delete_document(self, document_id: str) -> bool:
        """Delete document by ID."""
        Document = Query()
        removed = self.documents.remove(Document.document_id == document_id)
        return len(removed) > 0

    def list_documents(self) -> list[dict[str, Any]]:
        """List all documents."""
        return list(self.documents.all())

    def set_master_document(self, document_id: str) -> bool:
        """Set a document as the master, unsetting any existing master.
        Redundant--toRemove
        """
        Document = Query()
        # Unset current master
        self.documents.update({"is_master": False}, Document.is_master == True)
        # Set new master
        updated = self.documents.update(
            {"is_master": True}, Document.document_id == document_id
        )
        return len(updated) > 0

    # Job operations
    def create_job(
        self, content: str, document_id: str | None = None
    ) -> dict[str, Any]:
        """Create a new job description entry."""
        job_id = str(uuid4())
        now = datetime.now(timezone.utc).isoformat()

        doc = {
            "job_id": job_id,
            "content": content,
            "document_id": document_id,
            "created_at": now,
        }
        self.jobs.insert(doc)
        return doc

    def get_job(self, job_id: str) -> dict[str, Any] | None:
        """Get job by ID."""
        Job = Query()
        result = self.jobs.search(Job.job_id == job_id)
        return result[0] if result else None

    # Improvement operations
    def create_improvement(
        self,
        original_document_id: str,
        tailored_document_id: str,
        job_id: str,
        improvements: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Create an improvement result entry."""
        request_id = str(uuid4())
        now = datetime.now(timezone.utc).isoformat()

        doc = {
            "request_id": request_id,
            "original_document_id": original_document_id,
            "tailored_document_id": tailored_document_id,
            "job_id": job_id,
            "improvements": improvements,
            "created_at": now,
        }
        self.improvements.insert(doc)
        return doc

    # Stats
    def get_stats(self) -> dict[str, Any]:
        """Get database statistics."""
        return {
            "total_documents": len(self.documents),
            "total_jobs": len(self.jobs),
            "total_improvements": len(self.improvements),
            "has_master_document": self.get_master_document() is not None,
        }


# Global database instance
db = Database()
