
# Coursera Multimodal Intelligence Platform

An AI-powered educational analytics platform that helps educators identify student learning difficulties, investigate supporting course evidence, and review AI-generated teaching recommendations.

Built using Python, Streamlit, FastAPI, Google Gemini, ChromaDB, SQLite, and Retrieval-Augmented Generation (RAG).

---

## 1. Project Overview

Online learning platforms generate educational data from several sources:

- Quiz attempts and scores
- Student comments and feedback
- Course videos and transcripts
- PDF lesson materials
- Video screenshots and frame descriptions

Reviewing these sources separately can make it difficult for educators to identify learning difficulties and decide where additional teaching support may be useful.

The Coursera Multimodal Intelligence Platform combines these sources into an educator-facing application.

Educators can:

1. Explore quiz performance and topic-level learning difficulties.
2. Ask questions about student learning challenges.
3. Retrieve relevant educational evidence from multiple modalities.
4. Generate AI-assisted teaching recommendations.
5. Review citations and source limitations.
6. Approve, reject, or request changes to generated reports.

The platform is developed as an educational and portfolio prototype.

---

## 2. Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| Frontend | Streamlit |
| REST API | FastAPI |
| Data processing | Pandas |
| Video processing | OpenCV |
| Speech transcription | Faster-Whisper |
| LLM and visual analysis | Google Gemini |
| Vector database | ChromaDB |
| Text embeddings | Sentence Transformers |
| PDF extraction | PyMuPDF |
| PowerPoint extraction | python-pptx |
| Authentication | JWT |
| Password hashing | Passlib / bcrypt |
| Relational database | SQLite |
| Retrieval architecture | Retrieval-Augmented Generation |
| API documentation | FastAPI Swagger / OpenAPI |

The project provides two application interfaces:

- **Streamlit:** Educator dashboard, AI assistant, analytics, and human review.
- **FastAPI:** REST API for authentication, topics, evidence retrieval, AI questions, asset management, processing jobs, and reviews.

Both interfaces use the project's Python backend capabilities.

---

## 3. Main Features

### 3.1 Learning Analytics Dashboard

Displays topic-level learning difficulties using quiz results and student feedback.

The dashboard helps educators examine where learners may need additional instructional support.

Example metrics include:

- Total quiz attempts
- Correct and incorrect answers
- Incorrect-answer percentage
- Topic-level performance
- Student feedback and comments

### 3.2 Multimodal Evidence Retrieval

Retrieves educational information from multiple modalities:

- Quiz analytics
- Learner comments
- Video transcript segments
- Extracted course documents
- Video frame descriptions

Evidence is indexed in a persistent ChromaDB collection.

The retrieval pipeline uses semantic search and metadata filtering to identify relevant educational evidence.

### 3.3 AI Educator Assistant

Uses Gemini and retrieved course evidence to produce:

- Key findings
- Student difficulty analysis
- Supporting evidence
- Suggested teaching improvements
- Limitations and uncertainties

The assistant uses retrieved evidence to support AI-generated educational reports.

### 3.4 Video Frame Analysis

Selected video frames are processed using Gemini Vision.

The resulting descriptions are indexed and associated with candidate video timestamps and approximate topic ranges.

Timestamp and topic assignments are provisional and should not be interpreted as manually verified ground truth.

### 3.5 Citation Validation

Generated reports contain evidence references.

The application checks whether cited evidence IDs correspond to retrieved records.

This validation detects missing or invalid citation IDs.

It does not independently prove that every cited claim is fully supported by its source.

### 3.6 Educator Review and Approval

Educators can review AI-generated insights and choose:

- Approve
- Request changes
- Reject

The application stores review decisions, comments, answers, evidence identifiers, and timestamps in SQLite.

Review history can be examined through the educator interface.

### 3.7 Authentication and Role-Based Access Control

The FastAPI backend implements JWT-based authentication.

The application supports:

- Educator accounts
- Administrator accounts
- Password hashing
- JWT access tokens
- Protected API endpoints
- Role-based authorization
- Active-user validation

