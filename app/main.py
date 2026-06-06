from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pathlib import Path
import shutil

from app.rag.pipeline import RAGPipeline
from app.config.settings import settings
from app.utils.helpers import get_logger, ensure_uploads_dir, is_allowed_file
from app.tools.virustotal import VirusTotalClient
from app.db.database import create_tables
from app.db.models import ChatHistory, IncidentReport, DocumentRecord
from app.db.database import SessionLocal
from app.tools.report_generator import IncidentReportGenerator
from starlette.middleware.base import BaseHTTPMiddleware
from app.middleware.logger import log_requests
from app.middleware.rate_limiter import rate_limit
from app.middleware.error_handler import global_error_handler, not_found_handler

logger = get_logger(__name__)

# ── FastAPI App ───────────────────────────────────────────────
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=settings.APP_DESCRIPTION
)

# ── CORS ──────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

# ── Middleware ────────────────────────────────────────────────
app.add_middleware(BaseHTTPMiddleware, dispatch=log_requests)
app.add_middleware(BaseHTTPMiddleware, dispatch=rate_limit)

# ── Error Handlers ────────────────────────────────────────────
app.add_exception_handler(Exception, global_error_handler)
app.add_exception_handler(404, not_found_handler)

# ── Pipeline & Clients ────────────────────────────────────────
pipeline = RAGPipeline()
create_tables()
vt_client = VirusTotalClient()
report_generator = IncidentReportGenerator()

# ── Request Models ────────────────────────────────────────────
class QueryRequest(BaseModel):
    question: str

class IncidentRequest(BaseModel):
    title: str
    severity: str
    affected_systems: str
    description: str
    raw_logs: str = ""

# ── Root ──────────────────────────────────────────────────────
@app.get("/")
async def root():
    """Simple health check."""
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running"
    }

# ── Health ────────────────────────────────────────────────────
@app.get("/health")
async def health():
    """Detailed system status."""
    stats = pipeline.get_stats()
    return {
        "status": "healthy",
        "model": settings.OLLAMA_MODEL,
        "knowledge_base": stats,
        "timestamp": __import__("app.utils.helpers", fromlist=["get_timestamp"]).get_timestamp()
    }

# ── Query ─────────────────────────────────────────────────────
@app.post("/query")
async def query(request: QueryRequest):
    """
    Main query endpoint.
    Saves every question and answer to PostgreSQL.
    """
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    logger.info(f"Query request: {request.question[:80]}")
    result = pipeline.query(request.question)

    if result.get("status") == "error":
        raise HTTPException(status_code=500, detail=result.get("answer"))

    # Save to PostgreSQL
    db = SessionLocal()
    try:
        chat = ChatHistory(
            question=request.question,
            answer=result.get("answer", ""),
            model=result.get("model", "mistral"),
            prompt_type=result.get("prompt_type", "general")
        )
        db.add(chat)
        db.commit()
        logger.info("Chat saved to PostgreSQL")
    except Exception as e:
        logger.error(f"DB error: {str(e)}")
    finally:
        db.close()

    return result

# ── Upload ────────────────────────────────────────────────────
@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """
    Upload and ingest a new document into the knowledge base.
    Supports PDF, TXT, LOG, JSON.
    """
    if not is_allowed_file(file.filename):
        raise HTTPException(
            status_code=400,
            detail=f"File type not allowed. Supported: {settings.ALLOWED_EXTENSIONS}"
        )

    uploads_dir = ensure_uploads_dir()
    file_path = Path(uploads_dir) / file.filename

    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    logger.info(f"File uploaded: {file.filename}")
    result = pipeline.ingest_document(str(file_path))

    if result.get("status") == "error":
        raise HTTPException(status_code=500, detail=result.get("message"))

    # Save to PostgreSQL
    db = SessionLocal()
    try:
        doc = DocumentRecord(
            filename=result.get("filename", "unknown"),
            doc_type=result.get("doc_type", "unknown"),
            chunks_added=result.get("chunks_added", 0),
            file_size=0
        )
        db.add(doc)
        db.commit()
        logger.info("Document saved to PostgreSQL")
    except Exception as e:
        logger.error(f"DB error: {str(e)}")
    finally:
        db.close()

    return result

