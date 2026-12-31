import os
import requests

from collections import Counter

from datetime import date, datetime, timedelta, timezone

from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from pwdlib import PasswordHash
from jose import jwt, JWTError

from database import engine, Base, SessionLocal, get_db
import models

password_hash = PasswordHash.recommended()

SECRET_KEY = os.getenv("EVA_SECRET_KEY")

if not SECRET_KEY:
    raise RuntimeError("EVA_SECRET_KEY environment variable is missing")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/token")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    credentials_exception = HTTPException(
        status_code=401,
        detail="Invalid or expired token"
    )

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        username = payload.get("sub")

        if username is None:
            raise credentials_exception

    except JWTError:
        raise credentials_exception

    user = db.query(models.User).filter(
        models.User.username == username
    ).first()

    if user is None:
        raise credentials_exception

    return user

def get_admin_user(
    current_user: models.User = Depends(get_current_user)
):
    if current_user.role != "Admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )

    return current_user
# ==========================================
# DATABASE INITIALIZATION
# ==========================================

Base.metadata.create_all(bind=engine)


# ==========================================
# FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="EVA HR Portal",
    description="AI-Powered Employee Management System",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



# ==========================================
# PYDANTIC INPUT SCHEMAS
# ==========================================

class EmployeeCreate(BaseModel):
    name: str
    department: str
    role: str


class LeaveCreate(BaseModel):
    employee_name: str
    leave_type: str
    start_date: str
    end_date: str
    reason: str


class HRPolicyCreate(BaseModel):
    title: str
    category: str
    description: str

class UserCreate(BaseModel):
    username: str
    email: str
    password: str = Field(min_length=8)

class EmployeeAccountCreate(BaseModel):
    employee_id: int
    username: str
    email: str

class EmployeeInvitationAccept(BaseModel):
    token: str
    password: str = Field(min_length=8)

class UserLogin(BaseModel):
    username: str
    password: str

# ==========================================
# USER REGISTRATION API
# ==========================================

@app.post("/api/register")
def register_user(user: UserCreate, db: Session = Depends(get_db)):

    existing_user = db.query(models.User).filter(
        models.User.username == user.username
    ).first()

    if existing_user:
        raise HTTPException(status_code=400, detail="Username already exists")

    existing_email = db.query(models.User).filter(
        models.User.email == user.email
    ).first()

    if existing_email:
        raise HTTPException(status_code=400, detail="Email already exists")

    hashed_password = password_hash.hash(user.password)

    new_user = models.User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_password,
        role="Employee"
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "message": "User registered successfully",
        "username": new_user.username,
        "role": new_user.role
    }

