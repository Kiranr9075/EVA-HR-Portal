import models
from database import SessionLocal
def test_register_user_success(client):
    response = client.post(
        "/api/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "TestPass123!"
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "User registered successfully"
    assert response.json()["username"] == "testuser"
    assert response.json()["role"] == "Employee"


def test_register_duplicate_username(client):
    user = {
        "username": "testuser",
        "email": "test@example.com",
        "password": "TestPass123!"
    }

    client.post("/api/register", json=user)

    response = client.post(
        "/api/register",
        json={
            "username": "testuser",
            "email": "another@example.com",
            "password": "TestPass123!"
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Username already exists"


def test_register_duplicate_email(client):
    client.post(
        "/api/register",
        json={
            "username": "firstuser",
            "email": "test@example.com",
            "password": "TestPass123!"
        }
    )

    response = client.post(
        "/api/register",
        json={
            "username": "seconduser",
            "email": "test@example.com",
            "password": "TestPass123!"
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Email already exists"


def test_register_short_password(client):
    response = client.post(
        "/api/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "123"
        }
    )

    assert response.status_code == 422


def test_login_success(client):
    client.post(
        "/api/register",
        json={
            "username": "loginuser",
            "email": "login@example.com",
            "password": "TestPass123!"
        }
    )

    response = client.post(
        "/api/login",
        json={
            "username": "loginuser",
            "password": "TestPass123!"
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Login successful"
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"]


def test_login_wrong_password(client):
    client.post(
        "/api/register",
        json={
            "username": "loginuser",
            "email": "login@example.com",
            "password": "TestPass123!"
        }
    )

    response = client.post(
        "/api/login",
        json={
            "username": "loginuser",
            "password": "WrongPass123!"
        }
    )

    assert response.status_code == 401


def test_login_unknown_user(client):
    response = client.post(
        "/api/login",
        json={
            "username": "unknownuser",
            "password": "TestPass123!"
        }
    )

    assert response.status_code == 401


def test_verify_valid_token(client):
    client.post(
        "/api/register",
        json={
            "username": "verifyuser",
            "email": "verify@example.com",
            "password": "TestPass123!"
        }
    )

    login_response = client.post(
        "/api/login",
        json={
            "username": "verifyuser",
            "password": "TestPass123!"
        }
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/api/verify",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["valid"] is True
    assert response.json()["username"] == "verifyuser"
    assert response.json()["role"] == "Employee"


def test_verify_without_token(client):
    response = client.get("/api/verify")

    assert response.status_code == 401

def create_admin_token(client):
    client.post(
        "/api/register",
        json={
            "username": "adminuser",
            "email": "admin@example.com",
            "password": "AdminPass123!"
        }
    )

    db = SessionLocal()
    try:
        admin = db.query(models.User).filter(
            models.User.username == "adminuser"
        ).first()

        admin.role = "Admin"
        db.commit()
    finally:
        db.close()

    response = client.post(
        "/api/login",
        json={
            "username": "adminuser",
            "password": "AdminPass123!"
        }
    )

    return {
        "Authorization": f"Bearer {response.json()['access_token']}"
    }

def test_create_employee(client):
    headers = create_admin_token(client)

    response = client.post(
        "/api/employees",
        headers=headers,
        json={
            "name": "Test Employee",
            "department": "IT",
            "role": "Cloud Engineer"
        }
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Test Employee"


def test_get_employees(client):
    headers = create_admin_token(client)

    client.post(
        "/api/employees",
        headers=headers,
        json={
            "name": "Test Employee",
            "department": "IT",
            "role": "Cloud Engineer"
        }
    )

    response = client.get(
        "/api/employees",
        headers=headers
    )

    assert response.status_code == 200
    assert any(
        employee["name"] == "Test Employee"
        for employee in response.json()
    )


def test_update_employee(client):
    headers = create_admin_token(client)

    created = client.post(
        "/api/employees",
        headers=headers,
        json={
            "name": "Old Name",
            "department": "IT",
            "role": "Support Engineer"
        }
    )

    employee_id = created.json()["id"]

    response = client.put(
        f"/api/employees/{employee_id}",
        headers=headers,
        json={
            "name": "Updated Name",
            "department": "Cloud",
            "role": "Cloud Engineer"
        }
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Name"
    assert response.json()["department"] == "Cloud"


def test_delete_employee(client):
    headers = create_admin_token(client)

    created = client.post(
        "/api/employees",
        headers=headers,
        json={
            "name": "Delete Employee",
            "department": "IT",
            "role": "Tester"
        }
    )

    employee_id = created.json()["id"]

    response = client.delete(
        f"/api/employees/{employee_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Employee deleted successfully"


def test_create_leave(client):
    headers = create_admin_token(client)

    response = client.post(
        "/api/leaves",
        headers=headers,
        json={
            "employee_name": "Test Employee",
            "leave_type": "Casual",
            "start_date": "2027-01-05",
            "end_date": "2027-01-06",
            "reason": "Personal work"
        }
    )

    assert response.status_code == 200
    assert response.json()["employee_name"] == "Test Employee"
    assert response.json()["status"] == "Pending"


def test_get_leaves(client):
    headers = create_admin_token(client)

    client.post(
        "/api/leaves",
        headers=headers,
        json={
            "employee_name": "Test Employee",
            "leave_type": "Casual",
            "start_date": "2027-01-05",
            "end_date": "2027-01-06",
            "reason": "Personal work"
        }
    )

    response = client.get("/api/leaves", headers=headers)

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_approve_leave(client):
    headers = create_admin_token(client)

    created = client.post(
        "/api/leaves",
        headers=headers,
        json={
            "employee_name": "Test Employee",
            "leave_type": "Casual",
            "start_date": "2027-01-05",
            "end_date": "2027-01-06",
            "reason": "Personal work"
        }
    )

    leave_id = created.json()["id"]

    response = client.put(
        f"/api/leaves/{leave_id}/status?status=Approved",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["status"] == "Approved"


def test_reject_leave(client):
    headers = create_admin_token(client)

    created = client.post(
        "/api/leaves",
        headers=headers,
        json={
            "employee_name": "Test Employee",
            "leave_type": "Sick",
            "start_date": "2027-01-10",
            "end_date": "2027-01-11",
            "reason": "Medical appointment"
        }
    )

    leave_id = created.json()["id"]

    response = client.put(
        f"/api/leaves/{leave_id}/status?status=Rejected",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["status"] == "Rejected"


def test_mark_attendance(client):
    headers = create_admin_token(client)

    response = client.post(
        "/api/attendance",
        headers=headers,
        json={
            "employee_name": "Test Employee",
            "date": "2027-01-01",
            "status": "Present"
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Attendance marked successfully"
    assert response.json()["attendance"]["status"] == "Present"


def test_get_attendance(client):
    headers = create_admin_token(client)

    client.post(
        "/api/attendance",
        headers=headers,
        json={
            "employee_name": "Test Employee",
            "date": "2027-01-01",
            "status": "Present"
        }
    )

    response = client.get("/api/attendance", headers=headers)

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["employee_name"] == "Test Employee"


def test_update_attendance(client):
    headers = create_admin_token(client)

    created = client.post(
        "/api/attendance",
        headers=headers,
        json={
            "employee_name": "Test Employee",
            "date": "2027-01-01",
            "status": "Present"
        }
    )

    attendance_id = created.json()["attendance"]["id"]

    response = client.put(
        f"/api/attendance/{attendance_id}",
        headers=headers,
        json={
            "employee_name": "Test Employee",
            "date": "2027-01-01",
            "status": "Absent"
        }
    )

    assert response.status_code == 200
    assert response.json()["attendance"]["status"] == "Absent"


def test_delete_attendance(client):
    headers = create_admin_token(client)

    created = client.post(
        "/api/attendance",
        headers=headers,
        json={
            "employee_name": "Test Employee",
            "date": "2027-01-01",
            "status": "Present"
        }
    )

    attendance_id = created.json()["attendance"]["id"]

    response = client.delete(
        f"/api/attendance/{attendance_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Attendance deleted successfully"


def test_create_policy(client):
    headers = create_admin_token(client)

    response = client.post(
        "/api/policies",
        headers=headers,
        json={
            "title": "Work From Home Policy",
            "category": "Workplace",
            "description": "Employees need manager approval for WFH."
        }
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Work From Home Policy"


def test_get_policies(client):
    headers = create_admin_token(client)

    client.post(
        "/api/policies",
        headers=headers,
        json={
            "title": "Leave Policy",
            "category": "HR",
            "description": "Employees can request leave."
        }
    )

    response = client.get("/api/policies", headers=headers)

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Leave Policy"


def test_delete_policy(client):
    headers = create_admin_token(client)

    created = client.post(
        "/api/policies",
        headers=headers,
        json={
            "title": "Test Policy",
            "category": "HR",
            "description": "Test policy description."
        }
    )

    policy_id = created.json()["id"]

    response = client.delete(
        f"/api/policies/{policy_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Policy deleted successfully"

# PAYROLL TESTS

def test_create_payroll(client):
    headers = create_admin_token(client)

    response = client.post(
        "/api/payroll",
        headers=headers,
        json={
            "employee_name": "Kiran Rathod",
            "month": "December",
            "year": 2026,
            "basic_salary": 30000,
            "hra": 5000,
            "allowances": 2000,
            "deductions": 3000
        }
    )

    assert response.status_code == 200
    data = response.json()

    assert data["gross_salary"] == 37000
    assert data["net_salary"] == 34000
    assert data["status"] == "Pending"


def test_create_payroll_excessive_deductions(client):
    headers = create_admin_token(client)

    response = client.post(
        "/api/payroll",
        headers=headers,
        json={
            "employee_name": "Kiran Rathod",
            "month": "December",
            "year": 2026,
            "basic_salary": 20000,
            "hra": 2000,
            "allowances": 1000,
            "deductions": 30000
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Deductions cannot exceed gross salary"
    )


def test_get_payroll(client):
    headers = create_admin_token(client)

    client.post(
        "/api/payroll",
        headers=headers,
        json={
            "employee_name": "Kiran Rathod",
            "month": "December",
            "year": 2026,
            "basic_salary": 30000,
            "hra": 5000,
            "allowances": 2000,
            "deductions": 3000
        }
    )

    response = client.get("/api/payroll", headers=headers)

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["employee_name"] == "Kiran Rathod"


def test_create_payroll_without_admin(client):
    response = client.post(
        "/api/payroll",
        json={
            "employee_name": "Kiran Rathod",
            "month": "December",
            "year": 2026,
            "basic_salary": 30000
        }
    )

    assert response.status_code == 401


# RECRUITMENT TESTS

def create_test_job(client, headers):
    response = client.post(
        "/api/jobs",
        headers=headers,
        json={
            "job_title": "Cloud Support Engineer",
            "department": "IT",
            "location": "Pune",
            "employment_type": "Full-time",
            "description": "Entry-level cloud support role",
            "openings": 2
        }
    )
    return response.json()["job_id"]


def test_create_job(client):
    headers = create_admin_token(client)

    response = client.post(
        "/api/jobs",
        headers=headers,
        json={
            "job_title": "Cloud Engineer",
            "department": "IT",
            "location": "Pune",
            "employment_type": "Full-time",
            "description": "AWS cloud support",
            "openings": 2
        }
    )

    assert response.status_code == 200
    assert response.json()["job_title"] == "Cloud Engineer"
    assert response.json()["status"] == "Open"


def test_create_job_invalid_openings(client):
    headers = create_admin_token(client)

    response = client.post(
        "/api/jobs",
        headers=headers,
        json={
            "job_title": "Cloud Engineer",
            "department": "IT",
            "location": "Pune",
            "employment_type": "Full-time",
            "description": "Cloud role",
            "openings": 0
        }
    )

    assert response.status_code == 400


def test_get_jobs(client):
    headers = create_admin_token(client)
    create_test_job(client, headers)

    response = client.get("/api/jobs", headers=headers)

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_update_job(client):
    headers = create_admin_token(client)
    job_id = create_test_job(client, headers)

    response = client.put(
        f"/api/jobs/{job_id}",
        headers=headers,
        json={
            "job_title": "Senior Cloud Engineer",
            "department": "IT",
            "location": "Mumbai",
            "employment_type": "Full-time",
            "description": "AWS and Linux support",
            "openings": 3
        }
    )

    assert response.status_code == 200
    assert response.json()["job"]["job_title"] == "Senior Cloud Engineer"


def test_delete_job(client):
    headers = create_admin_token(client)
    job_id = create_test_job(client, headers)

    response = client.delete(
        f"/api/jobs/{job_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Job opening deleted successfully"


def test_delete_job_with_applications(client):
    headers = create_admin_token(client)
    job_id = create_test_job(client, headers)

    client.post(
        "/api/applications",
        headers=headers,
        json={
            "candidate_name": "Rahul Sharma",
            "email": "rahul@example.com",
            "phone": "9876543210",
            "job_id": job_id
        }
    )

    response = client.delete(
        f"/api/jobs/{job_id}",
        headers=headers
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Cannot delete job because candidate applications exist"
    )


def test_create_application(client):
    headers = create_admin_token(client)
    job_id = create_test_job(client, headers)

    response = client.post(
        "/api/applications",
        headers=headers,
        json={
            "candidate_name": "Rahul Sharma",
            "email": "rahul@example.com",
            "phone": "9876543210",
            "job_id": job_id
        }
    )

    assert response.status_code == 200
    assert response.json()["candidate_name"] == "Rahul Sharma"
    assert response.json()["status"] == "Applied"


def test_create_application_invalid_job(client):
    headers = create_admin_token(client)

    response = client.post(
        "/api/applications",
        headers=headers,
        json={
            "candidate_name": "Rahul Sharma",
            "email": "rahul@example.com",
            "phone": "9876543210",
            "job_id": 9999
        }
    )

    assert response.status_code == 404


def test_get_applications(client):
    headers = create_admin_token(client)
    job_id = create_test_job(client, headers)

    client.post(
        "/api/applications",
        headers=headers,
        json={
            "candidate_name": "Rahul Sharma",
            "email": "rahul@example.com",
            "phone": "9876543210",
            "job_id": job_id
        }
    )

    response = client.get("/api/applications", headers=headers)

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_update_application_status(client):
    headers = create_admin_token(client)
    job_id = create_test_job(client, headers)

    application = client.post(
        "/api/applications",
        headers=headers,
        json={
            "candidate_name": "Rahul Sharma",
            "email": "rahul@example.com",
            "phone": "9876543210",
            "job_id": job_id
        }
    )

    application_id = application.json()["application_id"]

    response = client.patch(
        f"/api/applications/{application_id}/status",
        headers=headers,
        params={"status": "Shortlisted"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "Shortlisted"


def test_update_application_invalid_status(client):
    headers = create_admin_token(client)
    job_id = create_test_job(client, headers)

    application = client.post(
        "/api/applications",
        headers=headers,
        json={
            "candidate_name": "Rahul Sharma",
            "email": "rahul@example.com",
            "phone": "9876543210",
            "job_id": job_id
        }
    )

    application_id = application.json()["application_id"]

    response = client.patch(
        f"/api/applications/{application_id}/status",
        headers=headers,
        params={"status": "Invalid"}
    )

    assert response.status_code == 400


def test_delete_application(client):
    headers = create_admin_token(client)
    job_id = create_test_job(client, headers)

    application = client.post(
        "/api/applications",
        headers=headers,
        json={
            "candidate_name": "Rahul Sharma",
            "email": "rahul@example.com",
            "phone": "9876543210",
            "job_id": job_id
        }
    )

    application_id = application.json()["application_id"]

    response = client.delete(
        f"/api/applications/{application_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Application deleted successfully"


# EMPLOYEE INVITATION TESTS

def create_test_employee_record():
    db = SessionLocal()
    try:
        employee = models.Employee(
            name="Test Employee",
            department="IT",
            role="Cloud Engineer"
        )
        db.add(employee)
        db.commit()
        db.refresh(employee)
        return employee.id
    finally:
        db.close()


def test_create_employee_invitation(client):
    headers = create_admin_token(client)
    employee_id = create_test_employee_record()

    response = client.post(
        "/api/employee-invitations",
        headers=headers,
        json={
            "employee_id": employee_id,
            "username": "testemployee",
            "email": "testemployee@example.com"
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Employee invitation created"
    assert response.json()["expires_in"] == "24 hours"
    assert response.json()["invitation_token"]


def test_invitation_employee_not_found(client):
    headers = create_admin_token(client)

    response = client.post(
        "/api/employee-invitations",
        headers=headers,
        json={
            "employee_id": 9999,
            "username": "testemployee",
            "email": "testemployee@example.com"
        }
    )

    assert response.status_code == 404


def test_invitation_duplicate_account(client):
    headers = create_admin_token(client)
    employee_id = create_test_employee_record()

    response = client.post(
        "/api/employee-invitations",
        headers=headers,
        json={
            "employee_id": employee_id,
            "username": "adminuser",
            "email": "newemail@example.com"
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Username or email already exists"
    )


def test_accept_employee_invitation(client):
    headers = create_admin_token(client)
    employee_id = create_test_employee_record()

    invitation = client.post(
        "/api/employee-invitations",
        headers=headers,
        json={
            "employee_id": employee_id,
            "username": "newemployee",
            "email": "newemployee@example.com"
        }
    )

    invitation_token = invitation.json()["invitation_token"]

    response = client.post(
        "/api/employee-invitations/accept",
        json={
            "token": invitation_token,
            "password": "EmployeePass123!"
        }
    )

    assert response.status_code == 200
    assert response.json()["username"] == "newemployee"
    assert response.json()["role"] == "Employee"


def test_accept_invalid_employee_invitation(client):
    response = client.post(
        "/api/employee-invitations/accept",
        json={
            "token": "invalid-token",
            "password": "EmployeePass123!"
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Invitation is invalid or expired"
    )


# ATTENDANCE SUMMARY TESTS

def test_attendance_summary(client):
    headers = create_admin_token(client)

    client.post(
        "/api/attendance",
        headers=headers,
        json={
            "employee_name": "Kiran Rathod",
            "date": "2026-12-30",
            "status": "Present"
        }
    )

    client.post(
        "/api/attendance",
        headers=headers,
        json={
            "employee_name": "Rahul Verma",
            "date": "2026-12-30",
            "status": "Absent"
        }
    )

    response = client.get(
        "/api/attendance/summary",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["total_records"] == 2
    assert response.json()["present"] == 1
    assert response.json()["absent"] == 1


