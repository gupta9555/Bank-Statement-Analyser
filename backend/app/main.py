from __future__ import annotations

import logging
import shutil
import uuid
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from app.config import get_settings
from app.models.schemas import UploadResponse
from app.services.analytics import build_analytics
from app.services.exporter import generate_csv, generate_excel_report, generate_json
from app.services.parser import StatementParseError, parse_hdfc_statement
from app.services.pdf_extractor import PdfExtractionError, extract_text_from_pdf

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger(__name__)
settings = get_settings()

app = FastAPI(title=settings.app_name, version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

LATEST_REPORT: dict[str, Path] = {}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": settings.app_name}


@app.post("/upload", response_model=UploadResponse)
async def upload(file: UploadFile = File(...)) -> UploadResponse:
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Invalid PDF. Please upload a .pdf file.")

    content_length = file.size or 0
    if content_length and content_length > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(status_code=413, detail=f"PDF exceeds {settings.max_upload_mb} MB upload limit.")

    request_id = uuid.uuid4().hex
    pdf_path = settings.upload_dir / f"{request_id}.pdf"
    report_path = settings.report_dir / "report.xlsx"
    csv_path = settings.report_dir / "report.csv"
    json_path = settings.report_dir / "report.json"

    try:
        with pdf_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        raw_text, pdf_type, confidence = extract_text_from_pdf(pdf_path)
        account_details, transactions, warnings = parse_hdfc_statement(raw_text)
        analytics = build_analytics(transactions)

        generate_excel_report(account_details, transactions, analytics, report_path)
        generate_csv(transactions, csv_path)
        generate_json(account_details, transactions, analytics, json_path)
        LATEST_REPORT.update({"xlsx": report_path, "csv": csv_path, "json": json_path})

        return UploadResponse(
            account_details=account_details,
            transactions=transactions,
            analytics=analytics,
            warnings=warnings,
            pdf_type=pdf_type,
            ocr_confidence_score=confidence,
            report_ready=True,
        )
    except PdfExtractionError as exc:
        logger.exception("PDF extraction failed")
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except StatementParseError as exc:
        logger.exception("Statement parsing failed")
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except TimeoutError as exc:
        logger.exception("Statement processing timed out")
        raise HTTPException(status_code=408, detail="Statement processing timed out.") from exc
    except Exception as exc:
        logger.exception("Unexpected upload failure")
        raise HTTPException(status_code=500, detail="Unexpected error while processing statement.") from exc
    finally:
        await file.close()


@app.get("/download")
def download(format: str = "xlsx") -> FileResponse:
    extension = format.lower()
    if extension not in {"xlsx", "csv", "json"}:
        raise HTTPException(status_code=400, detail="Supported formats: xlsx, csv, json.")

    path = LATEST_REPORT.get(extension) or settings.report_dir / f"report.{extension}"
    if not path.exists():
        raise HTTPException(status_code=404, detail="No report is available. Upload a statement first.")

    media_types = {
        "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "csv": "text/csv",
        "json": "application/json",
    }
    return FileResponse(path, filename=path.name, media_type=media_types[extension])
