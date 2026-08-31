import { useState } from "react";

import ResultBox from "../components/common/ResultBox";
import LoadingSpinner from "../components/common/LoadingSpinner";
import ErrorMessage from "../components/common/ErrorMessage";

import {
    identifyHash,
    crackHash,
} from "../services/api";


function Hashes() {

    // ======================================================
    // STATE
    // ======================================================

    const [operation, setOperation] = useState("identify");

    const [hashValue, setHashValue] = useState("");

    const [algorithm, setAlgorithm] = useState("MD5");

    const [wordlist, setWordlist] = useState("");

    const [maxAttempts, setMaxAttempts] = useState(100000);

    const [result, setResult] = useState(null);

    const [loading, setLoading] = useState(false);

    const [error, setError] = useState("");


    // ======================================================
    // RUN HASH OPERATION
    // ======================================================

    const handleRun = async () => {

        setError("");
        setResult(null);

        if (!hashValue.trim()) {
            setError("Please enter a hash.");
            return;
        }

        setLoading(true);

        try {

            if (operation === "identify") {

                const response = await identifyHash(
                    hashValue.trim()
                );

                setResult(response);

            } else {

                const words = wordlist
                    .split(/\r?\n/)
                    .map(word => word.trim())
                    .filter(Boolean);

                if (words.length === 0) {
                    setError(
                        "Please enter at least one word in the wordlist."
                    );
                    setLoading(false);
                    return;
                }

                const response = await crackHash(
                    hashValue.trim(),
                    algorithm,
                    words,
                    Number(maxAttempts)
                );

                setResult(response);
            }

        } catch (err) {

            setError(
                err.message || "Hash operation failed."
            );

        } finally {

            setLoading(false);
        }
    };


    // ======================================================
    // CLEAR
    // ======================================================

    const handleClear = () => {

        setHashValue("");
        setAlgorithm("MD5");
        setWordlist("");
        setMaxAttempts(100000);

        setResult(null);
        setError("");
    };


    // ======================================================
    // FORMAT IDENTIFICATION RESULT
    // ======================================================

    const renderIdentifyResult = () => {

        if (!result) {
            return null;
        }

        return (
            <div className="hash-result">

                <div className="hash-result-row">
                    <span>Input</span>
                    <strong>{result.input}</strong>
                </div>

                <div className="hash-result-row">
                    <span>Length</span>
                    <strong>{result.length}</strong>
                </div>

                <div className="hash-result-row">
                    <span>Hexadecimal</span>
                    <strong>
                        {result.is_hexadecimal ? "Yes" : "No"}
                    </strong>
                </div>

                <div className="hash-result-row">
                    <span>Possible Algorithms</span>

                    <strong>
                        {result.matches &&
                        result.matches.length > 0
                            ? result.matches
                                .map(match => match.algorithm)
                                .join(", ")
                            : "No matches found"
                        }
                    </strong>
                </div>

            </div>
        );
    };


    // ======================================================
    // FORMAT CRACK RESULT
    // ======================================================

    const renderCrackResult = () => {

        if (!result) {
            return null;
        }

        return (
            <div className="hash-result">

                <div className="hash-result-row">
                    <span>Algorithm</span>
                    <strong>{result.algorithm}</strong>
                </div>

                <div className="hash-result-row">
                    <span>Attempts</span>
                    <strong>{result.attempts}</strong>
                </div>

                <div className="hash-result-row">
                    <span>Status</span>

                    <strong>
                        {result.found
                            ? "Match Found"
                            : "No Match Found"
                        }
                    </strong>
                </div>

                <div className="hash-result-row">
                    <span>Plaintext</span>

                    <strong>
                        {result.found
                            ? result.plaintext
                            : "Not found"
                        }
                    </strong>
                </div>

            </div>
        );
    };


    // ======================================================
    // UI
    // ======================================================

    return (
        <div className="tool-page">

            {/* PAGE HEADER */}

            <div className="tool-page-header">

                <h1>Hash Tools</h1>

                <p>
                    Identify hash algorithms and perform
                    local wordlist-based hash cracking.
                </p>

            </div>


            {/* OPERATION SELECTOR */}

            <div className="operation-tabs">

                <button
                    className={
                        operation === "identify"
                            ? "operation-tab active"
                            : "operation-tab"
                    }
                    onClick={() => {
                        setOperation("identify");
                        setResult(null);
                        setError("");
                    }}
                >
                    Identify Hash
                </button>


                <button
                    className={
                        operation === "crack"
                            ? "operation-tab active"
                            : "operation-tab"
                    }
                    onClick={() => {
                        setOperation("crack");
                        setResult(null);
                        setError("");
                    }}
                >
                    Crack Hash
                </button>

            </div>


            {/* INPUT */}

            <div className="tool-card">

                <div className="input-group">

                    <label>
                        Hash
                    </label>

                    <textarea
                        value={hashValue}
                        onChange={(event) =>
                            setHashValue(event.target.value)
                        }
                        placeholder="Enter hash value..."
                        rows={4}
                    />

                </div>


                {/* CRACKING OPTIONS */}

                {operation === "crack" && (
                    <>

                        <div className="input-group">

                            <label>
                                Algorithm
                            </label>

                            <select
                                value={algorithm}
                                onChange={(event) =>
                                    setAlgorithm(event.target.value)
                                }
                            >

                                <option value="MD5">
                                    MD5
                                </option>

                                <option value="SHA-1">
                                    SHA-1
                                </option>

                                <option value="SHA-224">
                                    SHA-224
                                </option>

                                <option value="SHA-256">
                                    SHA-256
                                </option>

                                <option value="SHA-384">
                                    SHA-384
                                </option>

                                <option value="SHA-512">
                                    SHA-512
                                </option>

                            </select>

                        </div>


                        <div className="input-group">

                            <label>
                                Wordlist
                            </label>

                            <textarea
                                value={wordlist}
                                onChange={(event) =>
                                    setWordlist(event.target.value)
                                }
                                placeholder={
                                    "Enter one candidate per line...\n" +
                                    "admin\n" +
                                    "password\n" +
                                    "hello"
                                }
                                rows={8}
                            />

                        </div>


                        <div className="input-group">

                            <label>
                                Maximum Attempts
                            </label>

                            <input
                                type="number"
                                min="1"
                                max="100000"
                                value={maxAttempts}
                                onChange={(event) =>
                                    setMaxAttempts(event.target.value)
                                }
                            />

                        </div>

                    </>
                )}


                {/* BUTTONS */}

                <div className="tool-actions">

                    <button
                        className="primary-button"
                        onClick={handleRun}
                        disabled={loading}
                    >
                        {loading ? "Running..." : "Run"}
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

                    {operation === "identify"
                        ? renderIdentifyResult()
                        : renderCrackResult()
                    }

                </div>
            )}

        </div>
    );
}


export default Hashes;