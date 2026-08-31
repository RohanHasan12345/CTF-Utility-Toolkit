import { useEffect, useState } from "react";

import LoadingSpinner from "../components/common/LoadingSpinner";
import ErrorMessage from "../components/common/ErrorMessage";

import {
    testRegex,
    getRegexPresets,
} from "../services/api";


function Regex() {

    const [pattern, setPattern] = useState("");

    const [text, setText] = useState("");

    const [findAll, setFindAll] = useState(true);

    const [presets, setPresets] = useState({});

    const [selectedPreset, setSelectedPreset] = useState("");

    const [result, setResult] = useState(null);

    const [loading, setLoading] = useState(false);

    const [presetsLoading, setPresetsLoading] =
        useState(true);

    const [error, setError] = useState("");


    // ======================================================
    // LOAD PRESETS
    // ======================================================

    useEffect(() => {

        const loadPresets = async () => {

            try {

                const response =
                    await getRegexPresets();

                setPresets(
                    response.presets || {}
                );

            } catch (err) {

                setError(
                    err.message ||
                    "Unable to load Regex presets."
                );

            } finally {

                setPresetsLoading(false);
            }
        };

        loadPresets();

    }, []);


    // ======================================================
    // PRESET SELECTION
    // ======================================================

    const handlePresetChange = (event) => {

        const presetName =
            event.target.value;

        setSelectedPreset(presetName);
        setError("");
        setResult(null);

        if (!presetName) {
            return;
        }

        const preset =
            presets[presetName];

        if (!preset) {
            return;
        }

        // Support either:
        //
        // {
        //     "pattern": "..."
        // }
        //
        // or a direct string value.

        if (typeof preset === "string") {

            setPattern(preset);

        } else if (preset.pattern) {

            setPattern(
                preset.pattern
            );
        }
    };


    // ======================================================
    // RUN REGEX
    // ======================================================

    const handleRun = async () => {

        setError("");
        setResult(null);

        if (!pattern.trim()) {

            setError(
                "Please enter a Regex pattern."
            );

            return;
        }

        setLoading(true);

        try {

            const response =
                await testRegex(
                    pattern,
                    text,
                    findAll
                );

            setResult(response);

        } catch (err) {

            setError(
                err.message ||
                "Regex test failed."
            );

        } finally {

            setLoading(false);
        }
    };


    // ======================================================
    // CLEAR
    // ======================================================

    const handleClear = () => {

        setPattern("");
        setText("");
        setSelectedPreset("");
        setResult(null);
        setError("");
    };


    // ======================================================
    // UI
    // ======================================================

    return (
        <div className="tool-page">

            {/* ==================================================
                HEADER
            ================================================== */}

            <div className="tool-page-header">

                <h1>Regex Tester</h1>

                <p>
                    Test regular expressions against
                    text and quickly identify useful
                    CTF patterns.
                </p>

            </div>


            {/* ==================================================
                INPUT CARD
            ================================================== */}

            <div className="tool-card">

                {/* PRESETS */}

                <div className="input-group">

                    <label>
                        CTF Regex Preset
                    </label>

                    <select
                        value={selectedPreset}
                        onChange={
                            handlePresetChange
                        }
                        disabled={
                            presetsLoading ||
                            loading
                        }
                    >

                        <option value="">
                            Select a preset
                        </option>

                        {Object.keys(
                            presets
                        ).map((name) => (

                            <option
                                key={name}
                                value={name}
                            >
                                {name}
                            </option>

                        ))}

                    </select>

                </div>


                {/* PATTERN */}

                <div className="input-group">

                    <label>
                        Regex Pattern
                    </label>

                    <input
                        type="text"
                        value={pattern}
                        onChange={(event) =>
                            setPattern(
                                event.target.value
                            )
                        }
                        placeholder={
                            "flag\\{[^}]+\\}"
                        }
                        disabled={loading}
                    />

                </div>


                {/* TEXT */}

                <div className="input-group">

                    <label>
                        Text
                    </label>

                    <textarea
                        value={text}
                        onChange={(event) =>
                            setText(
                                event.target.value
                            )
                        }
                        placeholder={
                            "Enter text to search..."
                        }
                        rows={8}
                        disabled={loading}
                    />

                </div>


                {/* FIND ALL */}

                <label className="checkbox-row">

                    <input
                        type="checkbox"
                        checked={findAll}
                        onChange={(event) =>
                            setFindAll(
                                event.target.checked
                            )
                        }
                        disabled={loading}
                    />

                    <span>
                        Find all matches
                    </span>

                </label>


                {/* ACTIONS */}

                <div className="tool-actions">

                    <button
                        className="primary-button"
                        onClick={handleRun}
                        disabled={loading}
                    >
                        {loading
                            ? "Testing..."
                            : "Run"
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


            {/* ==================================================
                LOADING
            ================================================== */}

            {loading && (
                <LoadingSpinner />
            )}


            {/* ==================================================
                ERROR
            ================================================== */}

            {error && (
                <ErrorMessage
                    message={error}
                />
            )}


            {/* ==================================================
                RESULT
            ================================================== */}

            {!loading && result && (

                <div className="result-section">

                    <h2>Result</h2>


                    {/* SUMMARY */}

                    <div className="regex-summary">

                        <div className="regex-stat">

                            <span>
                                Pattern
                            </span>

                            <code>
                                {result.pattern}
                            </code>

                        </div>


                        <div className="regex-stat">

                            <span>
                                Matched
                            </span>

                            <strong
                                className={
                                    result.matched
                                        ? "match-success"
                                        : "match-none"
                                }
                            >
                                {result.matched
                                    ? "Yes"
                                    : "No"
                                }
                            </strong>

                        </div>


                        <div className="regex-stat">

                            <span>
                                Match Count
                            </span>

                            <strong>
                                {result.match_count}
                            </strong>

                        </div>

                    </div>


                    {/* MATCHES */}

                    {result.matches &&
                        result.matches.length > 0 && (

                        <div className="regex-matches">

                            <h3>
                                Matches
                            </h3>


                            {result.matches.map(
                                (match, index) => (

                                    <div
                                        className="regex-match"
                                        key={index}
                                    >

                                        <div className="regex-match-number">
                                            #{index + 1}
                                        </div>


                                        <div className="regex-match-content">

                                            <div>

                                                <span>
                                                    Text
                                                </span>

                                                <code>
                                                    {
                                                        match.text
                                                    }
                                                </code>

                                            </div>


                                            <div>

                                                <span>
                                                    Start
                                                </span>

                                                <strong>
                                                    {
                                                        match.start
                                                    }
                                                </strong>

                                            </div>


                                            <div>

                                                <span>
                                                    End
                                                </span>

                                                <strong>
                                                    {
                                                        match.end
                                                    }
                                                </strong>

                                            </div>

                                        </div>

                                    </div>

                                )
                            )}

                        </div>

                    )}


                    {/* NO MATCH */}

                    {!result.matched && (

                        <div className="regex-no-match">

                            No matches found.

                        </div>

                    )}

                </div>

            )}

        </div>
    );
}


export default Regex;