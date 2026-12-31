from sqlalchemy import Column, Integer, String, Float, ForeignKey
from database import Base


class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    department = Column(String(100), nullable=False)
    role = Column(String(100), nullable=False)

class HRPolicy(Base):
    __tablename__ = "hr_policies"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(150), nullable=False)
    category = Column(String(100), nullable=False)
    description = Column(String(1000), nullable=False)

class Leave(Base):
    __tablename__ = "leaves"

    id = Column(Integer, primary_key=True, index=True)
    employee_name = Column(String(100), nullable=False)
    leave_type = Column(String(50), nullable=False)
    start_date = Column(String(20), nullable=False)
    end_date = Column(String(20), nullable=False)
    reason = Column(String(300), nullable=False)
    status = Column(String(20), default="Pending")

class Attendance(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, index=True)
    employee_name = Column(String(100), nullable=False)
    date = Column(String(20), nullable=False)
    status = Column(String(20), nullable=False)

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(50), default="Employee")

    employee_id = Column(
        Integer,
        ForeignKey("employees.id"),
        nullable=True
    )
class Payroll(Base):
    __tablename__ = "payroll"

    id = Column(Integer, primary_key=True, index=True)
    employee_name = Column(String(100), nullable=False)
    month = Column(String(20), nullable=False)
    year = Column(Integer, nullable=False)

    basic_salary = Column(Float, default=0)
    hra = Column(Float, default=0)
    allowances = Column(Float, default=0)
    deductions = Column(Float, default=0)

    gross_salary = Column(Float, default=0)
    net_salary = Column(Float, default=0)

    status = Column(String(30), default="Pending")

# RECRUITMENT MANAGEMENT

class JobOpening(Base):
    __tablename__ = "job_openings"

    id = Column(Integer, primary_key=True, index=True)
    job_title = Column(String(150), nullable=False)
    department = Column(String(100), nullable=False)
    location = Column(String(150), nullable=False)
    employment_type = Column(String(50), nullable=False)
    description = Column(String(1000), nullable=False)
    openings = Column(Integer, default=1)
    status = Column(String(30), default="Open")


class JobApplication(Base):
    __tablename__ = "job_applications"

    id = Column(Integer, primary_key=True, index=True)
    candidate_name = Column(String(150), nullable=False)
    email = Column(String(150), nullable=False)
    phone = Column(String(20), nullable=False)

    job_id = Column(
        Integer,
        ForeignKey("job_openings.id"),
        nullable=False
    )

    status = Column(String(30), default="Applied")
    applied_date = Column(String(20), nullable=False)