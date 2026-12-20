
// TravelMate AI - Authentication Service

document.addEventListener("DOMContentLoaded", function () {

    initializeLogin();

    initializeRegistration();

    initializePasswordToggle();

});

// Display Authentication Messages

function showAuthMessage(message, type = "error") {

    const messageBox = document.getElementById("authMessage");

    if (!messageBox) {
        return;
    }

    messageBox.textContent = message;

    messageBox.className = `auth-message ${type}`;

    messageBox.hidden = false;

}

// Button Loading State

function setAuthLoading(isLoading, buttonText) {

    const button = document.getElementById("submitButton");

    if (!button) {
        return;
    }

    button.disabled = isLoading;

    button.textContent = buttonText;

}

// User Registration

function initializeRegistration() {

    const form = document.getElementById("registerForm");

    if (!form) {
        return;
    }

    form.addEventListener("submit", async function (event) {

        event.preventDefault();

        const fullName =
            document.getElementById("fullName").value.trim();

        const email =
            document.getElementById("email").value.trim();

        const password =
            document.getElementById("password").value;

        const confirmPassword =
            document.getElementById("confirmPassword").value;

        if (fullName.length < 2) {

            showAuthMessage("Please enter your full name.");

            return;

        }

        if (password !== confirmPassword) {

            showAuthMessage("Passwords do not match.");

            return;

        }

        if (password.length < 8) {

            showAuthMessage(
                "Password must contain at least 8 characters."
            );

            return;

        }

        setAuthLoading(true, "Creating account...");

        try {

            await API.post("/auth/register", {

                full_name: fullName,

                email: email,

                password: password

            });

            showAuthMessage(
                "Account created successfully. Redirecting to login...",
                "success"
            );

            form.reset();

            setTimeout(function () {

                window.location.href = "login.html";

            }, 1200);

        } catch (error) {

            showAuthMessage(error.message);

            setAuthLoading(false, "Create Account");

        }

    });

}

// User Login

function initializeLogin() {

    const form = document.getElementById("loginForm");

    if (!form) {
        return;
    }

    form.addEventListener("submit", async function (event) {

        event.preventDefault();

        const email =
            document.getElementById("email").value.trim();

        const password =
            document.getElementById("password").value;

        setAuthLoading(true, "Logging in...");

        try {

            removeToken();

            const response = await API.post("/auth/login", {

                email: email,

                password: password

            });

            if (!response?.access_token) {

                throw new Error("Access token was not received.");

            }

            saveToken(response.access_token);

            await API.get("/users/me");

            showAuthMessage(
                "Login successful!",
                "success"
            );

            setTimeout(function () {

                window.location.href = "index.html";

            }, 800);

        } catch (error) {

            removeToken();

            showAuthMessage(error.message);

            setAuthLoading(false, "Log in");

        }

    });

}

// Show or Hide Password

function initializePasswordToggle() {

    const buttons =
        document.querySelectorAll(".password-toggle");

    buttons.forEach(function (button) {

        button.addEventListener("click", function () {

            const input = document.getElementById(
                button.dataset.target
            );

            if (!input) {
                return;
            }

            const isHidden = input.type === "password";

            input.type = isHidden ? "text" : "password";

            button.innerHTML = isHidden
                ? '<i data-lucide="eye-off"></i>'
                : '<i data-lucide="eye"></i>';

            button.setAttribute(
                "aria-label",
                isHidden ? "Hide password" : "Show password"
            );

            if (window.lucide) {
                lucide.createIcons();
            }

        });

    });

}

// Check Login Status

function isAuthenticated() {

    return Boolean(getToken());

}

// Protect Private Pages

async function requireAuth() {

    if (!getToken()) {

        window.location.replace("login.html");

        return null;

    }

    try {

        return await API.get("/users/me");

    } catch (error) {

        if (!getToken()) {

            window.location.replace("login.html");

            return null;

        }

        throw error;

    }

}

// Logout

function logout() {

    removeToken();

    window.location.replace("login.html");

}