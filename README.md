# CTF Utility Toolkit

A self-hosted web-based **Capture The Flag (CTF) cybersecurity utility toolkit** designed to provide commonly used encoding, cryptography, hashing, file analysis, JWT, regex, number conversion, and AI-assisted utilities in one place.

The project is designed for CTF competitions, cybersecurity learning, and authorized security-testing environments.

---

## Features

### Encoding & Decoding

* Base64 encode/decode
* Base32 encode/decode
* Hex encode/decode
* URL encode/decode
* ROT13 / ROT-N
* Binary / ASCII conversion

### Classical Ciphers

* Caesar cipher
* Caesar brute-force
* Vigenère cipher
* Atbash
* Substitution cipher

### Hash Utilities

* Hash identification
* Common hash formats
* Local wordlist-based hash cracking helper
* MD5
* SHA-1
* SHA-256
* Other SHA-family hashes

### File Analysis

* File magic-byte detection
* EXIF metadata extraction
* Basic image steganography checks
* LSB-related analysis

### JWT

* JWT token inspection
* Header decoding
* Payload decoding
* Token structure analysis

### Regex

* Regular expression testing
* Common CTF regex presets
* Flag-format matching

### Number Conversion

* Binary
* Decimal
* Hexadecimal
* Octal
* Base conversion utilities

### AI-Assisted Features

The project also includes AI-powered functionality using **OpenRouter**.

AI features are separated from the deterministic cybersecurity utilities.

Planned/implemented AI capabilities include:

1. **Cipher / Encoding Guesser**

   * Analyzes an unknown string.
   * Suggests possible encodings or classical cipher types.
   * Helps determine which deterministic tool should be attempted.

2. **CTF Challenge Hint Assistant**

   * Accepts a CTF challenge description.
   * Provides graduated hints.
   * Designed to assist learning without directly revealing the flag.

3. **Source Code / Script Explainer**

   * Analyzes pasted source code or scripts.
   * Explains the code in understandable language.
   * Useful for reversing and pwn-style challenges.

4. **Flag Format Sanity Checker**

   * Reviews a candidate flag.
   * Checks common flag-format conventions.
   * Identifies possible formatting or typo problems.

---

# Architecture

The application follows a frontend/backend architecture:

```text
                    ┌─────────────────────┐
                    │      Frontend       │
                    │   React + Vite      │
                    └──────────┬──────────┘
                               │
                               │ HTTP / REST API
                               ▼
                    ┌─────────────────────┐
                    │       Backend       │
                    │       FastAPI       │
                    └───────┬───────┬─────┘
                            │       │
               Deterministic│       │AI requests
                   tools     │       │
                            ▼       ▼
                    ┌──────────┐  ┌────────────┐
                    │ CTF      │  │ OpenRouter │
                    │ Utilities│  │    LLM     │
                    └──────────┘  └────────────┘
```

The deterministic tools do not require an LLM.

AI functionality is isolated in the AI-related backend routes/services.

---

# Technology Stack

## Frontend

* React
* Vite
* JavaScript
* CSS

## Backend

* Python
* FastAPI
* Uvicorn

## AI

* OpenRouter API
* Configurable LLM model through environment variables

## Deployment

* Docker
* Docker Compose

---

# Project Structure

```text
CTF-Utility-Toolkit/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   ├── services/
│   │   └── main.py
│   │
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   └── services/
│   │
│   ├── package.json
│   ├── Dockerfile
│   └── vite.config.js
│
├── screenshots/
├── wordlists/
│
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

---

# Running the Project

## Requirements

Install:

* Docker Desktop
* Git

The application can then be started using Docker Compose.

```bash
docker compose up --build
```

After the containers start, access the frontend through the configured frontend port.

The FastAPI backend provides API endpoints under `/api`.

---

# Environment Variables

AI functionality uses OpenRouter.

Create a `.env` file based on `.env.example`.

Example:

```env
OPENROUTER_API_KEY=your_api_key_here
OPENROUTER_MODEL=your_selected_model
```

The `.env` file must **not** be committed to GitHub.

Only `.env.example` should be uploaded.

---

# Security Considerations

Because this application processes untrusted CTF input, input validation and resource control are important.

Important considerations include:

* Validate user input before processing.
* Limit request sizes.
* Avoid executing uploaded files or pasted code.
* Keep file-processing operations isolated.
* Use local wordlists for hash-cracking functionality.
* Do not expose secret API keys in frontend code.
* Store API credentials in environment variables.
* Protect AI endpoints against excessive requests.
* Treat pasted challenge descriptions and source code as untrusted data.
* Consider prompt-injection attacks against AI-powered functionality.
* Do not allow the LLM to execute commands on the host system.
* Do not expose unnecessary backend services publicly.

This application is intended for **CTF competitions, education, and authorized security testing only**.

---

# Deterministic Tools vs AI Tools

A major design decision is separating deterministic cybersecurity operations from AI-assisted operations.

## Deterministic

These operations use normal algorithms and libraries:

* Base64
* Base32
* Hex
* URL encoding
* Caesar
* Vigenère
* Atbash
* Hash identification
* Hash cracking
* JWT decoding
* Regex testing
* Number conversion
* File analysis

These tools provide predictable and reproducible results.

## AI-Assisted

The LLM is used where reasoning or interpretation is useful:

* Identifying possible encoding/cipher types
* Providing CTF hints
* Explaining source code
* Checking candidate flag formatting

The AI is therefore an assistant rather than the underlying implementation of the core cryptographic utilities.

---

# OpenRouter

The AI integration uses **OpenRouter** as the LLM gateway.

The backend communicates with OpenRouter and sends the user's request to the configured model.

The frontend never directly exposes the OpenRouter API key.

The selected model can be changed through environment configuration without changing the frontend.

---

# Docker Deployment

Docker Compose is used to provide a consistent deployment environment.

The project is separated into containerized services such as:

```text
Frontend
   │
   ▼
Backend
   │
   ▼
OpenRouter
```

The deterministic tools continue to operate independently of the AI service.

---

# Testing

The backend APIs can be tested through:

* The web interface
* FastAPI Swagger documentation
* Browser developer tools
* Docker logs

FastAPI documentation is available at:

```text
/docs
```

when the backend is running.

Docker logs can be viewed using:

```bash
docker compose logs backend
```

or:

```bash
docker compose logs -f backend
```

---

# Current API Categories

The backend currently contains routes for:

```text
/api/encoding
/api/ciphers
/api/hashes
/api/files
/api/jwt
/api/regex
/numbers
/api/ai
```

---

# Limitations

The toolkit is intentionally lightweight and focuses on common CTF workflows.

Possible future improvements include:

* More cipher types
* Advanced steganography detection
* PCAP analysis
* DNS/recon utilities
* More hash formats
* Larger configurable wordlists
* Automatic multi-step decoding
* More AI-assisted analysis
* Challenge history
* Exportable analysis reports
* User authentication
* Rate limiting
* More advanced file forensics

---

# Project Purpose

This project was developed as part of an internship/university task to demonstrate:

* Full-stack web development
* REST API development
* Python/FastAPI
* React frontend development
* Cybersecurity utility implementation
* Docker containerization
* AI integration
* Secure handling of untrusted input
* Practical software architecture

---

# License

This project is intended for educational and authorized cybersecurity use.
