import {
    Activity,
    Terminal,
    Trophy,
} from "lucide-react";

import { useLocation, useNavigate } from "react-router-dom";

function Header() {

    // Access challenge information passed through navigation state.
    const location = useLocation();
    const navigate = useNavigate();

    const selectedChallenge = location.state?.challenge;
    const selectedCompetition = location.state?.competition;
    const machineInstanceId = location.state?.machineInstanceId;

    return (
        <header className="header">

            {/* Left side: Toolkit branding */}
            <div className="header-left">

                <div className="terminal-icon">
                    <Terminal size={17} />
                </div>

                <div>
                    <div className="header-title">
                        CTF Utility Toolkit
                    </div>

                    <div className="header-subtitle">
                        Cybersecurity analysis workspace
                    </div>
                </div>

            </div>

            {/* Right side: Active challenge and backend status */}
            <div className="header-right">

                {selectedChallenge && (
                    <button
                        className="header-challenge-button"
                        type="button"
                        onClick={() => navigate(
                            machineInstanceId ? `/machine/${machineInstanceId}` : "/competition",
                            { state: { challenge: selectedChallenge, competition: selectedCompetition } }
                        )}
                    >
                        <Trophy size={15} />
                        <span>{selectedChallenge.name}</span>
                        <strong>{machineInstanceId ? "BACK TO MACHINE" : "BACK TO CHALLENGE"}</strong>
                    </button>
                )}

                <div className="backend-status">

                    <Activity size={16} />

                    <span>Backend</span>

                    <span className="online-dot"></span>

                    <strong>ONLINE</strong>

                </div>

            </div>

        </header>
    );
}

export default Header;