Administrator functionality includes:

- User management
- Role updates
- User deactivation
- Asset permission management
- Processing-job management

### 3.8 Asset Management and Permission Synchronization

The asset registry maintains registered educational assets and processing-job information in SQLite.

Asset registration includes:

- Asset identification
- File metadata
- Supported file-type validation
- Checksum calculation
- Owner information
- Access-level information
- Processing-job creation

Supported access levels include internal and restricted.

Asset permission changes are synchronized with associated ChromaDB evidence metadata.

The synchronization process reports updated and unmapped evidence records.

### 3.9 FastAPI REST API

The FastAPI application exposes endpoints for:

- Authentication
- Topic analytics
- Evidence retrieval
- AI question answering
- Asset registration and management
- Asset permission updates
- Processing jobs
- Educator reviews
- Administrator operations

Interactive API documentation is available through Swagger UI.

---

## 4. System Architecture

The platform consists of data-processing pipelines, AI-powered evidence retrieval, a Streamlit educator interface, and a FastAPI REST API.

### 4.1 Architecture Flow

```text
                 EDUCATIONAL DATA SOURCES
                            |
             +--------------+--------------+
             |              |              |
           Videos         CSV Files       PDF Files
             |              |              |
             +--------------+--------------+
                            |
                            v
                  DATA PREPROCESSING
                            |
             +--------------+--------------+
             |              |              |
        Transcription   Frame Analysis   Analytics
             |              |              |
             +--------------+--------------+
                            |
                            v
                  EMBEDDING GENERATION
                            |
                            v
                       CHROMADB
                            |
                            v
                TOPIC-AWARE RETRIEVAL
                            |
                            v
                       GEMINI AI
                            |
                            v
                 CITATION VALIDATION
                            |
                 +----------+----------+
                 |                     |
                 v                     v
           STREAMLIT UI           FASTAPI BACKEND
           Educator Dashboard    REST API
           AI Assistant          JWT Authentication
           Human Review          Role-Based Access
                 |                     |
                 v                     v
           REVIEW STORE          BACKEND SERVICES
                 |               Asset Management
                 |               Evidence Retrieval
                 |               Processing Jobs
                 |                     |
                 +----------+----------+
                            |
                            v
                       SQLITE DB
                    Users / Assets /
                       Reviews
```

### 4.2 Main Architecture Components

**1. Data Sources**

Educational inputs include videos, quiz datasets, student comments, PDF lesson notes, and extracted video frames.

**2. Data Processing**

Processing pipelines prepare educational content, including:

- Video transcription
- Video frame extraction
- Visual analysis
- Quiz analytics
- Student comment processing
- PDF and PowerPoint text extraction

**3. Embedding Generation**

Text and extracted evidence are converted into vector embeddings using Sentence Transformers.

**4. Vector Database**

ChromaDB stores searchable educational evidence with associated metadata.

**5. Evidence Retrieval**

The RAG pipeline retrieves relevant evidence using semantic search, topic filtering, and permission-aware retrieval.

**6. Gemini AI**

Gemini generates educational findings and recommendations using retrieved evidence.

**7. Citation Validation**

The application checks whether generated evidence references correspond to available retrieved records.

**8. Streamlit Frontend**

Provides the educator dashboard, AI assistant, analytics, and review workflow.

**9. FastAPI Backend**

Provides REST endpoints for authentication, topics, evidence, AI questions, assets, processing jobs, reviews, and administrator operations.

**10. SQLite Database**

Stores application information such as user accounts, asset registry records, processing jobs, and educator reviews.

### 4.3 Authentication and Permission Flow

```text
User
 |
 v
FastAPI Login
 |
 v
Credential Validation
 |
 v
JWT Token Generation
 |
 v
Protected API Request
 |
 v
Token Verification
 |
 v
Active User and Role Validation
 |
 v
Permission-Aware Evidence Retrieval
 |
 v
Authorized Response
```

Administrator-only operations are protected by role-based authorization.

Restricted evidence is filtered according to the assigned owner.

---

