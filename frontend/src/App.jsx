import { useState } from "react";

import Sidebar from "./components/layout/Sidebar";
import Header from "./components/layout/Header";

import Dashboard from "./pages/Dashboard";
import Encoding from "./pages/Encoding";
import Ciphers from "./pages/Ciphers";
import Hashes from "./pages/Hashes";
import Files from "./pages/Files";
import JWT from "./pages/JWT";
import Regex from "./pages/Regex";
import Numbers from "./pages/Numbers";
import AI from "./pages/AI";

import "./index.css";


function App() {
    const [activePage, setActivePage] = useState("dashboard");

    const renderPage = () => {
        switch (activePage) {
            case "encoding":
                return <Encoding />;

            case "ciphers":
                return <Ciphers />;

            case "hashes":
                return <Hashes />;

            case "files":
                return <Files />;

            case "jwt":
                return <JWT />;

            case "regex":
                return <Regex />;

            case "numbers":
                return <Numbers />;

            case "ai":
                return <AI />;

            default:
                return <Dashboard setActivePage={setActivePage} />;
        }
    };

    return (
        <div className="app">

            <Sidebar
                activePage={activePage}
                setActivePage={setActivePage}
            />

            <div className="main-area">

                <Header />

                <main className="page-content">
                    {renderPage()}
                </main>

            </div>

        </div>
    );
}

export default App;