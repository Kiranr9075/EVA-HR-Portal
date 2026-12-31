![EVA Backend Tests](https://github.com/Kiranr9075/EVA-HR-Portal/actions/workflows/backend-tests.yml/badge.svg)

# EVA – AI-Powered HR Management Portal
## Application Screenshots

### 1. Dashboard
![EVA Dashboard](docs/dashboard.png)

### 2. Employee Management
![Employee Management](docs/employees.png)

### 3. AI Assistant
![EVA AI Assistant](docs/ai-assistant.png)


## System Architecture

```mermaid
flowchart TB
    U["Admin / Employee"]
    FE["React Frontend (Vite)"]
    API["FastAPI Backend"]
    AUTH["JWT Authentication"]
    DB[("SQLite Database")]
    AI["Ollama Local AI (Qwen 2.5 0.5B)"]

    U --> FE
    FE <-->|HTTP / JSON| API
    API --> AUTH
    AUTH --> DB
    API <-->|AI requests| AI
```
