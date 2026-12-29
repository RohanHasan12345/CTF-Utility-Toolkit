import { BrowserRouter, Routes, Route } from "react-router-dom";
import { useState } from "react";


import Register from "./pages/Register";
import Login from "./pages/Login";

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
import Competition from "./pages/Competition";
import MachineWorkspace from "./pages/MachineWorkspace";
import Admin from "./pages/Admin";
import Leaderboard from "./pages/Leaderboard";

import "./index.css";



// ==========================================================
// TOOLKIT LAYOUT
// ==========================================================
// This keeps the original Sidebar + Header structure.
// ==========================================================

function ToolkitLayout() {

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
                return (
                    <Dashboard
                        setActivePage={setActivePage}
                    />
                );
        }
    };

    return (
        <div className="app">

            {/* Existing sidebar */}
            <Sidebar
                activePage={activePage}
                setActivePage={setActivePage}
            />

            <div className="main-area">

                {/* Existing header */}
                <Header />

                <main className="page-content">
                    {renderPage()}
                </main>

            </div>

        </div>
    );
}






// ==========================================================
// MAIN APP
// ==========================================================

function App() {

    return (
        <BrowserRouter>

            <Routes>

                {/* ==================================================
                    EXISTING TOOLKIT
                    ================================================== */}

                <Route
                    path="/*"
                    element={<ToolkitLayout />}
                />


                {/* ==================================================
                    CTF PLATFORM
                    ================================================== */}

                <Route
                    path="/login"
                    element={<Login />}
                />

                <Route
                    path="/register"
                    element={<Register />}
                />

                <Route
                    path="/competition"
                    element={<Competition />}
                />

                <Route
                    path="/machine/:instanceId"
                    element={<MachineWorkspace />}
                />

                <Route
                    path="/leaderboard"
                    element={<Leaderboard />}
                />

                <Route
                    path="/admin"
                    element={<Admin />}
                />


            </Routes>

        </BrowserRouter>
    );
}

export default App;