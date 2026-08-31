import { useState } from "react";

import LoadingSpinner from "../components/common/LoadingSpinner";
import ErrorMessage from "../components/common/ErrorMessage";

import { analyzeFile } from "../services/api";


function Files() {

    const [file, setFile] = useState(null);

    const [result, setResult] = useState(null);

    const [loading, setLoading] = useState(false);

    const [error, setError] = useState("");


    // ======================================================
    // FILE SELECTION
    // ======================================================

    const handleFileChange = (event) => {

        const selectedFile =
            event.target.files?.[0];

        setError("");
        setResult(null);

        if (!selectedFile) {
            setFile(null);
            return;
        }

        setFile(selectedFile);
    };


    // ======================================================
    // ANALYZE FILE
    // ======================================================

    const handleAnalyze = async () => {

        setError("");
        setResult(null);

        if (!file) {

            setError(
                "Please select a file first."
            );

            return;
        }

        setLoading(true);

        try {

            const response =
                await analyzeFile(file);

            setResult(response);

        } catch (err) {

            setError(
                err.message ||
                "File analysis failed."
            );

        } finally {

            setLoading(false);
        }
    };


    // ======================================================
    // CLEAR
    // ======================================================

    const handleClear = () => {

        setFile(null);
        setResult(null);
        setError("");

        const input =
            document.getElementById(
                "file-upload"
            );

        if (input) {
            input.value = "";
        }
    };


    // ======================================================
    // RESULT VALUE
    // ======================================================

    const renderValue = (value) => {

        if (
            value === null ||
            value === undefined
        ) {
            return "None";
        }

        if (typeof value === "object") {

            return (
                <pre>
                    {JSON.stringify(
                        value,
                        null,
                        2
                    )}
                </pre>
            );
        }

        return String(value);
    };


    // ======================================================
    // UI
    // ======================================================

    return (
        <div className="tool-page">

            {/* HEADER */}

            <div className="tool-page-header">

                <h1>File Analysis</h1>

                <p>
                    Analyze files for type signatures,
                    image metadata, and basic
                    steganography indicators.
                </p>

            </div>


            {/* UPLOAD CARD */}

            <div className="tool-card">

                <div className="input-group">

                    <label>
                        Select File
                    </label>

                    <input
                        id="file-upload"
                        type="file"
                        onChange={
                            handleFileChange
                        }
                    />

                </div>


                {/* SELECTED FILE */}

                {file && (

                    <div className="selected-file">

                        <span>
                            Selected file
                        </span>

                        <strong>
                            {file.name}
                        </strong>

                        <small>
                            {(
                                file.size / 1024
                            ).toFixed(2)} KB
                        </small>

                    </div>

                )}


                {/* ACTIONS */}

                <div className="tool-actions">

                    <button
                        className="primary-button"
                        onClick={handleAnalyze}
                        disabled={
                            loading ||
                            !file
                        }
                    >
                        {loading
                            ? "Analyzing..."
                            : "Analyze"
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
                <ErrorMessage
                    message={error}
                />
            )}


            {/* RESULT */}

            {!loading && result && (

                <div className="result-section">

                    <h2>Analysis Result</h2>

                    <div className="file-result">

                        {Object.entries(
                            result
                        ).map(
                            ([key, value]) => (

                                <div
                                    className="file-result-row"
                                    key={key}
                                >

                                    <span>
                                        {key}
                                    </span>

                                    <div>
                                        {renderValue(
                                            value
                                        )}
                                    </div>

                                </div>

                            )
                        )}

                    </div>

                </div>

            )}

        </div>
    );
}


export default Files;