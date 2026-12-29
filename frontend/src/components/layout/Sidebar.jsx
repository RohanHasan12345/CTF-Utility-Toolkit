
import {
    Shield,
    LayoutDashboard,
    Binary,
    LockKeyhole,
    Hash,
    FileSearch,
    KeyRound,
    Regex,
    Calculator,
    Bot,
    Trophy,
    Medal,
    Settings,
} from "lucide-react";

import { useNavigate, useLocation } from "react-router-dom";


// ==========================================================
// TOOLKIT MENU SECTIONS
// ==========================================================

const menuSections = [
    {
        title: "MAIN",
        items: [
            {
                id: "dashboard",
                label: "Dashboard",
                icon: LayoutDashboard,
            },
        ],
    },
    {
        title: "ENCODING",
        items: [
            {
                id: "encoding",
                label: "Encoding",
                icon: Binary,
            },
        ],
    },
    {
        title: "CRYPTO",
        items: [
            {
                id: "ciphers",
                label: "Ciphers",
                icon: LockKeyhole,
            },
            {
                id: "hashes",
                label: "Hashes",
                icon: Hash,
            },
            {
                id: "jwt",
                label: "JWT",
                icon: KeyRound,
            },
        ],
    },
    {
        title: "ANALYSIS",
        items: [
            {
                id: "regex",
                label: "Regex",
                icon: Regex,
            },
            {
                id: "numbers",
                label: "Numbers",
                icon: Calculator,
            },
        ],
    },
    {
        title: "FILE TOOLS",
        items: [
            {
                id: "files",
                label: "File Analysis",
                icon: FileSearch,
            },
        ],
    },
    {
        title: "AI",
        items: [
            {
                id: "ai",
                label: "AI Assistant",
                icon: Bot,
            },
        ],
    },
];


// ==========================================================
// CTF PLATFORM MENU
// ==========================================================

const platformItems = [
    {
        path: "/competition",
        label: "Competition",
        icon: Trophy,
    },
    {
        path: "/leaderboard",
        label: "Leaderboard",
        icon: Medal,
    },
    {
        path: "/admin",
        label: "Admin Panel",
        icon: Settings,
    },
];


// ==========================================================
// SIDEBAR COMPONENT
// ==========================================================

function Sidebar({ activePage, setActivePage }) {

    // Navigate between application routes.
    const navigate = useNavigate();

    // Get the current URL to highlight the active route.
    const location = useLocation();

    return (
        <aside className="sidebar">

            {/* ==================================================
                LOGO
            ================================================== */}

            <div className="sidebar-logo">

                <div className="logo-icon">
                    <Shield size={22} />
                </div>

                <div>
                    <div className="logo-title">
                        CTF TOOLKIT
                    </div>

                    <div className="logo-subtitle">
                        SECURITY UTILITIES
                    </div>
                </div>

            </div>


            {/* ==================================================
                CTF PLATFORM NAVIGATION
            ================================================== */}

            <nav className="sidebar-nav">

                <div className="nav-section">

                    <div className="nav-section-title">
                        CTF PLATFORM
                    </div>

                    {platformItems.map((item) => {

                        const Icon = item.icon;

                        const isActive =
                            location.pathname === item.path;

                        return (
                            <button
                                key={item.path}
                                className={`nav-item ${
                                    isActive ? "active" : ""
                                }`}
                                onClick={() => navigate(item.path)}
                            >

                                <Icon size={18} />

                                <span>
                                    {item.label}
                                </span>

                            </button>
                        );
                    })}

                </div>


                {/* ==================================================
                    EXISTING TOOLKIT NAVIGATION
                ================================================== */}

                {menuSections.map((section) => (

                    <div
                        className="nav-section"
                        key={section.title}
                    >

                        <div className="nav-section-title">
                            {section.title}
                        </div>

                        {section.items.map((item) => {

                            const Icon = item.icon;

                            const isActive =
                                activePage === item.id &&
                                location.pathname === "/";

                            return (
                                <button
                                    key={item.id}
                                    className={`nav-item ${
                                        isActive ? "active" : ""
                                    }`}
                                    onClick={() => {
                                        // Return to the toolkit homepage
                                        // before selecting a toolkit utility.
                                        if (location.pathname !== "/") {
                                            navigate("/");
                                        }

                                        setActivePage(item.id);
                                    }}
                                >

                                    <Icon size={18} />

                                    <span>
                                        {item.label}
                                    </span>

                                </button>
                            );
                        })}

                    </div>

                ))}

            </nav>


            {/* ==================================================
                SIDEBAR FOOTER
            ================================================== */}

            <div className="sidebar-footer">

                <div className="status-dot"></div>

                <div>
                    <div className="status-title">
                        LOCAL MODE
                    </div>

                    <div className="status-subtitle">
                        Self-hosted toolkit
                    </div>
                </div>

            </div>

        </aside>
    );
}

export default Sidebar;
