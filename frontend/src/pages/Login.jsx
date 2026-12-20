
// ==========================================================
// LOGIN PAGE
// ==========================================================
// Allows participants to log in to the CTF platform.
//
// Flow:
// 1. Enter username and password.
// 2. Send credentials to FastAPI.
// 3. Receive JWT access token.
// 4. Store token and user information.
// 5. Navigate to the Competition page.
// ==========================================================

import { useState } from "react";
import { useNavigate } from "react-router-dom";

// Import Login page styling.
import "./Login.css";


function Login() {

    // ------------------------------------------------------
    // STATE
    // ------------------------------------------------------

    const [username, setUsername] = useState("");
    const [password, setPassword] = useState("");

    const [error, setError] = useState("");
    const [loading, setLoading] = useState(false);

    // Controls password visibility.
    const [showPassword, setShowPassword] = useState(false);

    // Navigation.
    const navigate = useNavigate();


    // ======================================================
    // HANDLE LOGIN
    // ======================================================

    const handleLogin = async (event) => {

        // Prevent browser page refresh.
        event.preventDefault();

        // Prevent duplicate login requests.
        if (loading) return;

        // Clear previous error.
        setError("");

        // Validate username and password.
        const cleanUsername = username.trim();

        if (!cleanUsername || !password) {
            setError("Please enter your username and password.");
            return;
        }

        // Start loading state.
        setLoading(true);

        try {

            // --------------------------------------------------
            // SEND LOGIN REQUEST TO FASTAPI
            // --------------------------------------------------

            const response = await fetch(
                "http://127.0.0.1:8000/api/auth/login",
                {
                    method: "POST",

                    headers: {
                        "Content-Type": "application/json",
                    },

                    body: JSON.stringify({
                        username: cleanUsername,
                        password: password,
                    }),
                }
            );


            // Read backend response.
            const data = await response.json();


            // --------------------------------------------------
            // HANDLE LOGIN FAILURE
            // --------------------------------------------------

            if (!response.ok) {

                setError(
                    typeof data.detail === "string"
                        ? data.detail
                        : "Login failed. Please check your credentials."
                );

                return;
            }


            // --------------------------------------------------
            // VALIDATE LOGIN RESPONSE
            // --------------------------------------------------

            if (!data.access_token || !data.user) {
                setError("Invalid response received from the server.");
                return;
            }


            // --------------------------------------------------
            // SAVE JWT ACCESS TOKEN
            // --------------------------------------------------

            localStorage.setItem(
                "access_token",
                data.access_token
            );


            // --------------------------------------------------
            // SAVE USER INFORMATION
            // --------------------------------------------------

            localStorage.setItem(
                "user",
                JSON.stringify(data.user)
            );


            // --------------------------------------------------
            // LOGIN SUCCESSFUL
            // --------------------------------------------------

            navigate("/competition");

        } catch (err) {

            // Backend unavailable or network error.
            setError("Unable to connect to the server. Please try again.");

        } finally {

            // Stop loading state.
            setLoading(false);
        }
    };


    // ======================================================
    // PAGE UI
    // ======================================================

    return (

        <div className="login-page">

            <div className="login-card">

                {/* PAGE HEADER */}

                <div className="login-header">

                    <h1>CTF Utility Toolkit</h1>

                    <div className="login-heading-line"></div>

                    <h2>Welcome Back</h2>

                    <p>
                        Login to participate in the CTF competition.
                    </p>

                </div>


                {/* ==========================================
                    LOGIN FORM
                ========================================== */}

                <form onSubmit={handleLogin}>

                    {/* USERNAME */}

                    <div className="login-form-group">

                        <label htmlFor="login-username">
                            Username
                        </label>

                        <input
                            id="login-username"
                            type="text"
                            value={username}
                            onChange={(event) =>
                                setUsername(event.target.value)
                            }
                            placeholder="Enter username"
                            autoComplete="username"
                            required
                        />

                    </div>


                    {/* PASSWORD */}

                    <div className="login-form-group">

                        <label htmlFor="login-password">
                            Password
                        </label>

                        <div className="login-password-wrapper">

                            <input
                                id="login-password"
                                type={showPassword ? "text" : "password"}
                                value={password}
                                onChange={(event) =>
                                    setPassword(event.target.value)
                                }
                                placeholder="Enter password"
                                autoComplete="current-password"
                                required
                            />

                            <button
                                type="button"
                                className="login-password-toggle"
                                onClick={() =>
                                    setShowPassword(!showPassword)
                                }
                                aria-label={
                                    showPassword
                                        ? "Hide password"
                                        : "Show password"
                                }
                            >
                                {showPassword ? "Hide" : "Show"}
                            </button>

                        </div>

                    </div>


                    {/* ERROR MESSAGE */}

                    {error && (
                        <div
                            className="login-error"
                            role="alert"
                        >
                            {error}
                        </div>
                    )}


                    {/* LOGIN BUTTON */}

                    <button
                        type="submit"
                        className="login-submit-button"
                        disabled={loading}
                    >
                        {loading ? "Logging in..." : "Login"}
                    </button>

                </form>


                {/* ==========================================
                    REGISTER LINK
                ========================================== */}

                <div className="login-register-section">

                    <p>Don't have an account?</p>

                    <button
                        type="button"
                        className="login-register-button"
                        onClick={() => navigate("/register")}
                    >
                        Register
                    </button>

                </div>

            </div>

        </div>
    );
}

export default Login;