## 5. Project Structure

The following is a representative project structure. Additional processing scripts, configuration files, and test utilities may also be present.

```text
coursera-intelligence-platform/
|
|-- ai/
|   |-- rag_pipeline.py
|   |-- citation_validator.py
|   |-- index_documents.py
|   |-- index_visual_analysis.py
|   |-- align_visual_evidence.py
|
|-- backend/
|   |-- main.py
|   |-- auth.py
|   |-- user_store.py
|   |-- asset_registry.py
|   |-- processing_service.py
|   |-- review_store.py
|
|-- frontend/
|   |-- app.py
|   |-- pages/
|       |-- 2_Unified_Educator_Assistant.py
|
|-- pipelines/
|   |-- extract_video_frames.py
|   |-- transcribe_video.py
|   |-- map_transcript_topics.py
|   |-- analyze_video_frames.py
|   |-- map_video_frames.py
|   |-- analyze_learning.py
|
|-- data/
|   |-- raw/
|   |   |-- transcripts/
|   |   |-- pdfs/
|   |
|   |-- processed/
|       |-- video_frames/
|       |-- video_analysis/
|
|-- vector_database/
|
|-- docs/
|
|-- requirements.txt
|-- .env
|-- .gitignore
|-- README.md
```

The project also contains individual Python test scripts for RAG retrieval, transcript integrity, API validation, authentication, and related functionality.

Generated databases, processed files, and source datasets may be stored locally and may not all be included in a public repository.

---

## 6. Example Use Case

An educator wants to investigate the question:

"Why are students struggling with Python while loops?"

The system:

1. Retrieves while-loop quiz performance.
2. Retrieves student comments about while loops.
3. Searches relevant course transcripts.
4. Searches available lesson documents.
5. Retrieves eligible visual descriptions from the video.
6. Generates an evidence-based AI report.
7. Validates evidence reference identifiers.
8. Presents the report for educator review.

In the current demonstration dataset, while loops have:

- 120 quiz attempts
- 80 incorrect attempts
- 66.67% incorrect-answer rate

These are figures from the demonstration dataset, not independently verified Coursera production analytics.

---

## 7. Installation

### 7.1 Requirements

- Windows, Linux, or macOS
- Python 3.12 recommended for the current development environment
- pip
- A Google Gemini API key
- Access to the project source code
- Required input datasets

Some dependencies may require a Python version compatible with their published wheels.

### 7.2 Clone the Repository

```powershell
git clone YOUR_GITHUB_REPOSITORY_URL
```

Move into the project directory:

```powershell
cd coursera-intelligence-platform
```

Replace the repository URL with your actual GitHub repository URL.

### 7.3 Create a Virtual Environment

```powershell
python -m venv .venv
```

Activate it in Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 7.4 Install Dependencies

```powershell
python -m pip install --upgrade pip
```

Install project dependencies:

```powershell
python -m pip install -r requirements.txt
```

### 7.5 Configure Environment Variables

Create a `.env` file in the project root.

