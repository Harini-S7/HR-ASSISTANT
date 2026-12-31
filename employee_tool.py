
from sqlalchemy.orm import sessionmaker

from database.db import engine, Employee, LeaveBalance

Session = sessionmaker(bind=engine)


def get_employee_details(employee_id):

    session = Session()

    try:
        
        employee = session.query(Employee).filter_by(
            employee_id=employee_id
        ).first()

        if employee is None:
            return {
                "success": False,
                "message": "Employee not found"
            }

        # Retrieve leave balance
        balance = employee.leave_balance

        # Return employee information
        return {
            "success": True,
            "employee_id": employee.employee_id,
            "name": employee.name,
            "department": employee.department,
            "email": employee.email,
            "annual_leave": balance.annual_leave if balance else 0,
            "sick_leave": balance.sick_leave if balance else 0,
            "casual_leave": balance.casual_leave if balance else 0
        }

    finally:
        session.close()