# HR EMPLOYEE INVITATION
@app.post("/api/employee-invitations")
def create_employee_invitation(
    invitation: EmployeeAccountCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_admin_user)
):
    employee = db.query(models.Employee).filter(
        models.Employee.id == invitation.employee_id
    ).first()

    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    existing_user = db.query(models.User).filter(
        (models.User.username == invitation.username) |
        (models.User.email == invitation.email)
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Username or email already exists"
        )

    expire = datetime.now(timezone.utc) + timedelta(hours=24)

    token_data = {
        "username": invitation.username,
        "email": invitation.email,
        "employee_id": invitation.employee_id,
        "purpose": "employee_invite",
        "exp": expire
    }

    invitation_token = jwt.encode(
        token_data,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return {
        "message": "Employee invitation created",
        "invitation_token": invitation_token,
        "expires_in": "24 hours"
    }

# EMPLOYEE INVITATION ACTIVATION
@app.post("/api/employee-invitations/accept")
def accept_employee_invitation(
    invitation: EmployeeInvitationAccept,
    db: Session = Depends(get_db)
):
    try:
        payload = jwt.decode(
            invitation.token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        if payload.get("purpose") != "employee_invite":
            raise HTTPException(
                status_code=400,
                detail="Invalid invitation token"
            )

        username = payload.get("username")
        email = payload.get("email")
        employee_id = payload.get("employee_id")

        if not username or not email or not employee_id:
            raise HTTPException(
                status_code=400,
                detail="Invalid invitation details"
            )

    except JWTError:
        raise HTTPException(
            status_code=400,
            detail="Invitation is invalid or expired"
        )

    existing_user = db.query(models.User).filter(
        (models.User.username == username) |
        (models.User.email == email)
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Account already exists"
        )

    employee = db.query(models.Employee).filter(
        models.Employee.id == employee_id
    ).first()

    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    new_user = models.User(
        username=username,
        email=email,
        hashed_password=password_hash.hash(invitation.password),
        role="Employee",
        employee_id=employee_id
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "message": "Employee account activated successfully",
        "username": new_user.username,
        "role": new_user.role
    }

# ==========================================
# USER LOGIN API
# ==========================================


# ==========================================
# USER LOGIN API
# ==========================================

@app.post("/api/login")
def login_user(user: UserLogin, db: Session = Depends(get_db)):

    existing_user = db.query(models.User).filter(
        models.User.username == user.username
    ).first()

    if not existing_user:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    if not password_hash.verify(
        user.password,
        existing_user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    token_data = {
        "sub": existing_user.username,
        "role": existing_user.role,
        "exp": expire
    }

    access_token = jwt.encode(
        token_data,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return {
        "message": "Login successful",
        "access_token": access_token,
        "token_type": "bearer",
        "username": existing_user.username,
        "role": existing_user.role
    }
@app.post("/api/token")
def login_for_swagger(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    existing_user = db.query(models.User).filter(
        models.User.username == form_data.username
    ).first()

    if not existing_user:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    if not password_hash.verify(
        form_data.password,
        existing_user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    token_data = {
        "sub": existing_user.username,
        "role": existing_user.role,
        "exp": expire
    }

    access_token = jwt.encode(
        token_data,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

# ==========================================
# VERIFY LOGIN TOKEN
# ==========================================

@app.get("/api/verify")
def verify_token(
    current_user: models.User = Depends(get_current_user)
):
    return {
        "valid": True,
        "username": current_user.username,
        "role": current_user.role
    }

class ChatRequest(BaseModel):
    message: str
    history: list[dict] = []


class AttendanceCreate(BaseModel):
    employee_name: str
    date: str
    status: str
class PayrollCreate(BaseModel):
    employee_name: str
    month: str
    year: int
    basic_salary: float
    hra: float = 0
    allowances: float = 0
    deductions: float = 0
# RECRUITMENT SCHEMAS

class JobOpeningCreate(BaseModel):
    job_title: str
    department: str
    location: str
    employment_type: str
    description: str
    openings: int = 1


class JobApplicationCreate(BaseModel):
    candidate_name: str
    email: str
    phone: str
    job_id: int
# ==========================================
# DEMO EMPLOYEE DATA
# ==========================================

def seed_employees():
    db = SessionLocal()

    try:
        if db.query(models.Employee).count() == 0:
            employees = [
                models.Employee(
                    name="Aarav Sharma",
                    department="Engineering",
                    role="Software Engineer"
                ),
                models.Employee(
                    name="Priya Patil",
                    department="Human Resources",
                    role="HR Executive"
                ),
                models.Employee(
                    name="Rahul Verma",
                    department="Finance",
                    role="Accountant"
                )
            ]

            db.add_all(employees)
            db.commit()

    finally:
        db.close()


seed_employees()


# ==========================================
# HOME API
# ==========================================

@app.get("/")
def home():
    return {
        "message": "Welcome to EVA HR Portal API",
        "status": "Running"
    }


# ==========================================
# EMPLOYEE MANAGEMENT APIs
# ==========================================

@app.get("/api/employees")
def get_employees(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_admin_user)
):
    return db.query(models.Employee).all()


@app.post("/api/employees")
def create_employee(
    employee: EmployeeCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_admin_user)
):
    new_employee = models.Employee(
        name=employee.name,
        department=employee.department,
        role=employee.role
    )

    db.add(new_employee)
    db.commit()
    db.refresh(new_employee)

    return new_employee


@app.put("/api/employees/{employee_id}")
def update_employee(
    employee_id: int,
    employee: EmployeeCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_admin_user)
):
    existing_employee = db.query(models.Employee).filter(
        models.Employee.id == employee_id
    ).first()

    if not existing_employee:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    existing_employee.name = employee.name
    existing_employee.department = employee.department
    existing_employee.role = employee.role

    db.commit()
    db.refresh(existing_employee)

    return existing_employee


@app.delete("/api/employees/{employee_id}")
def delete_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_admin_user)
):
    employee = db.query(models.Employee).filter(
        models.Employee.id == employee_id
    ).first()

    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    db.delete(employee)
    db.commit()

    return {
        "message": "Employee deleted successfully"
    }
@app.post("/api/attendance")
def mark_attendance(
    attendance: AttendanceCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_admin_user)
):
    if current_user.role == "Admin":
        employee_name = attendance.employee_name

    else:
        if not current_user.employee_id:
            raise HTTPException(
                status_code=403,
                detail="Employee account is not linked"
            )

        employee = db.query(models.Employee).filter(
            models.Employee.id == current_user.employee_id
        ).first()

        if not employee:
            raise HTTPException(
                status_code=404,
                detail="Employee record not found"
            )

        employee_name = employee.name

    new_attendance = models.Attendance(
        employee_name=employee_name,
        date=attendance.date,
        status=attendance.status
    )

    db.add(new_attendance)
    db.commit()
    db.refresh(new_attendance)

    return {
        "message": "Attendance marked successfully",
        "attendance": {
            "id": new_attendance.id,
            "employee_name": new_attendance.employee_name,
            "date": new_attendance.date,
            "status": new_attendance.status
        }
    }
@app.get("/api/attendance")
def get_attendance(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.role == "Admin":
        return db.query(models.Attendance).all()

    if not current_user.employee_id:
        return []

    employee = db.query(models.Employee).filter(
        models.Employee.id == current_user.employee_id
    ).first()

    if not employee:
        return []

    return db.query(models.Attendance).filter(
        models.Attendance.employee_name == employee.name
    ).all()
# ==========================================
# LEAVE MANAGEMENT APIs
# ==========================================

@app.get("/api/leaves")
def get_leaves(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.role == "Admin":
        return db.query(models.Leave).all()

    if not current_user.employee_id:
        return []

    employee = db.query(models.Employee).filter(
        models.Employee.id == current_user.employee_id
    ).first()

    if not employee:
        return []

    return db.query(models.Leave).filter(
        models.Leave.employee_name == employee.name
    ).all()


@app.post("/api/leaves")
def create_leave(
    leave: LeaveCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.role == "Admin":
        employee_name = leave.employee_name

    else:
        if not current_user.employee_id:
            raise HTTPException(
                status_code=403,
                detail="Employee account is not linked to an employee record"
            )

        employee = db.query(models.Employee).filter(
            models.Employee.id == current_user.employee_id
        ).first()

        if not employee:
            raise HTTPException(
                status_code=404,
                detail="Employee record not found"
            )

        employee_name = employee.name

    new_leave = models.Leave(
        employee_name=employee_name,
        leave_type=leave.leave_type,
        start_date=leave.start_date,
        end_date=leave.end_date,
        reason=leave.reason,
        status="Pending"
    )

    db.add(new_leave)
    db.commit()
    db.refresh(new_leave)

    return new_leave


@app.put("/api/leaves/{leave_id}/status")
def update_leave_status(
    leave_id: int,
    status: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_admin_user)
):
    leave = db.query(models.Leave).filter(
        models.Leave.id == leave_id
    ).first()

    if not leave:
        raise HTTPException(
            status_code=404,
            detail="Leave request not found"
        )

    if status not in ["Approved", "Rejected"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid leave status"
        )

    leave.status = status
    db.commit()
    db.refresh(leave)

    return leave
@app.get("/api/attendance/summary")
def attendance_summary(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.role == "Admin":
        records = db.query(models.Attendance).all()
    else:
        employee = db.query(models.Employee).filter(
            models.Employee.id == current_user.employee_id
        ).first() if current_user.employee_id else None

        if not employee:
            records = []
        else:
            records = db.query(models.Attendance).filter(
                models.Attendance.employee_name == employee.name
            ).all()

    total = len(records)
    present = sum(1 for r in records if r.status.lower() == "present")
    absent = sum(1 for r in records if r.status.lower() == "absent")

    return {
        "total_records": total,
        "present": present,
        "absent": absent
    }

@app.get("/api/attendance/{employee_name}")
def get_employee_attendance(
    employee_name: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    records = db.query(models.Attendance).filter(
        models.Attendance.employee_name.ilike(employee_name)
    ).all()

    if not records:
        raise HTTPException(
            status_code=404,
            detail="No attendance records found"
        )

    return records

# UPDATE ATTENDANCE
@app.put("/api/attendance/{attendance_id}")
def update_attendance(
    attendance_id: int,
    attendance: AttendanceCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_admin_user)
):
    record = db.query(models.Attendance).filter(
        models.Attendance.id == attendance_id
    ).first()

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Attendance record not found"
        )

    record.employee_name = attendance.employee_name
    record.date = attendance.date
    record.status = attendance.status

    db.commit()
    db.refresh(record)

    return {
        "message": "Attendance updated successfully",
        "attendance": {
            "id": record.id,
            "employee_name": record.employee_name,
            "date": record.date,
            "status": record.status
        }
    }
# DELETE ATTENDANCE
@app.delete("/api/attendance/{attendance_id}")
def delete_attendance(
    attendance_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_admin_user)
):
    record = db.query(models.Attendance).filter(
        models.Attendance.id == attendance_id
    ).first()

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Attendance record not found"
        )

    db.delete(record)
    db.commit()

    return {
        "message": "Attendance deleted successfully"
    }

# ==========================================
# HR POLICIES APIs
# ==========================================

@app.get("/api/policies")
def get_policies(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    return db.query(models.HRPolicy).all()


@app.post("/api/policies")
def create_policy(
    policy: HRPolicyCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_admin_user)
):
    new_policy = models.HRPolicy(
        title=policy.title,
        category=policy.category,
        description=policy.description
    )

    db.add(new_policy)
    db.commit()
    db.refresh(new_policy)

    return new_policy


@app.delete("/api/policies/{policy_id}")
def delete_policy(
    policy_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_admin_user)
):
    policy = db.query(models.HRPolicy).filter(
        models.HRPolicy.id == policy_id
    ).first()

    if not policy:
        raise HTTPException(
            status_code=404,
            detail="Policy not found"
        )

    db.delete(policy)
    db.commit()

    return {
        "message": "Policy deleted successfully"
    }


