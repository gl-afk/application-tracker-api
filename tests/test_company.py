def test_create_company(client):
    response = client.post("/companies", json={"name": "test_company_1"})
    assert response.status_code == 201

def test_create_company_duplicate(client):
    p = {"name": "test_company_1"}
    first = client.post("/companies", json=p)
    assert first.status_code == 201
    second = client.post("/companies", json=p)
    assert second.status_code == 409

def test_get_companies(client):
    first = client.post("/companies", json={"name": "test_company_1"})
    assert first.status_code == 201
    second = client.post("/companies", json={"name": "test_company_2"})
    assert second.status_code == 201

    response = client.get("/companies")
    assert response.status_code == 200

    companies = response.json()["companies"]
    names = {company["name"] for company in companies}
    assert len(companies) == 2
    assert names == {"test_company_1", "test_company_2"}

def test_get_company(client):
    company = client.post("/companies", json={"name": "test_company_1"}).json()["id"]
    response = client.get(f"/companies/{company}")
    assert response.status_code == 200

    response_not_found = client.get(f"/companies/{999}")
    assert response_not_found.status_code == 404