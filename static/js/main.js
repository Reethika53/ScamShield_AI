document.addEventListener("DOMContentLoaded", () => {
    const logoutButton = document.getElementById("logout-btn");

    if (logoutButton) {
        logoutButton.addEventListener("click", async () => {
            try {
                const response = await fetch("/api/auth/logout", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({})
                });

                if (response.ok || response.status === 401) {
                    window.location.href = "/login";
                } else {
                    alert("Logout failed. Please try again.");
                }
            } catch (error) {
                alert("Unable to connect to the server.");
            }
        });
    }
});