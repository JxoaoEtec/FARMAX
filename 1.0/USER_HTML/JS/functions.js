/* Screen changer */
function changeScreen(pagina) {
    window.location.href = pagina;
}

/* Olho de senha */
const passwordInput = document.getElementById("clientPass");
const toggleButton = document.getElementById("togglePassword");
const eyeIcon = document.getElementById("eyeIcon");

toggleButton.addEventListener("click", () => {
    const isPasswordHidden = passwordInput.type === "password";

    passwordInput.type = isPasswordHidden ? "text" : "password";

    eyeIcon.src = isPasswordHidden ? "IMG/eye-off.png": "IMG/eye.png";
});



/* =========================================================
   CADASTRO DE CLIENTE
   Mantem a pagina sem recarrega-la
   ========================================================= */

document.addEventListener("DOMContentLoaded", () => {

    const registerForm = document.getElementById(
        "client-register-form"
    );

    const toast = document.getElementById("toast-popup");
    const toastMessage = document.getElementById("toast-message");

    // Displays success and error messages
    function showToast(message, success = false) {

        toastMessage.textContent = message;

        toast.classList.remove("success", "error");

        toast.classList.add(
            success ? "success" : "error"
        );

        toast.classList.add("show");
    }

    // Handles the registration form
    registerForm.addEventListener("submit", async (event) => {

        // Prevents the browser from changing pages
        event.preventDefault();

        const formData = new FormData(registerForm);

        try {

            // Sends the registration data to PHP
            const response = await fetch(
                registerForm.action,
                {
                    method: "POST",
                    body: formData
                }
            );

            const data = await response.json();

            // Displays the PHP response
            showToast(data.message, data.success);

            // Clears the form only after successful registration
            if (data.success) {
                registerForm.reset();
            }

        } catch (error) {

            console.error("Registration error:", error);

            showToast(
                "Unable to connect to the server. Please try again."
            );

        }

    });

});

// Abre a janela dos termos
const modal = document.getElementById("terms-modal");

document.getElementById("open-terms").addEventListener("click", function(event) {
    event.preventDefault();
    modal.style.display = "flex";
});

// Fecha a janela
document.getElementById("close-terms").addEventListener("click", function() {
    modal.style.display = "none";
});

// Fecha ao clicar fora da caixa
modal.addEventListener("click", function(event) {
    if (event.target === modal) {
        modal.style.display = "none";
    }
});