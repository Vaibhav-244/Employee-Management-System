import json
from typing import Dict, List, Optional

import streamlit as st
from streamlit_javascript import st_javascript


LOCAL_STORAGE_KEY = "streamlit_employee_records"

st.set_page_config(page_title="Employee Manager", page_icon="🗂️", layout="centered")


def load_from_local_storage() -> List[Dict[str, str]]:
    """Fetch persisted data from the browser localStorage via JS bridge."""
    raw_data = st_javascript(
        f"""
        () => {{
            const data = window.localStorage.getItem("{LOCAL_STORAGE_KEY}");
            if (!data) {{
                window.localStorage.setItem("{LOCAL_STORAGE_KEY}", JSON.stringify([]));
                return JSON.stringify([]);
            }}
            return data;
        }}
        """
    )

    if not raw_data:
        return []
    try:
        return json.loads(raw_data)
    except json.JSONDecodeError:
        return []


def sync_to_local_storage(payload: List[Dict[str, str]]) -> None:
    """Push updated dataset to localStorage."""
    serialized = json.dumps(payload)
    st_javascript(
        f"""
        () => {{
            const data = {serialized};
            window.localStorage.setItem("{LOCAL_STORAGE_KEY}", JSON.stringify(data));
            return null;
        }}
        """
    )


def init_state() -> None:
    """Initialize Streamlit session state."""
    if "employees" not in st.session_state:
        st.session_state["employees"] = load_from_local_storage()
    if "editing_index" not in st.session_state:
        st.session_state["editing_index"] = None
    if "form_seed" not in st.session_state:
        st.session_state["form_seed"] = 0


def reset_form_state() -> None:
    """Clear editing state and rerun form."""
    st.session_state["editing_index"] = None
    st.session_state["form_seed"] += 1


def set_for_editing(index: int) -> None:
    """Populate form for editing a row."""
    st.session_state["editing_index"] = index
    st.session_state["form_seed"] += 1


def delete_employee(index: int) -> None:
    """Delete employee by index."""
    employees = st.session_state["employees"]
    if 0 <= index < len(employees):
        employees.pop(index)
        st.session_state["employees"] = employees
        sync_to_local_storage(employees)
    if st.session_state.get("editing_index") == index:
        reset_form_state()


def save_employee(form_data: Dict[str, str]) -> None:
    """Create or update employee record, then persist to storage."""
    employees = st.session_state["employees"]
    edit_index: Optional[int] = st.session_state.get("editing_index")

    if edit_index is None:
        employees.append(form_data)
    else:
        employees[edit_index] = form_data

    st.session_state["employees"] = employees
    sync_to_local_storage(employees)
    reset_form_state()


def render_header() -> None:
    st.markdown(
        """
        <style>
        body {
            font-family: 'Inter', sans-serif;
            background: linear-gradient(120deg, #0f0c29, #302b63, #24243e);
            color: #f5f5f5;
        }
        .main {
            background: transparent;
        }
        .glass-card {
            background: rgba(255, 255, 255, 0.08);
            border-radius: 16px;
            padding: 24px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.35);
            backdrop-filter: blur(8px);
            animation: float 6s ease-in-out infinite;
        }
        @keyframes float {
            0%, 100% { transform: translateY(0px); }
            50% { transform: translateY(-6px); }
        }
        .employee-row {
            background: rgba(255, 255, 255, 0.05);
            padding: 1rem;
            border-radius: 12px;
            margin-bottom: 0.8rem;
            transition: transform 0.2s ease, background 0.2s ease;
        }
        .employee-row:hover {
            transform: translateY(-2px);
            background: rgba(255, 255, 255, 0.1);
        }
        .row-label {
            font-size: 0.9rem;
            color: #c5c6c7;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.title("🧑‍💼 Employee Management Hub")
    st.caption("Streamlined CRUD workflows with persistent browser storage.")


def employee_form() -> None:
    editing_index = st.session_state.get("editing_index")
    employees = st.session_state.get("employees", [])

    default = {"employee_id": "", "name": "", "salary": "", "designation": ""}
    if editing_index is not None and 0 <= editing_index < len(employees):
        default = employees[editing_index]

    with st.container():
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        title = "Update Employee" if editing_index is not None else "Add Employee"
        with st.form(key=f"employee-form-{st.session_state['form_seed']}"):
            st.subheader(title)
            col1, col2 = st.columns(2)
            employee_id = col1.text_input("Employee ID", value=default["employee_id"], max_chars=32)
            name = col2.text_input("Employee Name", value=default["name"], max_chars=64)
            salary = col1.text_input("Salary", value=default["salary"], max_chars=16)
            designation = col2.text_input("Designation", value=default["designation"], max_chars=32)

            submitted = st.form_submit_button("Save", use_container_width=True)
            cancel = False
            if editing_index is not None:
                cancel = st.form_submit_button("Cancel Edit", use_container_width=True)

        st.markdown("</div>", unsafe_allow_html=True)

    if submitted:
        form_data = {
            "employee_id": employee_id.strip(),
            "name": name.strip(),
            "salary": salary.strip(),
            "designation": designation.strip(),
        }

        if any(not value for value in form_data.values()):
            st.error("Every field is required.")
        else:
            save_employee(form_data)
            st.success("Employee data saved.")

    if cancel:
        reset_form_state()


def employee_table() -> None:
    employees = st.session_state.get("employees", [])
    st.markdown("### Employee Records")

    if not employees:
        st.info("No employee records yet. Add your first employee using the form above.")
        return

    for index, record in enumerate(employees):
        cols = st.columns((1.5, 2.5, 1.5, 2, 1, 1))
        with cols[0]:
            st.markdown(f"**ID**<br>{record['employee_id']}", unsafe_allow_html=True)
        with cols[1]:
            st.markdown(f"**Name**<br>{record['name']}", unsafe_allow_html=True)
        with cols[2]:
            st.markdown(f"**Salary**<br>{record['salary']}", unsafe_allow_html=True)
        with cols[3]:
            st.markdown(f"**Designation**<br>{record['designation']}", unsafe_allow_html=True)
        with cols[4]:
            if st.button("✏️ Edit", key=f"edit_{index}"):
                set_for_editing(index)
        with cols[5]:
            if st.button("🗑️ Delete", key=f"delete_{index}"):
                delete_employee(index)
                st.success("Employee removed.")
                st.experimental_rerun()


def main() -> None:
    init_state()
    render_header()
    employee_form()
    st.divider()
    employee_table()


if __name__ == "__main__":
    main()

