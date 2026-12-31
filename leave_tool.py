
from sqlalchemy.orm import sessionmaker
from database.db import engine, Employee

Session = sessionmaker(bind=engine)


def check_leave_balance(employee_id, leave_type, days):

    session = Session()

    try:
        # Find employee
        employee = session.query(Employee).filter_by(
            employee_id=employee_id
        ).first()

        if employee is None:
            return {
                "success": False,
                "message": "Employee not found"
            }

        # Get employee leave balance
        balance = employee.leave_balance

        if balance is None:
            return {
                "success": False,
                "message": "Leave balance not found"
            }

        # Supported leave types
        leave_types = {
            "annual": balance.annual_leave,
            "sick": balance.sick_leave,
            "casual": balance.casual_leave
        }

        leave_type = leave_type.lower()

        if leave_type not in leave_types:
            return {
                "success": False,
                "message": "Invalid leave type"
            }

        available_days = leave_types[leave_type]

        # Validate requested days
        if days <= 0:
            return {
                "success": False,
                "message": "Days must be greater than zero"
            }

        if days <= available_days:
            return {
                "success": True,
                "message": "Sufficient leave available",
                "available_days": available_days,
                "requested_days": days,
                "remaining_days": available_days - days
            }

        return {
            "success": False,
            "message": "Insufficient leave balance",
            "available_days": available_days,
            "requested_days": days
        }

    finally:
        session.close()
