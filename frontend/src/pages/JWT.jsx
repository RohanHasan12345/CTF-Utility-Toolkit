import { useState } from "react";

import LoadingSpinner from "../components/common/LoadingSpinner";
import ErrorMessage from "../components/common/ErrorMessage";

import { inspectJWT } from "../services/api";


function JWT() {

    const [token, setToken] = useState("");

    const [result, setResult] = useState(null);

    const [loading, setLoading] = useState(false);

    const [error, setError] = useState("");


    // ======================================================
    // INSPECT JWT
    // ======================================================

    const handleRun = async () => {

        setError("");
        setResult(null);

        if (!token.trim()) {
            setError("Please enter a JWT token.");
            return;
        }

        setLoading(true);

        try {

            const response = await inspectJWT(
                token.trim()
            );

            setResult(response);

        } catch (err) {

            setError(
                err.message || "JWT inspection failed."
            );

        } finally {

            setLoading(false);
        }
    };


    // ======================================================
    // CLEAR
    // ======================================================

    const handleClear = () => {

        setToken("");
        setResult(null);
        setError("");
    };


    // ======================================================
    // RESULT
    // ======================================================

    const renderValue = (value) => {

        if (value === null || value === undefined) {
            return "None";
        }

        if (typeof value === "object") {
            return JSON.stringify(value, null, 2);
        }

        return String(value);
    };


    const renderResult = () => {

        if (!result) {
            return null;
        }

        return (
            <div className="jwt-result">

                {Object.entries(result).map(
                    ([key, value]) => (

                        <div
                            className="jwt-result-row"
                            key={key}
                        >

                            <span>
                                {key}
                            </span>

                            <pre>
                                {renderValue(value)}
                            </pre>

                        </div>
                    )
                )}

            </div>
        );
    };


    // ======================================================
    // UI
    // ======================================================

    return (
        <div className="tool-page">

            {/* HEADER */}

            <div className="tool-page-header">

                <h1>JWT Inspector</h1>

                <p>
                    Decode and inspect JSON Web Token
                    header and payload information.
                </p>

            </div>


            {/* INPUT CARD */}

            <div className="tool-card">

                <div className="input-group">

                    <label>
                        JWT Token
                    </label>

                    <textarea
                        value={token}
                        onChange={(event) =>
                            setToken(event.target.value)
                        }
                        placeholder="Paste JWT token here..."
                        rows={7}
                    />

                </div>


                {/* ACTIONS */}

                <div className="tool-actions">

                    <button
                        className="primary-button"
                        onClick={handleRun}
                        disabled={loading}
                    >
                        {loading
                            ? "Inspecting..."
                            : "Inspect"
                        }
                    </button>


                    <button
                        className="secondary-button"
                        onClick={handleClear}
                        disabled={loading}
                    >
                        Clear
                    </button>

                </div>

            </div>


            {/* LOADING */}

            {loading && (
                <LoadingSpinner />
            )}


            {/* ERROR */}

            {error && (
                <ErrorMessage message={error} />
            )}


            {/* RESULT */}

            {!loading && result && (

                <div className="result-section">

                    <h2>Result</h2>

                    {renderResult()}

                </div>

            )}

        </div>
    );
}


export default JWT;