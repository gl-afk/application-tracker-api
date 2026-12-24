def test_empty_db(client):
    response = client.get("/statistics")
    assert response.status_code == 200
    assert response.json()["interview_percentage"] == 0

def test_distinct(client, company_id, app_id):
    second_application = client.post("/applications", json={"company": company_id, "role": "test_role_2", "sent_in": "2026-10-10", "state": "sent"})
    assert second_application.status_code == 201
    first_interview = client.post(f"/applications/{app_id}/interviews", json={"date": "2027-10-10", "type": "HR"})
    assert first_interview.status_code == 201
    second_interview = client.post(f"/applications/{app_id}/interviews", json={"date": "2027-10-12", "type": "HR"})
    assert second_interview.status_code == 201

    stats = client.get("/statistics")
    assert stats.status_code == 200
    assert stats.json()["interview_percentage"] == 50.0
    assert stats.json()["per_state"] == {"sent": 2}