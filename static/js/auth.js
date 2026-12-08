
document.addEventListener("DOMContentLoaded", function () {

    // =====================================
    // 1. SHOW / HIDE PASSWORD
    // =====================================

    const passwordToggleButtons = document.querySelectorAll(
        ".password-toggle"
    );

    passwordToggleButtons.forEach(function (button) {

        button.addEventListener("click", function () {

            const targetId = button.dataset.target;

            const passwordInput = document.getElementById(targetId);

            if (!passwordInput) {
                return;
            }

            if (passwordInput.type === "password") {

                passwordInput.type = "text";
                button.textContent = "Hide";
                button.setAttribute("aria-label", "Hide password");

            } else {

                passwordInput.type = "password";
                button.textContent = "Show";
                button.setAttribute("aria-label", "Show password");

            }

        });

    });


    // =====================================
    // 2. REGISTRATION FORM SUBMISSION
    // =====================================

    const registerForm = document.getElementById("registerForm");

    if (registerForm) {

        registerForm.addEventListener("submit", function () {

            const registerButton = document.getElementById(
                "registerButton"
            );

            const registerButtonText = document.getElementById(
                "registerButtonText"
            );

            if (registerButton.disabled) {
                return;
            }

            registerButton.disabled = true;

            registerButtonText.textContent = "Creating Account...";

        });

    }


    // =====================================
    // 3. LOGIN FORM SUBMISSION
    // =====================================

    const loginForm = document.getElementById("loginForm");

    if (loginForm) {

        loginForm.addEventListener("submit", function () {

            const loginButton = document.getElementById(
                "loginButton"
            );

            const loginButtonText = document.getElementById(
                "loginButtonText"
            );

            if (loginButton.disabled) {
                return;
            }

            loginButton.disabled = true;

            loginButtonText.textContent = "Logging in...";

        });

    }

});
