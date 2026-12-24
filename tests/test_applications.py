def test_create_application(client, company_id):
    response = client.post("/applications", json={"company": company_id, "role": "test_role_1", "sent_in": "2026-10-10", "state": "sent"})
    assert response.status_code == 201

    response_company_not_found = client.post("/applications", json={"company": 999, "role": "test_role_1", "sent_in": "2026-10-10", "state": "under_review"})
    assert response_company_not_found.status_code == 404

    response_already_exists = client.post("/applications", json={"company": company_id, "role": "test_role_1", "sent_in": "2026-10-10", "state": "sent"})
    assert response_already_exists.status_code == 409

def test_get_applications(client, company_id):
    first = client.post("/applications", json={"company": company_id, "role": "test_role_1", "sent_in": "2026-10-10", "state": "under_review"})
    assert first.status_code == 201
    second = client.post("/applications", json={"company": company_id, "role": "test_role_2", "sent_in": "2026-10-10", "state": "under_review"})
    assert second.status_code == 201

    response = client.get("/applications")
    assert response.status_code == 200

    applications = response.json()["applications"]
    roles = {app["role"] for app in applications}
    assert len(applications) == 2
    assert roles == {"test_role_1", "test_role_2"}

def test_edit_application(client, company_id):
    application = client.post("/applications", json={"company": company_id, "role": "test_role_1", "sent_in": "2026-10-10", "state": "sent"})

    assert application.status_code == 201
    initial = application.json()
    app_id = initial["id"]

    edited = client.patch(f"/applications/{app_id}", json={"state": "offer"})
    assert edited.status_code == 200
    assert edited.json()["state"] == "offer"

    response = client.get(f"/applications/{app_id}")
    assert response.status_code == 200
    final = response.json()

    assert final["state"] == "offer"
    assert initial != final

def test_delete_application(client, company_id):
    application = client.post("/applications", json={"company": company_id, "role": "test_role_1", "sent_in": "2026-10-01", "state": "sent"})
    assert application.status_code == 201

    deleted = client.delete(f"/applications/{application.json()['id']}")
    assert deleted.status_code == 204
    response = client.get(f"/applications/{application.json()['id']}")
    assert response.status_code == 404