Add the required configuration:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.1-flash-lite
JWT_SECRET_KEY=your_random_secret_key
```

Use the model name supported by your configured Gemini account and SDK.

Never publish actual API keys, JWT secrets, passwords, or other sensitive configuration values.

The `.env` file must be excluded from Git version control.

---

## 8. Data Preparation

The application requires processed educational evidence and a populated ChromaDB collection.

The project includes scripts for:

- Processing quiz and feedback data
- Transcribing video content
- Extracting video frames
- Analyzing selected video frames
- Extracting PDF and PowerPoint text
- Building vector embeddings
- Indexing multimodal evidence
- Mapping transcript segments to topics
- Mapping visual evidence to candidate topics

The current local prototype uses a sample Python tutorial video and demonstration educational datasets.

Some generated processing outputs and indexed records already exist in the development environment.

The original media files and generated data are not necessarily included in the public repository.

To reproduce the complete dataset, the required source files must be supplied and the ingestion pipelines rerun.

Avoid rerunning expensive video transcription and Gemini Vision processing unnecessarily when valid processed outputs already exist.

---

## 9. Running the Application

Run commands from the project root with the virtual environment activated.

### 9.1 Start the Streamlit Frontend

```powershell
python -m streamlit run frontend/app.py
```

Open the application:

```text
http://localhost:8501
```

If port 8501 is already occupied, Streamlit may use another available port.

Use the dashboard to explore course analytics.

Open the Unified Educator Assistant page to generate AI-assisted learning insights and manage educator reviews.

### 9.2 Start the FastAPI Backend

Open another PowerShell terminal in the project root.

Activate the virtual environment if it is not already active:

```powershell
.venv\Scripts\Activate.ps1
```

Start the API:

```powershell
python -m uvicorn backend.main:app --reload
```

The API runs locally at:

```text
http://127.0.0.1:8000
```

### 9.3 Open API Documentation

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

ReDoc:

```text
http://127.0.0.1:8000/redoc
```

OpenAPI JSON:

```text
http://127.0.0.1:8000/openapi.json
```

### 9.4 Health Check

```text
GET /health
```

The health endpoint can be used to check whether the API service is responding.

---

## 10. FastAPI Endpoint Documentation

The following endpoints are implemented in the current FastAPI application.

| Endpoint | Purpose |
|---|---|
| `GET /health` | API health check |
| `POST /api/login` | User authentication |
| `GET /api/topics` | Retrieve topic information |
| `GET /api/topics/{topic_id}` | Retrieve topic-specific analytics |
| `GET /api/evidence/{topic_id}` | Retrieve topic-related evidence |
| `POST /api/ask` | Ask an AI question |
| `GET /api/reviews` | Retrieve educator reviews |
| `GET /api/assets` | Retrieve registered assets |
| `POST /api/assets` | Register an asset |
| `PUT /api/assets/{asset_id}/permissions` | Update asset permissions |
| `GET /api/processing-jobs` | Retrieve processing jobs |
| `PUT /api/processing-jobs/{job_id}` | Update processing-job status |
| `GET /api/admin/users` | Administrator user management |
| `PUT /api/admin/users/{user_id}/role` | Update a user's role |
| `PUT /api/admin/users/{user_id}/deactivate` | Deactivate a user |

The exact request and response schemas can be inspected in the Swagger documentation.

### 10.1 Authentication

The login endpoint accepts user credentials and returns a JWT access token when authentication succeeds.

The token is used to access protected endpoints.

The backend validates the token and checks the active user and current role.

### 10.2 Authorization

The application supports educator and administrator roles.

Educators can access authorized learning and evidence functionality.

Administrator-only operations include user administration, role management, user deactivation, asset permission updates, and processing-job management.

The application prevents certain unsafe administrator operations, including self-deactivation and removal of the last active administrator.

### 10.3 Evidence Retrieval Permissions

Evidence records include access-level and ownership metadata.

The RAG retrieval pipeline applies permission filters before returning evidence to educators.

Internal evidence is available to authorized educators.

Restricted evidence is available only to its assigned owner.

Administrator access is governed by the administrator authorization logic.

---

## 11. Evaluation and QA Testing

The project includes targeted Python test scripts and manual API validation.

Testing areas include:

### 11.1 RAG Testing

- Topic filtering
- Semantic retrieval
- Evidence relevance
- Transcript integrity
- Transcript metadata
- Citation-ID validation
- Top-K validation
- Empty-question handling
- Invalid-topic handling

### 11.2 API Testing

- API health check
- User login
- Protected endpoint access
- Invalid authentication
- Topic retrieval
- Evidence retrieval
- AI question answering
- Review retrieval
- Invalid topic handling
- Invalid request validation

### 11.3 Authentication and RBAC Testing

- Educator login
- Administrator login
- JWT authentication
- Unauthorized endpoint access
- Administrator-only endpoint access
- Asset permission updates
- Restricted evidence access
- Non-owner evidence restriction
- Permission restoration

### 11.4 Permission Synchronization Test Results

The following RBAC scenario was executed against the local ChromaDB collection:

| Test | Expected Result | Actual Result | Status |
|---|---|---|---|
| Initial permission synchronization | No unmapped records | 0 unmapped | PASS |
| Restrict video asset | Associated records become restricted | 62 records updated | PASS |
| Owner retrieval | Owner can retrieve restricted evidence | Educator 1 retrieved transcript | PASS |
| Non-owner retrieval | Non-owner cannot retrieve restricted evidence | Educator 999 did not receive restricted transcript | PASS |
| Restore permissions | Records return to internal | 62 records restored | PASS |
| Final permission verification | No remaining restricted test records | 0 restricted records | PASS |

Final ChromaDB verification:

- Total indexed records: 195
- Remaining restricted test records: 0
- Unmapped records during synchronization: 0

These results demonstrate the tested permission scenarios. They do not represent exhaustive security testing.

### 11.5 Test Scripts

The project contains individual test scripts for areas including:

- Transcript integrity
- Transcript metadata
- Transcript relevance
- Semantic search
- Topic filtering
- Top-K validation
- Blank and empty question handling
- Invalid topic handling
- Gemini connectivity
- User authentication

Run individual test scripts from the project root using Python.

Example:

```powershell
python test_transcript_integrity.py
```

Use the actual script names available in the repository.

Manual API testing can also be performed through Swagger UI.

---

## 12. Current Prototype Status

The locally tested prototype includes:

- Quiz and learning difficulty analytics
- Multimodal evidence indexing
- Video transcript processing
- Video frame extraction and analysis
- Topic-aware retrieval
- Gemini-generated educational reports
- Evidence-ID validation
- Streamlit dashboard and educator interface
- SQLite educator review storage
- FastAPI REST endpoints
- JWT authentication
- Educator and administrator roles
- Role-based endpoint protection
- Asset registration and permission management
- ChromaDB permission synchronization
- Processing-job management
- Targeted RAG, API, and RBAC tests

The project has been tested in a local Windows development environment.

Additional improvements are needed before production use.

---

## 13. Limitations

### 13.1 Demonstration Data

Several inputs are synthetic or independently authored demonstration materials.

Results must not be presented as actual Coursera student outcomes.

### 13.2 Topic Alignment

Video topic ranges are approximate and can overlap.

Visual descriptions may inherit provisional topic labels.

### 13.3 Citation Grounding

The citation validator checks reference IDs.

It does not fully verify claim-level factual support.

### 13.4 Model Reliability

Gemini-generated descriptions and recommendations may contain errors or unsupported inferences.

Human review remains necessary.

### 13.5 Deployment

The current implementation is a locally tested prototype.

A complete production deployment has not yet been established.

Production-grade authentication hardening, infrastructure security, monitoring, privacy safeguards, scalability, backup, and operational controls require further work.

### 13.6 Data and Permissions

Permission synchronization has been tested against the existing local evidence collection.

Additional tests are required for larger datasets, concurrent permission updates, failure recovery, and complex ownership relationships.

---

## 14. Future Improvements

Potential improvements include:

- Human-reviewed answer evaluation
- Stronger claim-to-source grounding checks
- More precise video topic segmentation
- Real course datasets with appropriate permissions
- Multiple-course support
- Improved ingestion automation
- Enhanced monitoring and logging
- Production deployment
- More comprehensive security testing
- Improved retrieval relevance evaluation
- Better evidence freshness and update handling
- Automated regression testing

---

## 15. Intended Users

The primary intended users are:

- Educators
- Instructors
- Course administrators
- Instructional support teams
- Educational technology researchers

The platform supports educators' decision-making rather than automatically replacing human teaching judgment.

---

## 16. Project Purpose

This project demonstrates practical integration of:

- Data analytics
- Python data engineering
- Natural language processing
- Multimodal AI
- Retrieval-Augmented Generation
- Vector databases
- LLM API integration
- REST API development
- JWT authentication
- Role-based access control
- Human-in-the-loop review
- AI-assisted educational decision support

It is intended as a learning, demonstration, and portfolio project.

