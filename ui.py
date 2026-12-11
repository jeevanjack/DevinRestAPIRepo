import os

import httpx2
import streamlit as st

API_URL = os.getenv("EMPLOYEE_API_URL")

if API_URL:
    client = httpx2.Client(base_url=API_URL, timeout=10.0)
else:
    from fastapi.testclient import TestClient
    from main import app

    client = TestClient(app)


def api(method: str, path: str, **kwargs):
    return client.request(method, path, **kwargs)


def error_detail(resp) -> str:
    try:
        detail = resp.json().get("detail", resp.text)
    except ValueError:
        return resp.text
    if isinstance(detail, list):
        return "; ".join(
            f"{'.'.join(str(p) for p in e.get('loc', []))}: {e.get('msg')}" for e in detail
        )
    return str(detail)


st.set_page_config(page_title="Employee Management", layout="wide")
st.title("Employee Management")

if "notice" in st.session_state:
    st.success(st.session_state.pop("notice"))

@st.dialog("Delete employee")
def confirm_delete(emp: dict) -> None:
    st.write(f"Delete {emp['name']} ({emp['email']})? This cannot be undone.")
    if st.button("Delete permanently", type="primary"):
        resp = api("delete", f"/employees/{emp['id']}")
        if resp.status_code == 204:
            st.session_state["notice"] = f"Deleted {emp['name']}"
            st.rerun(scope="app")
        else:
            st.error(error_detail(resp))


with st.sidebar:
    st.header("Add employee")
    with st.form("add_employee", clear_on_submit=True):
        name = st.text_input("Name")
        email = st.text_input("Email")
        department = st.text_input("Department")
        role = st.text_input("Role")
        salary = st.number_input("Salary", min_value=0.0, step=1000.0)
        if st.form_submit_button("Add"):
            resp = api(
                "post",
                "/employees",
                json={
                    "name": name,
                    "email": email,
                    "department": department,
                    "role": role,
                    "salary": salary,
                },
            )
            if resp.status_code == 201:
                st.success(f"Added {resp.json()['name']} (id {resp.json()['id']})")
            else:
                st.error(error_detail(resp))

resp = api("get", "/employees")
if resp.status_code != 200:
    st.error(f"Could not load employees: {error_detail(resp)}")
    st.stop()

all_employees = resp.json()

if not all_employees:
    st.info("No employees yet — add one from the sidebar.")
    st.stop()

departments = sorted({e["department"] for e in all_employees})
dept_filter = st.selectbox("Filter by department", ["All"] + departments)
visible = (
    all_employees
    if dept_filter == "All"
    else [e for e in all_employees if e["department"] == dept_filter]
)

st.caption(f"{len(visible)} of {len(all_employees)} employees")
st.dataframe(visible, width="stretch", hide_index=True)

st.divider()
st.subheader("Manage employee")

by_id = {e["id"]: e for e in all_employees}
selected_id = st.selectbox(
    "Employee",
    options=list(by_id),
    format_func=lambda i: f"{by_id[i]['name']} ({by_id[i]['email']})",
)
emp = by_id.get(selected_id)
if emp is None:
    st.info("The selected employee no longer exists.")
    st.stop()

with st.form(f"edit_{emp['id']}"):
    name = st.text_input("Name", value=emp["name"], key=f"name_{emp['id']}")
    email = st.text_input("Email", value=emp["email"], key=f"email_{emp['id']}")
    department = st.text_input(
        "Department", value=emp["department"], key=f"dept_{emp['id']}"
    )
    role = st.text_input("Role", value=emp["role"], key=f"role_{emp['id']}")
    salary = st.number_input(
        "Salary", value=float(emp["salary"]), min_value=0.0, step=1000.0, key=f"sal_{emp['id']}"
    )
    if st.form_submit_button("Update"):
        resp = api(
            "put",
            f"/employees/{emp['id']}",
            json={
                "name": name,
                "email": email,
                "department": department,
                "role": role,
                "salary": salary,
            },
        )
        if resp.status_code == 200:
            st.session_state["notice"] = f"Updated {resp.json()['name']}"
            st.rerun()
        else:
            st.error(error_detail(resp))

if st.button("Delete employee"):
    confirm_delete(emp)
