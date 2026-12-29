
import { useEffect, useState } from "react";

// ==========================================================
// API CONFIGURATION
// ==========================================================

const API_URL = "http://127.0.0.1:8000/api";

// ==========================================================
// HELPER: CONVERT API RESPONSE INTO A USEFUL RESULT
// ==========================================================

async function apiRequest(endpoint, options = {}) {
    const token = localStorage.getItem("access_token");

    if (!token) {
        throw new Error("Please log in as an administrator.");
    }

    const response = await fetch(`${API_URL}${endpoint}`, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
            ...options.headers,
        },
    });

    // Some responses may not contain JSON.
    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        throw new Error(
            typeof data.detail === "string"
                ? data.detail
                : JSON.stringify(data.detail || data)
        );
    }

    return data;
}

// ==========================================================
// HELPER: FORMAT DATE FOR datetime-local INPUT
// ==========================================================

function toLocalDateTime(value) {
    if (!value) return "";

    const date = new Date(value);

    // Adjust for the browser's local timezone.
    const localDate = new Date(
        date.getTime() - date.getTimezoneOffset() * 60000
    );

    return localDate.toISOString().slice(0, 16);
}

// ==========================================================
// ADMIN COMPONENT
// ==========================================================

function Admin() {

    // ======================================================
    // CREATE COMPETITION FORM STATE
    // ======================================================

    const [name, setName] = useState("");
    const [description, setDescription] = useState("");
    const [startTime, setStartTime] = useState("");
    const [endTime, setEndTime] = useState("");

    // ======================================================
    // CREATE CHALLENGE FORM STATE
    // ======================================================

    const [competitionId, setCompetitionId] = useState("");
    const [challengeName, setChallengeName] = useState("");
    const [challengeDescription, setChallengeDescription] = useState("");
    const [category, setCategory] = useState("Encoding");
    const [difficulty, setDifficulty] = useState("Easy");
    const [points, setPoints] = useState(100);
    const [flag, setFlag] = useState("");
    const [hint, setHint] = useState("");
    const [hintPenalty, setHintPenalty] = useState(0);
    const [machineEnabled, setMachineEnabled] = useState(false);
    const [instanceTtlMinutes, setInstanceTtlMinutes] = useState(120);

    // ======================================================
    // MANAGEMENT DATA
    // ======================================================

    const [competitions, setCompetitions] = useState([]);
    const [challenges, setChallenges] = useState([]);

    const [selectedCompetitionId, setSelectedCompetitionId] =
        useState("");

    // ======================================================
    // EDIT FORM STATE
    // ======================================================

    const [editingCompetition, setEditingCompetition] = useState(null);
    const [editingChallenge, setEditingChallenge] = useState(null);

    // ======================================================
    // LOADING AND MESSAGE STATE
    // ======================================================

    const [message, setMessage] = useState("");
    const [error, setError] = useState("");

    const [loadingCompetition, setLoadingCompetition] = useState(false);
    const [loadingChallenge, setLoadingChallenge] = useState(false);
    const [loadingCompetitions, setLoadingCompetitions] = useState(false);
    const [loadingChallenges, setLoadingChallenges] = useState(false);
    // Tracks which competition is currently being cancelled or restored.
    const [updatingCancellationId, setUpdatingCancellationId] = useState(null);
    // ======================================================
    // LOAD ALL COMPETITIONS
    // ======================================================

    async function loadCompetitions() {
        setLoadingCompetitions(true);

        try {
            const data = await apiRequest("/competitions");

            setCompetitions(data.competitions || []);
        } catch (err) {
            setError(err.message);
        } finally {
            setLoadingCompetitions(false);
        }
    }

    // Load competitions when the Admin page opens.
    useEffect(() => {
        loadCompetitions();
    }, []);

    // ======================================================
    // LOAD CHALLENGES FOR SELECTED COMPETITION
    // ======================================================

    async function loadChallenges(id) {
        if (!id) {
            setChallenges([]);
            return;
        }

        setLoadingChallenges(true);
        setError("");

        try {
            const data = await apiRequest(
                `/challenges/admin/${id}`
            );

            setChallenges(data.challenges || []);
        } catch (err) {
            setError(err.message);
            setChallenges([]);
        } finally {
            setLoadingChallenges(false);
        }
    }

    // ======================================================
    // CREATE COMPETITION
    // ======================================================

    async function handleCompetitionSubmit(event) {
        event.preventDefault();

        setMessage("");
        setError("");
        setLoadingCompetition(true);

        try {
            const start = new Date(startTime);
            const end = new Date(endTime);

            if (end <= start) {
                throw new Error("End time must be after start time.");
            }

            const data = await apiRequest("/competitions", {
                method: "POST",
                body: JSON.stringify({
                    name,
                    description,
                    start_time: start.toISOString(),
                    end_time: end.toISOString(),
                }),
            });

            const createdId = data.competition.id;

            // Automatically select the newly created competition.
            setCompetitionId(String(createdId));
            setSelectedCompetitionId(String(createdId));

            setName("");
            setDescription("");
            setStartTime("");
            setEndTime("");

            setMessage(
                `Competition "${data.competition.name}" created successfully.`
            );

            await loadCompetitions();
            await loadChallenges(createdId);

        } catch (err) {
            setError(err.message);
        } finally {
            setLoadingCompetition(false);
        }
    }

    // ======================================================
    // CREATE CHALLENGE
    // ======================================================

    async function handleChallengeSubmit(event) {
        event.preventDefault();

        setMessage("");
        setError("");
        setLoadingChallenge(true);

        try {
            const data = await apiRequest("/challenges", {
                method: "POST",
                body: JSON.stringify({
                    competition_id: Number(competitionId),
                    challenge_name: challengeName,
                    challenge_description: challengeDescription,
                    category,
                    difficulty,
                    points: Number(points),
                    flag: flag.trim() || null,
                    hint: hint || null,
                    hint_penalty: Number(hintPenalty),
                    machine_enabled: machineEnabled,
                    machine_image: machineEnabled ? "ctf-linux-basics:v1" : null,
                    instance_ttl_minutes: Number(instanceTtlMinutes),
                }),
            });

            setMessage(
                `Challenge "${data.challenge.name}" created successfully.`
            );

            setChallengeName("");
            setChallengeDescription("");
            setFlag("");
            setHint("");
            setMachineEnabled(false);
            setInstanceTtlMinutes(120);

            // Refresh the selected competition's challenge list.
            setSelectedCompetitionId(String(competitionId));
            await loadChallenges(competitionId);

        } catch (err) {
            setError(err.message);
        } finally {
            setLoadingChallenge(false);
        }
    }

    // ======================================================
    // EDIT COMPETITION
    // ======================================================

    function openCompetitionEditor(competition) {
        setEditingCompetition({
            id: competition.id,
            name: competition.name,
            description: competition.description,
            start_time: toLocalDateTime(competition.start_time),
            end_time: toLocalDateTime(competition.end_time),
        });

        setEditingChallenge(null);
        setError("");
        setMessage("");
    }

    async function handleCompetitionUpdate(event) {
        event.preventDefault();

        setError("");
        setMessage("");

        try {
            const start = new Date(editingCompetition.start_time);
            const end = new Date(editingCompetition.end_time);

            if (end <= start) {
                throw new Error("End time must be after start time.");
            }

            await apiRequest(
                `/competitions/${editingCompetition.id}`,
                {
                    method: "PUT",
                    body: JSON.stringify({
                        name: editingCompetition.name,
                        description: editingCompetition.description,
                        start_time: start.toISOString(),
                        end_time: end.toISOString(),
                    }),
                }
            );

            setMessage("Competition updated successfully.");
            setEditingCompetition(null);

            await loadCompetitions();

        } catch (err) {
            setError(err.message);
        }
    }

    // ======================================================
    // DELETE COMPETITION
    // ======================================================

    async function handleCompetitionDelete(competition) {
        const confirmed = window.confirm(
            `Delete "${competition.name}"?\n\nThis permanently deletes its challenges, participants, scores, solve history and hint records.`
        );

        if (!confirmed) return;

        setError("");
        setMessage("");

        try {
            await apiRequest(
                `/competitions/${competition.id}`,
                { method: "DELETE" }
            );

            setMessage("Competition and related records deleted.");

            // Clear selection if the deleted competition was selected.
            if (String(selectedCompetitionId) === String(competition.id)) {
                setSelectedCompetitionId("");
                setCompetitionId("");
                setChallenges([]);
            }

            setCompetitions((previous) =>
                previous.filter((item) => item.id !== competition.id)
            );

        } catch (err) {
            setError(err.message);
        }
    }

    // ==========================================================
// CANCEL / RESTORE COMPETITION
// ==========================================================

async function handleCompetitionCancellation(competition) {

    // Determine whether this action should cancel or restore.
    const shouldCancel = !competition.is_cancelled;

    // Ask for confirmation before changing competition status.
    const confirmed = window.confirm(
        shouldCancel
            ? `Cancel "${competition.name}"?\n\nParticipants will no longer be able to use this competition.`
            : `Restore "${competition.name}"?\n\nIts status will return to the appropriate date-based state.`
    );

    if (!confirmed) return;

    setError("");
    setMessage("");
    setUpdatingCancellationId(competition.id);

    try {

        // Send the requested cancellation state to the backend.
        const data = await apiRequest(
            `/competitions/${competition.id}/cancellation`,
            {
                method: "PATCH",
                body: JSON.stringify({
                    is_cancelled: shouldCancel,
                }),
            }
        );

        // Update the competition immediately without reloading the page.
        setCompetitions((previous) =>
            previous.map((item) =>
                String(item.id) === String(competition.id)
                    ? {
                        ...item,
                        is_cancelled: data.is_cancelled,
                        status: data.status,
                    }
                    : item
            )
        );

        // Display the backend's confirmation message.
        setMessage(
            shouldCancel
                ? "Competition cancelled successfully."
                : "Competition restored successfully."
        );

    } catch (err) {

        setError(err.message);

    } finally {

        setUpdatingCancellationId(null);

    }
}

    // ======================================================
    // EDIT CHALLENGE
    // ======================================================

    function openChallengeEditor(challenge) {
        setEditingChallenge({
            id: challenge.id,
            name: challenge.name,
            description: challenge.description,
            category: challenge.category,
            difficulty: challenge.difficulty,
            points: challenge.points,
            flag: "",
            hint: challenge.hint || "",
            hint_penalty: challenge.hint_penalty,
        });

        setEditingCompetition(null);
        setError("");
        setMessage("");
    }

    async function handleChallengeUpdate(event) {
        event.preventDefault();

        setError("");
        setMessage("");

        try {
            const payload = {
                challenge_name: editingChallenge.name,
                challenge_description: editingChallenge.description,
                category: editingChallenge.category,
                difficulty: editingChallenge.difficulty,
                points: Number(editingChallenge.points),
                hint: editingChallenge.hint || null,
                hint_penalty: Number(editingChallenge.hint_penalty),
            };

            // Only send a flag when the admin entered a new one.
            if (editingChallenge.flag.trim()) {
                payload.flag = editingChallenge.flag;
            }

            await apiRequest(
                `/challenges/${editingChallenge.id}`,
                {
                    method: "PUT",
                    body: JSON.stringify(payload),
                }
            );

            setMessage("Challenge updated successfully.");
            setEditingChallenge(null);

            await loadChallenges(selectedCompetitionId);

        } catch (err) {
            setError(err.message);
        }
    }

    // ======================================================
    // DELETE CHALLENGE
    // ======================================================

    async function handleChallengeDelete(challenge) {
        const confirmed = window.confirm(
            `Delete "${challenge.name}"?\n\nThis permanently deletes its solve and hint history and adjusts participant scores.`
        );

        if (!confirmed) return;

        setError("");
        setMessage("");

        try {
            await apiRequest(
                `/challenges/${challenge.id}`,
                { method: "DELETE" }
            );

            setMessage("Challenge deleted successfully.");

            await loadChallenges(selectedCompetitionId);

            // Refresh competition information as well.
            await loadCompetitions();

        } catch (err) {
            setError(err.message);
        }
    }

    // ======================================================
    // ACTIVATE / DEACTIVATE CHALLENGE
    // ======================================================

    async function handleChallengeStatus(challenge) {
        setError("");
        setMessage("");

        try {
            await apiRequest(
                `/challenges/${challenge.id}/status`,
                {
                    method: "PATCH",
                    body: JSON.stringify({
                        is_active: !challenge.is_active,
                    }),
                }
            );

            setMessage(
                challenge.is_active
                    ? "Challenge deactivated."
                    : "Challenge activated."
            );

            await loadChallenges(selectedCompetitionId);

        } catch (err) {
            setError(err.message);
        }
    }

    // ======================================================
    // SELECT COMPETITION FOR CHALLENGE MANAGEMENT
    // ======================================================

    function handleCompetitionSelection(event) {
        const id = event.target.value;

        setSelectedCompetitionId(id);
        setChallenges([]);
        setEditingChallenge(null);

        if (id) {
            loadChallenges(id);
        }
    }

    // ======================================================
    // ADMIN DASHBOARD UI
    // ======================================================

    return (
        <div className="admin-page">

            {/* PAGE HEADER */}
            <div className="admin-heading">
                <div>
                    <span className="admin-eyebrow">CONTROL CENTER</span>
                    <h1>Admin Dashboard</h1>
                    <p>Manage competitions, challenges and platform content.</p>
                </div>

                <button
                    type="button"
                    className="admin-refresh-button"
                    onClick={loadCompetitions}
                    disabled={loadingCompetitions}
                >
                    {loadingCompetitions ? "Refreshing..." : "↻ Refresh"}
                </button>
            </div>

            {/* SUCCESS AND ERROR MESSAGES */}
            {message && (
                <div className="admin-message admin-success">
                    {message}
                </div>
            )}

            {error && (
                <div className="admin-message admin-error" role="alert">
                    {error}
                </div>
            )}

            {/* ==================================================
                COMPETITION MANAGEMENT
            ================================================== */}

            <section className="admin-section">
                <div className="admin-section-heading">
                    <div>
                        <span className="admin-eyebrow">MANAGEMENT</span>
                        <h2>Competitions</h2>
                    </div>

                    <span className="admin-count">
                        {competitions.length} Total
                    </span>
                </div>

                {loadingCompetitions ? (
                    <p className="admin-empty">Loading competitions...</p>
                ) : competitions.length === 0 ? (
                    <p className="admin-empty">
                        No competitions found. Create your first competition below.
                    </p>
                ) : (
                    <div className="admin-table-wrapper">
                        <table className="admin-table">
                            <thead>
                                <tr>
                                    <th>ID</th>
                                    <th>Name</th>
                                    <th>Status</th>
                                    <th>Start</th>
                                    <th>End</th>
                                    <th>Actions</th>
                                </tr>
                            </thead>

                            <tbody>
                                {competitions.map((competition) => (
                                    <tr key={competition.id}>
                                        <td>#{competition.id}</td>

                                        <td>
                                            <strong>{competition.name}</strong>
                                        </td>

                                        <td>
                                            <span
                                                className={`admin-status status-${competition.status.toLowerCase()}`}
                                            >
                                                {competition.status.replace("_", " ")}
                                            </span>
                                        </td>

                                        <td>
                                            {new Date(
                                                competition.start_time
                                            ).toLocaleString()}
                                        </td>

                                        <td>
                                            {new Date(
                                                competition.end_time
                                            ).toLocaleString()}
                                        </td>

                                        <td>
                                            <div className="admin-actions">
                                               {/* EDIT COMPETITION */}
<button
    type="button"
    className="admin-action edit-action"
    onClick={() =>
        openCompetitionEditor(competition)
    }
>
    Edit
</button>

{/* CANCEL / RESTORE COMPETITION */}
<button
    type="button"
    className="admin-action toggle-action"
    onClick={() =>
        handleCompetitionCancellation(competition)
    }
    disabled={
        updatingCancellationId === competition.id
    }
>
    {updatingCancellationId === competition.id
        ? "Updating..."
        : competition.is_cancelled
            ? "Restore"
            : "Cancel"}
</button>

{/* DELETE COMPETITION */}
<button
    type="button"
    className="admin-action delete-action"
    onClick={() =>
        handleCompetitionDelete(competition)
    }
>
    Delete
</button>
                                            </div>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                )}
            </section>

            {/* ==================================================
                EDIT COMPETITION FORM
            ================================================== */}

            {editingCompetition && (
                <section className="admin-section admin-editor">
                    <h2>Edit Competition #{editingCompetition.id}</h2>

                    <form onSubmit={handleCompetitionUpdate}>
                        <div className="admin-form-grid">
                            <div className="admin-field">
                                <label>Competition Name</label>
                                <input
                                    value={editingCompetition.name}
                                    onChange={(event) =>
                                        setEditingCompetition({
                                            ...editingCompetition,
                                            name: event.target.value,
                                        })
                                    }
                                    required
                                    maxLength={100}
                                />
                            </div>

                            <div className="admin-field">
                                <label>Description</label>
                                <textarea
                                    value={editingCompetition.description}
                                    onChange={(event) =>
                                        setEditingCompetition({
                                            ...editingCompetition,
                                            description: event.target.value,
                                        })
                                    }
                                    required
                                    maxLength={500}
                                />
                            </div>

                            <div className="admin-field">
                                <label>Start Date and Time</label>
                                <input
                                    type="datetime-local"
                                    value={editingCompetition.start_time}
                                    onChange={(event) =>
                                        setEditingCompetition({
                                            ...editingCompetition,
                                            start_time: event.target.value,
                                        })
                                    }
                                    required
                                />
                            </div>

                            <div className="admin-field">
                                <label>End Date and Time</label>
                                <input
                                    type="datetime-local"
                                    value={editingCompetition.end_time}
                                    onChange={(event) =>
                                        setEditingCompetition({
                                            ...editingCompetition,
                                            end_time: event.target.value,
                                        })
                                    }
                                    required
                                />
                            </div>
                        </div>

                        <div className="admin-form-actions">
                            <button type="submit" className="admin-primary-button">
                                Save Changes
                            </button>

                            <button
                                type="button"
                                className="admin-secondary-button"
                                onClick={() => setEditingCompetition(null)}
                            >
                                Cancel
                            </button>
                        </div>
                    </form>
                </section>
            )}

            {/* ==================================================
                CHALLENGE MANAGEMENT
            ================================================== */}

            <section className="admin-section">
                <div className="admin-section-heading">
                    <div>
                        <span className="admin-eyebrow">CHALLENGE CONTROL</span>
                        <h2>Manage Challenges</h2>
                    </div>
                </div>

                <div className="admin-field admin-competition-selector">
                    <label htmlFor="manage-competition">
                        Select Competition
                    </label>

                    <select
                        id="manage-competition"
                        value={selectedCompetitionId}
                        onChange={handleCompetitionSelection}
                    >
                        <option value="">Choose a competition</option>

                        {competitions.map((competition) => (
                            <option
                                key={competition.id}
                                value={competition.id}
                            >
                                #{competition.id} - {competition.name}
                            </option>
                        ))}
                    </select>
                </div>

                {selectedCompetitionId && (
                    <>
                        {loadingChallenges ? (
                            <p className="admin-empty">Loading challenges...</p>
                        ) : challenges.length === 0 ? (
                            <p className="admin-empty">
                                No challenges found for this competition.
                            </p>
                        ) : (
                            <div className="admin-table-wrapper">
                                <table className="admin-table">
                                    <thead>
                                        <tr>
                                            <th>ID</th>
                                            <th>Challenge</th>
                                            <th>Category</th>
                                            <th>Difficulty</th>
                                            <th>Points</th>
                                            <th>Status</th>
                                            <th>Actions</th>
                                        </tr>
                                    </thead>

                                    <tbody>
                                        {challenges.map((challenge) => (
                                            <tr key={challenge.id}>
                                                <td>#{challenge.id}</td>

                                                <td>
                                                    <strong>{challenge.name}</strong>
                                                </td>

                                                <td>{challenge.category}</td>
                                                <td>{challenge.difficulty}</td>
                                                <td>{challenge.points}</td>

                                                <td>
                                                    <span
                                                        className={`admin-status ${
                                                            challenge.is_active
                                                                ? "status-active"
                                                                : "status-inactive"
                                                        }`}
                                                    >
                                                        {challenge.is_active
                                                            ? "ACTIVE"
                                                            : "INACTIVE"}
                                                    </span>
                                                </td>

                                                <td>
                                                    <div className="admin-actions">
                                                        <button
                                                            type="button"
                                                            className="admin-action edit-action"
                                                            onClick={() =>
                                                                openChallengeEditor(challenge)
                                                            }
                                                        >
                                                            Edit
                                                        </button>

                                                        <button
                                                            type="button"
                                                            className="admin-action toggle-action"
                                                            onClick={() =>
                                                                handleChallengeStatus(challenge)
                                                            }
                                                        >
                                                            {challenge.is_active
                                                                ? "Deactivate"
                                                                : "Activate"}
                                                        </button>

                                                        <button
                                                            type="button"
                                                            className="admin-action delete-action"
                                                            onClick={() =>
                                                                handleChallengeDelete(challenge)
                                                            }
                                                        >
                                                            Delete
                                                        </button>
                                                    </div>
                                                </td>
                                            </tr>
                                        ))}
                                    </tbody>
                                </table>
                            </div>
                        )}
                    </>
                )}
            </section>

            {/* ==================================================
                EDIT CHALLENGE FORM
            ================================================== */}

            {editingChallenge && (
                <section className="admin-section admin-editor">
                    <h2>Edit Challenge #{editingChallenge.id}</h2>

                    <form onSubmit={handleChallengeUpdate}>
                        <div className="admin-form-grid">

                            <div className="admin-field">
                                <label>Challenge Name</label>
                                <input
                                    value={editingChallenge.name}
                                    onChange={(event) =>
                                        setEditingChallenge({
                                            ...editingChallenge,
                                            name: event.target.value,
                                        })
                                    }
                                    required
                                    maxLength={150}
                                />
                            </div>

                            <div className="admin-field">
                                <label>Description</label>
                                <textarea
                                    value={editingChallenge.description}
                                    onChange={(event) =>
                                        setEditingChallenge({
                                            ...editingChallenge,
                                            description: event.target.value,
                                        })
                                    }
                                    required
                                    maxLength={2000}
                                />
                            </div>

                            <div className="admin-field">
                                <label>Category</label>
                                <select
                                    value={editingChallenge.category}
                                    onChange={(event) =>
                                        setEditingChallenge({
                                            ...editingChallenge,
                                            category: event.target.value,
                                        })
                                    }
                                >
                                    <option>Encoding</option>
                                    <option>Crypto</option>
                                    <option>Forensics</option>
                                    <option>Recon</option>
                                    <option>Misc</option>
                                    <option>Web</option>
                                </select>
                            </div>

                            <div className="admin-field">
                                <label>Difficulty</label>
                                <select
                                    value={editingChallenge.difficulty}
                                    onChange={(event) => {
                                        const value = event.target.value;

                                        const defaults = {
                                            Easy: 100,
                                            Medium: 200,
                                            Hard: 300,
                                            Expert: 500,
                                        };

                                        setEditingChallenge({
                                            ...editingChallenge,
                                            difficulty: value,
                                            points: defaults[value],
                                        });
                                    }}
                                >
                                    <option>Easy</option>
                                    <option>Medium</option>
                                    <option>Hard</option>
                                    <option>Expert</option>
                                </select>
                            </div>

                            <div className="admin-field">
                                <label>Points</label>
                                <input
                                    type="number"
                                    min="1"
                                    value={editingChallenge.points}
                                    onChange={(event) =>
                                        setEditingChallenge({
                                            ...editingChallenge,
                                            points: event.target.value,
                                        })
                                    }
                                    required
                                />
                            </div>

                            <div className="admin-field">
                                <label>New Flag (leave blank to keep current)</label>
                                <input
                                    value={editingChallenge.flag}
                                    onChange={(event) =>
                                        setEditingChallenge({
                                            ...editingChallenge,
                                            flag: event.target.value,
                                        })
                                    }
                                    placeholder="Enter a new flag only if changing it"
                                />
                            </div>

                            <div className="admin-field">
                                <label>Hint</label>
                                <textarea
                                    value={editingChallenge.hint}
                                    onChange={(event) =>
                                        setEditingChallenge({
                                            ...editingChallenge,
                                            hint: event.target.value,
                                        })
                                    }
                                    maxLength={1000}
                                />
                            </div>

                            <div className="admin-field">
                                <label>Hint Penalty</label>
                                <input
                                    type="number"
                                    min="0"
                                    value={editingChallenge.hint_penalty}
                                    onChange={(event) =>
                                        setEditingChallenge({
                                            ...editingChallenge,
                                            hint_penalty: event.target.value,
                                        })
                                    }
                                    required
                                />
                            </div>
                        </div>

                        <div className="admin-form-actions">
                            <button type="submit" className="admin-primary-button">
                                Save Changes
                            </button>

                            <button
                                type="button"
                                className="admin-secondary-button"
                                onClick={() => setEditingChallenge(null)}
                            >
                                Cancel
                            </button>
                        </div>
                    </form>
                </section>
            )}

            {/* ==================================================
                CREATE COMPETITION FORM
            ================================================== */}

            <section className="admin-section">
                <span className="admin-eyebrow">NEW EVENT</span>
                <h2>Create Competition</h2>

                <form onSubmit={handleCompetitionSubmit}>
                    <div className="admin-form-grid">

                        <div className="admin-field">
                            <label htmlFor="competition-name">
                                Competition Name
                            </label>
                            <input
                                id="competition-name"
                                value={name}
                                onChange={(event) => setName(event.target.value)}
                                required
                                maxLength={100}
                            />
                        </div>

                        <div className="admin-field">
                            <label htmlFor="competition-description">
                                Description
                            </label>
                            <textarea
                                id="competition-description"
                                value={description}
                                onChange={(event) =>
                                    setDescription(event.target.value)
                                }
                                required
                                maxLength={500}
                            />
                        </div>

                        <div className="admin-field">
                            <label htmlFor="start-time">Start Date and Time</label>
                            <input
                                id="start-time"
                                type="datetime-local"
                                value={startTime}
                                onChange={(event) => setStartTime(event.target.value)}
                                required
                            />
                        </div>

                        <div className="admin-field">
                            <label htmlFor="end-time">End Date and Time</label>
                            <input
                                id="end-time"
                                type="datetime-local"
                                value={endTime}
                                onChange={(event) => setEndTime(event.target.value)}
                                required
                            />
                        </div>
                    </div>

                    <button
                        type="submit"
                        className="admin-primary-button"
                        disabled={loadingCompetition}
                    >
                        {loadingCompetition ? "Creating..." : "Create Competition"}
                    </button>
                </form>
            </section>

            {/* ==================================================
                CREATE CHALLENGE FORM
            ================================================== */}

            <section className="admin-section">
                <span className="admin-eyebrow">NEW TASK</span>
                <h2>Create Challenge</h2>

                <form onSubmit={handleChallengeSubmit}>
                    <div className="admin-form-grid">

                        <div className="admin-field">
                            <label htmlFor="challenge-competition-id">
                                Competition
                            </label>
                            <select
                                id="challenge-competition-id"
                                value={competitionId}
                                onChange={(event) => setCompetitionId(event.target.value)}
                                required
                            >
                                <option value="">Choose a competition</option>

                                {competitions.map((competition) => (
                                    <option
                                        key={competition.id}
                                        value={competition.id}
                                    >
                                        #{competition.id} - {competition.name}
                                    </option>
                                ))}
                            </select>
                        </div>

                        <div className="admin-field">
                            <label htmlFor="challenge-name">Challenge Name</label>
                            <input
                                id="challenge-name"
                                value={challengeName}
                                onChange={(event) =>
                                    setChallengeName(event.target.value)
                                }
                                required
                                maxLength={150}
                            />
                        </div>

                        <div className="admin-field">
                            <label htmlFor="challenge-description">
                                Challenge Description
                            </label>
                            <textarea
                                id="challenge-description"
                                value={challengeDescription}
                                onChange={(event) =>
                                    setChallengeDescription(event.target.value)
                                }
                                required
                                maxLength={2000}
                            />
                        </div>

                        <div className="admin-field">
                            <label htmlFor="challenge-category">Category</label>
                            <select
                                id="challenge-category"
                                value={category}
                                onChange={(event) => setCategory(event.target.value)}
                            >
                                <option>Encoding</option>
                                <option>Crypto</option>
                                <option>Forensics</option>
                                <option>Recon</option>
                                <option>Misc</option>
                                <option>Web</option>
                            </select>
                        </div>

                        <div className="admin-field">
                            <label htmlFor="challenge-difficulty">Difficulty</label>
                            <select
                                id="challenge-difficulty"
                                value={difficulty}
                                onChange={(event) => {
                                    const value = event.target.value;

                                    const defaults = {
                                        Easy: 100,
                                        Medium: 200,
                                        Hard: 300,
                                        Expert: 500,
                                    };

                                    setDifficulty(value);
                                    setPoints(defaults[value]);
                                }}
                            >
                                <option>Easy</option>
                                <option>Medium</option>
                                <option>Hard</option>
                                <option>Expert</option>
                            </select>
                        </div>

                        <div className="admin-field">
                            <label htmlFor="challenge-points">Points</label>
                            <input
                                id="challenge-points"
                                type="number"
                                min="1"
                                value={points}
                                onChange={(event) => setPoints(event.target.value)}
                                required
                            />
                        </div>

                        <div className="admin-field">
                            <label htmlFor="challenge-flag">{machineEnabled ? "Seed Flag (optional for machine challenges)" : "Correct Flag"}</label>
                            <input
                                id="challenge-flag"
                                value={flag}
                                onChange={(event) => setFlag(event.target.value)}
                                placeholder={machineEnabled ? "Leave blank for a generated per-player flag" : "Example: flag{example}"}
                                required={!machineEnabled}
                            />
                        </div>


                        <div className="admin-field admin-machine-field">
                            <label htmlFor="machine-enabled">Challenge Environment</label>
                            <label className="admin-machine-toggle">
                                <input
                                    id="machine-enabled"
                                    type="checkbox"
                                    checked={machineEnabled}
                                    onChange={(event) => setMachineEnabled(event.target.checked)}
                                />
                                Launch an isolated Linux machine for each participant
                            </label>
                            {machineEnabled && (
                                <>
                                    <p className="admin-help-text">Uses the prepared image: ctf-linux-basics:v1</p>
                                    <label htmlFor="instance-ttl">Machine lifetime (minutes)</label>
                                    <input
                                        id="instance-ttl"
                                        type="number"
                                        min="5"
                                        max="240"
                                        value={instanceTtlMinutes}
                                        onChange={(event) => setInstanceTtlMinutes(event.target.value)}
                                    />
                                </>
                            )}
                        </div>

                        <div className="admin-field">
                            <label htmlFor="challenge-hint">Hint (Optional)</label>
                            <textarea
                                id="challenge-hint"
                                value={hint}
                                onChange={(event) => setHint(event.target.value)}
                                maxLength={1000}
                            />
                        </div>

                        <div className="admin-field">
                            <label htmlFor="hint-penalty">Hint Penalty</label>
                            <input
                                id="hint-penalty"
                                type="number"
                                min="0"
                                value={hintPenalty}
                                onChange={(event) => setHintPenalty(event.target.value)}
                                required
                            />
                        </div>
                    </div>

                    <button
                        type="submit"
                        className="admin-primary-button"
                        disabled={loadingChallenge}
                    >
                        {loadingChallenge ? "Creating..." : "Create Challenge"}
                    </button>
                </form>
            </section>

        </div>
    );
}

export default Admin;
