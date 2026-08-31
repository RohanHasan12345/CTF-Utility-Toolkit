import { useState } from "react";

import { encodingAPI } from "../../services/api";

import ResultBox from "../common/ResultBox";
import LoadingSpinner from "../common/LoadingSpinner";
import ErrorMessage from "../common/ErrorMessage";


function EncodingTool() {

    const [operation, setOperation] = useState("base64Encode");

    const [input, setInput] = useState("");

    const [result, setResult] = useState("");

    const [loading, setLoading] = useState(false);

    const [error, setError] = useState("");


    // ======================================================
    // OPERATIONS
    // ======================================================

    const operations = [
        {
            value: "base64Encode",
            label: "Base64 Encode",
        },
        {
            value: "base64Decode",
            label: "Base64 Decode",
        },
        {
            value: "base32Encode",
            label: "Base32 Encode",
        },
        {
            value: "base32Decode",
            label: "Base32 Decode",
        },
        {
            value: "hexEncode",
            label: "Hex Encode",
        },
        {
            value: "hexDecode",
            label: "Hex Decode",
        },
        {
            value: "urlEncode",
            label: "URL Encode",
        },
        {
            value: "urlDecode",
            label: "URL Decode",
        },
        {
            value: "binaryEncode",
            label: "ASCII → Binary",
        },
        {
            value: "binaryDecode",
            label: "Binary → ASCII",
        },
    ];


    // ======================================================
    // RUN ENCODING OPERATION
    // ======================================================

    const handleSubmit = async (event) => {

        event.preventDefault();

        setError("");
        setResult("");


        if (!input.trim()) {

            setError("Please enter some text.");

            return;
        }


        setLoading(true);


        try {

            const apiFunction = encodingAPI[operation];

            const response = await apiFunction(input);

            setResult(response.result);

        } catch (error) {

            setError(error.message);

        } finally {

            setLoading(false);
        }
    };


    // ======================================================
    // CLEAR
    // ======================================================

    const handleClear = () => {

        setInput("");
        setResult("");
        setError("");
    };


    return (
        <div className="tool-container">

            <div className="tool-header">

                <h2>Encoding & Decoding</h2>

                <p>
                    Encode and decode data using common CTF
                    encoding formats.
                </p>

            </div>


            <form
                className="tool-form"
                onSubmit={handleSubmit}
            >

                {/* Operation */}

                <div className="form-group">

                    <label htmlFor="encoding-operation">
                        Operation
                    </label>

                    <select
                        id="encoding-operation"
                        value={operation}
                        onChange={(event) => {
                            setOperation(event.target.value);
                            setResult("");
                            setError("");
                        }}
                    >

                        {operations.map((item) => (

                            <option
                                key={item.value}
                                value={item.value}
                            >
                                {item.label}
                            </option>

                        ))}

                    </select>

                </div>


                {/* Input */}

                <div className="form-group">

                    <label htmlFor="encoding-input">
                        Input
                    </label>

                    <textarea
                        id="encoding-input"
                        value={input}
                        onChange={(event) => {
                            setInput(event.target.value);
                            setError("");
                        }}
                        placeholder="Enter text here..."
                        rows={8}
                    />

                </div>


                {/* Buttons */}

                <div className="form-actions">

                    <button
                        type="submit"
                        className="primary-button"
                        disabled={loading}
                    >
                        {loading ? "Processing..." : "Run"}
                    </button>


                    <button
                        type="button"
                        className="secondary-button"
                        onClick={handleClear}
                    >
                        Clear
                    </button>

                </div>

            </form>


            {/* Loading */}

            {loading && <LoadingSpinner />}


            {/* Error */}

            <ErrorMessage message={error} />


            {/* Result */}

            {!loading && result && (
                <ResultBox
                    title="Result"
                    result={result}
                />
            )}

        </div>
    );
}


export default EncodingTool;