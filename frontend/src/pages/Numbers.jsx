import { useState } from "react";
import api from "../services/api";
import ResultBox from "../components/common/ResultBox";

function Numbers() {
    const [value, setValue] = useState("");
    const [fromBase, setFromBase] = useState("10");

    const [result, setResult] = useState(null);
    const [error, setError] = useState("");

    const [loading, setLoading] = useState(false);

    const handleConvert = async () => {
        if (!value.trim()) {
            setError("Please enter a number.");
            setResult(null);
            return;
        }

        setLoading(true);
        setError("");
        setResult(null);

        try {
            const response = await api.convertNumber(
                value,
                Number(fromBase)
            );

            setResult(response);
        } catch (err) {
            setError(err.message || "Conversion failed.");
        } finally {
            setLoading(false);
        }
    };

    const handleClear = () => {
        setValue("");
        setFromBase("10");
        setResult(null);
        setError("");
    };

    return (
        <div className="tool-page">

            <div className="tool-header">
                <h1>Number Converter</h1>

                <p>
                    Convert numbers between binary, octal,
                    decimal, and hexadecimal formats.
                </p>
            </div>


            <div className="tool-card">

                {/* INPUT NUMBER */}

                <div className="form-group">

                    <label>Input Number</label>

                    <input
                        type="text"
                        value={value}
                        onChange={(e) => setValue(e.target.value)}
                        placeholder="Enter a number..."
                    />

                </div>


                {/* SOURCE BASE */}

                <div className="form-group">

                    <label>Input Base</label>

                    <select
                        value={fromBase}
                        onChange={(e) => setFromBase(e.target.value)}
                    >
                        <option value="2">
                            Binary (Base 2)
                        </option>

                        <option value="8">
                            Octal (Base 8)
                        </option>

                        <option value="10">
                            Decimal (Base 10)
                        </option>

                        <option value="16">
                            Hexadecimal (Base 16)
                        </option>
                    </select>

                </div>


                {/* BUTTONS */}

                <div className="tool-actions">

                    <button
                        className="primary-button"
                        onClick={handleConvert}
                        disabled={loading}
                    >
                        {loading ? "Converting..." : "Convert"}
                    </button>

                    <button
                        className="secondary-button"
                        onClick={handleClear}
                    >
                        Clear
                    </button>

                </div>


                {/* ERROR */}

                {error && (
                    <div className="error-message">
                        {error}
                    </div>
                )}

            </div>


            {/* RESULT */}

            {result && (
                <div className="number-result">

                    <div className="result-box">

                        <div className="result-header">
                            <h3>Conversion Result</h3>
                        </div>


                        <div className="number-result-grid">

                            <div className="number-result-item">
                                <span>Input</span>
                                <strong>{result.input}</strong>
                            </div>

                            <div className="number-result-item">
                                <span>Input Base</span>
                                <strong>Base {result.from_base}</strong>
                            </div>

                            <div className="number-result-item">
                                <span>Decimal</span>
                                <strong>{result.decimal}</strong>
                            </div>

                            <div className="number-result-item">
                                <span>Binary</span>
                                <strong>{result.binary}</strong>
                            </div>

                            <div className="number-result-item">
                                <span>Octal</span>
                                <strong>{result.octal}</strong>
                            </div>

                            <div className="number-result-item">
                                <span>Hexadecimal</span>
                                <strong>{result.hexadecimal}</strong>
                            </div>

                        </div>

                    </div>

                </div>
            )}

        </div>
    );
}

export default Numbers;