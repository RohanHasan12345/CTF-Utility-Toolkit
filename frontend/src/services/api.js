
// ==========================================================
// CTF UTILITY TOOLKIT - FRONTEND API SERVICE
// ==========================================================
//
// This file contains all communication between the React
// frontend and the FastAPI backend.
//
// Backend:
//     http://127.0.0.1:8000
//
// Frontend:
//     http://localhost:5173
//
// ==========================================================


// ==========================================================
// API BASE URL
// ==========================================================

const API_BASE_URL = "http://127.0.0.1:8000";


// ==========================================================
// GENERIC POST REQUEST
// ==========================================================
//
// This helper sends JSON data to the FastAPI backend.
//
// It also handles:
// - HTTP errors
// - FastAPI validation errors
// - Normal JSON responses
//
// ==========================================================

async function postRequest(endpoint, data) {

    const response = await fetch(
        `${API_BASE_URL}${endpoint}`,
        {
            method: "POST",

            headers: {
                "Content-Type": "application/json",
                "Accept": "application/json",
            },

            body: JSON.stringify(data),
        }
    );


    // ------------------------------------------------------
    // HANDLE HTTP ERRORS
    // ------------------------------------------------------

    if (!response.ok) {

        let errorMessage = "Something went wrong.";

        try {

            const errorData = await response.json();

            if (errorData.detail) {

                // FastAPI validation errors normally return
                // an array of error objects.

                if (Array.isArray(errorData.detail)) {

                    errorMessage = errorData.detail
                        .map(error => error.msg)
                        .join(", ");

                } else {

                    errorMessage = errorData.detail;
                }
            }

        } catch {
            // Keep the default error message.
        }

        throw new Error(errorMessage);
    }


    // ------------------------------------------------------
    // RETURN JSON RESPONSE
    // ------------------------------------------------------

    return await response.json();
}



// ==========================================================
// HEALTH CHECK
// ==========================================================
//
// Used to check whether the FastAPI backend is running.
//
// GET:
//     /api/health
//
// ==========================================================

export async function checkBackendHealth() {

    const response = await fetch(
        `${API_BASE_URL}/api/health`
    );

    if (!response.ok) {
        throw new Error("Backend is not responding.");
    }

    return await response.json();
}



// ==========================================================
// ENCODING API
// ==========================================================

export const encodingAPI = {

    // ------------------------------------------------------
    // Base64
    // ------------------------------------------------------

    base64Encode: (text) =>
        postRequest(
            "/api/encoding/base64/encode",
            { text }
        ),

    base64Decode: (text) =>
        postRequest(
            "/api/encoding/base64/decode",
            { text }
        ),


    // ------------------------------------------------------
    // Base32
    // ------------------------------------------------------

    base32Encode: (text) =>
        postRequest(
            "/api/encoding/base32/encode",
            { text }
        ),

    base32Decode: (text) =>
        postRequest(
            "/api/encoding/base32/decode",
            { text }
        ),


    // ------------------------------------------------------
    // Hex
    // ------------------------------------------------------

    hexEncode: (text) =>
        postRequest(
            "/api/encoding/hex/encode",
            { text }
        ),

    hexDecode: (text) =>
        postRequest(
            "/api/encoding/hex/decode",
            { text }
        ),


    // ------------------------------------------------------
    // URL Encoding
    // ------------------------------------------------------

    urlEncode: (text) =>
        postRequest(
            "/api/encoding/url/encode",
            { text }
        ),

    urlDecode: (text) =>
        postRequest(
            "/api/encoding/url/decode",
            { text }
        ),


    // ------------------------------------------------------
    // ROT-N
    // ------------------------------------------------------

    rot: (text, rotation) =>
        postRequest(
            "/api/encoding/rot",
            {
                text,
                rotation,
            }
        ),


    // ------------------------------------------------------
    // ASCII → Binary
    // ------------------------------------------------------

    binaryEncode: (text) =>
        postRequest(
            "/api/encoding/binary/encode",
            { text }
        ),


    // ------------------------------------------------------
    // Binary → ASCII
    // ------------------------------------------------------

    binaryDecode: (text) =>
        postRequest(
            "/api/encoding/binary/decode",
            { text }
        ),
};



