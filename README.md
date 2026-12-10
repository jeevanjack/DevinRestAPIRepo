# DevinRestAPIRepo

Employee Management REST API built with FastAPI.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run the API

```bash
uvicorn main:app --reload
```

Interactive API docs (Swagger UI) are available at http://127.0.0.1:8000/docs once the server is running.

## Endpoints

| Method | Path                  | Description                        |
| ------ | --------------------- | ---------------------------------- |
| POST   | `/employees`          | Add an employee (201)              |
| GET    | `/employees`          | List employees (`?department=` filter) |
| GET    | `/employees/{id}`     | Retrieve an employee               |
| PUT    | `/employees/{id}`     | Update an employee (partial)       |
| DELETE | `/employees/{id}`     | Delete an employee (204)           |

Employee fields: `name`, `email`, `department`, `role`, `salary` — validated with Pydantic.

## Tests

```bash
pytest tests/ -v
```
