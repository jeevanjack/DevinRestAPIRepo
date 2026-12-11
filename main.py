import itertools

from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, EmailStr, Field

app = FastAPI(
    title="Employee Management API",
    description="A REST API for managing employees with full CRUD support.",
    version="1.0.0",
)


class EmployeeBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    department: str = Field(min_length=1, max_length=100)
    role: str = Field(min_length=1, max_length=100)
    salary: float = Field(gt=0)


class EmployeeCreate(EmployeeBase):
    pass


class EmployeeUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    email: EmailStr | None = None
    department: str | None = Field(default=None, min_length=1, max_length=100)
    role: str | None = Field(default=None, min_length=1, max_length=100)
    salary: float | None = Field(default=None, gt=0)


class Employee(EmployeeBase):
    id: int


employees: dict[int, Employee] = {}
_id_seq = itertools.count(1)


def _next_id() -> int:
    return next(_id_seq)


def _find_by_email(email: str) -> Employee | None:
    return next((e for e in employees.values() if e.email == email), None)


def _get_or_404(employee_id: int) -> Employee:
    employee = employees.get(employee_id)
    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee {employee_id} not found",
        )
    return employee


@app.post(
    "/employees",
    response_model=Employee,
    status_code=status.HTTP_201_CREATED,
    summary="Add an employee",
)
def create_employee(payload: EmployeeCreate) -> Employee:
    if _find_by_email(payload.email) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An employee with this email already exists",
        )
    employee = Employee(id=_next_id(), **payload.model_dump())
    employees[employee.id] = employee
    return employee


@app.get("/employees", response_model=list[Employee], summary="List employees")
def list_employees(department: str | None = Query(default=None)) -> list[Employee]:
    if department is None:
        return list(employees.values())
    return [e for e in employees.values() if e.department == department]


@app.get("/employees/{employee_id}", response_model=Employee, summary="Retrieve an employee")
def get_employee(employee_id: int) -> Employee:
    return _get_or_404(employee_id)


@app.put("/employees/{employee_id}", response_model=Employee, summary="Update an employee")
def update_employee(employee_id: int, payload: EmployeeUpdate) -> Employee:
    employee = _get_or_404(employee_id)
    updates = payload.model_dump(exclude_unset=True)
    if "email" in updates:
        existing = _find_by_email(updates["email"])
        if existing is not None and existing.id != employee_id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An employee with this email already exists",
            )
    updated = employee.model_copy(update=updates)
    employees[employee_id] = updated
    return updated


@app.delete(
    "/employees/{employee_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an employee",
)
def delete_employee(employee_id: int) -> None:
    _get_or_404(employee_id)
    del employees[employee_id]
