
from sqlalchemy import create_engine, Column, Integer, String, ForeignKey
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
import os


# Database location
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATABASE_PATH = os.path.join(
    BASE_DIR,
    "data",
    "hr_agent.db"
)

DATABASE_URL = f"sqlite:///{DATABASE_PATH}"


# Create database engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)


# Create session
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# Base class
Base = declarative_base()


# Employee table
class Employee(Base):

    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(String, unique=True, index=True)

    name = Column(String)

    department = Column(String)

    email = Column(String)

    leave_balance = relationship(
        "LeaveBalance",
        back_populates="employee",
        uselist=False
    )


# Leave balance table
class LeaveBalance(Base):

    __tablename__ = "leave_balances"

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(
        Integer,
        ForeignKey("employees.id")
    )

    annual_leave = Column(Integer)

    sick_leave = Column(Integer)

    casual_leave = Column(Integer)

    employee = relationship(
        "Employee",
        back_populates="leave_balance"
    )


# Leave request table
class LeaveRequest(Base):

    __tablename__ = "leave_requests"

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(
        Integer,
        ForeignKey("employees.id")
    )

    start_date = Column(String)

    end_date = Column(String)

    reason = Column(String)

    status = Column(String, default="Pending")

    employee = relationship("Employee")


# HR policy table
class HRPolicy(Base):

    __tablename__ = "hr_policies"

    id = Column(Integer, primary_key=True, index=True)

    policy_name = Column(String)

    description = Column(String)


# Create tables
Base.metadata.create_all(bind=engine)
