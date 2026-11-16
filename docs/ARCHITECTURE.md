
# System Architecture Documentation

## 1. Project Overview

**Project Name:** Coursera Multimodal Intelligence Platform

The Coursera Multimodal Intelligence Platform is an AI-powered learning analytics and evidence retrieval system.

It processes multiple learning data sources, including:
- Course videos
- Video frames
- Transcripts
- PDF documents
- Quiz responses
- Learner comments
- Topic metadata

The platform combines data preprocessing, multimodal evidence indexing, Retrieval-Augmented Generation (RAG), Gemini AI and human review to help educators understand learner difficulties and make evidence-based decisions.

## 2. High-Level Architecture

The system consists of the following major layers:

1. Data Sources Layer
2. Data Ingestion and Preprocessing Layer
3. Multimodal Analysis Layer
4. Embedding and Vector Database Layer
5. Retrieval-Augmented Generation Layer
6. AI Response Generation Layer
7. Backend API Layer
8. Frontend Presentation Layer
9. Human Review and Feedback Layer
10. Security and Access Control Layer

## 3. Architecture Diagram

```mermaid
flowchart TD
    A["Learning Data Sources"]
    A1["Video Files"]
    A2["PDF Documents"]
    A3["Quiz Responses"]
    A4["Learner Comments"]
    A5["Course Metadata"]

    B["Data Ingestion and Preprocessing"]
    C["Video Frame Extraction"]
    D["Speech-to-Text Transcription"]
    E["Image and Frame Analysis"]
    F["Text and Quiz Analytics"]

    G["Unified Evidence Records"]
    H["Embedding Generation"]
    I[("ChromaDB Vector Database")]

    J["Permission-Aware Retrieval"]
    K["RAG Pipeline"]
    L["Gemini AI"]
    M["Grounded Answer and Citations"]

    N["FastAPI Backend"]
    O["Streamlit Frontend"]
    P["Educator Dashboard"]
    Q["Human Review Workflow"]
    R[("SQLite Review and Registry DB")]

    S["JWT Authentication and RBAC"]

    A --> B
    A1 --> C
    A1 --> D
    A1 --> E
    A2 --> B
    A3 --> F
    A4 --> F
    A5 --> B

    B --> C
    B --> F
    C --> G
    D --> G
    E --> G
    F --> G

    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M

    M --> N
    N --> O
    O --> P
    P --> Q
    Q --> R

    S --> N
    N --> R
```

## 4. Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Programming Language | Python | Application development |
| Frontend | Streamlit | Educator interface and dashboard |
| Backend | FastAPI | REST API services |
| AI Model | Google Gemini | AI-powered response generation and visual analysis |
| Embedding Model | Sentence Transformers | Text embedding generation |
| Vector Database | ChromaDB | Semantic evidence storage and retrieval |
| Relational Database | SQLite | Review, user and asset registry storage |
| Video Processing | OpenCV | Video frame extraction |
| Speech Recognition | Faster Whisper | Video transcription |
| Data Processing | Pandas | Dataset processing and analytics |
| Authentication | JWT | Secure API authentication |
| Password Security | Passlib and bcrypt | Password hashing |

## 5. Data Sources Layer

The platform uses multiple learning-related data sources.

### 5.1 Video Files

Course videos are used to extract:
- Video frames
- Frame timestamps
- Visual learning information
- Audio transcripts

### 5.2 PDF Documents

Course PDF files provide learning notes and supporting educational content.

### 5.3 Quiz Responses

Quiz response datasets provide information about:
- Total attempts
- Correct answers
- Incorrect answers
- Topic-level performance
- Learning difficulty

### 5.4 Learner Comments

Learner comments provide additional context about:
- Student questions
- Learning challenges
- Concept confusion
- Areas requiring educator attention

### 5.5 Course Metadata

Course metadata connects assets, topics and learning sequences.

## 6. Data Ingestion and Preprocessing

The ingestion and preprocessing layer prepares raw learning data for downstream processing.

Main responsibilities:
- Identify available source assets.
- Register assets and metadata.
- Validate supported input types.
- Extract and transform relevant content.
- Generate structured processing outputs.
- Maintain asset and processing job records.

The asset registry stores information about registered files and their processing status.

## 7. Multimodal Processing Layer

### 7.1 Video Frame Extraction

OpenCV extracts frames from course videos.

Each frame is associated with metadata such as:
- Video identifier
- Frame identifier
- Timestamp
- File location

### 7.2 Video Transcription

Faster Whisper converts video audio into text segments.

Transcript records contain:
- Segment identifier
- Start time
- End time
- Transcript text
- Topic mapping information

### 7.3 Visual Analysis

Gemini Vision analyzes selected video frames to generate descriptions of relevant visual content.

### 7.4 Learning Analytics

Pandas processes quiz responses, learner comments and course topic metadata to produce learning analytics.

## 8. Unified Evidence Layer

The platform organizes processed learning information into structured evidence records.

Evidence may include:
- Quiz analytics
- Video transcripts
- Video frames
- Visual analysis
- Learner comments
- Course documents

Evidence records maintain source information and relevant metadata to support retrieval and citations.

