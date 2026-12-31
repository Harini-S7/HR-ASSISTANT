
from database.db import SessionLocal, LeaveRequest


def update_leave_status(request_id, new_status):

    db = SessionLocal()

    try:
        # Find the leave request
        leave_request = db.query(LeaveRequest).filter(
            LeaveRequest.id == request_id
        ).first()

        # Check whether request exists
        if not leave_request:
            return {
                "success": False,
                "message": "Leave request not found."
            }

        # Validate status
        if new_status not in ["Approved", "Rejected"]:
            return {
                "success": False,
                "message": "Invalid status."
            }

        # Prevent changing an already processed request
        if leave_request.status != "Pending":
            return {
                "success": False,
                "message": (
                    f"This request has already been "
                    f"{leave_request.status.lower()}."
                )
            }

        # Update status
        leave_request.status = new_status

        db.commit()

        return {
            "success": True,
            "request_id": request_id,
            "status": new_status,
            "message": (
                f"Leave request {new_status.lower()} successfully."
            )
        }

    except Exception as e:
        db.rollback()

        return {
            "success": False,
            "message": str(e)
        }

    finally:
        db.close()
