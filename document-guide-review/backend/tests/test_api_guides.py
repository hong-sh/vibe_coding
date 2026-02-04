import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_create_and_list_guides(authenticated_client: AsyncClient):
    # 1. Create a guide
    guide_data = {
        "name": "Test Guide",
        "description": "Test Description",
        "type": "PATTERN",
        "content": "Test Content",
        "rules": [{"keyword": "test", "level": "WARNING", "description": "Test Rule"}]
    }
    response = await authenticated_client.post("/api/v1/guides", json=guide_data)
    assert response.status_code == 201
    created_guide = response.json()
    assert created_guide["name"] == guide_data["name"]
    assert created_guide["id"] is not None

    # 2. List guides
    response = await authenticated_client.get("/api/v1/guides")
    assert response.status_code == 200
    guides = response.json()
    assert len(guides) >= 1
    assert any(g["id"] == created_guide["id"] for g in guides)

@pytest.mark.asyncio
async def test_delete_guide(authenticated_client: AsyncClient):
    # Setup: Create a guide first
    guide_data = {
        "name": "To Delete",
        "description": "Will be deleted",
        "type": "EXPRESSION"
    }
    response = await authenticated_client.post("/api/v1/guides", json=guide_data)
    guide_id = response.json()["id"]

    # Action: Delete
    response = await authenticated_client.delete(f"/api/v1/guides/{guide_id}")
    assert response.status_code == 204

    # Verify: Get should fail or not return it
    response = await authenticated_client.get("/api/v1/guides")
    guides = response.json()
    assert not any(g["id"] == guide_id for g in guides)
