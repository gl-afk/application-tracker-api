def test_create_interview(client, app_id):
    response = client.post(f"/applications/{app_id}/interviews", json={"date": "2027-10-10", "type": "HR"})
    assert response.status_code == 201

    interview = client.get(f"/applications/{app_id}/interviews")
    assert len(interview.json()["interviews"]) == 1

def test_create_application_interview_rejected(client, app_id):
    edited = client.patch(f"/applications/{app_id}", json={"state": "rejected"})
    assert edited.status_code == 200
    response = client.post(f"/applications/{app_id}/interviews", json={"date": "2032-10-20", "type": "HR"})

    assert response.status_code == 409

def test_create_application_interview_date(client, app_id):
    response = client.post(f"/applications/{app_id}/interviews", json={"date": "2026-10-01", "type": "HR"})

    assert response.status_code == 422