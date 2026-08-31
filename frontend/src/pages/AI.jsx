
import { useState } from "react";
import ReactMarkdown from "react-markdown";
import api from "../services/api";


// ==========================================================
// CTF UTILITY TOOLKIT - AI ASSISTANT PAGE
// ==========================================================
//
// This page provides FOUR AI-assisted CTF tools:
//
// 1. Cipher / Encoding Guesser
// 2. CTF Challenge Hint Assistant
// 3. Source Code / Script Explainer
// 4. Flag Format Sanity Checker
//
// Each mode communicates with a different FastAPI endpoint.
//
// ==========================================================


function AI() {

    // ======================================================
    // CURRENT AI MODE
    // ======================================================

    const [mode, setMode] = useState("guess");


    // ======================================================
    // FORM STATES
    // ======================================================

    // Cipher / Encoding Guesser
    const [guessInput, setGuessInput] = useState("");


    // Challenge Hint Assistant
    const [category, setCategory] = useState("crypto");
    const [challengeDescription, setChallengeDescription] = useState("");
    const [hintLevel, setHintLevel] = useState("nudge");


    // Code Explainer
    const [code, setCode] = useState("");


    // Flag Checker
    const [flag, setFlag] = useState("");
    const [expectedFormat, setExpectedFormat] = useState("");


    // ======================================================
    // RESPONSE / ERROR / LOADING
    // ======================================================

    const [response, setResponse] = useState("");
    const [error, setError] = useState("");
    const [loading, setLoading] = useState(false);


    // ======================================================
    // MODE INFORMATION
    // ======================================================

    const modes = [
        {
            id: "guess",
            title: "Cipher / Encoding Guesser",
            description:
                "Analyze unknown text and identify likely encodings or classical ciphers.",
        },
        {
            id: "hint",
            title: "CTF Challenge Hint",
            description:
                "Get graduated hints for a CTF challenge without immediately revealing the flag.",
        },
        {
            id: "explain",
            title: "Code / Script Explainer",
            description:
                "Understand source code, scripts, commands, and CTF-related snippets.",
        },
        {
            id: "flag",
            title: "Flag Format Checker",
            description:
                "Check a candidate flag for obvious formatting problems.",
        },
    ];


    // ======================================================
    // HANDLE AI REQUEST
    // ======================================================

    const handleSend = async () => {

        setError("");
        setResponse("");


        // --------------------------------------------------
        // CIPHER / ENCODING GUESSER
        // --------------------------------------------------

        if (mode === "guess") {

            if (!guessInput.trim()) {

                setError("Please enter some text to analyze.");
                return;
            }

            setLoading(true);

            try {

                const result =
                    await api.guessCipherOrEncoding(
                        guessInput
                    );

                setResponse(result.response);

            } catch (err) {

                setError(
                    err.message ||
                    "Cipher / encoding analysis failed."
                );

            } finally {

                setLoading(false);
            }

            return;
        }


        // --------------------------------------------------
        // CTF CHALLENGE HINT
        // --------------------------------------------------

        if (mode === "hint") {

            if (!category.trim()) {

                setError("Please enter a challenge category.");
                return;
            }

            if (!challengeDescription.trim()) {

                setError(
                    "Please enter the challenge description."
                );

                return;
            }

            setLoading(true);

            try {

                const result =
                    await api.getChallengeHint(
                        category,
                        challengeDescription,
                        hintLevel
                    );

                setResponse(result.response);

            } catch (err) {

                setError(
                    err.message ||
                    "Unable to generate challenge hint."
                );

            } finally {

                setLoading(false);
            }

            return;
        }


        // --------------------------------------------------
        // CODE / SCRIPT EXPLAINER
        // --------------------------------------------------

        if (mode === "explain") {

            if (!code.trim()) {

                setError(
                    "Please paste some code or a script."
                );

                return;
            }

            setLoading(true);

            try {

                const result =
                    await api.explainCode(code);

                setResponse(result.response);

            } catch (err) {

                setError(
                    err.message ||
                    "Unable to explain the code."
                );

            } finally {

                setLoading(false);
            }

            return;
        }


        // --------------------------------------------------
        // FLAG FORMAT CHECKER
        // --------------------------------------------------

        if (mode === "flag") {

            if (!flag.trim()) {

                setError(
                    "Please enter a candidate flag."
                );

                return;
            }

            setLoading(true);

            try {

                const result =
                    await api.checkFlagFormat(
                        flag,
                        expectedFormat.trim()
                            ? expectedFormat
                            : null
                    );

                setResponse(result.response);

            } catch (err) {

                setError(
                    err.message ||
                    "Unable to check flag format."
                );

            } finally {

                setLoading(false);
            }
        }
    };


    // ======================================================
    // CHANGE AI MODE
    // ======================================================

    const handleModeChange = (newMode) => {

        setMode(newMode);

        // Clear previous result/error when changing tools.
        setResponse("");
        setError("");
    };


    // ======================================================
    // CLEAR CURRENT TOOL
    // ======================================================

    const handleClear = () => {

        setGuessInput("");

        setCategory("crypto");
        setChallengeDescription("");
        setHintLevel("nudge");

        setCode("");

        setFlag("");
        setExpectedFormat("");

        setResponse("");
        setError("");
    };


    // ======================================================
    // GET CURRENT MODE INFORMATION
    // ======================================================

    const currentMode =
        modes.find((item) => item.id === mode);


    // ======================================================
    // RENDER
    // ======================================================

    return (
        <div className="tool-page">

            {/* ==================================================
                PAGE HEADER
            ================================================== */}

            <div className="tool-header">

                <h1>CTF AI Assistant</h1>

                <p>
                    AI-assisted tools for CTF analysis,
                    challenge hints, code explanation,
                    and flag format checking.
                </p>

            </div>


            {/* ==================================================
                AI MODE SELECTOR
            ================================================== */}

            <div className="tool-card">

                <div className="form-group">

                    <label>AI Mode</label>

                    <div className="ai-mode-grid">

                        {modes.map((item) => (

                            <button
                                key={item.id}
                                type="button"
                                className={
                                    `ai-mode-button ${
                                        mode === item.id
                                            ? "active"
                                            : ""
                                    }`
                                }
                                onClick={() =>
                                    handleModeChange(item.id)
                                }
                            >

                                <strong>
                                    {item.title}
                                </strong>

                                <span>
                                    {item.description}
                                </span>

                            </button>

                        ))}

                    </div>

                </div>

            </div>


            {/* ==================================================
                CURRENT MODE
            ================================================== */}

            <div className="tool-card">

                <div className="form-group">

                    <h2>
                        {currentMode?.title}
                    </h2>

                    <p>
                        {currentMode?.description}
                    </p>

                </div>


                {/* ==================================================
                    MODE 1 - CIPHER / ENCODING GUESSER
                ================================================== */}

                {mode === "guess" && (

                    <div className="form-group">

                        <label>
                            Unknown Text
                        </label>

                        <textarea
                            value={guessInput}
                            onChange={(e) =>
                                setGuessInput(e.target.value)
                            }
                            placeholder={
                                "Paste an unknown encoded or encrypted string here..."
                            }
                            rows={8}
                        />

                        <small>
                            Example: SGVsbG8gV29ybGQ=
                        </small>

                    </div>

                )}


                {/* ==================================================
                    MODE 2 - CTF CHALLENGE HINT
                ================================================== */}

                {mode === "hint" && (

                    <>

                        <div className="form-group">

                            <label>
                                Challenge Category
                            </label>

                            <select
                                value={category}
                                onChange={(e) =>
                                    setCategory(e.target.value)
                                }
                            >

                                <option value="crypto">
                                    Crypto
                                </option>

                                <option value="web">
                                    Web
                                </option>

                                <option value="forensics">
                                    Forensics
                                </option>

                                <option value="reverse engineering">
                                    Reverse Engineering
                                </option>

                                <option value="pwn">
                                    Pwn
                                </option>

                                <option value="misc">
                                    Misc
                                </option>

                                <option value="osint">
                                    OSINT
                                </option>

                            </select>

                        </div>


                        <div className="form-group">

                            <label>
                                Hint Level
                            </label>

                            <select
                                value={hintLevel}
                                onChange={(e) =>
                                    setHintLevel(e.target.value)
                                }
                            >

                                <option value="nudge">
                                    Nudge
                                </option>

                                <option value="stronger">
                                    Stronger Hint
                                </option>

                                <option value="approach">
                                    Approach
                                </option>

                            </select>

                        </div>


                        <div className="form-group">

                            <label>
                                Challenge Description
                            </label>

                            <textarea
                                value={challengeDescription}
                                onChange={(e) =>
                                    setChallengeDescription(
                                        e.target.value
                                    )
                                }
                                placeholder={
                                    "Paste the CTF challenge description here..."
                                }
                                rows={10}
                            />

                        </div>

                    </>

                )}


                {/* ==================================================
                    MODE 3 - CODE / SCRIPT EXPLAINER
                ================================================== */}

                {mode === "explain" && (

                    <div className="form-group">

                        <label>
                            Source Code / Script
                        </label>

                        <textarea
                            value={code}
                            onChange={(e) =>
                                setCode(e.target.value)
                            }
                            placeholder={
                                "Paste Python, JavaScript, Bash, C/C++, exploit code, or another script here..."
                            }
                            rows={14}
                            className="code-input"
                        />

                    </div>

                )}


                {/* ==================================================
                    MODE 4 - FLAG FORMAT CHECKER
                ================================================== */}

                {mode === "flag" && (

                    <>

                        <div className="form-group">

                            <label>
                                Candidate Flag
                            </label>

                            <input
                                type="text"
                                value={flag}
                                onChange={(e) =>
                                    setFlag(e.target.value)
                                }
                                placeholder="flag{example}"
                            />

                        </div>


                        <div className="form-group">

                            <label>
                                Expected Format
                                <span>
                                    {" "} (Optional)
                                </span>
                            </label>

                            <input
                                type="text"
                                value={expectedFormat}
                                onChange={(e) =>
                                    setExpectedFormat(
                                        e.target.value
                                    )
                                }
                                placeholder="flag{...}"
                            />

                        </div>

                    </>

                )}


                {/* ==================================================
                    ACTION BUTTONS
                ================================================== */}

                <div className="tool-actions">

                    <button
                        className="primary-button"
                        onClick={handleSend}
                        disabled={loading}
                    >

                        {loading
                            ? "Thinking..."
                            : "Ask AI"}

                    </button>


                    <button
                        className="secondary-button"
                        onClick={handleClear}
                        disabled={loading}
                    >

                        Clear

                    </button>

                </div>


                {/* ==================================================
                    ERROR MESSAGE
                ================================================== */}

                {error && (

                    <div className="error-message">
                        {error}
                    </div>

                )}

            </div>


            {/* ==================================================
                AI RESPONSE
            ================================================== */}

            {response && (

                <div className="result-box ai-result">

                    <div className="result-header">

                        <h3>
                            AI Response
                        </h3>

                    </div>


                    <div className="ai-response">

                        <ReactMarkdown
                            components={{

                                table: ({ children }) => (

                                    <div className="ai-table-wrapper">

                                        <table>
                                            {children}
                                        </table>

                                    </div>

                                ),

                            }}
                        >

                            {response}

                        </ReactMarkdown>

                    </div>

                </div>

            )}

        </div>
    );
}


export default AI;