# ==========================================
# EVA LOCAL AI CHATBOT - OLLAMA
# ==========================================


@app.post("/api/chat")
def eva_chat(
    data: ChatRequest,
    db: Session = Depends(get_db),
current_user: models.User = Depends(get_current_user)
):
    question = data.message.strip()

    if not question:
        return {"reply": "Please enter your question."}

    try:
# GET EMPLOYEE INFORMATION
        employees = db.query(models.Employee).all()

        # DEPARTMENT-WISE EMPLOYEE COUNT
        department_counts = Counter(
            e.department for e in employees
        )

        department_summary = "\n".join(
            f"{department}: {count} employee(s)"
            for department, count in department_counts.items()
        ) or "No departments available."

        employee_data = "\n".join(
            f"Name: {e.name}, Department: {e.department}, Role: {e.role}"
            for e in employees
        ) or "No employee records available."

        # GET LEAVE INFORMATION
        leaves = db.query(models.Leave).all()

        pending = [l for l in leaves if l.status.lower() == "pending"]
        approved = [l for l in leaves if l.status.lower() == "approved"]
        rejected = [l for l in leaves if l.status.lower() == "rejected"]

        # HANDLE LEAVE STATUS QUESTIONS
        q = question.lower()

        # RESOLVE FOLLOW-UP QUESTIONS USING CHAT HISTORY
        history_text = " ".join(
            message.get("content", "")
            for message in data.history[-4:]
        ).lower()

        employees = db.query(models.Employee).all()



        employee_data = "\n".join(
            f"Name: {e.name}, Department: {e.department}, Role: {e.role}"
            for e in employees
        ) or "No employee records available."

        # GET LEAVE INFORMATION
        leaves = db.query(models.Leave).all()

        # CALCULATE LEAVE COUNTS DIRECTLY FROM DATABASE
        pending = [l for l in leaves if l.status.lower() == "pending"]
        approved = [l for l in leaves if l.status.lower() == "approved"]
        rejected = [l for l in leaves if l.status.lower() == "rejected"]

        # HANDLE LEAVE STATUS QUESTIONS WITHOUT AI
        q = question.lower()
                        # RESOLVE FOLLOW-UP QUESTIONS USING CHAT HISTORY

        history_text = " ".join(
            message.get("content", "")
            for message in data.history[-4:]
        ).lower()

        # Resolve references to a previous department
        if any(phrase in q for phrase in [
            "same department",
            "that department",
            "this department"
        ]):
            for employee in employees:
                department = employee.department.strip()

                if department.lower() in history_text:
                    q += " " + department.lower()
                    break

        # Resolve references to a previous employee
        if any(word in q.split() for word in [
            "he", "him", "his", "she", "her"
        ]):
            for employee in employees:
                if employee.name.lower() in history_text:
                    q += " " + employee.name.lower()
                    break
        # ATTENDANCE INTELLIGENCE

        attendance_keywords = [
            "attendance", "present today", "absent today",
            "who is absent", "who is present"
        ]

        if any(word in q for word in attendance_keywords):

            attendance_records = db.query(models.Attendance).all()

            today = date.today().isoformat()

            today_records = [
                record for record in attendance_records
                if record.date == today
            ]

            # CHECK INDIVIDUAL EMPLOYEE ATTENDANCE
            for employee in employees:
                if employee.name.lower() in q:

                    employee_records = [
                        record for record in attendance_records
                        if record.employee_name.lower() == employee.name.lower()
                    ]

                    if not employee_records:
                        return {
                            "reply": f"No attendance records found for {employee.name}."
                        }

                    reply = f"Attendance records for {employee.name}:\n\n"

                    for record in employee_records:
                        reply += (
                            f"Date: {record.date}\n"
                            f"Status: {record.status}\n\n"
                        )

                    return {"reply": reply}

            # TODAY'S ATTENDANCE SUMMARY
            if not today_records:
                return {
                    "reply": f"No attendance records found for today ({today})."
                }

            present = [
                r for r in today_records
                if r.status.lower() == "present"
            ]

            absent = [
                r for r in today_records
                if r.status.lower() == "absent"
            ]

            reply = (
                f"Today's Attendance Summary ({today})\n\n"
                f"Total Records: {len(today_records)}\n"
                f"Present: {len(present)}\n"
                f"Absent: {len(absent)}\n"
            )
            if "absent" in q:
                if absent:
                    reply += "\nAbsent Employees:\n"
                    for record in absent:
                        reply += f"- {record.employee_name}\n"
                else:
                    reply += "\nNo employees are absent today."

            elif "present" in q:
                if present:
                    reply += "\nPresent Employees:\n"
                    for record in present:
                        reply += f"- {record.employee_name}\n"
                else:
                    reply += "\nNo employees are marked present today."

            return {"reply": reply}
                       # HR POLICY INTELLIGENCE

        if any(word in q for word in [
            "policy", "policies", "work from home",
            "wfh", "casual leave", "sick leave",
            "leave policy", "attendance policy"
        ]):

            policies = db.query(models.HRPolicy).all()

            if not policies:
                return {
                    "reply": "No HR policies are currently registered."
                }

            matching_policies = []

            keywords = [
                word for word in q.split()
                if len(word) > 3
            ]

            for policy in policies:
                searchable_text = (
                    policy.title + " " +
                    policy.category + " " +
                    policy.description
                ).lower()

                if any(word in searchable_text for word in keywords):
                    matching_policies.append(policy)

            if not matching_policies:
                matching_policies = policies

            result = "Here are the relevant HR policies:\n\n"

            for policy in matching_policies:
                result += (
                    f"Policy: {policy.title}\n"
                    f"Category: {policy.category}\n"
                    f"Description: {policy.description}\n\n"
                )

            return {"reply": result}

        # AI EMPLOYEE INTELLIGENCE

        employee_keywords = [
            "employee", "employees", "staff",
            "department", "workforce"
        ]

        employee_query = any(
            word in q for word in employee_keywords
        )


                # ACCURATE EMPLOYEE FIELD ANSWERS
        for employee in employees:
            if employee.name.lower() in q:

                if "department" in q and (
                    "role" in q or "designation" in q
                ):
                    return {
                        "reply": (
                            f"{employee.name} works in the "
                            f"{employee.department} department. "
                            f"Their role is {employee.role}."
                        )
                    }

                if "department" in q:
                    return {
                        "reply": (
                            f"{employee.name} works in the "
                            f"{employee.department} department."
                        )
                    }

                if "role" in q or "designation" in q:
                    return {
                        "reply": (
                            f"{employee.name}'s role is "
                            f"{employee.role}."
                        )
                    }
        for employee in employees:
            if employee.name.lower() in q:

                if "department" in q:
                    return {
                        "reply": (
                            f"{employee.name} works in the "
                            f"{employee.department} department."
                        )
                    }

                if "role" in q or "designation" in q:
                    return {
                        "reply": (
                            f"{employee.name}'s role is "
                            f"{employee.role}."
                        )
                    }

        # CHECK DEPARTMENT QUESTIONS
        if employee_query or any(phrase in q for phrase in [
            "same department",
            "that department",
            "this department"
        ]):
            for employee in employees:
                department = employee.department.strip()

                if department.lower() in q:
                    department_employees = [
                        e for e in employees
                        if e.department.lower() == department.lower()
                    ]

                    reply = (
                        f"Department: {department}\n"
                        f"Total Employees: {len(department_employees)}\n\n"
                        "Employees:\n"
                    )

                    for e in department_employees:
                        reply += f"- {e.name} ({e.role})\n"

                    return {"reply": reply}


        # CHECK INDIVIDUAL EMPLOYEE DETAILS
        if "leave" not in q and any(phrase in q for phrase in [
            "details", "profile", "tell me about"
        ]):
            for employee in employees:
                if employee.name.lower() in q:
                    return {
                        "reply": (
                            f"Employee Details:\n"
                            f"Name: {employee.name}\n"
                            f"Employee ID: {employee.id}\n"
                            f"Department: {employee.department}\n"
                            f"Role: {employee.role}"
                        )
                    }

        # CHECK TOTAL EMPLOYEE COUNT
                        # DEPARTMENT-WISE EMPLOYEE SUMMARY
        if any(phrase in q for phrase in [
            "each department",
            "by department",
            "department-wise",
            "department wise"
        ]):
            return {
                "reply": (
                    f"Department-wise Employee Count:\n\n"
                    f"{department_summary}\n\n"
                    f"Total Employees: {len(employees)}"
                )
            }
        if employee_query and any(
            word in q for word in ["how many", "total", "count"]
        ):
            return {
                "reply": f"Total registered employees: {len(employees)}"
            }

        # SHOW ALL EMPLOYEES
        if employee_query and any(
            word in q for word in ["show", "list", "all", "display"]
        ):
            reply = f"Total Employees: {len(employees)}\n\n"

            for e in employees:
                reply += (
                    f"Name: {e.name}\n"
                    f"Department: {e.department}\n"
                    f"Role: {e.role}\n\n"
                )

            return {"reply": reply}

        # CHECK LEAVE QUERIES
        is_leave_query = (
            "leave" in q
            and any(word in q for word in [
                "pending", "approved", "rejected",
                "status", "request", "requests",
                "how many", "show", "list", "who", "has"
            ])
            and "policy" not in q
        )

        if is_leave_query:

            # CHECK INDIVIDUAL EMPLOYEE LEAVE DETAILS
            for leave in leaves:
                employee_name = leave.employee_name.strip()

                if employee_name.lower() in q:
                    return {
                        "reply": (
                            f"Leave details for {employee_name}:\n"
                            f"Leave Type: {leave.leave_type}\n"
                            f"Start Date: {leave.start_date}\n"
                            f"End Date: {leave.end_date}\n"
                            f"Status: {leave.status}\n"
                            f"Reason: {leave.reason}"
                        )
                    }
                            # SHOW ONLY PENDING LEAVES
            if "pending" in q:
                if not pending:
                    return {
                        "reply": "There are currently no pending leave requests."
                    }

                reply = "Pending Leave Requests:\n\n"

                for l in pending:
                    reply += (
                        f"- {l.employee_name}: {l.leave_type}, "
                        f"{l.start_date} to {l.end_date}\n"
                    )

                return {"reply": reply}

            # RETURN LEAVE SUMMARY
            reply = (
                f"Leave Request Summary:\n\n"
                f"Total Requests: {len(leaves)}\n"
                f"Pending: {len(pending)}\n"
                f"Approved: {len(approved)}\n"
                f"Rejected: {len(rejected)}\n"
            )

            # RETURN LEAVE SUMMARY
            reply = (
                f"Leave Request Summary:\n\n"
                f"Total Requests: {len(leaves)}\n"
                f"Pending: {len(pending)}\n"
                f"Approved: {len(approved)}\n"
                f"Rejected: {len(rejected)}\n"
            )


            if approved:
                reply += "\nApproved Leaves:\n"
                for l in approved:
                    reply += (
                        f"- {l.employee_name}: {l.leave_type}, "
                        f"{l.start_date} to {l.end_date}\n"
                    )

            if rejected:
                reply += "\nRejected Leaves:\n"
                for l in rejected:
                    reply += (
                        f"- {l.employee_name}: {l.leave_type}, "
                        f"{l.start_date} to {l.end_date}\n"
                    )

            if pending:
                reply += "\nPending Leaves:\n"
                for l in pending:
                    reply += (
                        f"- {l.employee_name}: {l.leave_type}, "
                        f"{l.start_date} to {l.end_date}\n"
                    )

            return {"reply": reply}

        # GET HR POLICIES
        policies = db.query(models.HRPolicy).all()

        policy_data = "\n".join(
            f"Title: {p.title}, "
            f"Category: {p.category}, "
            f"Description: {p.description}"
            for p in policies
        ) or "No HR policies available."

        # PREPARE AI CONTEXT
        leave_data = "\n".join(
            f"{l.employee_name}: {l.leave_type}, "
            f"{l.status}, {l.start_date} to {l.end_date}"
            for l in leaves
        ) or "No leave records."

        context = f"""You are EVA, an HR assistant.
Answer in simple, professional English.
Use only the supplied company information.
Never invent employee, leave or policy details.
If information is unavailable, say so.

EMPLOYEES:
{employee_data}

LEAVES:
{leave_data}

HR POLICIES:
{policy_data}
"""

        # CONNECT TO OLLAMA AI
        response = requests.post(
            "http://127.0.0.1:11434/api/chat",
            json={
                "model": "qwen2.5:0.5b",
                "messages": [
                    {"role": "system", "content": context},
                    *data.history[-4:],
                    {"role": "user", "content": question}
                ],
                "stream": False
            },
            timeout=600
        )

        response.raise_for_status()

        result = response.json()
        reply = result.get("message", {}).get("content", "")

        if not reply:
            raise HTTPException(
                status_code=502,
                detail="Ollama returned an empty response."
            )

        return {"reply": reply.strip()}

    except requests.exceptions.ConnectionError:
        raise HTTPException(
            status_code=503,
            detail="Cannot connect to Ollama. Please check that Ollama is running."
        )

    except requests.exceptions.Timeout:
        raise HTTPException(
            status_code=504,
            detail="EVA AI took too long to respond. Please try again."
        )

    except requests.exceptions.RequestException as e:
        print("OLLAMA REQUEST ERROR:", repr(e))
        raise HTTPException(
            status_code=502,
            detail=f"Ollama request failed: {str(e)}"
        )

    except HTTPException:
        raise

    except Exception as e:
        print("EVA AI ERROR:", repr(e))
        raise HTTPException(
            status_code=500,
            detail=f"EVA AI error: {str(e)}"
        )



