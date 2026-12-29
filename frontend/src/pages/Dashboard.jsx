import { useLocation, useNavigate } from "react-router-dom";

function Dashboard({ setActivePage }) {

        // Access the challenge information passed from Competition.jsx.
        const location = useLocation();
        const navigate = useNavigate();

        const selectedChallenge = location.state?.challenge;
        const selectedCompetition = location.state?.competition;
        const machineInstanceId = location.state?.machineInstanceId;
    const tools = [
        {
            id: "encoding",
            name: "Encoding",
            description: "Base64, Base32, Hex, URL, ROT and Binary conversions.",
        },
        {
            id: "ciphers",
            name: "Ciphers",
            description: "Caesar, Vigenere, Atbash and Substitution ciphers.",
        },
        {
            id: "hashes",
            name: "Hashes",
            description: "Identify hash types and perform local wordlist cracking.",
        },
        {
            id: "files",
            name: "File Analysis",
            description: "Inspect file signatures, metadata and LSB indicators.",
        },
        {
            id: "jwt",
            name: "JWT Inspector",
            description: "Decode and inspect JWT headers, payloads and claims.",
        },
        {
            id: "regex",
            name: "Regex Tester",
            description: "Search text using regular expressions and CTF presets.",
        },
        {
            id: "numbers",
            name: "Number Converter",
            description: "Convert values between binary, decimal, octal and hexadecimal.",
        },
        {
            id: "ai",
            name: "AI Assistant",
            description: "Get CTF-focused cybersecurity explanations and guidance.",
        },
    ];


    return (
        <section className="dashboard">

            {/* ==================================================
                HERO
            ================================================== */}

            <div className="dashboard-hero">

                <div className="dashboard-hero-content">

                    <div className="dashboard-label">
                        CTF UTILITY TOOLKIT
                    </div>

                    <h1>
                        Your Cybersecurity
                        <span> Swiss Army Knife.</span>
                    </h1>

                    <p>
                        A self-hosted collection of practical utilities
                        for solving Capture The Flag challenges,
                        analyzing data and learning cybersecurity.
                    </p>

                    <button
                        className="dashboard-primary-button"
                        onClick={() => setActivePage("encoding")}
                    >
                        Start Using Toolkit
                    </button>

                </div>


                <div className="dashboard-terminal">

                    <div className="terminal-header">
                        <span>CTF_TOOLKIT</span>
                        <span className="terminal-status">
                            ● ONLINE
                        </span>
                    </div>

                    <div className="terminal-body">

                        <div>
                            <span className="terminal-prompt">$</span>
                            toolkit --status
                        </div>

                        <div className="terminal-output">
                            SYSTEM READY
                        </div>

                        <div>
                            <span className="terminal-prompt">$</span>
                            toolkit --tools
                        </div>

                        <div className="terminal-output">
                            08 UTILITIES AVAILABLE
                        </div>

                        <div>
                            <span className="terminal-prompt">$</span>
                            toolkit --mode
                        </div>

                        <div className="terminal-output">
                            LOCAL / SELF-HOSTED
                        </div>

                    </div>

                </div>

            </div>


            {/* ==================================================
                SELECTED CHALLENGE CONTEXT
            ================================================== */}

            {selectedChallenge && (
                <div className="dashboard-challenge-context">

                    <div>
                        <span>ACTIVE CHALLENGE</span>

                        <h2>{selectedChallenge.name}</h2>

                        <p>
                            Competition: {selectedCompetition?.name}
                        </p>

                        <p>
                            Category: {selectedChallenge.category}
                            {" | "}
                            Difficulty: {selectedChallenge.difficulty}
                            {" | "}
                            Points: {selectedChallenge.points}
                        </p>

                        <p>
                            Use the available utilities below to solve this challenge.
                        </p>
                    </div>

                    <button
                        type="button"
                        onClick={() => navigate(
                            machineInstanceId ? `/machine/${machineInstanceId}` : "/competition",
                            { state: { challenge: selectedChallenge, competition: selectedCompetition } }
                        )}
                    >
                        ← Back to Challenge
                    </button>

                </div>
            )}

            {/* ==================================================
                STATS
            ================================================== */}

            <div className="dashboard-stats">

                <div className="dashboard-stat">
                    <strong>08</strong>
                    <span>TOOLS</span>
                </div>

                <div className="dashboard-stat">
                    <strong>100%</strong>
                    <span>LOCAL UTILITIES</span>
                </div>

                <div className="dashboard-stat">
                    <strong>01</strong>
                    <span>AI ASSISTANT</span>
                </div>

                <div className="dashboard-stat">
                    <strong>CTF</strong>
                    <span>FOCUSED</span>
                </div>

            </div>


            {/* ==================================================
                TOOLS
            ================================================== */}

            <div className="dashboard-section-header">

                <div>
                    <span>UTILITY COLLECTION</span>
                    <h2>Available Tools</h2>
                </div>

                <p>
                    Select a utility to begin.
                </p>

            </div>


            <div className="dashboard-tools">

                {tools.map((tool, index) => (

                    <button
                        key={tool.id}
                        className="dashboard-tool-card"
                        onClick={() => setActivePage(tool.id)}
                    >

                        <div className="dashboard-tool-top">

                            <span className="dashboard-tool-number">
                                {String(index + 1).padStart(2, "0")}
                            </span>

                            <span className="dashboard-tool-arrow">
                                →
                            </span>

                        </div>

                        <h3>
                            {tool.name}
                        </h3>

                        <p>
                            {tool.description}
                        </p>

                    </button>

                ))}

            </div>


            {/* ==================================================
                QUICK START
            ================================================== */}

            <div className="dashboard-quick-start">

                <div>

                    <span>QUICK START</span>

                    <h2>
                        Ready for your next challenge?
                    </h2>

                    <p>
                        Start with encoding, inspect a suspicious file,
                        analyze a hash or ask the AI assistant for help.
                    </p>

                </div>

                <button
                    className="dashboard-secondary-button"
                    onClick={() => setActivePage("ai")}
                >
                    Open AI Assistant →
                </button>

            </div>

        </section>
    );
}

export default Dashboard;