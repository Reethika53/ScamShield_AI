document.addEventListener("DOMContentLoaded", () => {

    const loginForm = document.getElementById("login-form");
    const registerForm = document.getElementById("register-form");
    const messageBox = document.getElementById("auth-message");

    function showMessage(message, type) {
        messageBox.textContent = message;
        messageBox.className = `auth-message ${type}`;
        messageBox.hidden = false;
    }

    // Show or hide password
    document.querySelectorAll(".password-toggle").forEach(button => {
        button.addEventListener("click", () => {
            const input = document.getElementById(button.dataset.target);

            const isHidden = input.type === "password";

            input.type = isHidden ? "text" : "password";
            button.textContent = isHidden ? "Hide" : "Show";
        });
    });

    // Registration
    if (registerForm) {
        registerForm.addEventListener("submit", async event => {
            event.preventDefault();

            const name = document.getElementById("name").value.trim();
            const email = document.getElementById("email").value.trim();
            const password = document.getElementById("password").value;

            const confirmPassword =
                document.getElementById("confirm-password").value;

            if (password !== confirmPassword) {
                showMessage("Passwords do not match.", "error");
                return;
            }

            const button = registerForm.querySelector(
                "button[type='submit']"
            );

            button.disabled = true;
            button.textContent = "Creating Account...";

            try {
                const response = await fetch("/api/auth/register", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        name,
                        email,
                        password
                    })
                });

                const data = await response.json();

                if (response.ok) {
                    showMessage(
                        "Account created successfully! Redirecting...",
                        "success"
                    );

                    setTimeout(() => {
                        window.location.href = "/login";
                    }, 1000);
                } else {
                    showMessage(
                        data.error || "Registration failed.",
                        "error"
                    );
                }

            } catch (error) {
                showMessage("Unable to connect to server.", "error");
            } finally {
                button.disabled = false;
                button.textContent = "Create Account";
            }
        });
    }

    // Login
    if (loginForm) {
        loginForm.addEventListener("submit", async event => {
            event.preventDefault();

            const email = document.getElementById("email").value.trim();
            const password = document.getElementById("password").value;

            const button = loginForm.querySelector(
                "button[type='submit']"
            );

            button.disabled = true;
            button.textContent = "Signing In...";

            try {
                const response = await fetch("/api/auth/login", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        email,
                        password
                    })
                });

                const data = await response.json();

                if (response.ok) {
                    showMessage("Login successful!", "success");

                    window.location.href = "/dashboard";
                } else {
                    showMessage(
                        data.error || "Login failed.",
                        "error"
                    );
                }

            } catch (error) {
                showMessage("Unable to connect to server.", "error");
            } finally {
                button.disabled = false;
                button.textContent = "Sign In";
            }
        });
    }

});