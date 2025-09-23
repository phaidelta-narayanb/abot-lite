from fastapi import FastAPI, UploadFile, File, HTTPException
from src.abot.config import settings, logger
from src.abot.api.routes import upload
from src.abot.core.models import FileUploadResponse, FileInfo, ErrorResponse


app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
)

app.include_router(upload.router)


@app.on_event("startup")
async def startup_event():
    """Run when FastAPI starts up"""
    logger.info(
        f"Starting {settings.app_name} API on {settings.api_host}:{settings.api_port}"
    )
    logger.info(f"Debug mode: {settings.debug}")
    logger.info(f"Max file size: {settings.max_file_size / 1024 / 1024:.1f}MB")
    logger.info("Upload directory: %s", settings.upload_dir)


@app.get("/")
def read_root():
    logger.info("Root endpoint accessed")  # This will log to file and console
    return {"message": "Hello from FastAPI!", "debug": settings.debug}


@app.get("/health")
def health_check():
    return {"status": "healthy", "service": settings.app_name, "debug": settings.debug}
