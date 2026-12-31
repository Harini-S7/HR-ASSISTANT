
from datetime import date
from sqlalchemy.orm import sessionmaker

from database.db import (
    engine,
    Employee,
    LeaveRequest
)

from tools.leave_tool import check_leave_balance

Session = sessionmaker(bind=engine)


def submit_leave_request(
    employee_id,
    leave_type,
    start_date,
    end_date,
    reason
):

    # Convert date strings into Python dates
    try:
        start_date = date.fromisoformat(start_date)
        end_date = date.fromisoformat(end_date)
    except ValueError:
        return {
            "success": False,
            "message": "Invalid date format. Use YYYY-MM-DD."
        }

    # Validate date range
    if end_date < start_date:
        return {
            "success": False,
            "message": "End date cannot be before start date."
        }

    if start_date < date.today():
        return {
            "success": False,
            "message": "Past dates cannot be requested."
        }

    # Calculate requested days (calendar days)
    requested_days = (end_date - start_date).days + 1

    # Check leave balance
    balance_result = check_leave_balance(
        employee_id,
        leave_type,
        requested_days
    )

    if not balance_result["success"]:
        return balance_result

    session = Session()

    try:
        employee = session.query(Employee).filter_by(
            employee_id=employee_id
        ).first()

        if employee is None:
            return {
                "success": False,
                "message": "Employee not found."
            }

        # Create leave request
        request = LeaveRequest(
            employee_id=employee.id,
            start_date=start_date,
            end_date=end_date,
            reason=reason,
            status="Pending"
        )

        session.add(request)
        session.commit()

        return {
            "success": True,
            "message": "Leave request submitted successfully.",
            "employee_id": employee_id,
            "leave_type": leave_type,
            "requested_days": requested_days,
            "status": "Pending"
        }

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()
