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
} from "lucide-react";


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


function Sidebar({ activePage, setActivePage }) {

    return (
        <aside className="sidebar">

            {/* Logo */}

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


            {/* Navigation */}

            <nav className="sidebar-nav">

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
                                activePage === item.id;

                            return (
                                <button
                                    key={item.id}
                                    className={`nav-item ${
                                        isActive
                                            ? "active"
                                            : ""
                                    }`}
                                    onClick={() =>
                                        setActivePage(item.id)
                                    }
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


            {/* Footer */}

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
