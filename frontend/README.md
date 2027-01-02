![EVA Backend Tests](https://github.com/Kiranr9075/EVA-HR-Portal/actions/workflows/backend-tests.yml/badge.svg)
# EVA – AI-Powered HR Management Portal

EVA is a web-based Human Resource Management Portal built using React and FastAPI. It helps manage employee information, attendance, leave requests, payroll, HR policies, and recruitment through a centralized dashboard.

## Features

- JWT-based user authentication
- Role-based access control (Admin and Employee)
- Employee management
- Attendance management
- Leave management and approval
- HR policy management
- Payroll management
- Recruitment and candidate tracking
- AI-powered HR assistant using Ollama

## Technology Stack

**Frontend**
- React
- Vite
- JavaScript
- Axios
- CSS

**Backend**
- Python
- FastAPI
- SQLAlchemy
- SQLite
- JWT Authentication

**AI**
- Ollama
- Qwen 2.5 (0.5B)

## Project Structure

```text
EVA-HR-Portal/
├── backend/
├── frontend/
├── database/
├── docker/
├── terraform/
├── docs/
├── .gitignore
└── README.md
```

## Local Setup

### Backend

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Set the JWT secret environment variable before starting the backend:

```powershell
$env:EVA_SECRET_KEY = "your-own-secret-value"
```

Start the API:

```bash
python -m uvicorn main:app --host 127.0.0.1 --port 8001
```

API documentation: `http://127.0.0.1:8001/docs`

### Frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend: `http://localhost:5173`

## Security Notes

- Never commit `.env` files, database files, passwords, tokens, or private keys.
- Set your own `EVA_SECRET_KEY` environment variable.
- This is a learning and portfolio project. Additional security testing and production deployment work are required.

## Project Status

- Core HR modules and recruitment features implemented.
- Backend automated testing implemented using Pytest and HTTPX.
- GitHub Actions CI workflow configured and passing.
- Docker configuration prepared; local Docker testing pending.
- AWS cloud deployment and Terraform infrastructure deployment are planned.