# PAYROLL MANAGEMENT API

@app.post("/api/payroll")
def create_payroll(
    payroll: PayrollCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_admin_user)
):
    gross_salary = (
        payroll.basic_salary
        + payroll.hra
        + payroll.allowances
    )

    net_salary = gross_salary - payroll.deductions

    if net_salary < 0:
        raise HTTPException(
            status_code=400,
            detail="Deductions cannot exceed gross salary"
        )

    new_payroll = models.Payroll(
        employee_name=payroll.employee_name,
        month=payroll.month,
        year=payroll.year,
        basic_salary=payroll.basic_salary,
        hra=payroll.hra,
        allowances=payroll.allowances,
        deductions=payroll.deductions,
        gross_salary=gross_salary,
        net_salary=net_salary,
        status="Pending"
    )

    db.add(new_payroll)
    db.commit()
    db.refresh(new_payroll)

    return {
        "message": "Payroll created successfully",
        "payroll_id": new_payroll.id,
        "employee_name": new_payroll.employee_name,
        "month": new_payroll.month,
        "year": new_payroll.year,
        "gross_salary": new_payroll.gross_salary,
        "net_salary": new_payroll.net_salary,
        "status": new_payroll.status
    }


# RECRUITMENT MANAGEMENT API


# CREATE JOB OPENING

