import itertools
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import main
from main import Employee, employees

UI_PATH = str(Path(__file__).resolve().parent.parent / "ui.py")


def seed_employee(**overrides):
    data = {
        "id": 1,
        "name": "Alice Smith",
        "email": "alice@example.com",
        "department": "Engineering",
        "role": "Software Engineer",
        "salary": 95000.0,
    }
    data.update(overrides)
    employees[data["id"]] = Employee(**data)
    return employees[data["id"]]


@pytest.fixture(autouse=True)
def reset_store():
    employees.clear()
    main._id_seq = itertools.count(1)
    yield
    employees.clear()


def test_ui_shows_empty_state():
    at = AppTest.from_file(UI_PATH)
    at.run()
    assert not at.exception
    assert at.title[0].value == "Employee Management"
    assert at.info[0].value == "No employees yet — add one from the sidebar."


def test_ui_lists_seeded_employees():
    seed_employee()
    at = AppTest.from_file(UI_PATH)
    at.run()
    assert not at.exception
    assert len(at.dataframe) == 1
    assert at.selectbox[0].label == "Filter by department"


def test_ui_add_employee_via_sidebar_form():
    at = AppTest.from_file(UI_PATH)
    at.run()

    at.sidebar.text_input[0].set_value("Bob Jones")
    at.sidebar.text_input[1].set_value("bob@example.com")
    at.sidebar.text_input[2].set_value("HR")
    at.sidebar.text_input[3].set_value("Manager")
    at.sidebar.number_input[0].set_value(80000.0)
    submit = next(b for b in at.sidebar.button if b.label == "Add")
    submit.click().run()

    assert not at.exception
    assert any("Added Bob Jones" in s.value for s in at.success)
    assert len(employees) == 1
    assert employees[1].email == "bob@example.com"


def test_ui_update_employee_via_edit_form():
    seed_employee()
    at = AppTest.from_file(UI_PATH)
    at.run()

    at.text_input[0].set_value("Alice Cooper")
    at.number_input[0].set_value(110000.0)
    next(b for b in at.button if b.label == "Update").click().run()

    assert not at.exception
    assert employees[1].name == "Alice Cooper"
    assert employees[1].salary == 110000.0
    assert any("Updated Alice Cooper" in s.value for s in at.success)


def test_ui_delete_employee_with_confirmation():
    seed_employee()
    at = AppTest.from_file(UI_PATH)
    at.run()

    next(b for b in at.button if b.label == "Delete employee").click().run()
    assert not at.exception
    assert employees  # not yet deleted — confirmation required

    next(b for b in at.button if b.label == "Delete permanently").click().run()

    assert not at.exception
    assert employees == {}
    assert any("Deleted Alice Smith" in s.value for s in at.success)