// ==========================================================
// CIPHER API
// ==========================================================


// ----------------------------------------------------------
// Caesar Cipher
// ----------------------------------------------------------

export async function caesarCipher(text, shift) {

    return postRequest(
        "/api/ciphers/caesar",
        {
            text,
            shift,
        }
    );
}


// ----------------------------------------------------------
// Caesar Bruteforce
// ----------------------------------------------------------

export async function caesarBruteforce(text) {

    return postRequest(
        "/api/ciphers/caesar/bruteforce",
        {
            text,
        }
    );
}


// ----------------------------------------------------------
// Vigenere Cipher
// ----------------------------------------------------------

export async function vigenereCipher(
    text,
    key,
    decrypt = false
) {

    return postRequest(
        "/api/ciphers/vigenere",
        {
            text,
            key,
            decrypt,
        }
    );
}


// ----------------------------------------------------------
// Atbash Cipher
// ----------------------------------------------------------

export async function atbashCipher(text) {

    return postRequest(
        "/api/ciphers/atbash",
        {
            text,
        }
    );
}


// ----------------------------------------------------------
// Substitution Cipher
// ----------------------------------------------------------

export async function substitutionCipher(
    text,
    key,
    decrypt = false
) {

    return postRequest(
        "/api/ciphers/substitution",
        {
            text,
            key,
            decrypt,
        }
    );
}



// ==========================================================
// NUMBER CONVERSION API
// ==========================================================

export async function convertNumber(
    value,
    fromBase
) {

    return postRequest(
        "/numbers/convert",
        {
            value,
            from_base: fromBase,
        }
    );
}



// ==========================================================
// HASH API
// ==========================================================


// ----------------------------------------------------------
// Hash Identification
// ----------------------------------------------------------

export async function identifyHash(hashValue) {

    return postRequest(
        "/api/hashes/identify",
        {
            hash_value: hashValue,
        }
    );
}


// ----------------------------------------------------------
// Hash Cracking
// ----------------------------------------------------------

export async function crackHash(
    hashValue,
    algorithm,
    wordlist,
    maxAttempts = 100000
) {

    return postRequest(
        "/api/hashes/crack",
        {
            hash_value: hashValue,
            algorithm,
            wordlist,
            max_attempts: maxAttempts,
        }
    );
}



// ==========================================================
// JWT API
// ==========================================================

export async function inspectJWT(token) {

    return postRequest(
        "/api/jwt/inspect",
        {
            token,
        }
    );
}



// ==========================================================
// FILE ANALYSIS API
// ==========================================================

export async function analyzeFile(file) {

    const formData = new FormData();

    formData.append("file", file);


    const response = await fetch(
        `${API_BASE_URL}/api/files/analyze`,
        {
            method: "POST",
            body: formData,
        }
    );


    // ------------------------------------------------------
    // HANDLE FILE ANALYSIS ERRORS
    // ------------------------------------------------------

    if (!response.ok) {

        let errorMessage = "File analysis failed.";

        try {

            const errorData = await response.json();

            if (errorData.detail) {

                if (Array.isArray(errorData.detail)) {

                    errorMessage = errorData.detail
                        .map(error => error.msg)
                        .join(", ");

                } else {

                    errorMessage = errorData.detail;
                }
            }

        } catch {
            // Keep default error message.
        }

        throw new Error(errorMessage);
    }


    return await response.json();
}



// ==========================================================
// REGEX API
// ==========================================================


// ----------------------------------------------------------
// Test Regex
// ----------------------------------------------------------

export async function testRegex(
    pattern,
    text,
    findAll = true
) {

    return postRequest(
        "/api/regex/test",
        {
            pattern,
            text,
            find_all: findAll,
        }
    );
}


// ----------------------------------------------------------
// Regex Presets
// ----------------------------------------------------------

