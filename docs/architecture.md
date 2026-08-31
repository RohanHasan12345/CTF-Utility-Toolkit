# CTF Utility Toolkit — Architecture

## 1. Overview

CTF Utility Toolkit is a self-hosted web application designed to provide common Capture The Flag (CTF) utilities in one place. The application separates deterministic cybersecurity utilities from AI-assisted features.

The system consists of:

- React/Vite frontend
- FastAPI backend
- OpenRouter-based AI service
- Local project resources such as wordlists
- Docker deployment configuration

## 2. High-Level Architecture

The application follows a frontend-backend architecture:

User
↓
React / Vite Frontend
↓
HTTP / JSON Requests
↓
FastAPI Backend
↓
├── Deterministic CTF Services
│   ├── Encoding
│   ├── Ciphers
│   ├── Hashes
│   ├── File Analysis
│   ├── JWT
│   ├── Numbers
│   └── Regex
│
└── AI Services
    └── OpenRouter
↓
JSON Response
↓
React / Vite Frontend
↓
User

## 3. Frontend

The frontend is built using React with Vite.

Main responsibilities:

- Provide the user interface for CTF tools
- Collect user input
- Send requests to the FastAPI backend
- Display results and errors
- Provide separate interfaces for deterministic and AI-assisted tools

The main frontend structure is:

- `src/pages/` — application pages
- `src/components/tools/` — individual CTF tool components
- `src/components/common/` — reusable UI components
- `src/components/layout/` — navigation and layout
- `src/services/api.js` — backend API communication

## 4. Backend

The backend uses Python and FastAPI.

Main responsibilities:

- Expose REST API endpoints
- Validate incoming requests
- Execute deterministic CTF operations
- Handle AI requests
- Return structured JSON responses
- Apply input validation and security controls

The backend is organized into:

- `app/api/routes/` — API endpoints
- `app/services/` — application logic
- `app/models/` — request and response models
- `app/core/` — configuration and security functionality

## 5. Deterministic Utility Services

The deterministic utilities do not require an LLM.

These include:

- Encoding and decoding
- Classical cipher operations
- Hash identification
- Local wordlist-based hash cracking
- File type detection
- EXIF metadata extraction
- Basic LSB steganography analysis
- JWT inspection
- Number base conversion
- Regex testing

These operations are implemented in dedicated service modules under:

`backend/app/services/`

This separation makes deterministic operations predictable, testable, and independent from the AI service.

## 6. AI Architecture

Four AI-assisted features are provided:

1. Cipher / Encoding Guesser
2. CTF Challenge Hint Assistant
3. Source Code / Script Explainer
4. Flag Format Sanity Checker

The frontend sends requests to the FastAPI AI routes.

The backend validates the input and passes it to the OpenRouter service.

The AI integration is isolated in:

`backend/app/services/openrouter_service.py`

The basic flow is:

Frontend
↓
FastAPI AI Route
↓
Input Validation
↓
OpenRouter Service
↓
OpenRouter API
↓
LLM Response
↓
FastAPI
↓
Frontend

## 7. API Communication

The frontend communicates with the backend through HTTP requests.

The frontend API wrapper is located at:

`frontend/src/services/api.js`

The backend exposes separate routes for different utility categories.

This separation makes the application easier to maintain and allows additional tools to be added without redesigning the entire system.

## 8. Testing Architecture

The backend contains automated tests under:

`backend/tests/`

The tests cover:

- API endpoints
- Encoding
- Ciphers
- File analysis
- Hash operations
- JWT inspection
- Number conversion
- OpenRouter integration
- Regex functionality

The current test suite contains 133 tests.

All 133 tests currently pass successfully.

## 9. Deployment Architecture

The project includes Docker configuration for deployment.

Docker Compose is used to manage the application's containerized services and provide a reproducible deployment environment.

## 10. Design Principle

The main architectural principle is separation of concerns:

- Frontend handles presentation
- FastAPI handles HTTP/API operations
- Service modules handle application logic
- OpenRouter service handles AI communication
- Tests verify backend behavior
- Docker provides reproducible deployment

This structure keeps the project modular, maintainable, and suitable for future extensions.