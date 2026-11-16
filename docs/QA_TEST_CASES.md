
# QA Test Cases and Execution Report

## 1. Project Information

| Field | Details |
|---|---|
| Project | Coursera Multimodal Intelligence Platform |
| Testing Type | Functional, API, Integration, Security and Negative Testing |
| Testing Approach | Manual and API-based testing |
| Backend | FastAPI |
| Frontend | Streamlit |
| AI Integration | Gemini |
| Vector Database | ChromaDB |
| Relational Database | SQLite |
| Test Status | Development testing |

## 2. Testing Objectives

The objectives of testing are:

- Verify the functionality of the educator dashboard.
- Validate topic-level learning analytics.
- Verify multimodal evidence retrieval.
- Validate AI-generated responses and citations.
- Verify JWT authentication.
- Validate role-based access control.
- Verify asset permission synchronization.
- Validate human review workflows.
- Test API responses and error handling.
- Verify persistence of review records.

## 3. Test Environment

| Component | Environment |
|---|---|
| Operating System | Windows 11 |
| Programming Language | Python 3.12 |
| IDE | Visual Studio Code |
| Frontend | Streamlit |
| Backend | FastAPI |
| API Testing | Swagger UI |
| AI Model | Gemini |
| Vector Database | ChromaDB |
| Database | SQLite |

## 4. Test Cases

### 4.1 Application and Dashboard Testing

| Test Case ID | Test Scenario | Expected Result | Priority | Status |
|---|---|---|---|---|
| TC_001 | Launch Streamlit application | Application should load successfully | P0 | Pass |
| TC_002 | Open educator dashboard | Dashboard should display analytics | P0 | Pass |
| TC_003 | Verify total quiz attempts | Total attempts should display correctly | P1 | Pass |
| TC_004 | Verify learner comments count | Comment count should display correctly | P1 | Pass |
| TC_005 | Verify topic-level analytics | Topic performance should be displayed | P0 | Pass |
| TC_006 | Verify correct and incorrect attempts | Correct and incorrect counts should be displayed | P0 | Pass |
| TC_007 | Verify topic filtering | Selected topic data should be displayed | P1 | Pass |

### 4.2 Learning Analytics Testing

| Test Case ID | Test Scenario | Expected Result | Priority | Status |
|---|---|---|---|---|
| TC_008 | Verify while_loop analytics | 120 attempts and 80 incorrect attempts should be displayed | P0 | Pass |
| TC_009 | Verify while_loop incorrect percentage | Incorrect percentage should be 66.67% | P1 | Pass |
| TC_010 | Verify for_loop analytics | 120 attempts and 66 incorrect attempts should be displayed | P0 | Pass |
| TC_011 | Verify for_loop incorrect percentage | Incorrect percentage should be 55% | P1 | Pass |
| TC_012 | Verify learner comment association | Relevant comments should be available for topic analysis | P1 | Pass |

### 4.3 Multimodal Processing Testing

| Test Case ID | Test Scenario | Expected Result | Priority | Status |
|---|---|---|---|---|
| TC_013 | Extract video frames | Frames and metadata should be generated | P0 | Pass |
| TC_014 | Generate video transcript | Transcript segments should be generated | P0 | Pass |
| TC_015 | Verify transcript topic mapping | Transcript segments should be associated with relevant topics | P0 | Pass |
| TC_016 | Analyze selected video frames | Visual descriptions should be generated | P1 | Pass |
| TC_017 | Verify transcript segment identifiers | Transcript identifiers should be unique | P1 | Pass |
| TC_018 | Verify transcript metadata | Transcript text and topic metadata should be available | P1 | Pass |

### 4.4 Vector Database and RAG Testing

| Test Case ID | Test Scenario | Expected Result | Priority | Status |
|---|---|---|---|---|
| TC_019 | Verify ChromaDB collection | Evidence collection should be accessible | P0 | Pass |
| TC_020 | Verify evidence indexing | Learning evidence should be indexed | P0 | Pass |
| TC_021 | Search for_loop evidence | Relevant evidence should be retrieved | P0 | Pass |
| TC_022 | Search while_loop evidence | Relevant evidence should be retrieved | P0 | Pass |
| TC_023 | Submit an educator question | RAG pipeline should process the question | P0 | Pass |
| TC_024 | Verify Gemini response generation | AI-generated response should be returned | P0 | Pass |
| TC_025 | Verify evidence citations | Response should include supporting evidence references | P0 | Pass |
| TC_026 | Verify empty question handling | Empty or invalid questions should be rejected | P1 | Pass |

### 4.5 FastAPI Testing

