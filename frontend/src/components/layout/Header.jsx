import {
    Activity,
    Terminal,
} from "lucide-react";


function Header() {

    return (
        <header className="header">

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


            <div className="backend-status">

                <Activity size={16} />

                <span>
                    Backend
                </span>

                <span className="online-dot"></span>

                <strong>
                    ONLINE
                </strong>

            </div>

        </header>
    );
}

export default Header;