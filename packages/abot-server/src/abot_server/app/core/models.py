from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional


class FileInfo(BaseModel):
    original_name: str
    file_path: str
    size_bytes: int = Field(gt=0, le=50 * 1024 * 1024, description="File size in bytes")
    content_type: Optional[str]
    uploaded_at: datetime = Field(default_factory=datetime.now)


class FileUploadResponse(BaseModel):
    success: bool
    message: str
    file_info: FileInfo
    analysis: dict


class ErrorResponse(BaseModel):
    success: bool = False
    error: str
    details: Optional[str] = None


class ColumnAnalysisResult(BaseModel):
    pass


class ColumnClassification(BaseModel):
    name: str
    semantic_type: str
    data_type: str
    aggregation_rule: str
    confidence: float


class QualityIssue(BaseModel):
    column: str
    issue_type: str
    severity: str  # 'error', 'warning', 'info'
    count: int
    message: str
