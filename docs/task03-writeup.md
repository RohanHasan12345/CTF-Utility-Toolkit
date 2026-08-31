# Task 03 — CTF Utility Toolkit

## Design, Security, Limitations and Future Extensions

### 1. Design Decisions

The CTF Utility Toolkit was designed as a lightweight web-based "Swiss Army knife" for common Capture The Flag (CTF) activities. The main goal was to provide frequently used cybersecurity utilities in one self-hosted application instead of requiring users to switch between multiple online tools.

The application uses a **React/Vite frontend** and a **Python FastAPI backend**. React was selected because it provides a simple way to build a responsive single-page interface with reusable components, while FastAPI was selected for the backend because it provides a lightweight, high-performance Python framework with straightforward API development, request validation, and automatic API documentation.

The application separates deterministic cybersecurity utilities from AI-assisted functionality. Deterministic operations such as encoding, decoding, cipher operations, hashing, file analysis, JWT inspection, regular-expression testing, and number conversion are implemented as normal backend services. This makes these operations predictable, fast, and independent of an AI model.

The toolkit includes encoding and decoding utilities such as Base64, Base32, Hex, URL encoding, ROT variants, and Binary/ASCII conversion. Classical cipher functionality includes Caesar, Vigenère, Atbash, and related cipher operations. Other utilities include hash identification and wordlist-based cracking, file analysis, JWT inspection, regex testing with CTF-oriented presets, and number-base conversion.

AI functionality is separated into its own service layer and is accessed through **OpenRouter**. The AI features provide capabilities where language understanding and reasoning are useful rather than replacing deterministic algorithms. These features include a cipher/encoding guesser, CTF challenge hint assistant, source-code/script explainer, and flag-format sanity checker.

The selected OpenRouter model is configured through environment variables rather than being hardcoded into the application. This makes it possible to change the model without modifying the source code. The API key is also stored in an environment file and excluded from version control.

The entire application is Dockerized using Dockerfiles and Docker Compose. This provides a consistent way to run the frontend and backend and makes the project easier to deploy and demonstrate on another machine.

### 2. Security Considerations

Because this application is intended for cybersecurity and CTF usage, all user-provided input is treated as untrusted data. Backend request models and validation are used to restrict invalid or excessively large input where appropriate.

A major security consideration is the AI-backed functionality. User-provided challenge descriptions, source code, scripts, and other text may contain malicious or intentionally misleading instructions. Such content can attempt to perform **prompt injection**, where text inside the user's input tries to override the AI's intended instructions. The AI service therefore treats submitted challenge material as data to be analyzed rather than as trusted system instructions.

The OpenRouter API key is never intended to be stored in source code. The project provides an `.env.example` file containing placeholder configuration, while the real `.env` file is excluded through `.gitignore`. This prevents accidental publication of credentials to GitHub.

The toolkit also avoids depending on external cracking or rainbow-table services. Hash-cracking functionality uses local wordlists, keeping the operation under the user's control and reducing unnecessary external data exposure.

Resource consumption is another consideration. File-processing, hashing, wordlist operations, and AI requests can potentially consume significant CPU, memory, or processing time. In a production deployment, additional controls such as request size limits, execution timeouts, rate limiting, authentication, and stronger container resource limits could be applied.

The application should also be deployed only in trusted environments when exposed beyond the local machine. CORS configuration, API access controls, container isolation, logging, and secret management should be reviewed before exposing the application to an untrusted network.

### 3. Limitations

The toolkit is intended as a practical CTF utility rather than a complete replacement for mature security platforms such as CyberChef or specialized forensic and penetration-testing tools.

The AI features depend on the availability and capabilities of the configured OpenRouter model. AI-generated explanations and suggestions may be incorrect, incomplete, or inconsistent, so users should verify important results using deterministic tools or manual analysis.

Hash cracking is limited by the supplied local wordlists and computational resources. It does not attempt to provide universal password recovery.

File analysis currently focuses on basic CTF-oriented checks rather than comprehensive digital forensics. Similarly, the regex, JWT, cipher, and encoding tools focus on common CTF requirements rather than every possible format or cryptographic algorithm.

The application also requires appropriate configuration of the OpenRouter credentials for AI functionality. Without valid AI configuration, the deterministic utilities can still operate independently, but AI-assisted features will not function.

### 4. Future Extensions

Possible future improvements include adding more encoding formats, modern and custom cipher implementations, additional hash algorithms, stronger file and steganography analysis, archive analysis, DNS and network utilities, and additional CTF-specific reconnaissance helpers.

The AI system could also be extended with better structured outputs, confidence scores for cipher/encoding detection, configurable hint levels, improved prompt-injection defenses, and model selection based on the task.

Additional security improvements could include authentication, per-user rate limiting, stronger input-size restrictions, sandboxed file processing, container resource limits, audit logging, and configurable API access policies.

A future version could also support multiple local or remote model providers through a common abstraction layer, allowing the AI backend to be changed without modifying the frontend or individual AI tools.

Overall, the current implementation provides a practical foundation for a self-hosted CTF toolkit while maintaining a clear separation between reliable deterministic utilities and AI-assisted analysis.