# ── Stats ─────────────────────────────────────────────────────
@app.get("/stats")
async def get_stats():
    """Knowledge base statistics."""
    return pipeline.get_stats()

# ── Delete Document ───────────────────────────────────────────
@app.delete("/document/{filename}")
async def delete_document(filename: str):
    """Delete a document from the knowledge base."""
    deleted = pipeline.vector_db.delete_by_filename(filename)
    return {
        "status": "success",
        "filename": filename,
        "chunks_deleted": deleted
    }

# ── VirusTotal: IP Lookup ─────────────────────────────────────
@app.get("/threat/ip/{ip}")
async def check_ip(ip: str):
    """Check if an IP address is malicious."""
    logger.info(f"IP lookup: {ip}")
    result = vt_client.check_ip(ip)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result

# ── VirusTotal: Hash Lookup ───────────────────────────────────
@app.get("/threat/hash/{file_hash}")
async def check_hash(file_hash: str):
    """Analyze a file hash with VirusTotal."""
    logger.info(f"Hash lookup: {file_hash}")
    result = vt_client.check_hash(file_hash)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result

# ── VirusTotal: URL Lookup ────────────────────────────────────
@app.get("/threat/url")
async def check_url(url: str):
    """Check if a URL is malicious."""
    logger.info(f"URL lookup: {url}")
    result = vt_client.check_url(url)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result

# ── Incident Report ───────────────────────────────────────────
@app.post("/report/generate")
async def generate_report(request: IncidentRequest):
    """
    Generates a professional incident report.
    Saves report to PostgreSQL automatically.
    """
    logger.info(f"Report generation request: {request.title}")

    result = report_generator.generate({
        "title": request.title,
        "severity": request.severity,
        "affected_systems": request.affected_systems,
        "description": request.description,
        "raw_logs": request.raw_logs
    })

    if result.get("status") == "error":
        raise HTTPException(status_code=500, detail="Report generation failed")

    # Save to PostgreSQL
    db = SessionLocal()
    try:
        report = IncidentReport(
            title=request.title,
            severity=request.severity,
            affected_systems=request.affected_systems,
            description=request.description,
            raw_logs=request.raw_logs,
            report=result.get("report", "")
        )
        db.add(report)
        db.commit()
        logger.info("Report saved to PostgreSQL")
    except Exception as e:
        logger.error(f"DB error: {str(e)}")
    finally:
        db.close()

    return result

# ── History: Chats ────────────────────────────────────────────
@app.get("/history/chats")
async def get_chat_history(limit: int = 50):
    """Returns all chat history from PostgreSQL."""
    db = SessionLocal()
    try:
        chats = db.query(ChatHistory).order_by(
            ChatHistory.timestamp.desc()
        ).limit(limit).all()
        return [{
            "id": str(c.id),
            "question": c.question,
            "answer": c.answer,
            "model": c.model,
            "prompt_type": c.prompt_type,
            "timestamp": str(c.timestamp)
        } for c in chats]
    finally:
        db.close()

# ── History: Reports ──────────────────────────────────────────
@app.get("/history/reports")
async def get_reports_history(limit: int = 20):
    """Returns all incident reports from PostgreSQL."""
    db = SessionLocal()
    try:
        reports = db.query(IncidentReport).order_by(
            IncidentReport.timestamp.desc()
        ).limit(limit).all()
        return [{
            "id": str(r.id),
            "title": r.title,
            "severity": r.severity,
            "affected_systems": r.affected_systems,
            "timestamp": str(r.timestamp)
        } for r in reports]
    finally:
        db.close()

# ── History: Documents ────────────────────────────────────────
@app.get("/history/documents")
async def get_documents_history(limit: int = 50):
    """Returns all uploaded documents from PostgreSQL."""
    db = SessionLocal()
    try:
        docs = db.query(DocumentRecord).order_by(
            DocumentRecord.timestamp.desc()
        ).limit(limit).all()
        return [{
            "id": str(d.id),
            "filename": d.filename,
            "doc_type": d.doc_type,
            "chunks_added": d.chunks_added,
            "timestamp": str(d.timestamp)
        } for d in docs]
    finally:
        db.close()