## 9. Embedding and Vector Database Layer

Sentence Transformers generates embeddings for searchable learning evidence.

ChromaDB stores the embeddings along with associated metadata.

Main responsibilities:
- Store vector embeddings.
- Perform semantic similarity searches.
- Filter evidence using metadata.
- Support permission-aware retrieval.
- Maintain source references for evidence citations.

The current indexed evidence collection contains 195 records.

## 10. Retrieval-Augmented Generation (RAG)

The RAG pipeline connects semantic retrieval with AI response generation.

### Processing flow

1. The educator submits a question.
2. The question is converted into an embedding.
3. ChromaDB searches for relevant evidence.
4. Metadata and access permissions are applied.
5. Relevant evidence is selected and ranked.
6. Evidence is provided to Gemini.
7. Gemini generates an evidence-grounded answer.
8. The response includes supporting evidence citations.

The RAG pipeline is designed to reduce unsupported answers by grounding responses in retrieved course information.

## 11. Backend API Layer

FastAPI provides REST endpoints for frontend and backend communication.

Main responsibilities:
- Authentication and authorization.
- Topic analytics.
- Evidence retrieval.
- AI question answering.
- Review history.
- User administration.
- Asset management.
- Processing job management.
- Asset permission updates.

The API exposes interactive documentation through Swagger UI and ReDoc.

## 12. Frontend Layer

Streamlit provides the educator-facing application.

Main modules include:

### 12.1 Educator Dashboard

Displays course analytics and topic-level learning performance.

### 12.2 Unified Educator Assistant

Allows educators to ask questions and retrieve supporting learning evidence.

### 12.3 Evidence Presentation

Displays supporting evidence and citations from different learning sources.

### 12.4 Human Review Interface

Allows educators to:
- Approve AI-generated reports.
- Request changes.
- Reject reports.
- Add reviewer comments.
- Review previously saved decisions.

## 13. Human Review and Feedback Layer

Human review provides an approval step before AI-generated outputs are used operationally.

The review workflow supports:
- Approve
- Request changes
- Reject

Review records are persisted in SQLite.

Stored information includes review decisions, reviewer comments and timestamps.

## 14. Security and Access Control

The platform implements authentication and role-based authorization.

### Authentication

JWT tokens are used to authenticate protected API requests.

### Authorization

The platform supports two roles:

| Role | Access |
|---|---|
| Educator | Learning analytics, evidence retrieval, AI assistance and review history |
| Admin | Educator permissions plus user administration, asset management and processing job management |

### Asset Permissions

Assets can have:
- Internal access
- Restricted access

Restricted evidence is filtered according to its owner permissions.

The platform synchronizes asset permission changes with ChromaDB evidence metadata.

## 15. Database Architecture

### SQLite

SQLite stores:
- User information
- Asset registry information
- Processing job information
- Human review records

### ChromaDB

ChromaDB stores:
- Evidence embeddings
- Evidence identifiers
- Source metadata
- Access-level metadata
- Ownership information

## 16. End-to-End Data Flow

The complete processing flow is:

1. Learning datasets and course media are provided.
2. Assets are registered.
3. Raw content is preprocessed.
4. Video frames are extracted.
5. Video audio is transcribed.
6. Selected frames are analyzed.
7. Quiz and learner comment analytics are generated.
8. Evidence records are created.
9. Embeddings are generated.
10. Evidence is indexed in ChromaDB.
11. An educator submits a question.
12. The RAG pipeline retrieves relevant evidence.
13. Gemini generates a grounded response.
14. The frontend displays the answer and citations.
15. The educator reviews the generated output.
16. Review decisions are saved in SQLite.

## 17. Current Implementation Status

| Component | Status |
|---|---|
| Data preprocessing | Implemented |
| Video frame extraction | Implemented |
| Video transcription | Implemented |
| Selected frame visual analysis | Implemented |
| Quiz analytics | Implemented |
| Learner comment processing | Implemented |
| ChromaDB evidence indexing | Implemented |
| Semantic retrieval | Implemented |
| Gemini RAG integration | Implemented |
| Evidence citations | Implemented |
| Streamlit dashboard | Implemented |
| FastAPI backend | Implemented |
| JWT authentication | Implemented |
| Role-based access control | Implemented |
| Asset registry | Implemented |
| Asset permission synchronization | Implemented |
| Human review workflow | Implemented |
| Production deployment | Pending |

## 18. Current Architecture Limitations

This implementation is an academic project prototype.

Further work is required before production deployment, including:
- Production-grade identity management.
- Centralized monitoring and alerting.
- Scalable database infrastructure.
- Automated backup and recovery.
- Comprehensive performance and security testing.
- Production hosting and deployment configuration.
- Stronger privacy, retention and audit controls.

## 19. Conclusion

The Coursera Multimodal Intelligence Platform combines multimodal data processing, semantic retrieval, generative AI, learning analytics and human review.

Its architecture connects Streamlit, FastAPI, Gemini, Sentence Transformers, ChromaDB and SQLite to support evidence-based educational insights.

The platform demonstrates an end-to-end prototype for converting learning content into searchable evidence and AI-assisted educator recommendations.
```


