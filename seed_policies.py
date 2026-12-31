
from sqlalchemy.orm import sessionmaker
from database.db import engine, HRPolicy

Session = sessionmaker(bind=engine)
session = Session()

policies = [
    {
        "policy_name": "Annual Leave",
        "description": "Employees can request annual leave based on their available leave balance. All requests require manager approval."
    },
    {
        "policy_name": "Sick Leave",
        "description": "Employees can request sick leave when they are unwell. Supporting medical documentation may be required according to company rules."
    },
    {
        "policy_name": "Casual Leave",
        "description": "Casual leave can be requested for personal reasons, subject to available balance and manager approval."
    },
    {
        "policy_name": "Leave Application",
        "description": "Employees should submit leave requests in advance whenever possible. Emergency leave can be reported to the manager as soon as possible."
    },
    {
        "policy_name": "Leave Approval",
        "description": "Leave requests remain pending until an authorized manager approves or rejects them."
    }
]

try:
    for policy in policies:
        existing = session.query(HRPolicy).filter_by(
            policy_name=policy["policy_name"]
        ).first()

        if not existing:
            session.add(HRPolicy(**policy))

    session.commit()
    print("HR policies inserted successfully!")

except Exception:
    session.rollback()
    raise

finally:
    session.close()