export async function getRegexPresets() {

    const response = await fetch(
        `${API_BASE_URL}/api/regex/presets`
    );

    if (!response.ok) {

        throw new Error(
            "Unable to load Regex presets."
        );
    }

    return await response.json();
}



// ==========================================================
// AI API
// ==========================================================
//
// IMPORTANT:
//
// The backend does NOT have:
//
//     POST /api/ai/chat
//
// It has FOUR separate AI modes:
//
//     POST /api/ai/guess
//     POST /api/ai/hint
//     POST /api/ai/explain
//     POST /api/ai/flag-check
//
// Therefore the frontend must call the correct endpoint
// depending on which AI mode the user selects.
//
// ==========================================================


// ==========================================================
// 1. CIPHER / ENCODING GUESSER
// ==========================================================
//
// Backend:
//     POST /api/ai/guess
//
// Request:
//     {
//         input: "SGVsbG8="
//     }
//
// Response:
//     {
//         response: "..."
//     }
//
// ==========================================================

export async function guessCipherOrEncoding(input) {

    return postRequest(
        "/api/ai/guess",
        {
            input,
        }
    );
}



// ==========================================================
// 2. CTF CHALLENGE HINT ASSISTANT
// ==========================================================
//
// Backend:
//     POST /api/ai/hint
//
// Request:
//     {
//         category: "crypto",
//         description: "...",
//         hint_level: "nudge"
//     }
//
// Valid hint levels:
//
//     nudge
//     stronger
//     approach
//
// ==========================================================

export async function getChallengeHint(
    category,
    description,
    hintLevel = "nudge"
) {

    return postRequest(
        "/api/ai/hint",
        {
            category,
            description,
            hint_level: hintLevel,
        }
    );
}



// ==========================================================
// 3. SOURCE CODE / SCRIPT EXPLAINER
// ==========================================================
//
// Backend:
//     POST /api/ai/explain
//
// Request:
//     {
//         code: "print('hello')"
//     }
//
// ==========================================================

export async function explainCode(code) {

    return postRequest(
        "/api/ai/explain",
        {
            code,
        }
    );
}



// ==========================================================
// 4. FLAG FORMAT SANITY CHECKER
// ==========================================================
//
// Backend:
//     POST /api/ai/flag-check
//
// Request:
//     {
//         flag: "flag{example}",
//         expected_format: "flag{...}"
//     }
//
// expectedFormat is optional.
//
// ==========================================================

export async function checkFlagFormat(
    flag,
    expectedFormat = null
) {

    return postRequest(
        "/api/ai/flag-check",
        {
            flag,
            expected_format: expectedFormat,
        }
    );
}



// ==========================================================
// AI API OBJECT
// ==========================================================
//
// This groups all four AI features together.
//
// You can use:
//
//     aiAPI.guess(...)
//     aiAPI.hint(...)
//     aiAPI.explain(...)
//     aiAPI.flagCheck(...)
//
// ==========================================================

export const aiAPI = {

    // Cipher / Encoding Guesser
    guess: guessCipherOrEncoding,

    // CTF Challenge Hint Assistant
    hint: getChallengeHint,

    // Source Code / Script Explainer
    explain: explainCode,

    // Flag Format Sanity Checker
    flagCheck: checkFlagFormat,
};



// ==========================================================
// DEFAULT API OBJECT
// ==========================================================

const api = {

    // Backend
    checkBackendHealth,

    // Encoding
    encodingAPI,

    // Ciphers
    caesarCipher,
    caesarBruteforce,
    vigenereCipher,
    atbashCipher,
    substitutionCipher,

    // Numbers
    convertNumber,

    // Hashes
    identifyHash,
    crackHash,

    // JWT
    inspectJWT,

    // Files
    analyzeFile,

    // Regex
    testRegex,
    getRegexPresets,

    // AI
    aiAPI,
    guessCipherOrEncoding,
    getChallengeHint,
    explainCode,
    checkFlagFormat,
};


// ==========================================================
// DEFAULT EXPORT
// ==========================================================

export default api;