@app.post("/api/jobs")
def create_job(
    job: JobOpeningCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_admin_user)
):
    if job.openings < 1:
        raise HTTPException(
            status_code=400,
            detail="At least one opening is required"
        )

    new_job = models.JobOpening(
        job_title=job.job_title,
        department=job.department,
        location=job.location,
        employment_type=job.employment_type,
        description=job.description,
        openings=job.openings,
        status="Open"
    )

    db.add(new_job)
    db.commit()
    db.refresh(new_job)

    return {
        "message": "Job opening created successfully",
        "job_id": new_job.id,
        "job_title": new_job.job_title,
        "status": new_job.status
    }


# GET ALL JOB OPENINGS

@app.get("/api/jobs")
def get_jobs(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_admin_user)
):
    return db.query(models.JobOpening).all()
# UPDATE JOB OPENING
@app.put("/api/jobs/{job_id}")
def update_job(
    job_id: int,
    job_data: JobOpeningCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_admin_user)
):
    job = db.query(models.JobOpening).filter(
        models.JobOpening.id == job_id
    ).first()

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job opening not found"
        )

    job.job_title = job_data.job_title
    job.department = job_data.department
    job.location = job_data.location
    job.employment_type = job_data.employment_type
    job.description = job_data.description
    job.openings = job_data.openings

    db.commit()
    db.refresh(job)

    return {
        "message": "Job opening updated successfully",
        "job": job
    }

