# CTF Utility Toolkit — Design Decisions

## 1. Backend: FastAPI

FastAPI was selected for the backend because it is lightweight, fast, and well suited for building REST APIs with Python.

Python also provides a strong ecosystem for cybersecurity, cryptography, file analysis, hashing, and automation tasks.

FastAPI provides:

- Simple API route development
- Request validation
- JSON-based API responses
- Automatic API documentation
- Asynchronous support

## 2. Frontend: React with Vite

React with Vite was selected for the frontend because it provides a lightweight and responsive way to build a single-page application.

React allows the different CTF utilities to use reusable components, while Vite provides a fast development and build workflow.

## 3. Separation of Deterministic and AI Features

The project separates deterministic utilities from AI-assisted utilities.

Deterministic operations such as Base64 decoding, hashing, JWT inspection, and number conversion produce predictable results and do not require an LLM.

AI is used where reasoning or interpretation provides additional value.

This makes the core cybersecurity utilities reliable and reduces unnecessary AI usage.

## 4. OpenRouter for AI Integration

OpenRouter is used as the AI provider for the current implementation.

The AI service is isolated in:

`backend/app/services/openrouter_service.py`

The frontend does not communicate directly with OpenRouter. AI requests are handled by the FastAPI backend.

This keeps the API key on the backend and makes it easier to change the AI provider or model in the future.

## 5. Four AI-Assisted Features

The application uses AI for four tasks:

### Cipher / Encoding Guesser

The LLM analyzes unknown text and suggests likely encoding or cipher types.

### CTF Challenge Hint Assistant

The LLM generates graduated hints instead of immediately revealing a complete solution.

### Source Code / Script Explainer

The LLM explains source code, scripts, and CTF-related snippets in plain language.

### Flag Format Sanity Checker

The LLM checks candidate flags for common formatting problems and possible mistakes.

## 6. Input Validation

User input is treated as untrusted.

The backend validates incoming data before processing it or sending it to the AI service.

Input size limits are also used to reduce excessive resource consumption.

## 7. Local Deterministic Processing

Hash cracking uses local wordlists rather than external rainbow-table services.

This keeps the deterministic cracking operation under the application's control and avoids unnecessary external dependencies.

## 8. Docker

Docker was selected to make deployment reproducible.

The application can be packaged together with its dependencies so that it can run consistently across different environments.

Docker Compose is used to manage the containerized application services.

## 9. Testing

Automated backend tests were created to verify the application's core functionality.

The current test suite contains 133 tests covering the major backend services and API behavior.

Current result:

`133 passed`

## 10. Maintainability

The project separates:

- API routes
- Service logic
- Request and response models
- Frontend pages
- Frontend components
- AI integration
- Tests

This modular structure makes the project easier to maintain and extend.

## 11. Future Extensibility

The architecture allows additional CTF utilities to be added without significantly changing the existing application.

Possible future extensions include:

- Additional cipher solvers
- More file-analysis techniques
- More hash algorithms
- Additional AI-assisted analysis
- More CTF-specific regex presets
- Local LLM deployment using Ollama