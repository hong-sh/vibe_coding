import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_upload_document(authenticated_client: AsyncClient):
    # Prepare dummy file
    files = {'file': ('test.txt', b'Dummy content', 'text/plain')}
    
    response = await authenticated_client.post("/api/v1/documents/upload", files=files)
    assert response.status_code == 202
    data = response.json()
    assert data["id"] is not None
    assert data["status"] == "UPLOADING"

@pytest.mark.asyncio
async def test_list_documents(authenticated_client: AsyncClient):
    # Upload first
    files = {'file': ('list_test.txt', b'Content', 'text/plain')}
    await authenticated_client.post("/api/v1/documents/upload", files=files)

    response = await authenticated_client.get("/api/v1/documents")
    assert response.status_code == 200
    docs = response.json()
    assert len(docs) >= 1

@pytest.mark.asyncio
async def test_download_report_not_found(authenticated_client: AsyncClient):
    # Non-existent ID
    response = await authenticated_client.get("/api/v1/documents/non-existent-id/report")
    assert response.status_code == 404
