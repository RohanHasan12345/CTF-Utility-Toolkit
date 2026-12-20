
import { useEffect, useState } from "react";

// Backend API base URL.
const API_URL = "http://127.0.0.1:8000/api";

function Leaderboard() {

    // ======================================================
    // STATE MANAGEMENT
    // ======================================================

    const [competition, setCompetition] = useState(null);
    const [leaderboard, setLeaderboard] = useState([]);

    const [loading, setLoading] = useState(true);
    const [refreshing, setRefreshing] = useState(false);
    const [error, setError] = useState("");

    // Get the currently logged-in user's information.
    const currentUser = JSON.parse(
        localStorage.getItem("user") || "null"
    );

    // ======================================================
    // LOAD LEADERBOARD
    // ======================================================

    async function loadLeaderboard(isRefresh = false) {

        // Show the appropriate loading state.
        if (isRefresh) {
            setRefreshing(true);
        } else {
            setLoading(true);
        }

        setError("");

        try {

            // Fetch the current competition.
            const competitionResponse = await fetch(
                `${API_URL}/competitions/current`
            );

            const competitionData = await competitionResponse.json();

            if (!competitionResponse.ok) {
                throw new Error("Could not load competition.");
            }

            const currentCompetition = competitionData.competition;

            // Stop if no competition exists.
            if (!currentCompetition) {
                setCompetition(null);
                setLeaderboard([]);
                throw new Error("No active or upcoming competition found.");
            }

            setCompetition(currentCompetition);

            // Fetch leaderboard participants.
            const leaderboardResponse = await fetch(
                `${API_URL}/competitions/${currentCompetition.id}/leaderboard`
            );

            const leaderboardData = await leaderboardResponse.json();

            if (!leaderboardResponse.ok) {
                throw new Error(
                    leaderboardData.detail || "Could not load leaderboard."
                );
            }

            // Save leaderboard results.
            setLeaderboard(leaderboardData.leaderboard || []);

        } catch (err) {

            setError(err.message || "Something went wrong.");

        } finally {

            setLoading(false);
            setRefreshing(false);
        }
    }

    // ======================================================
    // LOAD DATA WHEN PAGE OPENS
    // ======================================================

    useEffect(() => {
        loadLeaderboard();
    }, []);

    // ======================================================
    // LOADING STATE
    // ======================================================

    if (loading) {
        return <p>Loading leaderboard...</p>;
    }

    // ======================================================
    // ERROR STATE
    // ======================================================

    if (error && !competition) {
        return <p role="alert">{error}</p>;
    }

    // ======================================================
    // LEADERBOARD UI
    // ======================================================

    return (
        <div className="leaderboard-page">

            <h1>Competition Leaderboard</h1>

            {competition && (
                <p>
                    Competition: <strong>{competition.name}</strong>
                </p>
            )}

            {/* ======================================================
                TOP THREE PODIUM
            ====================================================== */}

            {leaderboard.length > 0 && (
                <div className="leaderboard-podium">

                    {[2, 1, 3].map((rank) => {

                        // Find the participant at this rank.
                        const player = leaderboard.find(
                            (item) => item.rank === rank
                        );

                        // Skip empty positions.
                        if (!player) return null;

                        return (
                            <div
                                key={rank}
                                className={`podium-card podium-rank-${rank}`}
                            >
                                <span className="podium-medal">
                                    {rank === 1 ? "🥇" :
                                    rank === 2 ? "🥈" : "🥉"}
                                </span>

                                <h3>{player.username}</h3>

                                <strong>{player.score} POINTS</strong>

                                <span>RANK #{rank}</span>
                            </div>
                        );
                    })}

                </div>
            )}

            {/* Refresh leaderboard button */}
            <button
                type="button"
                onClick={() => loadLeaderboard(true)}
                disabled={refreshing}
            >
                {refreshing ? "Refreshing..." : "Refresh Leaderboard"}
            </button>

            {/* Display refresh or loading errors */}
            {error && <p role="alert">{error}</p>}

            {/* Empty leaderboard */}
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

                        {leaderboard.map((player) => {

                            // Check whether this row belongs to the logged-in user.
                            const isCurrentUser =
                                player.username === currentUser?.username;

                            // Assign a special class to the top three positions.
                            const rankClass =
                                player.rank === 1 ? "rank-first" :
                                player.rank === 2 ? "rank-second" :
                                player.rank === 3 ? "rank-third" : "";

                            return (
                                <tr
                                    key={player.rank}
                                    className={`${rankClass} ${
                                        isCurrentUser ? "current-user-row" : ""
                                    }`}
                                >

                                    <td>
                                        {player.rank === 1 ? "🥇" :
                                         player.rank === 2 ? "🥈" :
                                         player.rank === 3 ? "🥉" :
                                         player.rank}
                                    </td>

                                    <td>
                                        {player.username}

                                        {isCurrentUser && (
                                            <strong> (You)</strong>
                                        )}
                                    </td>

                                    <td>{player.score}</td>

                                </tr>
                            );
                        })}

                    </tbody>

                </table>
            )}

        </div>
    );
}

export default Leaderboard;
