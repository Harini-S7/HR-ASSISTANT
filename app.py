
import streamlit as st
import pandas as pd
import plotly.express as px

from agent.hr_agent import run_hr_agent
from agent.response_formatter import format_response
from database.db import SessionLocal, Employee, LeaveRequest
from tools.approval_tool import update_leave_status


st.set_page_config(
    page_title="AI HR Assistant",
    page_icon="🤖",
    layout="wide"
)


# --------------------------------
# DASHBOARD DATA
# --------------------------------

def get_dashboard_data():

    db = SessionLocal()

    try:
        return (
            db.query(Employee).count(),
            db.query(Employee.department).distinct().count(),
            db.query(LeaveRequest).count(),
            db.query(LeaveRequest).filter(
                LeaveRequest.status == "Pending"
            ).count()
        )

    finally:
        db.close()


# --------------------------------
# SIDEBAR
# --------------------------------

st.sidebar.title("🤖 AI HR Assistant")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Employee Management",
        "Leave Management",
        "Leave Approval",
        "HR Assistant",
        "HR Policies"
    ]
)


# --------------------------------
# DASHBOARD
# --------------------------------

if page == "Dashboard":

    st.title("📊 HR Dashboard")
    st.write("Welcome to your AI-powered HR management system.")

    (
        total_employees,
        total_departments,
        total_leave_requests,
        pending_requests
    ) = get_dashboard_data()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Employees", total_employees)
    col2.metric("Departments", total_departments)
    col3.metric("Leave Requests", total_leave_requests)
    col4.metric("Pending Requests", pending_requests)

    st.divider()

    # Employee distribution

    st.subheader("👥 Employee Distribution by Department")

    db = SessionLocal()

    try:
        employees = db.query(Employee).all()

        department_data = pd.DataFrame([
            {
                "Department": emp.department,
                "Employee Count": 1
            }
            for emp in employees
        ])

        if not department_data.empty:

            department_summary = (
                department_data
                .groupby("Department", as_index=False)
                ["Employee Count"]
                .sum()
            )

            fig = px.pie(
                department_summary,
                names="Department",
                values="Employee Count",
                title="Employees Across Departments",
                hole=0.4
            )

            st.plotly_chart(fig, width="stretch")

    finally:
        db.close()

    st.divider()

    # Leave requests by status

    st.subheader("📅 Leave Requests by Status")

    db = SessionLocal()

    try:
        requests = db.query(LeaveRequest).all()

        if requests:

            status_df = pd.DataFrame([
                {"Status": req.status}
                for req in requests
            ])

            status_summary = (
                status_df.groupby("Status")
                .size()
                .reset_index(name="Number of Requests")
            )

            fig = px.bar(
                status_summary,
                x="Status",
                y="Number of Requests",
                title="Leave Request Status Overview",
                text="Number of Requests"
            )

            st.plotly_chart(fig, width="stretch")

        else:
            st.info("No leave requests available.")

    finally:
        db.close()

    st.divider()

    # Leave balance comparison

    st.subheader("📊 Employee Leave Balance Comparison")

    db = SessionLocal()

    try:
        employees = db.query(Employee).all()

        balance_data = []

        for emp in employees:

            if emp.leave_balance:

                balance_data.extend([
                    {
                        "Employee": emp.name,
                        "Leave Type": "Annual Leave",
                        "Available Days": emp.leave_balance.annual_leave
                    },
                    {
                        "Employee": emp.name,
                        "Leave Type": "Sick Leave",
                        "Available Days": emp.leave_balance.sick_leave
                    },
                    {
                        "Employee": emp.name,
                        "Leave Type": "Casual Leave",
                        "Available Days": emp.leave_balance.casual_leave
                    }
                ])

        if balance_data:

            balance_df = pd.DataFrame(balance_data)

            fig = px.bar(
                balance_df,
                x="Employee",
                y="Available Days",
                color="Leave Type",
                barmode="group",
                title="Available Leave Balance by Employee",
                text="Available Days"
            )

            st.plotly_chart(fig, width="stretch")

        else:
            st.info("No leave balance data available.")

    finally:
        db.close()


