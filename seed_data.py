
from database.db import (
    engine, Employee, LeaveBalance, Base
)
from sqlalchemy.orm import sessionmaker

Session = sessionmaker(bind=engine)
session = Session()


employees = [
    {
        "employee_id": "E001",
        "name": "Priya",
        "department": "IT",
        "email": "priya@company.com",
        "annual_leave": 12,
        "sick_leave": 6,
        "casual_leave": 5
    },
    {
        "employee_id": "E002",
        "name": "Rahul",
        "department": "HR",
        "email": "rahul@company.com",
        "annual_leave": 8,
        "sick_leave": 5,
        "casual_leave": 4
    },
    {
        "employee_id": "E003",
        "name": "Ananya",
        "department": "Finance",
        "email": "ananya@company.com",
        "annual_leave": 15,
        "sick_leave": 7,
        "casual_leave": 6
    },
    {
        "employee_id": "E004",
        "name": "Arjun",
        "department": "IT",
        "email": "arjun@company.com",
        "annual_leave": 5,
        "sick_leave": 4,
        "casual_leave": 3
    },
    {
        "employee_id": "E005",
        "name": "Sneha",
        "department": "Marketing",
        "email": "sneha@company.com",
        "annual_leave": 10,
        "sick_leave": 6,
        "casual_leave": 5
    }
]

try:
    for data in employees:

        existing = session.query(Employee).filter_by(
            employee_id=data["employee_id"]
        ).first()

        if existing:
            continue

        employee = Employee(
            employee_id=data["employee_id"],
            name=data["name"],
            department=data["department"],
            email=data["email"]
        )

        session.add(employee)
        session.flush()

        balance = LeaveBalance(
            employee_id=employee.id,
            annual_leave=data["annual_leave"],
            sick_leave=data["sick_leave"],
            casual_leave=data["casual_leave"]
        )

        session.add(balance)

    session.commit()
    print("Employee data inserted successfully!")

except Exception:
    session.rollback()
    raise

finally:
    session.close()