| Test Case ID | Test Scenario | Expected Result | Priority | Status |
|---|---|---|---|---|
| TC_027 | GET /health | HTTP 200 | P0 | Pass |
| TC_028 | GET /api/topics | HTTP 200 | P0 | Pass |
| TC_029 | GET /api/topics/for_loop | HTTP 200 with topic analytics | P0 | Pass |
| TC_030 | GET /api/evidence/for_loop | HTTP 200 with evidence | P0 | Pass |
| TC_031 | POST /api/ask | HTTP 200 with AI response | P0 | Pass |
| TC_032 | GET /api/reviews | HTTP 200 with review history | P1 | Pass |
| TC_033 | Request an invalid topic | HTTP 404 | P1 | Pass |
| TC_034 | Submit an invalid short question | HTTP 422 | P1 | Pass |

### 4.6 Authentication and Authorization Testing

| Test Case ID | Test Scenario | Expected Result | Priority | Status |
|---|---|---|---|---|
| TC_035 | Login using valid educator credentials | JWT access token should be returned | P0 | Pass |
| TC_036 | Login using valid admin credentials | JWT access token should be returned | P0 | Pass |
| TC_037 | Access protected API with valid token | Request should be authorized | P0 | Pass |
| TC_038 | Access admin users endpoint as educator | HTTP 403 should be returned | P0 | Pass |
| TC_039 | Access admin endpoint as admin | Authorized request should succeed | P0 | Pass |
| TC_040 | Access protected endpoint without token | Request should be rejected | P0 | Not recorded |
| TC_041 | Access protected endpoint with invalid token | Request should be rejected | P0 | Not recorded |

### 4.7 Asset Permission Testing

| Test Case ID | Test Scenario | Expected Result | Priority | Status |
|---|---|---|---|---|
| TC_042 | Retrieve registered assets | Asset records should be returned | P1 | Pass |
| TC_043 | Retrieve processing jobs | Processing job records should be returned | P1 | Pass |
| TC_044 | Change asset access to restricted | Asset permission should be updated | P0 | Pass |
| TC_045 | Verify ChromaDB permission synchronization | Corresponding evidence metadata should be updated | P0 | Pass |
| TC_046 | Retrieve restricted evidence as asset owner | Owner should receive permitted evidence | P0 | Pass |
| TC_047 | Retrieve restricted evidence as another user | Restricted evidence should not be returned | P0 | Pass |
| TC_048 | Restore asset to internal access | Shared internal access should be restored | P0 | Pass |

### 4.8 Human Review Testing

| Test Case ID | Test Scenario | Expected Result | Priority | Status |
|---|---|---|---|---|
| TC_049 | Approve an AI-generated report | Approval should be saved | P0 | Pass |
| TC_050 | Request changes to a report | Change request should be saved | P0 | Pass |
| TC_051 | Reject an AI-generated report | Rejection should be saved | P0 | Pass |
| TC_052 | Add reviewer comments | Comments should be stored | P1 | Pass |
| TC_053 | Refresh review history | Previously saved review records should remain available | P0 | Pass |
| TC_054 | Verify review timestamp | Review timestamp should be displayed | P1 | Pass |

## 5. Test Execution Summary

The following summary reflects the development test results recorded during implementation.

| Metric | Count |
|---|---:|
| Test Cases Documented | 54 |
| Passed | 52 |
| Not Recorded | 2 |
| Failed | 0 |

**Important:** The two authentication negative scenarios are documented but their execution results were not recorded. The summary is based on the 54 scenarios listed above, not a complete independent regression or security audit.

## 6. Defect and Issue Management

Issues identified during testing should be documented with:

- Defect ID
- Module
- Description
- Steps to reproduce
- Expected result
- Actual result
- Severity
- Priority
- Status
- Screenshot or supporting evidence

No unverified defects are reported in this document.

## 7. Priority Definitions

| Priority | Description |
|---|---|
| P0 | Critical functionality or security issue |
| P1 | High-priority functionality issue |
| P2 | Medium-priority issue |
| P3 | Low-priority or cosmetic issue |

## 8. Testing Limitations

The current test execution is development-level validation.

The following testing activities are not yet established as completed:

- Full end-to-end regression across all workflows.
- Automated test suite execution and coverage reporting.
- Load and stress testing.
- Independent penetration testing.
- Production deployment testing.
- Cross-browser compatibility testing.
- Long-duration reliability testing.

## 9. QA Conclusion

The development testing performed so far confirms successful execution of important application workflows, including learning analytics, multimodal evidence retrieval, Gemini-based question answering, API operations, authentication, role-based access control, asset permission synchronization and human review.

The project has a working prototype with several verified functional and integration scenarios.

Additional regression, performance, security and deployment testing should be completed before production use.