# --------------------------------
# EMPLOYEE MANAGEMENT
# --------------------------------

elif page == "Employee Management":

    st.title("👥 Employee Management")

    db = SessionLocal()

    try:
        employees = db.query(Employee).all()

        employee_data = []

        for emp in employees:

            employee_data.append({
                "Employee ID": emp.employee_id,
                "Name": emp.name,
                "Department": emp.department,
                "Email": emp.email
            })

        st.dataframe(employee_data, width="stretch")

    finally:
        db.close()


# --------------------------------
# LEAVE MANAGEMENT
# --------------------------------

elif page == "Leave Management":

    st.title("📅 Leave Management")

    db = SessionLocal()

    try:
        requests = db.query(LeaveRequest).all()

        leave_data = []

        for req in requests:

            leave_data.append({
                "Request ID": req.id,
                "Employee ID": req.employee.employee_id,
                "Employee Name": req.employee.name,
                "Start Date": req.start_date,
                "End Date": req.end_date,
                "Reason": req.reason,
                "Status": req.status
            })

        if leave_data:
            st.dataframe(leave_data, width="stretch")
        else:
            st.info("No leave requests found.")

    finally:
        db.close()


# --------------------------------
# LEAVE APPROVAL
# --------------------------------

elif page == "Leave Approval":

    st.title("✅ Leave Approval Center")

    st.write(
        "Review employee leave applications and approve or reject them."
    )

    db = SessionLocal()

    try:
        pending_requests = db.query(LeaveRequest).filter(
            LeaveRequest.status == "Pending"
        ).all()

        if pending_requests:

            st.subheader("Pending Leave Applications")

            for req in pending_requests:

                with st.container(border=True):

                    st.write(f"**Request ID:** {req.id}")
                    st.write(
                        f"**Employee:** {req.employee.name} "
                        f"({req.employee.employee_id})"
                    )
                    st.write(
                        f"**Department:** {req.employee.department}"
                    )
                    st.write(f"**Start Date:** {req.start_date}")
                    st.write(f"**End Date:** {req.end_date}")
                    st.write(f"**Reason:** {req.reason}")

                    col1, col2 = st.columns(2)

                    if col1.button(
                        "✅ Approve",
                        key=f"approve_{req.id}"
                    ):

                        result = update_leave_status(
                            req.id,
                            "Approved"
                        )

                        if result["success"]:
                            st.success(result["message"])
                        else:
                            st.error(result["message"])

                        st.rerun()

                    if col2.button(
                        "❌ Reject",
                        key=f"reject_{req.id}"
                    ):

                        result = update_leave_status(
                            req.id,
                            "Rejected"
                        )

                        if result["success"]:
                            st.success(result["message"])
                        else:
                            st.error(result["message"])

                        st.rerun()

        else:
            st.success("There are no pending leave applications.")

    finally:
        db.close()


# --------------------------------
# HR ASSISTANT
# --------------------------------

elif page == "HR Assistant":

    st.title("🤖 AI HR Assistant")

    st.write(
        "Ask questions about employee details, leave balances, "
        "HR policies and leave applications."
    )

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_input = st.chat_input("Ask your HR question...")

    if user_input:

        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })

        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):

            with st.spinner("HR Assistant is thinking..."):

                result = run_hr_agent(user_input)
                response = format_response(result)

                st.markdown(response)

        st.session_state.messages.append({
            "role": "assistant",
            "content": response
        })


# --------------------------------
# HR POLICIES
# --------------------------------

elif page == "HR Policies":

    st.title("📋 HR Policies")

    from tools.policy_tool import search_hr_policy

    keyword = st.text_input(
        "Search HR Policy",
        placeholder="Example: Annual Leave"
    )

    if st.button("Search Policy"):

        if keyword:

            result = search_hr_policy(keyword)

            if result.get("results"):

                for policy in result["results"]:

                    with st.expander(policy["policy_name"]):
                        st.write(policy["description"])

            else:
                st.warning("No matching policies found.")

        else:
            st.warning("Please enter a policy keyword.")
