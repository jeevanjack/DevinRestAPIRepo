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

## Run the UI

```bash
streamlit run ui.py
```

The Streamlit app (http://localhost:8501) lets you add, browse, filter, update, and delete employees. By default it talks to the FastAPI app in-process — no separate API server needed. To use a running API instead:

```bash
EMPLOYEE_API_URL=http://127.0.0.1:8000 streamlit run ui.py
```

## Tests

```bash
pytest tests/ -v
```
