
// ==========================================================
// REGISTER PAGE
// ==========================================================
// Allows new participants to create an account.
//
// Flow:
// 1. Enter username, email and password.
// 2. Send registration data to FastAPI.
// 3. Display success or error message.
// 4. Redirect to Login after successful registration.
// ==========================================================

import { useState } from "react";
import { useNavigate } from "react-router-dom";

// Import registration page styling.
import "./Register.css";


function Register() {

    // ------------------------------------------------------
    // FORM STATE
    // ------------------------------------------------------

    const [username, setUsername] = useState("");
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");

    // Controls password visibility.
    const [showPassword, setShowPassword] = useState(false);

    // Stores API response messages.
    const [error, setError] = useState("");
    const [success, setSuccess] = useState("");

    // Tracks registration request.
    const [loading, setLoading] = useState(false);

    // Navigation.
    const navigate = useNavigate();


    // ======================================================
    // HANDLE REGISTRATION
    // ======================================================

    const handleRegister = async (event) => {

        // Prevent browser page refresh.
        event.preventDefault();

        // Prevent duplicate requests.
        if (loading) return;

        // Clear previous messages.
        setError("");
        setSuccess("");

        // Basic input validation.
        const cleanUsername = username.trim();
        const cleanEmail = email.trim();

        if (!cleanUsername || !cleanEmail || !password) {
            setError("Please fill in all fields.");
            return;
        }

        // Start loading.
        setLoading(true);

        try {

            // --------------------------------------------------
            // SEND REQUEST TO FASTAPI
            // --------------------------------------------------

            const response = await fetch(
                "http://127.0.0.1:8000/api/auth/register",
                {
                    method: "POST",

                    headers: {
                        "Content-Type": "application/json",
                    },

                    body: JSON.stringify({
                        username: cleanUsername,
                        email: cleanEmail,
                        password: password,
                    }),
                }
            );

            // Read backend response safely.
            const data = await response.json();

            // --------------------------------------------------
            // HANDLE REGISTRATION FAILURE
            // --------------------------------------------------

            if (!response.ok) {

                setError(
                    typeof data.detail === "string"
                        ? data.detail
                        : "Registration failed. Please try again."
                );

                return;
            }

            // --------------------------------------------------
            // REGISTRATION SUCCESSFUL
            // --------------------------------------------------

            setSuccess("Account created successfully! Redirecting to Login...");

            // Redirect after showing success message.
            setTimeout(() => {
                navigate("/login");
            }, 1200);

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

        <div className="register-page">

            <div className="register-card">

                {/* PAGE HEADING */}

                <div className="register-header">

                    <h1>CTF Utility Toolkit</h1>

                    <div className="register-heading-line"></div>

                    <h2>Create Account</h2>

                    <p>
                        Register to participate in the CTF competition.
                    </p>

                </div>


                {/* ==========================================
                    REGISTRATION FORM
                ========================================== */}

                <form onSubmit={handleRegister}>

                    {/* USERNAME */}

                    <div className="register-form-group">

                        <label htmlFor="register-username">
                            Username
                        </label>

                        <input
                            id="register-username"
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


                    {/* EMAIL */}

                    <div className="register-form-group">

                        <label htmlFor="register-email">
                            Email
                        </label>

                        <input
                            id="register-email"
                            type="email"
                            value={email}
                            onChange={(event) =>
                                setEmail(event.target.value)
                            }
                            placeholder="Enter email address"
                            autoComplete="email"
                            required
                        />

                    </div>


                    {/* PASSWORD */}

                    <div className="register-form-group">

                        <label htmlFor="register-password">
                            Password
                        </label>

                        <div className="register-password-wrapper">

                            <input
                                id="register-password"
                                type={showPassword ? "text" : "password"}
                                value={password}
                                onChange={(event) =>
                                    setPassword(event.target.value)
                                }
                                placeholder="Enter password"
                                autoComplete="new-password"
                                required
                            />

                            <button
                                type="button"
                                className="register-password-toggle"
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
                            className="register-message register-error"
                            role="alert"
                        >
                            {error}
                        </div>
                    )}


                    {/* SUCCESS MESSAGE */}

                    {success && (
                        <div
                            className="register-message register-success"
                            role="status"
                        >
                            {success}
                        </div>
                    )}


                    {/* REGISTER BUTTON */}

                    <button
                        type="submit"
                        className="register-submit-button"
                        disabled={loading}
                    >
                        {loading
                            ? "Creating Account..."
                            : "Create Account"
                        }
                    </button>

                </form>


                {/* ==========================================
                    LOGIN LINK
                ========================================== */}

                <div className="register-login-section">

                    <p>Already have an account?</p>

                    <button
                        type="button"
                        className="register-login-button"
                        onClick={() => navigate("/login")}
                    >
                        Login
                    </button>

                </div>

            </div>

        </div>
    );
}

export default Register;
