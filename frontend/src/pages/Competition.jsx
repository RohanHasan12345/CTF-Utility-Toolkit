import { useEffect, useState } from "react";
import { useNavigate, useLocation } from "react-router-dom";
import "./Competition.css";

// Backend API base URL.
const API_URL = "http://127.0.0.1:8000/api";

function Competition() {
    // Navigate between the competition and toolkit pages.
    const navigate = useNavigate();

    // Read information passed back from the toolkit.
    const location = useLocation();
    // ======================================================
    // STATE MANAGEMENT
    // ======================================================

    // Stores the current active or upcoming competition.
    const [competition, setCompetition] = useState(null);

    // Stores all challenges in the competition.
    const [challenges, setChallenges] = useState([]);

    // Stores the selected challenge.
    const [selectedChallenge, setSelectedChallenge] = useState(null);

    // Stores the flag entered by the user.
    const [flag, setFlag] = useState("");
    const [searchTerm, setSearchTerm] = useState("");
    const [categoryFilter, setCategoryFilter] = useState("All");
    const [difficultyFilter, setDifficultyFilter] = useState("All");

    // Stores leaderboard participants.
    const [leaderboard, setLeaderboard] = useState([]);

    // Stores revealed hints, indexed by challenge ID.
    const [revealedHints, setRevealedHints] = useState({});

    // Tracks loading and button operations.
    const [loading, setLoading] = useState(true);
    const [joining, setJoining] = useState(false);
    const [submitting, setSubmitting] = useState(false);
    const [revealingHint, setRevealingHint] = useState(false);

    // Tracks whether the user has joined.
    const [hasJoined, setHasJoined] = useState(false);

    // Stores error and success messages.
    const [error, setError] = useState("");
    const [message, setMessage] = useState("");

    // Tracks the participant's isolated Docker machine.
    const [machineInstanceId, setMachineInstanceId] = useState(null);
    const [machineExpiresAt, setMachineExpiresAt] = useState(null);
    const [machineChallengeId, setMachineChallengeId] = useState(null);
    const [launchingMachine, setLaunchingMachine] = useState(false);
    const [stoppingMachine, setStoppingMachine] = useState(false);


    // ======================================================
// COMPETITION LIFECYCLE HELPERS
// ======================================================

// Check whether participants are allowed to join.
const canJoinCompetition =
    competition?.status === "NOT_STARTED" ||
    competition?.status === "ACTIVE";

// Hints and flag submissions are only allowed while active.
const isCompetitionActive =
    competition?.status === "ACTIVE";

// Refresh competition information from the backend.
// This also detects cancellation because the backend's
// current competition endpoint excludes cancelled events.
async function refreshCompetitionState() {
    const response = await fetch(
        `${API_URL}/competitions/current`
    );

    const data = await response.json();

    if (!response.ok) {
        throw new Error(
            data.detail || "Could not refresh competition."
        );
    }

    const currentCompetition = data.competition;

    setCompetition(currentCompetition);

    // If the competition was cancelled or is no longer
    // available, clear its participant-side information.
    if (!currentCompetition) {
        setChallenges([]);
        setSelectedChallenge(null);
        setHasJoined(false);
        setRevealedHints({});
        setLeaderboard([]);
        return;
    }

    // If a different competition is now current, clear
    // information belonging to the previous competition.
    if (
        competition &&
        competition.id !== currentCompetition.id
    ) {
        setChallenges([]);
        setSelectedChallenge(null);
        setHasJoined(false);
        setRevealedHints({});
    }
}

    // ======================================================
    // LOAD LEADERBOARD
    // ======================================================

    async function loadLeaderboard(competitionId) {
        const response = await fetch(
            `${API_URL}/competitions/${competitionId}/leaderboard`
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.detail || "Could not load leaderboard."
            );
        }

        setLeaderboard(data.leaderboard || []);
    }


    // ======================================================
    // LOAD COMPETITION AND CHALLENGES
    // ======================================================

    useEffect(() => {
        async function loadCompetition() {
            try {
                // Fetch the current competition.
                const response = await fetch(
                    `${API_URL}/competitions/current`
                );

                const data = await response.json();

                if (!response.ok) {
                    throw new Error("Could not load competition.");
                }

                const currentCompetition = data.competition;

                setCompetition(currentCompetition);

                // Stop if no competition is available.
                if (!currentCompetition) {
                    return;
                }

                // Get the user's authentication token.
                const token = localStorage.getItem("access_token");

                if (!token) {
                    throw new Error(
                        "Please log in before viewing challenges."
                    );
                }

                // ======================================================
                // RESTORE COMPETITION MEMBERSHIP
                // ======================================================
                // Check whether this user has already joined.
                // This restores membership after a page refresh.
                // ======================================================

                const membershipResponse = await fetch(
                    `${API_URL}/competitions/${currentCompetition.id}/membership`,
                    {
                        headers: {
                            Authorization: `Bearer ${token}`,
                        },
                    }
                );

                const membershipData = await membershipResponse.json();

                if (!membershipResponse.ok) {
                    throw new Error(
                        membershipData.detail || "Could not check competition membership."
                    );
                }

                // Restore the user's membership status.
                setHasJoined(membershipData.joined);

                // Fetch competition challenges.
                const challengeResponse = await fetch(
                    `${API_URL}/challenges/competition/${currentCompetition.id}`,
                    {
                        headers: {
                            Authorization: `Bearer ${token}`,
                        },
                    }
                );

                const challengeData = await challengeResponse.json();

                if (!challengeResponse.ok) {
                    throw new Error(
                        challengeData.detail || "Could not load challenges."
                    );
                }

               // Store the challenges received from the backend.
                const loadedChallenges = challengeData.challenges || [];

                setChallenges(loadedChallenges);

                // Restore this participant's active machine after returning
                // from the workspace or refreshing the competition page.
                const activeMachineResponse = await fetch(
                    API_URL + "/instances/mine/active",
                    { headers: { Authorization: "Bearer " + token } }
                );
                const activeMachineData = await activeMachineResponse.json().catch(() => ({}));
                if (activeMachineResponse.ok && activeMachineData.instance) {
                    setMachineInstanceId(activeMachineData.instance.instance_id);
                    setMachineExpiresAt(activeMachineData.instance.expires_at);
                    setMachineChallengeId(activeMachineData.instance.challenge_id);
                }

                // ======================================================
                // RESTORE THE PREVIOUSLY SELECTED CHALLENGE
                // ======================================================

                // Get the challenge ID passed back from the toolkit.
                const previousChallengeId = location.state?.challenge?.id;

                if (previousChallengeId) {

                    // Find the same challenge in the loaded challenge list.
                    const previousChallenge = loadedChallenges.find(
                        (challenge) => challenge.id === previousChallengeId
                    );

                    // Automatically select the previous challenge.
                    if (previousChallenge) {
                        setSelectedChallenge(previousChallenge);
                    }
                }

                // Fetch the competition leaderboard.
                await loadLeaderboard(currentCompetition.id);

            } catch (err) {
                setError(err.message || "Something went wrong.");
            } finally {
                setLoading(false);
            }
        }

        loadCompetition();
    }, [location.state]);


    // ======================================================
    // JOIN COMPETITION
    // ======================================================

    async function joinCompetition() {
        if (!canJoinCompetition) {
            setError("This competition is not currently accepting participants.");
            return;
        }
        const token = localStorage.getItem("access_token");

        if (!token) {
            setError("Please log in before joining.");
            return;
        }

        setJoining(true);
        setError("");
        setMessage("");

        try {
            const response = await fetch(
                `${API_URL}/competitions/${competition.id}/join`,
                {
                    method: "POST",
                    headers: {
                        Authorization: `Bearer ${token}`,
                    },
                }
            );

            const data = await response.json().catch(() => ({}));

            if (!response.ok) {
                throw new Error(
                    data.detail || "Could not join competition."
                );
            }

            setHasJoined(true);
            setMessage("You have joined the competition successfully.");

            // Refresh leaderboard after joining.
            await loadLeaderboard(competition.id);

        } catch (err) {
            setError(err.message || "Could not join competition.");
        } finally {
            setJoining(false);
        }
    }


    // ======================================================
    // SELECT A CHALLENGE
    // ======================================================

    function openChallenge(challenge) {
        setSelectedChallenge(challenge);
        setFlag("");
        setError("");
        setMessage("");
    }


    // ======================================================
    // REVEAL CHALLENGE HINT
    // ======================================================
    //
    // Calls:
    // POST /api/challenges/{challenge_id}/hint
    //
    // The backend handles the penalty and ensures that
    // repeated hint requests do not deduct points again.
    // ======================================================

    async function revealHint() {
        const token = localStorage.getItem("access_token");

        // Check authentication.
        if (!token) {
            setError("Please log in again.");
            return;
        }

        // Check challenge selection.
        if (!selectedChallenge) {
            setError("Please select a challenge.");
            return;
        }

        // The player must join before requesting a hint.
        if (!hasJoined) {
            setError("Join the competition before requesting hints.");
            return;
        }

        // Do not reveal hints after solving a challenge.
        if (selectedChallenge.solved) {
            setError("You have already solved this challenge.");
            return;
        }

        setRevealingHint(true);
        setError("");
        setMessage("");

        try {
            // Send the hint request to the backend.
            const response = await fetch(
                `${API_URL}/challenges/${selectedChallenge.id}/hint`,
                {
                    method: "POST",
                    headers: {
                        Authorization: `Bearer ${token}`,
                    },
                }
            );

            const data = await response.json();

            // Handle backend errors.
            if (!response.ok) {
                throw new Error(
                    data.detail || "Could not reveal hint."
                );
            }

            // Save the revealed hint for this challenge.
            setRevealedHints((previousHints) => ({
                ...previousHints,
                [selectedChallenge.id]: {
                    hint: data.hint,
                    penalty: data.penalty_applied,
                    alreadyUsed: data.already_used,
                },
            }));

            // Display the penalty information.
            if (data.already_used) {
                setMessage(
                    "You already revealed this hint. No additional points deducted."
                );
            } else {
                setMessage(
                    `Hint revealed! ${data.penalty_applied} points deducted. ` +
                    `Your total score is ${data.total_score}.`
                );
            }

            // Refresh leaderboard to display the updated score.
            await loadLeaderboard(competition.id);

        } catch (err) {
            setError(err.message || "Could not reveal hint.");

            // Refresh competition state in case an admin
            // cancelled or ended the competition.
            await refreshCompetitionState().catch(() => {});
        } finally {
            setRevealingHint(false);
        }
    }


    // ======================================================
    // SUBMIT FLAG
    // ======================================================

    async function submitFlag(event) {
        event.preventDefault();

        const token = localStorage.getItem("access_token");

        if (!token) {
            setError("Please log in again.");
            return;
        }

        if (!selectedChallenge) {
            setError("Please select a challenge.");
            return;
        }

        if (!hasJoined) {
            setError("Join the competition before submitting flags.");
            return;
        }

        if (!flag.trim()) {
            setError("Please enter a flag.");
            return;
        }

        setSubmitting(true);
        setError("");
        setMessage("");

        try {
            // Send the flag to the backend.
            const response = await fetch(
                `${API_URL}/challenges/submit`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        Authorization: `Bearer ${token}`,
                    },
                    body: JSON.stringify({
                        challenge_id: selectedChallenge.id,
                        flag: flag.trim(),
                        ...(selectedChallenge.machine_enabled && machineInstanceId
                            ? { instance_id: machineInstanceId }
                            : {}),
                    }),
                }
            );

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.detail || "Flag submission failed."
                );
            }

            // Handle a correct flag.
            if (data.correct) {
                setMessage(
                    `Correct flag! You earned ${data.points_awarded} points. ` +
                    `Your total score is ${data.total_score}.`
                );

                // Update the challenge's solved status.
                setChallenges((previousChallenges) =>
                    previousChallenges.map((challenge) =>
                        challenge.id === selectedChallenge.id
                            ? { ...challenge, solved: true }
                            : challenge
                    )
                );

                // Update the selected challenge.
                setSelectedChallenge((previousChallenge) => ({
                    ...previousChallenge,
                    solved: true,
                }));

                // Clear the flag input.
                setFlag("");

                // Refresh leaderboard with the updated score.
                await loadLeaderboard(competition.id);

            } else {
                // Handle an incorrect flag.
                setError(data.message || "Incorrect flag. Try again.");
            }

        } catch (err) {
            setError(err.message || "Could not submit flag.");

            // Check whether the competition lifecycle changed.
            await refreshCompetitionState().catch(() => {});
        } finally {
            setSubmitting(false);
        }
    }



    // ======================================================
    // LAUNCH / STOP PARTICIPANT MACHINE
    // ======================================================

    async function launchMachine() {
        const token = localStorage.getItem("access_token");
        if (!token || !selectedChallenge) {
            setError("Please log in and select a challenge.");
            return;
        }
        setLaunchingMachine(true);
        setError("");
        setMessage("");
        try {
            const response = await fetch(
                `${API_URL}/instances/launch/${selectedChallenge.id}`,
                { method: "POST", headers: { Authorization: `Bearer ${token}` } }
            );
            const data = await response.json();
            if (!response.ok) throw new Error(data.detail || "Could not launch machine.");
            setMachineInstanceId(data.instance_id);
            setMachineExpiresAt(data.expires_at);
            setMachineChallengeId(selectedChallenge.id);
            navigate(`/machine/${data.instance_id}`, {
                state: {
                    challenge: selectedChallenge,
                    competition,
                },
            });
        } catch (err) {
            setError(err.message || "Could not launch machine.");
        } finally {
            setLaunchingMachine(false);
        }
    }

    async function stopMachine() {
        const token = localStorage.getItem("access_token");
        if (!token || !machineInstanceId) return;
        setStoppingMachine(true);
        setError("");
        try {
            const response = await fetch(
                `${API_URL}/instances/${machineInstanceId}/stop`,
                { method: "POST", headers: { Authorization: `Bearer ${token}` } }
            );
            const data = await response.json();
            if (!response.ok) throw new Error(data.detail || "Could not stop machine.");
            setMachineInstanceId(null);
            setMachineExpiresAt(null);
            setMachineChallengeId(null);
            setMessage("Your machine has been stopped.");
        } catch (err) {
            setError(err.message || "Could not stop machine.");
        } finally {
            setStoppingMachine(false);
        }
    }

    // ======================================================
    // LOADING AND EMPTY STATES
    // ======================================================

    // Show loading state.
    if (loading) {
        return <p>Loading competition...</p>;
    }

    // Show errors if competition loading failed.
    if (error && !competition) {
        return <p role="alert">{error}</p>;
    }

    // Show message if no competition exists.
    if (!competition) {
        return (
            <div className="competition-page">
                <h1>CTF Competition</h1>
                <p>No active or upcoming competition is available.</p>
                <p>Please check again later.</p>
            </div>
        );
    }


    // ======================================================
    // FRONTEND UI
    // ======================================================

    return (
        <div className="competition-page">

            {/* Competition information */}
            <h1>{competition.name}</h1>

            <p>{competition.description}</p>

            <p>
                Status: <strong>{competition.status.replace("_", " ")}</strong>
            </p>

            {competition.status === "NOT_STARTED" && (
                <p>Competition has not started yet. You can join now.</p>
            )}

            {competition.status === "ACTIVE" && (
                <p>Competition is live! You can solve challenges and submit flags.</p>
            )}

            {competition.status === "ENDED" && (
                <p>This competition has ended. Challenge submissions are closed.</p>
            )}


            {/* Join competition button */}
            <button
                type="button"
                onClick={joinCompetition}
                disabled={joining || hasJoined || !canJoinCompetition}
            >
                {joining
                    ? "Joining..."
                    : hasJoined
                        ? "Joined Successfully"
                        : competition.status === "ENDED"
                            ? "Competition Ended"
                            : competition.status === "CANCELLED"
                                ? "Competition Cancelled"
                                : "Join Competition"}
            </button>


            {/* Display errors and success messages */}
            {error && <p role="alert">{error}</p>}
            {message && <p role="status">{message}</p>}
            {machineInstanceId && machineChallengeId !== selectedChallenge?.id && (
                <div className="active-machine-notice">
                    <span>You have an active private Linux machine.</span>
                    <button type="button" onClick={() => {
                        const activeChallenge = challenges.find(item => item.id === machineChallengeId);
                        navigate("/machine/" + machineInstanceId, { state: { challenge: activeChallenge, competition } });
                    }}>Resume machine ↗</button>
                </div>
            )}


            {/* ==================================================
                CHALLENGE LIST
            ================================================== */}

            <div className="challenge-section-heading">
                <div>
                    <p className="challenge-section-kicker">COMPETITION ARENA</p>
                    <h2>Choose your challenge</h2>
                    <p>Select a challenge to view its mission brief, launch a private machine, and submit your flag.</p>
                </div>
                <span className="challenge-count">{challenges.length} CHALLENGES</span>
            </div>

            <div className="challenge-filters">
                <input
                    aria-label="Search challenges"
                    value={searchTerm}
                    onChange={(event) => setSearchTerm(event.target.value)}
                    placeholder="Search challenges..."
                />
                <select aria-label="Filter by category" value={categoryFilter} onChange={(event) => setCategoryFilter(event.target.value)}>
                    <option value="All">All categories</option>
                    {[...new Set(challenges.map((item) => item.category))].map((item) => <option key={item} value={item}>{item}</option>)}
                </select>
                <select aria-label="Filter by difficulty" value={difficultyFilter} onChange={(event) => setDifficultyFilter(event.target.value)}>
                    <option value="All">All difficulties</option>
                    {[...new Set(challenges.map((item) => item.difficulty))].map((item) => <option key={item} value={item}>{item}</option>)}
                </select>
            </div>

            {challenges.length === 0 ? (
                <p>No challenges have been added yet.</p>
            ) : filteredChallenges.length === 0 ? (
                <p className="challenge-empty">No challenges match those filters.</p>
            ) : (
                <div className="challenge-list">

                    {filteredChallenges.map((challenge) => (
                        <div
                            className="challenge-card"
                            key={challenge.id}
                        >
                            <h3>{challenge.name}</h3>

                            <p>Category: {challenge.category}</p>

                            <p>Difficulty: {challenge.difficulty}</p>

                            <p>Points: {challenge.points}</p>
                            {challenge.machine_enabled && <p className="machine-tag">Linux Machine</p>}

                            <p>
                                Status:{" "}
                                <strong>
                                    {challenge.solved ? "Solved" : "Unsolved"}
                                </strong>
                            </p>

                            <button
                                type="button"
                                onClick={() => openChallenge(challenge)}
                            >
                                {selectedChallenge?.id === challenge.id
                                    ? "Challenge Selected"
                                    : "Open Challenge"}
                            </button>
                        </div>
                    ))}

                </div>
            )}


            {/* ==================================================
                SELECTED CHALLENGE DETAILS
            ================================================== */}

            {selectedChallenge && (
                <section className="challenge-details">

                    <h2>{selectedChallenge.name}</h2>

                    <p>
                        {selectedChallenge.description ||
                            "No description available."}
                    </p>

                    <p>
                        Points: <strong>{selectedChallenge.points}</strong>
                    </p>

                    {selectedChallenge.machine_enabled && !selectedChallenge.solved && (
                        <div className="machine-launch-panel">
                            <h3>Machine Environment</h3>
                            <p>Launch your private Linux container to work on this challenge. Each participant receives a separate instance and flag.</p>
                            {!machineInstanceId ? (
                                <button type="button" onClick={launchMachine} disabled={launchingMachine || !hasJoined || !isCompetitionActive}>
                                    {launchingMachine ? "Starting machine..." : "Launch Linux Machine"}
                                </button>
                            ) : machineChallengeId === selectedChallenge.id ? (
                                <>
                                    <p className="machine-status">Your private machine is running · Expires {machineExpiresAt ? new Date(machineExpiresAt).toLocaleTimeString() : "at competition end"}</p>
                                    <button type="button" onClick={() => navigate("/machine/" + machineInstanceId, { state: { challenge: selectedChallenge, competition } })}>
                                        Open Machine Workspace →
                                    </button>
                                </>
                            ) : (
                                <p className="machine-status">You already have a machine running for another challenge. Resume or stop that machine before launching another one.</p>
                            )}
                            {!hasJoined && <p>Join the competition before launching a machine.</p>}
                            {hasJoined && !isCompetitionActive && <p>Machines can only be launched during an active competition.</p>}
                        </div>
                    )}

                    {/* Open toolkit to help solve the selected challenge */}
                    <button
                        type="button"
                        onClick={() => navigate("/", {
                            state: {
                                challenge: selectedChallenge,
                                competition: competition
                            }
                        })}
                    >
                        Open Toolkit
                    </button>

                    {/* ==================================================
                        HINT SECTION
                    ================================================== */}

                    {!selectedChallenge.solved && (
                        <div className="hint-section">

                            <h3>Need a hint?</h3>

                            {/* Reveal hint button */}
                            <button
                                type="button"
                                onClick={revealHint}
                                disabled={
                                    revealingHint ||
                                    !hasJoined ||
                                    !isCompetitionActive
                                }                            >
                                {revealingHint
                                    ? "Revealing Hint..."
                                    : revealedHints[selectedChallenge.id]
                                        ? "Show Hint Again"
                                        : "Reveal Hint"}
                            </button>

                            {/* Explain why the button is disabled */}
                            {!hasJoined ? (
                                <p>Join the competition to reveal hints.</p>
                            ) : !isCompetitionActive ? (
                                <p>Hints are available only while the competition is active.</p>
                            ) : null}

                            {/* Display the revealed hint */}
                            {revealedHints[selectedChallenge.id] && (
                                <div className="revealed-hint">

                                    <h4>Challenge Hint</h4>

                                    <p>
                                        {
                                            revealedHints[
                                                selectedChallenge.id
                                            ].hint
                                        }
                                    </p>

                                    <p>
                                        Penalty applied:{" "}
                                        <strong>
                                            {
                                                revealedHints[
                                                    selectedChallenge.id
                                                ].penalty
                                            } points
                                        </strong>
                                    </p>

                                </div>
                            )}

                        </div>
                    )}


                    {/* ==================================================
                        FLAG SUBMISSION SECTION
                    ================================================== */}

                    {/* Hide submission form if already solved */}
                    {selectedChallenge.solved ? (
                        <p>You have already solved this challenge.</p>
                    ) : (
                        <form onSubmit={submitFlag}>

                            <label htmlFor="flag-input">
                                Enter your flag
                            </label>

                            <input
                                id="flag-input"
                                type="text"
                                value={flag}
                                onChange={(event) =>
                                    setFlag(event.target.value)
                                }
                                placeholder="flag{your_answer_here}"
                                autoComplete="off"
                            />

                            <button
                                type="submit"
                                disabled={
                                    submitting ||
                                    !hasJoined ||
                                    !isCompetitionActive
                                }
                            >
                                {submitting
                                    ? "Checking..."
                                    : "Submit Flag"}
                            </button>

                            {!hasJoined ? (
                                <p>Join the competition to submit flags.</p>
                            ) : !isCompetitionActive ? (
                                <p>Flag submissions are available only while the competition is active.</p>
                            ) : null}

                        </form>
                    )}

                </section>
            )}


            {/* ======================================================
                COMPETITION LEADERBOARD
            ====================================================== */}

            <section className="leaderboard">

                <h2>Leaderboard</h2>

                {leaderboard.length === 0 ? (
                    <p>No participants on the leaderboard yet.</p>
                ) : (
                    <table>
                        <thead>
                            <tr>
                                <th>Rank</th>
                                <th>Username</th>
                                <th>Score</th>
                            </tr>
                        </thead>

                        <tbody>
                            {leaderboard.map((player) => (
                                <tr key={player.rank}>
                                    <td>{player.rank}</td>
                                    <td>{player.username}</td>
                                    <td>{player.score}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                )}

            </section>

        </div>
    );
}

export default Competition;
