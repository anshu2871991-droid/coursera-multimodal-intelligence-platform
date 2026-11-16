
# Deployment Guide

## 1. Project Overview

**Project:** Coursera Multimodal Intelligence Platform

This guide explains how to configure, install and run the project locally.

The application contains two main services:

- **Frontend:** Streamlit
- **Backend:** FastAPI

The platform also integrates Gemini AI, Sentence Transformers, ChromaDB and SQLite.

> Current status: The project is a locally runnable academic prototype. Production deployment has not yet been completed.

## 2. System Requirements

| Requirement | Details |
|---|---|
| Operating System | Windows 10/11, Linux or macOS |
| Python | Python 3.12 recommended |
| IDE | Visual Studio Code |
| Package Manager | pip |
| Frontend | Streamlit |
| Backend | FastAPI and Uvicorn |
| Vector Database | ChromaDB |
| AI Service | Google Gemini API |

## 3. Project Structure

The main project directories include:

```text
coursera-intelligence-platform/
│
├── ai/
├── backend/
├── frontend/
├── pipelines/
├── data/
├── vector_database/
├── docs/
├── tests/
│
├── .env
├── .gitignore
├── README.md
└── requirements.txt
```

## 4. Python Environment Setup

Install Python 3.12 and verify the installation:

```powershell
py -3.12 --version
```

Navigate to the project directory:

```powershell
cd "C:\Users\ADMIN\Desktop\coursera-intelligence-platform"
```

Create a virtual environment if one does not already exist:

```powershell
py -3.12 -m venv .venv
```

Activate the environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt or configure the PowerShell execution policy according to your organization's security requirements.

## 5. Install Project Dependencies

Upgrade pip:

```powershell
python -m pip install --upgrade pip
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Verify package consistency:

```powershell
python -m pip check
```

## 6. Environment Configuration

The project uses environment variables for application configuration and API credentials.

Create a `.env` file in the project root if one does not already exist.

Example configuration:

```text
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.1-flash-lite
JWT_SECRET_KEY=your_private_random_secret
```

### Important Security Notes

- Obtain a valid Gemini API key from Google AI Studio.
- Never commit `.env` to GitHub.
- Never share API keys or JWT secrets publicly.
- Use separate secrets for development and production.
- Configure secrets through the deployment platform's environment settings when deploying.

## 7. Running the Backend

Open a terminal in the project root.

Activate the virtual environment if it is not already active.

Run:

```powershell
python -m uvicorn backend.main:app --reload
```

The backend should be available at:

`http://127.0.0.1:8000`

### Backend verification

Open:

- Health: `http://127.0.0.1:8000/health`
- Swagger: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

The health endpoint should return a successful response when the backend is running correctly.

## 8. Running the Frontend

Open a second terminal in VS Code.

Navigate to the project root and activate the virtual environment if required.

Run:

```powershell
python -m streamlit run frontend/app.py
```

Streamlit normally opens the application at:

`http://localhost:8501`

If port 8501 is already in use, Streamlit may select another available port.

## 9. Application Startup Sequence

Start the services in this order:

1. Open the project in VS Code.
2. Activate the Python virtual environment.
3. Ensure the `.env` configuration is available.
4. Start the FastAPI backend.
5. Start the Streamlit frontend in a second terminal.
6. Open the Streamlit application.
7. Sign in using a provisioned development account.
8. Test dashboard, evidence retrieval and AI assistant functionality.

## 10. Database and Storage

The application uses two main storage technologies.

### SQLite

SQLite stores application records such as:
- User information.
- Asset registry information.
- Processing jobs.
- Human review history.

### ChromaDB

ChromaDB stores:
- Evidence embeddings.
- Evidence identifiers.
- Source metadata.
- Access-level information.
- Ownership information.

The project also maintains processed datasets, transcripts, extracted frames and other pipeline outputs under the data directories.

**Important:** Preserve the database and vector database directories when backing up the application. Do not delete them during normal startup.

## 11. API Configuration

The backend exposes the following API documentation interfaces:

| Service | Local URL |
|---|---|
| FastAPI | http://127.0.0.1:8000 |
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |
| OpenAPI JSON | http://127.0.0.1:8000/openapi.json |

For complete endpoint details, refer to:

`docs/API_DOCUMENTATION.md`

## 12. Frontend and Backend Communication

The frontend provides the educator interface.

The backend provides REST API services for:
- Authentication.
- Topic analytics.
- Evidence retrieval.
- AI question answering.
- Review history.
- User administration.
- Asset and processing job management.

Both services must be running for workflows that depend on both frontend and backend functionality.

## 13. GitHub Deployment Preparation

Before pushing the project to GitHub:

1. Review `.gitignore`.
2. Exclude `.env` and private credentials.
3. Exclude `.venv/`.
4. Exclude unnecessary cache files.
5. Review large datasets, video files and generated artifacts.
6. Include source code, documentation and required project configuration.
7. Ensure no personal or confidential information is committed.

Suggested Git commands:

```powershell
git init
git add .
git status
git commit -m "Initial Coursera Multimodal Intelligence Platform"
```

Create an empty repository on GitHub and connect it:

```powershell
git branch -M main
git remote add origin YOUR_GITHUB_REPOSITORY_URL
git push -u origin main
```

Replace `YOUR_GITHUB_REPOSITORY_URL` with the actual repository URL.

## 14. Production Deployment Considerations

The current project is configured for local development.

Before deploying to production, consider:

- Hosting the frontend on a suitable Streamlit-compatible hosting platform.
- Hosting the FastAPI backend on a suitable Python application hosting platform.
- Configuring environment variables securely.
- Configuring persistent storage for SQLite and ChromaDB or migrating to managed services.
- Configuring frontend-to-backend API connectivity.
- Enabling HTTPS.
- Adding monitoring and centralized logging.
- Performing load, performance and security testing.
- Configuring backups and recovery procedures.

A production deployment has not yet been verified. These steps are deployment considerations, not completed deployment claims.

## 15. Troubleshooting

### Python command not found

Verify Python installation:

```powershell
py -3.12 --version
```

### Dependency installation failure

Run:

```powershell
python -m pip install -r requirements.txt
```

### Gemini API errors

Check:
- API key configuration.
- Internet connectivity.
- Gemini model availability.
- API quota and service status.

### Streamlit port already in use

Start Streamlit using another port:

```powershell
python -m streamlit run frontend/app.py --server.port 8502
```

### FastAPI port already in use

Use another port:

```powershell
python -m uvicorn backend.main:app --reload --port 8001
```

### Database or vector database issues

Verify that the expected database and vector database directories exist and that the application has permission to access them.

## 16. Conclusion

This guide provides the setup and execution instructions for the Coursera Multimodal Intelligence Platform.

The application can be run locally using Streamlit and FastAPI with the configured AI and retrieval services.

Production hosting, infrastructure hardening and deployment verification remain separate activities.
