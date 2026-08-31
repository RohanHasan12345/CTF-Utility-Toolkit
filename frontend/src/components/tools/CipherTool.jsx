import { useState } from "react";
import {
    caesarCipher,
    caesarBruteforce,
    vigenereCipher,
    atbashCipher,
    substitutionCipher,
} from "../../services/api";

import ResultBox from "../common/ResultBox";
import LoadingSpinner from "../common/LoadingSpinner";
import ErrorMessage from "../common/ErrorMessage";

function CipherTool() {

    const [cipher, setCipher] = useState("caesar");

    const [text, setText] = useState("");
    const [shift, setShift] = useState(3);
    const [key, setKey] = useState("");

    const [decrypt, setDecrypt] = useState(false);

    const [result, setResult] = useState(null);
    const [error, setError] = useState("");

    const [loading, setLoading] = useState(false);


    const runCipher = async () => {

        if (!text.trim()) {
            setError("Please enter some text.");
            setResult(null);
            return;
        }

        setLoading(true);
        setError("");
        setResult(null);

        try {

            let response;

            switch (cipher) {

                case "caesar":

                    response = await caesarCipher(
                        text,
                        Number(shift)
                    );

                    break;


                case "bruteforce":

                    response = await caesarBruteforce(
                        text
                    );

                    break;


                case "vigenere":

                    if (!key.trim()) {
                        throw new Error(
                            "Please enter a Vigenere key."
                        );
                    }

                    response = await vigenereCipher(
                        text,
                        key,
                        decrypt
                    );

                    break;


                case "atbash":

                    response = await atbashCipher(
                        text
                    );

                    break;


                case "substitution":

                    if (!key.trim()) {
                        throw new Error(
                            "Please enter a substitution key."
                        );
                    }

                    response = await substitutionCipher(
                        text,
                        key,
                        decrypt
                    );

                    break;


                default:
                    throw new Error("Unknown cipher.");
            }


            setResult(response);

        } catch (err) {

            setError(
                err.message || "Something went wrong."
            );

        } finally {

            setLoading(false);
        }
    };


    const clearAll = () => {

        setText("");
        setKey("");
        setShift(3);
        setDecrypt(false);
        setResult(null);
        setError("");
    };


    return (
        <div className="tool-container">

            {/* =================================================
                CIPHER SELECTOR
            ================================================= */}

            <div className="tool-panel">

                <div className="tool-panel-title">
                    Cipher
                </div>

                <div className="operation-buttons">

                    <button
                        className={
                            cipher === "caesar"
                                ? "operation-button active"
                                : "operation-button"
                        }
                        onClick={() => {
                            setCipher("caesar");
                            setResult(null);
                            setError("");
                        }}
                    >
                        Caesar
                    </button>


                    <button
                        className={
                            cipher === "bruteforce"
                                ? "operation-button active"
                                : "operation-button"
                        }
                        onClick={() => {
                            setCipher("bruteforce");
                            setResult(null);
                            setError("");
                        }}
                    >
                        Caesar Bruteforce
                    </button>


                    <button
                        className={
                            cipher === "vigenere"
                                ? "operation-button active"
                                : "operation-button"
                        }
                        onClick={() => {
                            setCipher("vigenere");
                            setResult(null);
                            setError("");
                        }}
                    >
                        Vigenere
                    </button>


                    <button
                        className={
                            cipher === "atbash"
                                ? "operation-button active"
                                : "operation-button"
                        }
                        onClick={() => {
                            setCipher("atbash");
                            setResult(null);
                            setError("");
                        }}
                    >
                        Atbash
                    </button>


                    <button
                        className={
                            cipher === "substitution"
                                ? "operation-button active"
                                : "operation-button"
                        }
                        onClick={() => {
                            setCipher("substitution");
                            setResult(null);
                            setError("");
                        }}
                    >
                        Substitution
                    </button>

                </div>

            </div>


            {/* =================================================
                INPUT
            ================================================= */}

            <div className="tool-panel">

                <div className="tool-panel-title">
                    Input
                </div>


                <textarea
                    className="tool-textarea"
                    placeholder="Enter text..."
                    value={text}
                    onChange={(event) =>
                        setText(event.target.value)
                    }
                />


                {/* =================================================
                    CAESAR OPTIONS
                ================================================= */}

                {cipher === "caesar" && (

                    <div className="tool-options">

                        <label>
                            Shift
                        </label>

                        <input
                            className="tool-input"
                            type="number"
                            min="0"
                            max="25"
                            value={shift}
                            onChange={(event) =>
                                setShift(event.target.value)
                            }
                        />

                    </div>

                )}


                {/* =================================================
                    VIGENERE OPTIONS
                ================================================= */}

                {cipher === "vigenere" && (

                    <div className="tool-options">

                        <label>
                            Key
                        </label>

                        <input
                            className="tool-input"
                            type="text"
                            placeholder="Enter key..."
                            value={key}
                            onChange={(event) =>
                                setKey(event.target.value)
                            }
                        />


                        <label className="checkbox-option">

                            <input
                                type="checkbox"
                                checked={decrypt}
                                onChange={(event) =>
                                    setDecrypt(
                                        event.target.checked
                                    )
                                }
                            />

                            Decrypt

                        </label>

                    </div>

                )}


                {/* =================================================
                    SUBSTITUTION OPTIONS
                ================================================= */}

                {cipher === "substitution" && (

                    <div className="tool-options">

                        <label>
                            Key
                        </label>

                        <input
                            className="tool-input"
                            type="text"
                            placeholder="Enter substitution key..."
                            value={key}
                            onChange={(event) =>
                                setKey(event.target.value)
                            }
                        />


                        <label className="checkbox-option">

                            <input
                                type="checkbox"
                                checked={decrypt}
                                onChange={(event) =>
                                    setDecrypt(
                                        event.target.checked
                                    )
                                }
                            />

                            Decrypt

                        </label>

                    </div>

                )}


                {/* =================================================
                    ACTION BUTTONS
                ================================================= */}

                <div className="tool-actions">

                    <button
                        className="primary-button"
                        onClick={runCipher}
                        disabled={loading}
                    >
                        {loading
                            ? "Running..."
                            : "Run"
                        }
                    </button>


                    <button
                        className="secondary-button"
                        onClick={clearAll}
                    >
                        Clear
                    </button>

                </div>

            </div>


            {/* =================================================
                LOADING
            ================================================= */}

            {loading && (
                <LoadingSpinner />
            )}


            {/* =================================================
                ERROR
            ================================================= */}

            {error && (
                <ErrorMessage message={error} />
            )}


            {/* =================================================
                RESULT
            ================================================= */}

            {result && !loading && (
                <ResultBox result={result} />
            )}

        </div>
    );
}

export default CipherTool;