from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
import uuid
import pandas as pd
from src.abot.core.models import FileUploadResponse, ErrorResponse, FileInfo
from src.abot.config import logger, settings
from src.abot.engine.parser import FileParser

router = APIRouter(prefix="/upload", tags=["upload"])


async def validate_file(file: UploadFile) -> None:
    """Validate uploaded file - raise HTTPException if invalid"""

    if not file.filename:
        raise HTTPException(status_code=400, detail="File needs to have file name")

    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in settings.allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Only {settings.allowed_extensions} type files are allowed",
        )

    if file.size and file.size > settings.max_file_size:
        size_mb = settings.max_file_size / 1024 / 1024
        detail = f"File too large. Max size: {size_mb:.1f}MB"
        raise HTTPException(status_code=400, detail=detail)

    logger.info("File %s validated successfully!", file.filename)


async def save_uploaded_file(file: UploadFile) -> Path:
    """Save uploaded file to uploads directory and return file path"""

    if not Path(settings.upload_dir).exists():
        Path.mkdir(settings.upload_dir, exist_ok=True)

    base = Path(settings.upload_dir)

    uniq_filename = f"{uuid.uuid4()}+{file.filename}"
    file_path = base / uniq_filename

    try:
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)

        logger.info("File %s saved successfully", file.filename)
        return file_path
    except Exception as e:
        logger.error("File %s could not be saved", file.filename)
        raise HTTPException(
            status_code=400, detail=f"File {file.filename} could not be saved!"
        )


@router.post("/", response_model=FileUploadResponse)
async def upload_file(file: UploadFile = File(...)) -> FileUploadResponse:
    """Upload and validate a file"""

    logger.info("Uploading file %s...", file.filename)

    try:
        await validate_file(file=file)
        path = await save_uploaded_file(file=file)

        parser = FileParser()
        analysis: pd.DataFrame = parser.parse_file(path)

        return FileUploadResponse(
            success=True,
            message="File saved & analysed successfully",
            file_info=FileInfo(
                original_name=file.filename,
                content_type=file.content_type,
                file_path=str(path),
                size_bytes=file.size,
            ),
            analysis={
                "rows": analysis["rows"],
                "columns": analysis["columns"],
                "column_names": analysis["column_names"],
            },
        )
    except HTTPException:
        logger.error("Error occurred")
        raise
    except Exception:
        logger.error("Unexpected server error!!!")
        raise HTTPException(
            status_code=500, detail="Unexpected server error encountered!"
        )