# DELETE JOB OPENING
@app.delete("/api/jobs/{job_id}")
def delete_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_admin_user)
):
    job = db.query(models.JobOpening).filter(
        models.JobOpening.id == job_id
    ).first()

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job opening not found"
        )

    existing_applications = db.query(models.JobApplication).filter(
        models.JobApplication.job_id == job_id
    ).first()

    if existing_applications:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete job because candidate applications exist"
        )

    db.delete(job)
    db.commit()

    return {"message": "Job opening deleted successfully"}

# GET ALL PAYROLL RECORDS (ADMIN ONLY)
@app.get("/api/payroll")
def get_payroll(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.role == "Admin":
        return db.query(models.Payroll).all()

    if not current_user.employee_id:
        return []

    employee = db.query(models.Employee).filter(
        models.Employee.id == current_user.employee_id
    ).first()

    if not employee:
        return []

    return db.query(models.Payroll).filter(
        models.Payroll.employee_name == employee.name
    ).all()

# CREATE JOB APPLICATION

@app.post("/api/applications")
def create_application(
    application: JobApplicationCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_admin_user)
):
    job = db.query(models.JobOpening).filter(
        models.JobOpening.id == application.job_id
    ).first()

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job opening not found"
        )

    new_application = models.JobApplication(
        candidate_name=application.candidate_name,
        email=application.email,
        phone=application.phone,
        job_id=application.job_id,
        status="Applied",
        applied_date=date.today().isoformat()
    )

    db.add(new_application)
    db.commit()
    db.refresh(new_application)

    return {
        "message": "Application submitted successfully",
        "application_id": new_application.id,
        "candidate_name": new_application.candidate_name,
        "job_id": new_application.job_id,
        "status": new_application.status
    }

   # GET ALL JOB APPLICATIONS
@app.get("/api/applications")
def get_applications(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_admin_user)
):
    return db.query(models.JobApplication).all()

# DELETE JOB APPLICATION
@app.delete("/api/applications/{application_id}")
def delete_application(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_admin_user)
):
    application = db.query(models.JobApplication).filter(
        models.JobApplication.id == application_id
    ).first()

    if not application:
        raise HTTPException(
            status_code=404,
            detail="Application not found"
        )

    db.delete(application)
    db.commit()

    return {"message": "Application deleted successfully"}
# UPDATE APPLICATION STATUS

@app.patch("/api/applications/{application_id}/status")
def update_application_status(
    application_id: int,
    status: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_admin_user)
):
    application = db.query(models.JobApplication).filter(
        models.JobApplication.id == application_id
    ).first()

    if not application:
        raise HTTPException(
            status_code=404,
            detail="Application not found"
        )

    allowed_statuses = [
        "Applied",
        "Shortlisted",
        "Interview",
        "Selected",
        "Rejected"
    ]

    if status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid application status"
        )

    application.status = status

    db.commit()
    db.refresh(application)

    return {
        "message": "Application status updated successfully",
        "application_id": application.id,
        "status": application.status
    }
