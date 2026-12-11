import itertools

import pytest
from fastapi.testclient import TestClient

import main
from main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_store():
    main.employees.clear()
    main._id_seq = itertools.count(1)
    yield
    main.employees.clear()


def make_employee(**overrides):
    data = {
        "name": "Alice Smith",
        "email": "alice@example.com",
        "department": "Engineering",
        "role": "Software Engineer",
        "salary": 95000.0,
    }
    data.update(overrides)
    return data


class TestCreateEmployee:
    def test_create_employee_returns_201_and_assigns_id(self):
        response = client.post("/employees", json=make_employee())
        assert response.status_code == 201
        body = response.json()
        assert body["id"] == 1
        assert body["name"] == "Alice Smith"
        assert body["email"] == "alice@example.com"

    def test_create_employee_rejects_invalid_email(self):
        response = client.post("/employees", json=make_employee(email="not-an-email"))
        assert response.status_code == 422

    def test_create_employee_rejects_non_positive_salary(self):
        response = client.post("/employees", json=make_employee(salary=0))
        assert response.status_code == 422

    def test_create_employee_rejects_missing_fields(self):
        response = client.post("/employees", json={"name": "Bob"})
        assert response.status_code == 422

    def test_create_employee_rejects_duplicate_email(self):
        client.post("/employees", json=make_employee())
        response = client.post("/employees", json=make_employee(name="Alice Clone"))
        assert response.status_code == 409


class TestGetEmployee:
    def test_get_employee_returns_details(self):
        created = client.post("/employees", json=make_employee()).json()
        response = client.get(f"/employees/{created['id']}")
        assert response.status_code == 200
        assert response.json() == created

    def test_get_employee_returns_404_for_unknown_id(self):
        response = client.get("/employees/999")
        assert response.status_code == 404


class TestListEmployees:
    def test_list_employees_empty(self):
        response = client.get("/employees")
        assert response.status_code == 200
        assert response.json() == []

    def test_list_employees_returns_all(self):
        client.post("/employees", json=make_employee())
        client.post("/employees", json=make_employee(name="Bob", email="bob@example.com"))
        response = client.get("/employees")
        assert response.status_code == 200
        assert len(response.json()) == 2

    def test_list_employees_filters_by_department(self):
        client.post("/employees", json=make_employee())
        client.post(
            "/employees",
            json=make_employee(name="Bob", email="bob@example.com", department="HR"),
        )
        response = client.get("/employees", params={"department": "HR"})
        assert response.status_code == 200
        body = response.json()
        assert len(body) == 1
        assert body[0]["department"] == "HR"


class TestUpdateEmployee:
    def test_update_employee_modifies_fields(self):
        created = client.post("/employees", json=make_employee()).json()
        response = client.put(
            f"/employees/{created['id']}", json={"role": "Senior Engineer", "salary": 120000.0}
        )
        assert response.status_code == 200
        body = response.json()
        assert body["role"] == "Senior Engineer"
        assert body["salary"] == 120000.0
        assert body["name"] == "Alice Smith"

    def test_update_employee_returns_404_for_unknown_id(self):
        response = client.put("/employees/999", json={"role": "Manager"})
        assert response.status_code == 404

    def test_update_employee_validates_input(self):
        created = client.post("/employees", json=make_employee()).json()
        response = client.put(f"/employees/{created['id']}", json={"salary": -5})
        assert response.status_code == 422

    def test_update_employee_rejects_email_taken_by_another(self):
        client.post("/employees", json=make_employee())
        bob = client.post(
            "/employees", json=make_employee(name="Bob", email="bob@example.com")
        ).json()
        response = client.put(f"/employees/{bob['id']}", json={"email": "alice@example.com"})
        assert response.status_code == 409


class TestDeleteEmployee:
    def test_delete_employee_returns_204_and_removes_record(self):
        created = client.post("/employees", json=make_employee()).json()
        response = client.delete(f"/employees/{created['id']}")
        assert response.status_code == 204
        assert client.get(f"/employees/{created['id']}").status_code == 404

    def test_delete_employee_returns_404_for_unknown_id(self):
        response = client.delete("/employees/999")
        assert response.status_code == 404


class TestApiDocs:
    def test_openapi_schema_is_generated(self):
        response = client.get("/openapi.json")
        assert response.status_code == 200
        paths = response.json()["paths"]
        for path in ("/employees", "/employees/{employee_id}"):
            assert path in paths

    def test_swagger_ui_is_served(self):
        response = client.get("/docs")
        assert response.status_code == 200
