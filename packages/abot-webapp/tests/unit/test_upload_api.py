import pytest
from fastapi.testclient import TestClient
from pathlib import Path
import pandas as pd
from io import BytesIO

from abot_webapp.api.main import app

# Create test client
client = TestClient(app)


def create_test_excel() -> BytesIO:
    """Create a simple Excel file in memory for testing"""
    data = {
        "Date": ["2024-01-01", "2024-01-02"],
        "Revenue": [5000, 4200],
        "Region": ["East", "West"],
    }
    df = pd.DataFrame(data)

    # Save to BytesIO (in-memory file)
    excel_buffer = BytesIO()
    df.to_excel(excel_buffer, index=False)
    excel_buffer.seek(0)  # Reset pointer to beginning
    return excel_buffer


def test_upload_valid_excel():
    """Test uploading a valid Excel file"""
    excel_data = create_test_excel()

    response = client.post(
        "/upload/",
        files={
            "file": (
                "test.xlsx",
                excel_data,
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        },
    )

    assert response.status_code == 200
    data = response.json()

    assert data["success"] is True
    assert data["message"] == "File saved successfully"
    assert "test.xlsx" in data["file_info"]["original_name"]
    assert data["file_info"]["size_bytes"] > 0


def test_upload_no_file():
    """Test uploading with no file"""
    response = client.post("/upload/")

    assert response.status_code == 422  # FastAPI validation error


def test_upload_wrong_file_type():
    """Test uploading wrong file type"""
    response = client.post(
        "/upload/", files={"file": ("test.txt", b"some text", "text/plain")}
    )

    assert response.status_code == 400
    assert "allowed" in response.json()["detail"].lower()
