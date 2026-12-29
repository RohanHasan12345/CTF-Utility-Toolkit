import { useEffect, useState } from "react";
import { useNavigate, useParams, useLocation } from "react-router-dom";
import MachineTerminal from "../components/MachineTerminal";
import "./MachineWorkspace.css";

const API_URL = "http://127.0.0.1:8000/api";

async function request(path, options = {}) {
    const token = localStorage.getItem("access_token");
    const response = await fetch(`${API_URL}${path}`, {
        ...options,
        headers: {
            Authorization: `Bearer ${token}`,
            ...(options.headers || {}),
        },
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.detail || "Request failed.");
    return data;
}

export default function MachineWorkspace() {
    const { instanceId } = useParams();
    const navigate = useNavigate();
    const location = useLocation();
    const [instance, setInstance] = useState(null);
    const [challenge, setChallenge] = useState(location.state?.challenge || null);
    const [competition, setCompetition] = useState(location.state?.competition || null);
    const [flag, setFlag] = useState("");
    const [submitting, setSubmitting] = useState(false);
    const [stopping, setStopping] = useState(false);
    const [error, setError] = useState("");
    const [notice, setNotice] = useState("");

    useEffect(() => {
        let cancelled = false;
        async function loadWorkspace() {
            try {
                const status = await request(`/instances/${instanceId}`);
                if (cancelled) return;
                setInstance(status);
                let currentCompetition = location.state?.competition || null;
                if (!currentCompetition || currentCompetition.id !== status.competition_id) {
                    const result = await request("/competitions/current");
                    currentCompetition = result.competition;
                }
                if (!currentCompetition) throw new Error("The competition is no longer available.");
                if (cancelled) return;
                setCompetition(currentCompetition);
                if (!location.state?.challenge || location.state.challenge.id !== status.challenge_id) {
                    const result = await request(`/challenges/competition/${status.competition_id}`);
                    const found = (result.challenges || []).find(item => item.id === status.challenge_id);
                    if (!found) throw new Error("Challenge details could not be loaded.");
                    setChallenge(found);
                }
            } catch (err) {
                if (!cancelled) setError(err.message);
            }
        }
        loadWorkspace();
        return () => { cancelled = true; };
    }, [instanceId, location.state]);

    async function submitFlag(event) {
        event.preventDefault();
        if (!flag.trim()) return;
        setSubmitting(true);
        setError("");
        setNotice("");
        try {
            const result = await request("/challenges/submit", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    challenge_id: challenge.id,
                    instance_id: instanceId,
                    flag: flag.trim(),
                }),
            });
            if (result.correct) {
                setNotice(`Correct flag — ${result.points_awarded} points awarded. Total score: ${result.total_score}.`);
                setFlag("");
            } else {
                setError(result.message || "Incorrect flag. Keep investigating.");
            }
        } catch (err) {
            setError(err.message);
        } finally {
            setSubmitting(false);
        }
    }

    async function stopMachine() {
        setStopping(true);
        setError("");
        try {
            await request(`/instances/${instanceId}/stop`, { method: "POST" });
            navigate("/competition", { state: { challenge, competition } });
        } catch (err) {
            setError(err.message);
        } finally {
            setStopping(false);
        }
    }

    return (
        <main className="machine-workspace">
            <header className="workspace-topbar">
                <button type="button" className="workspace-back" onClick={() => navigate("/competition", { state: { challenge, competition } })}>← Challenges</button>
                <div className="workspace-brand"><span className="workspace-live-dot" /> ISOLATED LINUX ENVIRONMENT</div>
                <button type="button" className="workspace-stop" onClick={stopMachine} disabled={stopping}>{stopping ? "Stopping…" : "Stop machine"}</button>
            </header>

            <section className="workspace-heading">
                <div>
                    <p className="workspace-eyebrow">{competition?.name || "CTF COMPETITION"} / MACHINE CHALLENGE</p>
                    <h1>{challenge?.name || "Loading challenge…"}</h1>
                    <p>{challenge?.description || "Your private Linux environment is ready. Investigate the machine and locate the challenge flag."}</p>
                    {instance?.expires_at && <p className="workspace-expiry">Session expires: {new Date(instance.expires_at).toLocaleString()}</p>}
                </div>
                <div className="workspace-meta">
                    <span>{challenge?.category || "Linux"}</span>
                    <span>{challenge?.difficulty || "Machine"}</span>
                    <strong>{challenge?.points ?? "—"} PTS</strong>
                </div>
            </section>

            <div className="workspace-layout">
                <section className="workspace-terminal-panel">
                    <div className="workspace-panel-heading">
                        <div><span className="workspace-panel-dot" /> TERMINAL SESSION</div>
                        <span>Ubuntu · isolated container</span>
                    </div>
                    {instance?.status === "running" ? (
                        <MachineTerminal instanceId={instanceId} />
                    ) : (
                        <div className="workspace-machine-unavailable">
                            <strong>Machine is {instance?.status || "unavailable"}.</strong>
                            <p>Return to the challenge arena to launch a new environment.</p>
                        </div>
                    )}
                    <p className="workspace-terminal-help">This shell is running inside your own container. It is isolated from other participants and the host system.</p>
                </section>

                <aside className="workspace-sidebar">
                    <section className="workspace-card">
                        <p className="workspace-eyebrow">MISSION BRIEF</p>
                        <h2>Find the flag</h2>
                        <p>Explore the Linux filesystem, inspect files and directories, and identify the hidden flag. Submit the exact flag string below.</p>
                        <div className="workspace-command-list">
                            <code>whoami</code><code>pwd</code><code>ls -la</code><code>find / -type f 2&gt;/dev/null</code>
                        </div>
                    </section>

                    <section className="workspace-card workspace-submit-card">
                        <p className="workspace-eyebrow">FLAG SUBMISSION</p>
                        <form onSubmit={submitFlag}>
                            <label htmlFor="workspace-flag">Recovered flag</label>
                            <input id="workspace-flag" value={flag} onChange={event => setFlag(event.target.value)} placeholder="CTF{...}" autoComplete="off" spellCheck="false" />
                            <button type="submit" disabled={submitting || !challenge || instance?.status !== "running" || !flag.trim()}>{submitting ? "Checking…" : "Submit flag"}</button>
                        </form>
                        {error && <p className="workspace-error" role="alert">{error}</p>}
                        {notice && <p className="workspace-success" role="status">{notice}</p>}
                    </section>

                    <section className="workspace-card workspace-tools-card">
                        <p className="workspace-eyebrow">NEED A HAND?</p>
                        <h2>CTF Utility Toolkit</h2>
                        <p>Use the platform's encoding, hashing, file analysis, regex and AI utilities without losing your machine session.</p>
                        <button type="button" onClick={() => navigate("/", { state: { challenge, competition, machineInstanceId: instanceId } })}>Open analysis tools ↗</button>
                    </section>
                </aside>
            </div>
        </main>
    );
}
