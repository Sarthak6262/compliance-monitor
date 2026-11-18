def test_get_document_types(client, hr_headers):
    """Test retrieving seeded document types."""
    res = client.get("/api/document-types", headers=hr_headers)
    assert res.status_code == 200
    data = res.get_json()["data"]
    assert len(data) >= 8
    # Ensure PAN, Aadhaar exist
    names = [d["document_name"] for d in data]
    assert "PAN" in names
    assert "Aadhaar / Identity Proof" in names


def test_create_custom_document_type(client, hr_headers):
    """Test creating a new document type."""
    payload = {
        "document_name": "Medical Fitness Certificate",
        "mandatory": True,
        "validity_period": 365,
        "applicable_to": "ALL"
    }
    res = client.post("/api/document-types", json=payload, headers=hr_headers)
    assert res.status_code == 201
    data = res.get_json()["data"]
    assert data["document_name"] == "Medical Fitness Certificate"
    assert data["mandatory"] is True


def test_duplicate_document_type_rejection(client, hr_headers):
    """Test that creating duplicate document type fails."""
    payload = {
        "document_name": "PAN",  # Already exists
        "mandatory": True
    }
    res = client.post("/api/document-types", json=payload, headers=hr_headers)
    assert res.status_code == 400
    assert "already exists" in res.get_json()["message"].lower()


def test_update_document_type(client, hr_headers):
    """Test updating document type validity and mandatory status."""
    # Find PAN id
    types_res = client.get("/api/document-types", headers=hr_headers)
    pan_type = next(t for t in types_res.get_json()["data"] if t["document_name"] == "PAN")

    res = client.put(f"/api/document-types/{pan_type['id']}", json={
        "mandatory": True,
        "validity_period": 0
    }, headers=hr_headers)
    assert res.status_code == 200
    assert res.get_json()["data"]["mandatory"] is True
